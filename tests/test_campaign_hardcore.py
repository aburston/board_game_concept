"""A hardcore save: its player is told what their army knows, and no more.

What is told is read off the served answers as they were sent. What the
interface makes of it is walked by `campaign_hardcore` under `tests/browser/`.
"""

import json

import pytest

from board_game_concept.http.app import create_app
from board_game_concept.http.views import FLAG_SYMBOL
from board_game_concept.service import campaign as service
from board_game_concept.service import replay
from board_game_concept.service.errors import GameError
from board_game_concept.storage.campaign_store import make_campaign_store

from conftest import make_player, token_for
from game_harness import DEFAULT_BACKEND, GameHarness

ACCOUNT = 7
OURS, THEIRS = service.PLAYER_SEAT, service.OPPONENT_SEAT


@pytest.fixture(params=('yaml', 'sqlite'))
def store(request, tmp_path):
    return make_campaign_store(request.param, str(tmp_path))


def playing(store, save=None):
    return service.Campaign(store, ACCOUNT, save=save)


def kinds(campaign):
    return [save.get('hardcore') for save in campaign.saves()]


def win_everything(campaign):
    """Have every level of this save open, as if all were won."""
    with campaign._changing() as document:
        document['won'] = [step.number for step in service.ladder()]
        for level in service.levels():
            document['steps'][level.key] = {'fought': 1, 'won': 1}
    return campaign


def record_of(campaign, key, turn, which='latest'):
    return campaign._repository(
        campaign._kept(key, which)['fight']).read_turn(turn)


# --- which kind a save is


def test_an_empty_save_is_begun_as_either(store):
    campaign = playing(store)
    campaign.play(1, True)
    campaign.play(2)
    campaign.play(3, False)
    assert kinds(campaign) == [True, False, False]
    campaign.play(1)
    assert campaign.overview()['hardcore'] is True
    assert campaign.overview()['arrive'] == 'basics-1'
    campaign.play(2)
    assert campaign.overview()['hardcore'] is False


def test_what_a_save_is_cannot_be_changed(store):
    campaign = playing(store)
    campaign.play(2, True)
    campaign.play(1)
    index = store.read_index(ACCOUNT)
    for number, other in ((1, True), (2, False)):
        with pytest.raises(GameError, match='cannot be changed'):
            campaign.play(number, other)
        assert store.read_index(ACCOUNT) == index
    # asked for as what it is, it is played
    campaign.play(2, True)
    assert campaign.overview()['save']['number'] == 2


def test_an_index_from_before_is_of_ordinary_saves(store):
    store.write_index(ACCOUNT, {'version': 1, 'playing': 2, 'next': 3,
                                'saves': {'1': 1, '2': 2}})
    campaign = playing(store)
    campaign.read()
    assert campaign.overview()['hardcore'] is False
    # and nothing is added to it but by a hardcore save
    campaign.play(3)
    assert 'hardcore' not in store.read_index(ACCOUNT)


def test_cleared_while_played_it_is_hardcore_again(store):
    campaign = playing(store)
    campaign.play(1, True)
    old = campaign.overview()['save']['id']
    campaign.clear(1)
    assert campaign.overview()['hardcore'] is True
    assert campaign.overview()['save']['id'] != old
    assert store.read_index(ACCOUNT)['hardcore'] == [
        campaign.overview()['save']['id']]


def test_cleared_and_left_empty_it_may_be_begun_as_either(store):
    campaign = playing(store)
    campaign.play(2, True)
    campaign.play(1)
    campaign.clear(2)
    assert store.read_index(ACCOUNT)['hardcore'] == []
    campaign.play(2)
    assert kinds(campaign)[1] is False


@pytest.mark.parametrize('after', [False, True])
def test_clearing_interrupted_never_changes_the_kind(store, monkeypatch, after):
    campaign = playing(store)
    campaign.play(1, True)
    write = store.write_index

    def stop(*given):
        if after:
            write(*given)
        raise KeyboardInterrupt
    monkeypatch.setattr(store, 'write_index', stop)
    with pytest.raises(KeyboardInterrupt):
        campaign.clear(1)
    monkeypatch.undo()
    assert campaign.overview()['hardcore'] is True


