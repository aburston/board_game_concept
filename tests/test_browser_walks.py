"""The interface, walked in a real browser.

`test_static_serving.py` reads the page's source and `test_web_flow.py`
drives the contract the page calls; neither opens the page. These do: a
deployment is served on a local port and a script under `tests/browser/`
drives it with Playwright the way a person would, failing with a sentence
the first time the page is not as it should be.

They need Node with Playwright and its browser. Where those are not
installed the walks are skipped, saying so, and nothing else in the suite
depends on them.
"""

import json
import os
import shutil
import subprocess
import sys
import threading

import pytest
from werkzeug.serving import make_server

sys.path.insert(0, os.path.dirname(__file__))

from conftest import (OBSERVER_PASSWORD, PLAYER_PASSWORD,       # noqa: E402
                      authorise, make_admin, make_observer,
                      make_player, past_basics, past_hacker, past_workshop)
from game_harness import DEFAULT_BACKEND, GameHarness           # noqa: E402
from board_game_concept.domain import army                      # noqa: E402
from board_game_concept.http.app import create_app              # noqa: E402
from board_game_concept.service import campaign as campaigns    # noqa: E402
from board_game_concept.service import registry                 # noqa: E402
from board_game_concept.storage.campaign_store import (         # noqa: E402
    make_campaign_store)

WALKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'browser')


def _has_a_browser():
    node = shutil.which('node')
    if node is None:
        return False
    probe = subprocess.run(
        [node, '-e', "require('playwright')"], cwd=WALKS,
        capture_output=True, check=False)
    return probe.returncode == 0


pytestmark = pytest.mark.skipif(
    not _has_a_browser(),
    reason='the browser walks need Node with Playwright installed')