def test_a_damaged_save_still_says_what_it_is(store):
    campaign = playing(store)
    campaign.play(2, True)
    held = store.at(campaign.overview()['save']['id'])
    with open(held._path(ACCOUNT), 'wb') as file:
        file.write(b'\xff\x00 not a campaign')
    assert campaign.saves()[1]['state'] == 'unreadable'
    assert kinds(campaign)[1] is True
    campaign.clear(2)
    assert campaign.overview()['hardcore'] is True


# --- the record, and the view of one seat


MARCH = '#include <unit.h>\nint main(void) {{ move({}); return 0; }}\n'


def a_meeting(base_path, mine, theirs, gap=1):
    """One unit of each side walking at the other down a column: `(attack,
    health)` for each. Answers the records of the turns."""
    harness = GameHarness(base_path, gameno='meet')
    harness.create(5, 6, [1, 2], budget=200)
    for number, (attack, health), y, way in (
            (1, theirs, 1, 'SOUTH'), (2, mine, 4, 'NORTH')):
        harness.publish_setup(
            number, [('Walker', 'WM'[number - 1], attack, health, 20, 2,
                      MARCH.format(way))],
            [('Walker', f'walker{number}', 2, y)])
    harness.play()
    repository = harness.repository()
    return [repository.read_turn(turn) for turn in repository.turn_numbers()]


@pytest.mark.parametrize('mine, theirs', [
    ((2, 9), (1, 9)),       # blows on both sides
    ((0, 9), (0, 9)),       # a contest without one
    ((1, 1), (9, 10)),      # the unit that met it falls
])
def test_a_record_says_whom_an_army_met(tmp_path, mine, theirs):
    records = a_meeting(tmp_path, mine, theirs)
    met = [record for record in records if record['contacts'].get('2')]
    assert met and met[0]['contacts']['2'] == [[1, 'walker1']]
    assert not records[0]['contacts']
    fallen = mine == (1, 1)
    # it is seen a turn before it is fought, and what a unit that has fallen
    # met is forgotten with it
    assert (len(met) == 2) or not fallen
    shown = [{unit['player'] for unit in replay.seat_view(each, 2)['units']}
             for each in met[:2]]
    assert shown == [{1, 2}, {1} if fallen else {1, 2}]


def test_a_seat_is_shown_an_enemy_only_while_it_is_met(tmp_path):
    records = a_meeting(tmp_path, (1, 1), (9, 10))
    first, last = (at for at, record in enumerate(records)
                   if record['contacts'].get('2'))
    before, then = (replay.seat_view(records[at], 2)
                    for at in (first - 1, last))
    assert [unit['name'] for unit in before['units']] == ['walker2']
    [enemy] = then['units']
    assert (enemy['attack'], enemy['number']) == (9, None)
    assert then['board']['rows'][enemy['y']][enemy['x']] == 'W'
    assert any(event['kind'] == 'destroyed' for event in then['events'])


def test_an_enemy_beside_a_unit_is_shown_and_met_before_any_blow(tmp_path):
    records = a_meeting(tmp_path, (2, 9), (1, 9))
    seen = next(at for at, record in enumerate(records)
                if record['contacts'].get('2'))
    then = replay.seat_view(records[seen], 2)
    assert {unit['name'] for unit in then['units']} == {'walker1', 'walker2'}
    assert not any(event['fighting'] for event in then['events'])
    # the turn before they were too far apart, and nothing of it is there
    before = replay.seat_view(records[seen - 1], 2)
    assert 'walker1' not in json.dumps(before)
    [enemy] = replay.enemies_met(records[:seen + 1], 2)
    assert (enemy['name'], len(enemy['seen'])) == ('walker1', 1)