@pytest.fixture(name='served')
def _served(request, tmp_path):
    """A deployment served on a local port: `(app, base url, base path)`."""
    app = create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND,
                     **getattr(request, 'param', {}))
    server = make_server('127.0.0.1', 0, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield app, f'http://127.0.0.1:{server.server_port}', tmp_path
    finally:
        server.shutdown()
        thread.join(timeout=5)


def run_walk(name, **arguments):
    """Run one walk and fail with what it said if it did not pass."""
    done = subprocess.run(
        ['node', os.path.join(WALKS, f'{name}.cjs'), json.dumps(arguments)],
        cwd=WALKS, capture_output=True, text=True, timeout=180, check=False)
    assert done.returncode == 0, (done.stderr or done.stdout).strip()


def a_stock_game(base_path, gameno, size=army.DEFAULT_SIZE_X):
    harness = GameHarness(base_path, gameno=gameno)
    harness.create(size, size, [1, 2])
    assert harness.session(1).clientSave()
    assert harness.session(2).clientSave()
    harness.play()
    return harness


def forget_the_lines(harness):
    """Leave a game's record as one kept before lines were recorded."""
    repository = harness.repository()
    with repository.held():
        for turn in repository.turn_numbers():
            record = repository.read_turn(turn)
            for trace in record.get('traces') or []:
                trace.pop('ran', None)
            repository.write_turn(turn, record)


def test_the_replay_marks_what_a_program_ran(served):
    app, base, base_path = served
    a_stock_game(base_path, 'stock')
    forget_the_lines(a_stock_game(base_path, 'old'))
    for gameno in ('stock', 'old'):
        authorise(app, gameno, 2, username='walker')
    run_walk('replay_marks', base=base, username='walker',
             password=PLAYER_PASSWORD, seat=2, unit='runner1',
             enemy='1/runner1')


def test_turns_are_shown_in_the_order_they_are_asked_for(served):
    app, base, base_path = served
    a_stock_game(base_path, 'stock')
    authorise(app, 'stock', 2, username='walker')
    run_walk('turns_in_order', base=base, username='walker',
             password=PLAYER_PASSWORD, seat=2)


@pytest.mark.parametrize('part', ['fight', 'slides', 'pace', 'speeds',
                                  'known', 'hidden'])
def test_units_slide_and_turns_keep_the_beat(served, part):
    app, base, base_path = served
    # a small board, on which the two armies meet on the fourth turn
    a_stock_game(base_path, 'stock', size=8)
    a_campaign(app, base_path, 'walker').add_type(RUNNER, [FORWARD])
    authorise(app, 'stock', 2, username='walker')
    run_walk('movement', base=base, username='walker',
             password=PLAYER_PASSWORD, seat=2, part=part)


MARCH = '#include <unit.h>\nint main(void) {{ move({}); return 0; }}\n'


def a_game_of_three(base_path, gameno):
    """Players 1 and 3 walk into one another a long way from player 2, who is
    told nothing of it. Answers the turn they meet on."""
    harness = GameHarness(base_path, gameno=gameno)
    harness.create(6, 6, [1, 2, 3], budget=200)
    for number, (x, y), way in ((1, (0, 0), 'EAST'), (3, (4, 0), 'WEST')):
        harness.publish_setup(
            number, [('Walker', 'W', 1, 9, 20, 2, MARCH.format(way))],
            [('Walker', f'walker{number}', x, y)])
    harness.publish_setup(2, [('Post', 'P', 0, 9, 9)], [('Post', 'post', 5, 5)])
    harness.play()
    repository = harness.repository()
    return next(turn for turn in repository.turn_numbers() if any(
        event['kind'] == 'attacked'
        for event in repository.read_turn(turn).get('events') or []))


@pytest.mark.parametrize('part', ['press', 'none', 'fighting', 'told',
                                  'result', 'units', 'armoury', 'unkept',
                                  'control',
                                  'control on a phone',
                                  'finger on a phone'])
def test_what_is_heard_and_how_it_is_turned_down(served, part):
    app, base, base_path = served
    part, _, phone = part.partition(' on a ')
    quiet = None
    if part == 'told':
        quiet = a_game_of_three(base_path, 'three')
        authorise(app, 'three', 2, username='listener')
    elif part in ('press', 'none', 'fighting', 'control'):
        # a small board, on which the two armies meet on the fourth turn
        a_stock_game(base_path, 'stock', size=8)
        authorise(app, 'stock', 2, username='listener')
    if part == 'armoury':
        # types to deploy, and nothing deployed
        harness = GameHarness(base_path, gameno='open')
        harness.create(army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
        harness.take_back_default_army([2])
        authorise(app, 'open', 2, username='listener')
    if part in ('result', 'units', 'control', 'unkept', 'finger'):
        a_campaign(app, base_path, 'listener').add_type(RUNNER, [FORWARD])
        loser = having_said(a_campaign(app, base_path, 'loser'), 1)
        loser.add_type(RUNNER, [FORWARD])
        loser.arrange('2', [{'type': 'Runner', 'x': 7, 'y': 15}], 'runner1')
    run_walk('sounds', base=base, username='listener', loser='loser',
             password=PLAYER_PASSWORD, seat=2, part=part, quiet=quiet,
             phone=phone and ('finger' if part == 'finger' else 'keys'))


@pytest.mark.parametrize('part', ['fight', 'long', 'speeds', 'brought in',
                                  'stalled', 'screens', 'themes'])
def test_the_music_and_the_turns_keep_together(served, part):
    app, base, base_path = served
    a_stock_game(base_path, 'stock')
    GameHarness(base_path, gameno='open').create(
        army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
    listener = a_campaign(app, base_path, 'listener')
    listener.add_type(RUNNER, [FORWARD])
    if part == 'themes':
        # a level of every chapter may be opened
        having_finished(listener)
    for gameno in ('stock', 'open'):
        authorise(app, gameno, 2, username='listener')
    run_walk('music', base=base, username='listener',
             password=PLAYER_PASSWORD, seat=2, part=part,
             third=campaigns.doctrines()[2].key)


def test_a_crowd_of_sounds_is_not_distorted(served):
    app, base, _base_path = served
    make_player(app, 'listener')
    run_walk('limits', base=base, username='listener',
             password=PLAYER_PASSWORD)


def test_rows_are_divided_into_pages_by_what_fits(served):
    _app, base, _base_path = served
    run_walk('pages', base=base)


# --- the campaign


RUNNER = {'name': 'Runner', 'symbol': 'r', 'attack': 2, 'health': 4,
          'energy': 10, 'compute': 1}
FORWARD = {'when': {'id': 'always'}, 'do': {'id': 'forward'}}


def a_campaign(app, base_path, username):
    """The campaign of a registered account, reached round the outside so
    that a walk can begin from wherever it is about: at the beginning of
    Workshop, unless something more is said to be won."""
    return past_basics(a_beginner(app, base_path, username))


def a_beginner(app, base_path, username, upto=1):
    """The campaign of a registered account at this level of Basics."""
    account = make_player(app, username)
    campaign = campaigns.Campaign(
        make_campaign_store(DEFAULT_BACKEND, str(base_path)),
        account.account_id)
    document = campaign.read()
    for level in campaigns.basics()[:upto - 1]:
        document['steps'][level.key] = {'fought': 1, 'won': 1}
    campaign.store.write(campaign.account_id, document)
    return campaign


def having_won(campaign, *steps):
    """Win these steps with their reference armies."""
    for step in steps:
        campaigns.with_reference(campaign, str(step))
        assert campaign.fight(str(step))['result'] == campaigns.WON
    return campaign


def having_said(campaign, *steps):
    """Say these steps are won, without the fights."""
    document = campaign.read()
    document['won'] = list(steps)
    campaign.store.write(campaign.account_id, document)
    return campaign


def having_finished(campaign):
    """Say every level is won that leads to another."""
    return past_workshop(campaign, command=len(campaigns.command_levels()))


def test_a_player_arrives_where_they_are_wanted(served):
    app, base, base_path = served
    harness = GameHarness(base_path, gameno='lobby1')
    harness.create(army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
    make_observer(app)
    make_admin(app, PLAYER_PASSWORD)
    veteran = having_won(a_campaign(app, base_path, 'veteran'), 1, 2)
    document = veteran.read()
    document['steps']['1']['best']['points'] += 1
    veteran.store.write(veteran.account_id, document)
    authorise(app, 'lobby1', 1, username='veteran')
    having_finished(a_campaign(app, base_path, 'master'))
    past_workshop(a_campaign(app, base_path, 'finisher'))
    run_walk('campaign_arrival', base=base, password=PLAYER_PASSWORD,
             observerPassword=OBSERVER_PASSWORD, gameno='lobby1',
             steps=len(campaigns.ladder()))


@pytest.mark.parametrize('part, phone, keys', [
    ('choosing', None, False), ('choosing', 'finger', False),
    ('clearing', None, False), ('clearing', 'finger', False),
    ('clearing', None, True), ('closing', None, False),
    ('waiting', None, False), ('tabs', None, False), ('icons', None, False),
    ('fits', None, False), ('observer', None, False),
    ('unreachable', None, False)])
def test_a_save_is_chosen_and_settings_opened_over_anything(
        served, part, phone, keys):
    app, base, base_path = served
    password = PLAYER_PASSWORD
    if part == 'observer':
        make_observer(app)
        password = OBSERVER_PASSWORD
    elif part == 'choosing':
        make_player(app, 'chooser')
    else:
        a_campaign(app, base_path, 'chooser').add_type(RUNNER, [FORWARD])
    if part == 'icons':
        having_said(a_campaign(app, base_path, 'chooser'), 1)
        again = a_campaign(app, base_path, 'again')
        again.clear(1)
        with again._changing() as document:
            for level in campaigns.basics():
                document['steps'][level.key] = {'fought': 1, 'won': 1}
    if part in ('closing', 'waiting'):
        a_stock_game(base_path, 'stock')
        authorise(app, 'stock', 2, username='chooser')
    run_walk('campaign_saves', base=base, password=password, part=part,
             username='observer' if part == 'observer' else 'chooser',
             phone=phone, keys=keys, seat=2, begunAgain='again',
             shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize(
    'served', [{'multiplayer': False, 'one_player': True}], indirect=True,
    ids=['the app'])
def test_a_server_that_offers_no_multiplayer_has_no_way_to_it(served):
    app, base, base_path = served
    having_finished(a_campaign(app, base_path, 'loner'))
    a_stock_game(base_path, 'stock')
    authorise(app, 'stock', 2, username='loner')
    run_walk('campaign_saves', base=base, username='loner', part='alone',
             password=PLAYER_PASSWORD,
             levels=['1', campaigns.doctrines()[0].key])


def test_a_type_is_made_in_the_workshop(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'designer')
    having_won(a_campaign(app, base_path, 'veteran'), 1, 2)
    run_walk('campaign_workshop', base=base, username='designer',
             veteran='veteran', password=PLAYER_PASSWORD)


def test_cards_are_put_in_order_by_mouse_by_finger_and_by_keyboard(served):
    app, base, base_path = served
    campaign = having_said(a_campaign(app, base_path, 'sorter'), 1)
    campaign.add_type(dict(RUNNER, compute=3), [
        FORWARD, {'when': {'id': 'always'}, 'do': {'id': 'sleep', 'value': 1}},
        {'when': {'id': 'always'}, 'do': {'id': 'hold'}}])
    the_fullest(app, base_path, 'fullest')
    run_walk('campaign_order', base=base, username='sorter', many='fullest',
             password=PLAYER_PASSWORD)


def test_a_level_is_one_screen_whose_board_does_not_move(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'few').add_type(RUNNER, [FORWARD])
    many = having_said(a_campaign(app, base_path, 'many'), *range(1, 8))
    for index in range(8):
        many.add_type(dict(RUNNER, name=f'Type{index}', symbol=str(index),
                           compute=4), [FORWARD] * 3)
    run_walk('campaign_screen', base=base, few='few', many='many',
             password=PLAYER_PASSWORD)


def the_fullest(app, base_path, username, finished=False):
    """A campaign at the last level of Workshop with every icon there is
    unlocked, eight types, and as many cards on the first as there may be."""
    full = having_said(a_campaign(app, base_path, username), *range(1, 8))
    if finished:
        having_finished(full)
    entries = full.vocabulary()
    whens, acts = entries['conditions'], entries['actions']

    def part(entry):
        asks = entry.get('asks')
        made = {'id': entry['id']}
        if entry['squad']:
            made['squad'] = 'Type1'
        if not asks:
            return made
        if asks['kind'] == 'order':
            return {**made, 'value': 'goto', 'place': [8, 8]}
        if asks.get('choices'):
            return {**made, 'value': asks['choices'][0]}
        return {**made, 'value': asks.get('low') or 1}
    if finished:
        # those of Command are the last
        whens, acts = whens[::-1], acts[::-1]
    cards = [{'when': part(whens[index % len(whens)]),
              'do': part(acts[index % len(acts)])}
             for index in range(entries['most_rules'])]
    for index in range(8):
        full.add_type(dict(RUNNER, name=f'Type{index}', symbol=str(index),
                           compute=(20 if finished else 10) if not index
                           else 4),
                      cards if not index else [FORWARD] * 3)
    full.arrange('8', [{'type': 'Type0', 'x': 7, 'y': 15},
                       {'type': 'Type1', 'x': 8, 'y': 15}], 'type01')
    return full


# the smallest there is to be room for, a phone, a tablet, and three desktops
SIZES = ((360, 640), (360, 740), (768, 1024), (1280, 720), (1280, 800),
         (1366, 600))


@pytest.mark.parametrize('size', SIZES, ids=lambda size: f'{size[0]}x{size[1]}')
def test_nothing_in_the_campaign_scrolls_and_nothing_is_lost(served, size):
    app, base, base_path = served
    the_fullest(app, base_path, 'fullest')
    run_walk('campaign_fits', base=base, username='fullest',
             password=PLAYER_PASSWORD, sizes=[size])


@pytest.mark.parametrize('size', [(360, 640), (1280, 720)],
                         ids=lambda size: f'{size[0]}x{size[1]}')
def test_an_army_of_any_size_and_the_whole_map_fit(served, size):
    """With every level won: twenty types, and the doctrines on the map."""
    app, base, base_path = served
    full = the_fullest(app, base_path, 'fullest', finished=True)
    for index in range(8, 20):
        full.add_type(dict(RUNNER, name=f'Type{index}', symbol=chr(57 + index)),
                      [FORWARD])
    run_walk('campaign_fits', base=base, username='fullest',
             password=PLAYER_PASSWORD, sizes=[size], short=True)


def test_a_window_too_small_or_a_letter_too_large_scrolls(served):
    app, base, base_path = served
    the_fullest(app, base_path, 'fullest')
    run_walk('campaign_enlarged', base=base, username='fullest',
             password=PLAYER_PASSWORD)


def test_a_narrow_level_has_two_sides(served):
    app, base, base_path = served
    the_fullest(app, base_path, 'fullest')
    run_walk('campaign_sides', base=base, username='fullest',
             password=PLAYER_PASSWORD)


def test_what_is_changed_is_kept_and_a_fight_waits_for_it(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'hasty').add_type(RUNNER, [FORWARD])
    run_walk('campaign_kept', base=base, username='hasty',
             password=PLAYER_PASSWORD)


def test_a_type_edited_on_one_level_is_left_alone_on_the_others(served):
    app, base, base_path = served
    campaign = having_said(a_campaign(app, base_path, 'refiner'),
                           *range(1, 5))
    campaign.add_type(RUNNER, [FORWARD])
    for key in ('2', '3', '4'):
        campaign.arrange(key, [{'type': 'Runner', 'x': 7, 'y': 15}], 'runner1')
    run_walk('campaign_versions', base=base, username='refiner',
             password=PLAYER_PASSWORD)


def test_a_formation_is_arranged_on_the_levels_board(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'arranger').add_type(RUNNER, [FORWARD])
    first = campaigns.ladder()[0]
    setup = campaigns.doctrine_setup(first.opponent, first.base,
                                     campaigns.OPPONENT_SEAT)
    run_walk('campaign_formation', base=base, username='arranger',
             password=PLAYER_PASSWORD, enemies=setup['units'])


def test_a_fight_is_shown_and_its_end_told_only_at_its_end(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'fighter').add_type(RUNNER, [FORWARD])
    # alone, it carries the flag into the Keep, which destroys it in one blow
    loser = having_said(a_campaign(app, base_path, 'loser'), 1)
    loser.add_type(RUNNER, [FORWARD])
    loser.arrange('2', [{'type': 'Runner', 'x': 7, 'y': 15}], 'runner1')
    run_walk('campaign_showing', base=base, username='fighter', loser='loser',
             password=PLAYER_PASSWORD)


def test_a_fight_is_studied_with_what_each_card_did(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'student').add_type(RUNNER, [FORWARD])
    a_campaign(app, base_path, 'sleeper').add_type(RUNNER, [
        {'when': {'id': 'always'}, 'do': {'id': 'sleep', 'value': 5}},
        FORWARD])
    # two cards that cost more than the compute carries: the unit behind
    # cannot step, tries its second card and is stopped in it
    halter = a_campaign(app, base_path, 'halter')
    halter.add_type({'name': 'Mite', 'symbol': 'm', 'attack': 1, 'health': 1,
                     'energy': 6, 'compute': 1}, [FORWARD, FORWARD])
    halter.arrange('1', [{'type': 'Mite', 'x': 7, 'y': 15},
                         {'type': 'Mite', 'x': 7, 'y': 14}], 'mite1')
    run_walk('campaign_study', base=base, username='student',
             sleeper='sleeper', halter='halter', password=PLAYER_PASSWORD)


def the_proof(step):
    """A level's reference army, as a walk is told to build it: whoever is
    given orders before whoever gives them."""
    setup = campaigns.reference_setup(step)
    setup['types'].sort(key=lambda design: any(
        rule['do']['id'] == 'order' for rule in design['rules']))
    return {'step': step.key, 'number': step.number,
            'types': [{**{key: design[key] for key in (
                'name', 'attack', 'health', 'energy', 'compute')},
                       'rules': campaigns.rule_program.normalise(
                           design['rules'])} for design in setup['types']],
            'units': setup['units'],
            'flag': next(unit for unit in setup['units']
                         if unit['name'] == setup['flag'])}


SPRITES = ('crab', 'squid', 'ghost', 'moth', 'saucer', 'beetle', 'tank',
           'scout')


def test_workshop_is_played_from_its_first_level_to_its_last(served):
    """A player with no army, through the interface alone, wins every level
    with its reference army and all three stars; the games listed are the
    games there were."""
    app, base, base_path = served
    a_campaign(app, base_path, 'voyager')
    registry.create('lobby1', backend=DEFAULT_BACKEND,
                    base_path=str(base_path))
    listed = registry.games(backend=DEFAULT_BACKEND, base_path=str(base_path))
    run_walk('campaign_levels', base=base, username='voyager',
             password=PLAYER_PASSWORD, sprites=SPRITES, keys=False,
             levels=[the_proof(step) for step in campaigns.ladder()])
    assert registry.games(backend=DEFAULT_BACKEND,
                          base_path=str(base_path)) == listed


def the_way_to_win(level):
    """What a walk is to read and do on a level of Basics: from the units it
    opens with to those it is won with."""
    opens, wins = level.opens_with, level.reference
    before = {unit['name']: unit for unit in opens['units']}
    after = {unit['name']: unit for unit in wins['units']}
    given = level.given[-1]
    taken = {(unit['x'], unit['y'])
             for unit in list(before.values()) + list(after.values())}
    return {
        'key': level.key, 'number': level.number, 'asks': level.asks,
        'exact': level.exact, 'stars': len(level.targets),
        'opens': opens['units'],
        'new': {'name': given['name'], 'cost': campaigns.cost_of(given),
                'figures': [str(given[each]) for each in (
                    'attack', 'health', 'energy', 'compute')],
                'sentences': [campaigns.rule_program.sentence(rule)
                              for rule in given['rules']]},
        'moves': [{'unit': unit, 'to': after[name]}
                  for name, unit in before.items()
                  if name in after and unit != after[name]],
        'back': [unit for name, unit in before.items() if name not in after],
        'added': [unit for name, unit in after.items() if name not in before],
        'flag': (after[wins['flag']] if wins['flag'] != opens['flag']
                 else None),
        # a square of the player's half with nobody on it at either time
        'free': next({'x': x, 'y': y} for y in (14, 13, 12) for x in range(16)
                     if (x, y) not in taken)}


@pytest.mark.parametrize('how', ['mouse', 'finger', 'keys'])
def test_basics_is_played_from_registering_and_on_into_workshop(
        served, how):
    _app, base, _base_path = served
    run_walk('campaign_basics', base=base, username='voyager',
             password=PLAYER_PASSWORD, how=how,
             phone='finger' if how == 'finger' else None,
             levels=[the_way_to_win(level) for level in campaigns.basics()],
             first=the_proof(campaigns.ladder()[0]))


def lines_of(meter, charged, step, strike, theirs):
    """What the five bubbles of the first attack read, where the Pawn has 2
    energy before it and after it."""
    before, ticks, after = meter
    left = 2 - charged - step - strike
    return [
        [f'Meter before | {before}',
         f'Thinking | the ticks it thought for | +{ticks}',
         *(['Full | emptied, for 1 energy | −300'] if charged else []),
         f'Meter now | {after} of 300'],
        ['Held | 2',
         'Thinking | the meter filled | −1' if charged
         else 'Thinking | the meter did not fill | 0',
         'Step | a quarter of its health of 4, rounded up | −1' if step
         else 'Step | it stood still | 0',
         'Strike | its attack is 1 | −1' if strike
         else 'Strike | it needs 1 and has 0: no strike | 0',
         f'Left | {left}'],
        [f'Left | {left}', f'End of turn | up to 2, every turn | +{2 - left}',
         'Now | 2 of 2'],
        ['Had | 4', "The Stray's strike | its attack is 1 | −1", 'Now | 3 of 4'],
        ['Had | 2',
         "Your Pawn's strike | its attack is 1 | −1" if strike
         else "Your Pawn's strike | it had no energy for it | 0",
         f'Now | {theirs} of 2']]


# a square for each way the first attack can go
WAYS = [{'square': square, 'bubbles': lines_of(*held)} for square, held in (
    ([7, 15], ((84, 96, 180), 0, 1, 1, 1)),
    ([6, 14], ((156, 99, 255), 0, 0, 1, 1)),
    ([5, 15], ((252, 99, 51), 1, 0, 1, 1)),
    ([7, 14], ((288, 96, 84), 1, 1, 0, 2)))]


@pytest.mark.parametrize('part, how, squares', [
    ('sums', 'mouse', WAYS[:2]), ('sums', 'mouse', WAYS[2:]),
    # in the middle, at the top edge and at each side
    ('fits', 'mouse', [[7, 15], [6, 14]]), ('fits', 'mouse', [[0, 14], [15, 14]]),
    ('fits', 'mouse', [[0, 13], [15, 12]]),
    ('goes', 'mouse', None), ('goes', 'finger', None), ('goes', 'keys', None),
    ('ends', 'mouse', None)])
def test_the_first_attack_is_explained(served, part, how, squares):
    app, base, base_path = served
    a_beginner(app, base_path, 'newcomer', 2)
    run_walk('campaign_explain', base=base, username='newcomer',
             password=PLAYER_PASSWORD, part=part, how=how, squares=squares,
             phone='finger' if how == 'finger' else None)


@pytest.mark.parametrize('number, outlines, moments', [
    (4, ['.heals'], [
        [['Hurt', '2/pawn1', ['Only your flag gives it back']],
         ['Your flag heals', '2/keep1', ['2 squares', '+1', 'too far']],
         ['Supply', '2/keep1', ['9 of 9', 'every 16 turns']]],
        [['Healed', '2/keep2', ['+1', '5 of 10']],
         ['Supply', '2/keep1', ['8 of 9']]]]),
    (6, ['.sees'], [
        [['Sight', '2/scout1', ['6 squares', '1 square']],
         ['Found', '1/runner1', ['your whole army knows']]]])])
def test_healing_and_sight_are_explained(served, number, outlines, moments):
    app, base, base_path = served
    campaign = a_beginner(app, base_path, 'newcomer', number)
    campaigns.with_reference(campaign, f'basics-{number}')
    run_walk('campaign_teaches', base=base, username='newcomer',
             password=PLAYER_PASSWORD, level=f'basics-{number}',
             moments=moments, outlines=outlines)


def made_hardcore(campaign):
    """Make a save that holds a campaign hardcore, as no player can."""
    index = campaign.store.read_index(campaign.account_id)
    campaign.store.write_index(campaign.account_id, dict(index, hardcore=[1]))


def test_a_large_board_is_worked_with_a_finger(served):
    app, base, base_path = served
    campaign = having_said(a_campaign(app, base_path, 'thumb'), 1)
    campaign.add_type(RUNNER, [FORWARD])
    run_walk('campaign_finger', base=base, username='thumb',
             password=PLAYER_PASSWORD, phone='finger')


@pytest.mark.parametrize('how', ['mouse', 'finger', 'keys'])
def test_a_large_board_is_zoomed_in_on(served, how):
    app, base, base_path = served
    campaign = having_said(a_campaign(app, base_path, 'near'), 1)
    campaign.add_type(RUNNER, [FORWARD])
    run_walk('campaign_zoom', base=base, username='near', how=how,
             password=PLAYER_PASSWORD,
             phone='finger' if how == 'finger' else None,
             shots=os.environ.get('WALK_SHOTS'))


def test_two_fingers_zoom_the_boards_of_a_multiplayer_game(served):
    app, base, base_path = served
    a_stock_game(base_path, 'stock')
    for gameno, size in (('open', (16, 16)), ('broad', (16, 10)),
                         ('small', (8, 8))):
        GameHarness(base_path, gameno=gameno).create(*size, [1, 2])
    for gameno in ('stock', 'open', 'broad', 'small'):
        authorise(app, gameno, 2, username='pincher')
    run_walk('multiplayer_zoom', base=base, username='pincher',
             password=PLAYER_PASSWORD, seat=2, phone='finger',
             shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('how', ['mouse', 'finger', 'keys'])
def test_a_hardcore_save_shows_what_its_army_knows(served, how):
    app, base, base_path = served
    make_player(app, 'blind')
    veteran = a_campaign(app, base_path, 'veteran')
    made_hardcore(veteran)
    run_walk('campaign_hardcore', base=base, username='blind', how=how,
             password=PLAYER_PASSWORD, keys=how == 'keys', veteran='veteran',
             other='basics-8',
             phone='finger' if how == 'finger' else None,
             shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('first, last', [(1, 3), (4, 5), (6, 7), (8, 8)])
def test_command_is_played_from_its_first_level_to_its_last(
        served, first, last):
    """As Workshop is, a few levels at a time."""
    app, base, base_path = served
    past_workshop(a_campaign(app, base_path, 'voyager'), command=first - 1)
    run_walk('campaign_levels', base=base, username='voyager',
             password=PLAYER_PASSWORD, sprites=SPRITES, keys=False,
             levels=[the_proof(level) for level
                     in campaigns.command_levels()[first - 1:last]],
             on=last < len(campaigns.command_levels()),
             shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('number', range(9, 17))
def test_the_harder_half_of_freeplay_is_won_by_building_an_army(
        served, number):
    app, base, base_path = served
    past_workshop(a_campaign(app, base_path, 'voyager'),
                  command=len(campaigns.command_levels()))
    level = next(level for level in campaigns.harder_levels()
                 if level.number == number)
    run_walk('campaign_levels', base=base, username='voyager',
             password=PLAYER_PASSWORD, sprites=SPRITES, keys=False,
             levels=[the_proof(level)], freeplay=True,
             shots=os.environ.get('WALK_SHOTS'))


def commanding(campaign):
    """Give an army the first level's headquarters and soldiers, on it and on
    the last, and a type that is on no level."""
    campaign.take_ready('command-1')
    campaign.add_type(dict(RUNNER, name='Moth', symbol='m', sprite='moth'),
                      [FORWARD])
    campaign.arrange('command-8', [{'type': 'Post', 'x': 7, 'y': 15},
                                   {'type': 'Lance', 'x': 6, 'y': 14},
                                   {'type': 'Lance', 'x': 8, 'y': 14}], 'post1')
    return campaign


def test_command_is_begun_with_a_finger_from_the_last_of_workshop(served):
    app, base, base_path = served
    beginner = having_said(a_campaign(app, base_path, 'beginner'),
                           *range(1, campaigns.last_step()))
    campaigns.with_reference(beginner, str(campaigns.last_step()))
    run_walk('campaign_command', base=base, username='beginner', part='on',
             password=PLAYER_PASSWORD, phone='finger',
             shots=os.environ.get('WALK_SHOTS'),
             second={'rules': [
                 {'when': {'id': 'always'},
                  'do': {'id': 'order', 'squad': 'Lance2', 'value': 'guard'}},
                 {'when': {'id': 'always'}, 'do': {'id': 'hold'}}]})


@pytest.mark.parametrize('phone, keys, size', [
    (None, False, None), ('finger', False, None), ('keys', True, None),
    (None, False, (1280, 720))],
    ids=['mouse', 'finger', 'keys', '1280x720'])
def test_an_order_is_built_from_who_what_and_where(served, phone, keys, size,
                                                   hardcore=False):
    app, base, base_path = served
    marshal = commanding(past_workshop(
        a_campaign(app, base_path, 'marshal'), command=7))
    if hardcore:
        made_hardcore(marshal)
    run_walk('campaign_command', base=base, username='marshal', part='card',
             password=PLAYER_PASSWORD, phone=phone, keys=keys, size=size,
             hardcore=hardcore, shots=os.environ.get('WALK_SHOTS'))


def test_an_order_is_built_where_only_their_flag_is_known(served):
    test_an_order_is_built_from_who_what_and_where(served, None, False, None,
                                                   hardcore=True)


@pytest.mark.parametrize('phone, keys, size', [
    (None, False, None), ('finger', False, None), ('keys', True, None),
    (None, False, (1280, 720))],
    ids=['mouse', 'finger', 'keys', '1280x720'])
def test_a_card_that_cannot_work_says_so(served, phone, keys, size):
    app, base, base_path = served
    stuck = past_workshop(a_campaign(app, base_path, 'marshal'), command=7)
    always = {'id': 'always'}
    hold = {'when': always, 'do': {'id': 'hold'}}
    lances = {'id': 'order', 'squad': 'Lance'}
    stuck.add_type(
        {'name': 'Post', 'attack': 1, 'health': 5, 'energy': 5,
         'compute': 10, 'sprite': 'crab'},
        [{'when': always, 'do': dict(lances, value='line', place=16)},
         {'when': {'id': 'formed_up', 'squad': 'Lance'},
          'do': dict(lances, value='flag')}, hold])
    stuck.add_type(
        {'name': 'Lance', 'attack': 5, 'health': 8, 'energy': 14,
         'compute': 8, 'sprite': 'tank'},
        [{'when': always, 'do': {'id': 'obey'}},
         {'when': always, 'do': {'id': 'report'}}, hold])
    stuck.arrange('command-6', [{'type': 'Post', 'x': 7, 'y': 15}] + [
        {'type': 'Lance', 'x': x, 'y': 12} for x in (4, 5, 10, 11)], 'post1')
    run_walk('campaign_command', base=base, username='marshal', part='warned',
             password=PLAYER_PASSWORD, phone=phone, keys=keys, size=size,
             shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('phone', [None, 'finger'])
def test_a_unit_studied_says_what_it_was_told_and_by_whom(served, phone):
    app, base, base_path = served
    commanding(past_workshop(a_campaign(app, base_path, 'marshal'), command=7))
    run_walk('campaign_command', base=base, username='marshal', part='study',
             password=PLAYER_PASSWORD, phone=phone,
             shots=os.environ.get('WALK_SHOTS'))


def test_a_level_of_freeplay_leads_back_to_the_map(served):
    app, base, base_path = served
    master = having_said(a_campaign(app, base_path, 'master'),
                         *range(1, campaigns.last_step() + 1))
    # step six's army beats the first doctrine, which step five's does not
    campaigns.with_reference(master, '6')
    level = campaigns.doctrines()[0]
    army_of = master.formation('6')
    master.arrange(level.key, [
        {key: unit[key] for key in ('type', 'x', 'y')}
        for unit in army_of['units']], army_of['flag'])
    run_walk('campaign_freeplay', base=base, username='master',
             password=PLAYER_PASSWORD,
             level={'key': level.key, 'number': level.number,
                    'name': level.name})


@pytest.mark.parametrize('phone', ['finger', 'keys'])
def test_a_whole_level_is_played_on_a_phone(served, phone):
    """From building to studying in a window of 360 by 640, with a finger and
    from the keyboard alone."""
    app, base, base_path = served
    having_said(a_campaign(app, base_path, 'commuter'), 1)
    run_walk('campaign_levels', base=base, username='commuter', phone=phone,
             password=PLAYER_PASSWORD, sprites=SPRITES, keys=phone == 'keys',
             levels=[the_proof(campaigns.ladder()[1])])


def test_a_whole_level_is_played_from_the_keyboard_alone(served):
    app, base, base_path = served
    having_said(a_campaign(app, base_path, 'typist'), 1)
    run_walk('campaign_levels', base=base, username='typist',
             password=PLAYER_PASSWORD, sprites=SPRITES, keys=True,
             levels=[the_proof(campaigns.ladder()[1])])


def the_program(name):
    """One of the programs Hacker ships."""
    return campaigns.content.read_program(f'programs/{name}.c',
                                          campaigns.content.HACKER)


HACKING = [('mouse', None, False, (1280, 720)), ('finger', 'finger', False, None),
           ('keys', 'keys', True, None)]


@pytest.mark.parametrize('phone, keys, size', [each[1:] for each in HACKING],
                         ids=[each[0] for each in HACKING])
@pytest.mark.parametrize('part', ['first', 'types', 'study'])
def test_hacker_is_played_in_code(
        served, part, phone, keys, size):
    app, base, base_path = served
    if part == 'types':
        # with an army in Workshop to bring a type from
        a_campaign(app, base_path, 'hacker').add_type(RUNNER, [FORWARD])
    else:
        # Hacker is open to somebody who has played nothing
        make_player(app, 'hacker')
    run_walk('campaign_hacker', base=base, username='hacker', part=part,
             password=PLAYER_PASSWORD, phone=phone, keys=keys, size=size,
             programs={name: the_program(name) for name in ('first', 'walk')},
             shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('phone, keys, size', [each[1:] for each in HACKING],
                         ids=[each[0] for each in HACKING])
def test_the_text_of_a_program_is_made_smaller(served, phone, keys, size):
    app, base, base_path = served
    make_player(app, 'typist')
    run_walk('campaign_hacker', base=base, username='typist', part='sizes',
             password=PLAYER_PASSWORD, phone=phone, keys=keys, size=size,
             programs={}, shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('phone, size', [(None, (1280, 720)),
                                         ('finger', None)],
                         ids=['1280x720', '360x640'])
def test_a_program_is_typed_without_being_disturbed(served, phone, size):
    app, base, base_path = served
    make_player(app, 'typist')
    run_walk('campaign_hacker', base=base, username='typist', part='typing',
             password=PLAYER_PASSWORD, phone=phone, size=size,
             programs={}, shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('phone', [None, 'finger'])
def test_the_last_of_hacker_is_won_in_code(served, phone):
    app, base, base_path = served
    past_hacker(past_basics(a_beginner(app, base_path, 'hacker')), 7)
    level = campaigns.hacker_levels()[-1]
    setup = campaigns.reference_setup(level)
    run_walk('campaign_hacker', base=base, username='hacker', part='last',
             password=PLAYER_PASSWORD, phone=phone,
             solution={
                 'types': level.reference['types'],
                 'units': setup['units'],
                 'flag': next(unit for unit in setup['units']
                              if unit['name'] == setup['flag'])},
             shots=os.environ.get('WALK_SHOTS'))


def test_the_armoury_writes_in_the_same_editor(served):
    app, base, base_path = served
    make_player(app, 'smith')
    harness = GameHarness(base_path, gameno='open')
    harness.create(army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
    authorise(app, 'open', 2, username='smith')
    run_walk('program_editor', base=base, username='smith',
             password=PLAYER_PASSWORD, gameno='open', seat=2,
             shots=os.environ.get('WALK_SHOTS'))


@pytest.mark.parametrize('size', [(360, 640), (1280, 720)],
                         ids=lambda size: f'{size[0]}x{size[1]}')
def test_every_button_has_an_icon_and_its_words(served, size):
    app, base, base_path = served
    a_stock_game(base_path, 'stock')
    GameHarness(base_path, gameno='open').create(
        army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
    registry.create('bare', backend=DEFAULT_BACKEND, base_path=str(base_path))
    a_campaign(app, base_path, 'presser').add_type(RUNNER, [FORWARD])
    for gameno in ('stock', 'open'):
        authorise(app, gameno, 2, username='presser')
    run_walk('buttons', base=base, username='presser', size=size, seat=2,
             password=PLAYER_PASSWORD, shots=os.environ.get('WALK_SHOTS'))