def test_all_that_meeting_an_enemy_told_is_kept(tmp_path):
    records = a_meeting(tmp_path, (2, 9), (1, 9))
    [enemy] = replay.enemies_met(records, 2)
    assert (enemy['player'], enemy['type'], enemy['attack'],
            enemy['health'], enemy['energy']) == (1, 'Walker', 1, 9, 20)
    told = {}
    for record in records:
        for unit in replay.seat_view(record, 2)['units']:
            if unit['player'] == 1:
                told[record['turn']] = tuple(
                    unit[each] for each in ('x', 'y', 'health', 'energy'))
    assert told and told == {
        seen['turn']: tuple(seen[each] for each in ('x', 'y', 'health',
                                                    'energy'))
        for seen in enemy['seen'] if not seen['fell']}
    # and no more of it than that: not how it thinks
    assert not {'compute', 'program'} & set(json.dumps(enemy).split('"'))


def test_an_enemy_that_falls_when_it_is_met_is_learned_of(tmp_path):
    records = a_meeting(tmp_path, (9, 10), (1, 1))
    [enemy] = replay.enemies_met(records, 2)
    sighted, seen = enemy['seen']
    assert not sighted['fell'] and sighted['health'] == 1
    assert seen['fell'] and seen['health'] == 0
    assert (enemy['attack'], enemy['health']) == (1, 1)


# --- what is told, on every level


@pytest.fixture(name='app')
def _app(tmp_path):
    return create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND)


def served_to(app, tmp_path, hardcore=True):
    account = make_player(app, 'hidden')
    campaign = service.Campaign(
        make_campaign_store(DEFAULT_BACKEND, str(tmp_path)),
        account.account_id)
    campaign.play(1, hardcore)
    headers = {'Authorization': f'Bearer {token_for(app, account)}'}
    client = app.test_client()

    def ask(method, path, body=None):
        answer = client.open(f'/campaign{path}', method=method, json=body,
                             headers=headers)
        assert answer.status_code == 200, answer.get_data(as_text=True)
        return answer.get_json()
    return campaign, ask


@pytest.mark.parametrize('level', service.levels(), ids=lambda each: each.key)
def test_nothing_not_met_is_in_any_answer(app, tmp_path, level):
    campaign, ask = served_to(app, tmp_path)
    win_everything(campaign)
    if level.reference:
        service.with_reference(campaign, level.key)
    else:
        # a doctrine ships with none, and is met with the last step's
        last = service.ladder()[-1]
        service.with_reference(campaign, last.key)
        army = service.reference_setup(last)
        campaign.arrange(level.key, army['units'], army['flag'])
    setup = service.doctrine_setup(level.opponent, level.base, THEIRS)

    briefing = ask('GET', f'/steps/{level.key}')['briefing']
    [carrier] = [unit for unit in setup['units']
                 if unit['name'] == setup['flag']]
    assert briefing['opponent'] == {
        'name': level.opponent.get('name'),
        **({} if level.hides_flags
           else {'flag': {'x': carrier['x'], 'y': carrier['y']}})}
    assert briefing['hardcore'] is True
    # neither here nor in any other answer read before the fight
    for path in ('', f'/steps/{level.key}/formation', '/vocabulary',
                 '/saves', *(() if level.in_code or level.given
                             else (f'/army?step={level.key}',))):
        said = ask('GET', path)
        assert 'opponent' not in json.dumps(said).replace(
            level.lesson, ''), path
        for each in (said.get('campaign') or {}).get('chapters') or []:
            assert not any('sprite' in one for one in each['levels'])

    fought = ask('POST', f'/steps/{level.key}/fight')['fight']
    kept = ask('GET', f'/steps/{level.key}/fights/latest')['fight']
    ours = {held['name'] for held in kept['types']}
    met = kept.pop('met')
    for told in (fought, kept):
        # an opposing type of a name of its own is nowhere in either
        words = json.dumps(told)
        for design in setup['types']:
            if design['name'] not in ours | {level.name}:
                assert f'"{design["name"]}"' not in words

    named = {unit['name'] for unit in setup['units']}
    hidden = 0
    for turn in kept['turns']:
        path = f'/steps/{level.key}/fights/latest/turns/{turn}'
        view = ask('GET', path)['turn']
        assert ask('GET', f'{path}?known=1')['turn'] == view
        record = record_of(campaign, level.key, turn)
        hidden += held_to(view, record, named)
        learned_on(met, view, record)
    assert hidden
    seen = [each['turn'] for unit in met for each in unit['seen']]
    assert set(seen) <= set(kept['turns'])
    assert all(unit['seen'] for unit in met)


def learned_on(met, view, record):
    """Hold what is kept of the enemies to what meeting them told on a turn:
    all of that, and nothing else."""
    told = {(unit['name'], unit['type'], unit['type_attack'],
             unit['type_health'], unit['type_energy'], unit['x'], unit['y'],
             unit['health'], unit['energy'])
            for unit in view['units'] if unit['player'] == THEIRS}
    fell = {entry['detail']['unit'] for entry in view['events']
            if entry['kind'] == 'destroyed'
            and entry['detail'].get('players') == str(THEIRS)}
    kept = [(unit, seen) for unit in met for seen in unit['seen']
            if seen['turn'] == record['turn']]
    assert {(unit['name'], unit['type'], unit['attack'], unit['health'],
             unit['energy'], seen['x'], seen['y'], seen['health'],
             seen['energy']) for unit, seen in kept
            if not seen['fell']} == told
    assert {unit['name'] for unit, seen in kept if seen['fell']} == fell
    for unit, _ in kept:
        assert set(unit) == {'player', 'name', 'type', 'sprite', 'attack',
                             'health', 'energy', 'sight', 'seen'}


def held_to(view, record, named):
    """Hold one turn's answer to what the army knew. Answers how many units
    were kept from it."""
    met = {name for _, name in record['contacts'].get(str(OURS)) or []}
    standing = {unit['name']: unit for unit in record['units']
                if unit['player'] == THEIRS and not unit['destroyed']
                and unit['on_board']}
    shown = {unit['name'] for unit in view['units']
             if unit['player'] == THEIRS}
    assert shown == met
    assert all(unit['number'] is None for unit in view['units']
               if unit['player'] == THEIRS)

    # every square is one of those there are reasons for
    rows = view['board']['rows']
    at = {(unit['x'], unit['y']): unit['symbol'] for unit in view['units']}
    known = record['flags']
    if record['flags_hidden']:
        # an enemy's is where it was last seen, and nowhere until it has been
        known = record['known_flags'].get(str(OURS)) or []
        assert view['flags'] == known
        for flag in known:
            assert flag['player'] == OURS or flag['supply'] is None
            assert flag['found'] or flag['x'] is flag['y'] is None
    flags = {(flag['x'], flag['y']) for flag in known if flag['standing']}
    army_map = record['maps'].get(str(OURS)) or {'visited': [], 'enemies': []}
    walked = {(x, y) for x, y, _ in army_map['visited']}
    marked = {(x, y) for x, y, *_ in army_map['enemies']}
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            where = (x, y)
            assert cell == (
                at[where] if where in at else FLAG_SYMBOL if where in flags
                else replay.ENEMY_SYMBOL if where in marked
                else view['board']['empty'] if where in walked
                else replay.UNKNOWN_SYMBOL), where
    assert {(x, y) for x, y, *_ in view['map'].get('enemies') or []} == (
        marked - set(at))

    # a unit the army did not meet, or see fall, is not named: ours may have
    # the same names, which are then no news
    fell = {entry['detail']['unit'] for entry in view['events']
            if entry['kind'] == 'destroyed'}
    mine = {unit['name'] for unit in record['units']
            if unit['player'] == OURS}
    words = json.dumps(view)
    for name in named - met - fell - mine:
        assert f'"{name}"' not in words, name
    for entry in view['events']:
        owners = str(entry['detail'].get('players', '')).split(',')
        assert (str(OURS) in owners or entry['kind'] in (
            'contested', 'emptied', 'destroyed', 'removed', 'flag_fallen',
            'undecided', 'collided')), entry
    assert all(trace['player'] == OURS for trace in view['traces'])
    return len(set(standing) - met)


@pytest.mark.parametrize('key', ['basics-1', 'basics-8', '6', 'command-5',
                                 'hacker-6'])
def test_a_fight_is_the_same_in_both_kinds_of_save(store, key):
    campaign = playing(store)
    told = []
    for number, hardcore in ((1, False), (2, True)):
        campaign.play(number, hardcore)
        win_everything(campaign)
        service.with_reference(campaign, key)
        told.append((campaign.fight(key), campaign.kept_fight(key, 'latest')))
    # but for what a hardcore one learned, which an ordinary one was shown
    assert 'met' not in told[0][1]
    assert told[1][1].pop('met')
    assert told[0] == told[1]
    # and the ordinary one is told all of it
    campaign.play(1)
    last = told[0][0]['shown_until']
    whole = campaign.kept_turn(key, 'latest', last)
    assert whole['hardcore'] is False
    assert len(whole['units']) == sum(
        not unit['destroyed'] for unit
        in record_of(campaign, key, last)['units'])


def test_the_first_attack_is_accounted_for_of_an_enemy_met(store):
    campaign = playing(store)
    campaign.play(1, True)
    campaign.fight('basics-1')
    accounts = [view for turn in campaign.kept_fight(
        'basics-1', 'latest')['turns'] if 'account' in (
            view := campaign.kept_turn('basics-1', 'latest', turn))]
    assert len(accounts) == 1
    theirs = accounts[0]['account']['health'][1]['unit']
    assert theirs in [unit['name'] for unit in accounts[0]['units']]


def test_a_flag_that_fell_to_the_army_is_told(store):
    campaign = playing(store)
    campaign.play(1, True)
    answer = campaign.fight('basics-1')
    assert answer['their_flag_fell'] is True
    last = campaign.kept_turn('basics-1', 'latest', answer['shown_until'])
    assert [event['detail']['player'] for event in last['events']
            if event['kind'] == 'flag_fallen'] == [THEIRS]


def test_how_a_win_came_is_worked_out_for_a_fight_kept_before(store):
    campaign = playing(store)
    campaign.fight('basics-1')
    with campaign._changing() as document:
        for entry in document['steps']['basics-1'].values():
            if isinstance(entry, dict):
                entry.pop('their_flag_fell', None)
    assert campaign.kept_fight('basics-1', 'latest')['their_flag_fell'] is True


@pytest.mark.parametrize('result, health, fell', [
    ('won', 0, True), ('won', 3, False), ('lost', 0, False)])
def test_a_win_is_by_the_flag_only_where_it_fell(store, result, health, fell):
    class Kept:
        @staticmethod
        def read_turn(_turn):
            return {'units': [{'player': THEIRS, 'flag': True,
                               'health': health}]}
    assert playing(store)._theirs_fell(Kept, result, {'turn': 4}) is fell


# --- over HTTP


def test_the_kind_is_asked_for_and_told(app):
    account = make_player(app, 'one')
    client = app.test_client()
    headers = {'Authorization': f'Bearer {token_for(app, account)}'}

    def play(number, **given):
        answer = client.post(f'/campaign/saves/{number}/play',
                             headers=headers, **given)
        return answer.status_code, answer.get_json()
    # a client that sends nothing begins an ordinary one
    assert play(1)[1]['saves'][0]['hardcore'] is False
    status, body = play(2, json={'hardcore': True})
    assert status == 200 and body['saves'][1]['hardcore'] is True
    assert 'hardcore' not in body['saves'][2]
    assert play(1, json={'hardcore': True})[0] == 400
    for wrong in ({'hardcore': 'yes'}, {'hardcore': 1}, [True]):
        assert play(3, json=wrong)[0] == 400
