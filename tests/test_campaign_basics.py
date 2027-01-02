"""Basics: the first chapter, fought with units the game gives.

What its levels are, what may be done with their units, and the proof of
each: the first is won as it opens, no other is, every one is won with every
star by the formation it ships with, and each is harder than the last.
"""

import sys
from pathlib import Path

import pytest

from board_game_concept import campaign as content
from board_game_concept.domain import Player, army, rule_program
from board_game_concept.domain.sprites import CATALOGUE_SPRITES
from board_game_concept.service import campaign as service
from board_game_concept.service.errors import GameError

from conftest import past_basics
from test_campaign_service import (
    BACKENDS, FORWARD, RUNNER, a_new_campaign, having_won, win)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'matches'))
import basics as measuring  # noqa: E402

# how many in a hundred of the sample `matches/basics.py` draws win each
# level. It is what "harder than the last" is held to, and is measured again
# below: a change that moves one is to be looked at, and written here
SHARES = (99.0, 92.0, 46.5, 37.5, 36.5, 25.0, 20.5, 7.5)

EIGHT = range(1, 9)


@pytest.fixture(name='beginner')
def _beginner(tmp_path):
    return a_new_campaign(tmp_path)


def having_begun(campaign, upto):
    """Say the levels of Basics before this one are won."""
    document = campaign.read()
    for level in service.basics()[:upto - 1]:
        document['steps'][level.key] = {'fought': 1, 'won': 1}
    campaign.store.write(campaign.account_id, document)
    return campaign


def key(number):
    return f'basics-{number}'


def cost_of_opponent(level):
    setup = service.doctrine_setup(level.opponent, level.base,
                                   service.OPPONENT_SEAT)
    costs = {held['name']: service.cost_of(held) for held in setup['types']}
    return sum(costs[unit['type']] for unit in setup['units'])


# ------------------------------------------------------------ what they are

def test_basics_grows_from_one_unit_to_a_full_army():
    levels = service.basics()
    assert [level.number for level in levels] == list(EIGHT)
    assert [level.key for level in levels] == [key(each) for each in EIGHT]
    assert len(levels[0].opens_with['units']) == 1
    for before, level in zip(levels, levels[1:]):
        assert level.given[:-1] == before.given
        assert level.given[-1]['name'] not in {
            held['name'] for held in before.given}
        assert level.budget >= before.budget
    assert len(levels[-1].opens_with['units']) == 22
    assert levels[-1].budget == Player.DEFAULT_BUDGET
    assert [level.exact for level in levels] == [True] * 4 + [False] * 4
    for level, step in zip(levels, service.ladder()):
        assert level.budget <= step.budget


def test_the_given_types_are_the_stock_types():
    given = {held['name']: held for held in service.basics()[-1].given}
    assert set(given) == {row[0] for row in army.CATALOGUE}
    for (name, symbol, attack, health, energy, compute, sight,
         _c) in army.CATALOGUE:
        held = given[name]
        assert (held['symbol'], held['attack'], held['health'],
                held['energy'], held['compute'], held['sight'],
                held['sprite']) == (
                    symbol, attack, health, energy, compute, sight,
                    CATALOGUE_SPRITES[name])
        # lawful, and within what the type can think in a turn
        assert held['rules'] == rule_program.normalise(held['rules'])
        if compute:
            assert held['rules']
            assert service.priced(held, held['rules'])['fits']


def _positions(tmp_path, setups, budget):
    trials = a_new_campaign(tmp_path)
    repository = trials._resolve('cards', budget, setups, hide_flags=False)
    outcome = (repository.read_progress() or {}).get('outcome') or {}
    return outcome.get('winner'), [
        {(int(unit['player']), unit['name']): (unit['x'], unit['y'])
         for unit in repository.read_turn(turn)['units']}
        for turn in repository.turn_numbers()]


def _as_c(types):
    """The same types with the C the catalogue gives them."""
    programs = {row[0]: row[-1] for row in army.CATALOGUE}
    return [dict({key: value for key, value in held.items()
                  if key != 'program'},
                 **({'program': programs[held['name']]}
                    if programs[held['name']] else {})) for held in types]


@pytest.mark.parametrize('number', EIGHT)
def test_the_cards_play_as_the_stock_programs_do(tmp_path, number):
    """Every formation the chapter ships wins with either or with neither, and
    begins alike. They are not the same to the turn: a rule list costs a
    few ticks more than the C written by hand, so a unit now and then rests
    a turn sooner or later, and a Pawn at the enemy's edge goes on asking to
    step where the stock one rests."""
    level = service.basics()[number - 1]
    for formation in (level.opens_with, level.reference):
        cards, _ = a_new_campaign(tmp_path)._player_setup(
            {'types': []}, level, formation)
        theirs = service.doctrine_setup(level.opponent, level.base, 1)
        won, moves = _positions(tmp_path, {1: theirs, 2: cards}, level.budget)
        stock = dict(cards, types=_as_c(cards['types']))
        won_too, moves_too = _positions(tmp_path, {1: theirs, 2: stock},
                                        level.budget)
        assert (won == service.PLAYER_SEAT) == (
            won_too == service.PLAYER_SEAT)
        assert moves[:4] == moves_too[:4]


@pytest.mark.parametrize('wrong, said', [
    ({'new': {'type': 'Dragon', 'rules': None}}, 'no stock type called'),
    ({'new': {'type': 'Pawn', 'rules': 'vanguard'}}, 'level before gave'),
    ({'targets': {'points': 9, 'turns': 9, 'ticks': 9}},
     'needs a target for each of turns, ticks'),
    ({'targets': {'turns': 9}}, 'needs a target for each of turns, ticks'),
    ({'asks': 'x' * 61}, 'needs one line'),
    ({'reference': {'units': [['Runner', 'runner1', 3, 0]],
                    'flag': 'runner1'}}, 'other units than the level gives'),
    ({'reference': {'units': [['Keep', 'keep1', 3, 0]], 'flag': 'keep1'}},
     'has a Keep, which it does not give'),
    ({'opens_with': {'units': [['Pawn', 'pawn1', 3, 0]], 'flag': 'pawn2'}},
     'one carrying the flag'),
    ({'budget': 20, 'targets': {'points': 9, 'turns': 9, 'ticks': 9}},
     'over its own budget'),
    ({'budget': 40, 'targets': {'points': 40, 'turns': 9, 'ticks': 9}},
     'not less than its budget'),
])
def test_a_bad_file_is_not_loaded(wrong, said):
    before = service.basics()[0].given
    assert service.basics_from(content.read_basics(2), before).number == 2
    with pytest.raises(ValueError, match=said):
        service.basics_from(dict(content.read_basics(2), **wrong), before)


def test_the_lines_and_lessons_are_for_somebody_who_designs_nothing():
    for level in service.basics():
        assert 0 < len(level.asks) <= service.MAX_ASKS
        assert level.lesson
        for word in ('design', 'compute', 'budget', 'program'):
            assert word not in (level.asks + level.lesson).lower()


# -------------------------------------------------------------- the proofs

@pytest.mark.parametrize('backend', BACKENDS)
def test_the_chapter_is_won_level_by_level(tmp_path, backend):
    """Each level as it opens, then with the formation it ships with: only
    the first is won unchanged, and each is won with every star. Nothing
    but the win opens the next, and the last opens Workshop."""
    campaign = a_new_campaign(tmp_path, backend)
    for level in service.basics():
        assert campaign.overview()['arrive'] == level.key
        opening = campaign.formation(level.key)
        assert opening['refusal'] is None and not opening['arranged']
        fight = campaign.fight(level.key)
        assert (fight['result'] == service.WON) is (level.number == 1)
        if level.number > 1:
            assert fight['next'] is None
            assert campaign.overview()['arrive'] == level.key
        service.with_reference(campaign, level.key)
        fight = campaign.fight(level.key)
        assert fight['result'] == service.WON
        assert fight['met'] == list(level.targets)
        assert fight['next'] == (key(level.number + 1)
                                 if level.number < 8 else '1')
        assert fight['opened'] == (1 if level.number == 8 else None)
    overview = campaign.overview()
    assert overview['arrive'] == '1' and overview['furthest'] == 1
    assert overview['room'] == 1 and campaign.army() == []


def test_the_second_level_is_won_by_moving_one_unit(beginner):
    level = service.basics()[1]
    moved = [(unit, other) for unit, other in
             zip(level.opens_with['units'], level.reference['units'])
             if unit != other]
    assert len(moved) == 1
    assert level.opens_with['flag'] == level.reference['flag']
    having_begun(beginner, 2)
    there = moved[0][1]
    beginner.move(level.key, there['name'], there['x'], there['y'])
    assert beginner.fight(level.key)['result'] == service.WON


def test_no_opponent_costs_more_than_the_player_or_less_than_the_last():
    costs = [cost_of_opponent(level) for level in service.basics()]
    assert costs == sorted(costs)
    for level, cost in zip(service.basics(), costs):
        assert cost <= level.budget


def test_each_level_is_harder_than_the_last():
    """Measured again, the same way for every level. The measuring keeps
    its fights in SQLite whichever backend the suite is run for."""
    assert list(SHARES) == sorted(set(SHARES), reverse=True)
    assert tuple(measuring.share(level)
                 for level in service.basics()) == SHARES


def _one_column():
    """A level won from one column alone: a Pawn that walks at a flag which
    does nothing."""
    return service.basics_from({
        'level': 1, 'name': 'One Column', 'asks': 'Find the column.',
        'new': {'type': 'Pawn', 'rules': 'vanguard'},
        'targets': {'turns': 99, 'ticks': 99999},
        'opponent': {'name': 'Post', 'rebuild': True, 'types': [
            {'name': 'Post', 'symbol': 'P', 'attack': 0, 'health': 1,
             'energy': 1, 'compute': 0}],
                     'units': [['Post', 'post1', 5, 0]], 'flag': 'post1'},
        'opens_with': {'units': [['Pawn', 'pawn1', 5, 0]], 'flag': 'pawn1'},
        'reference': {'units': [['Pawn', 'pawn1', 5, 0]], 'flag': 'pawn1'}})


def test_a_level_is_measured_by_the_share_of_its_sample_that_wins():
    level = _one_column()
    sample = measuring.sample(level, 40)
    known = 100 * sum(formation['units'][0]['x'] == 9
                      for formation in sample) / 40
    assert 0 < known < 50
    assert measuring.share(level, 40) == known == measuring.share(level, 40)
    for level in service.basics()[4:]:
        for formation in measuring.sample(level, 20):
            costs = {held['name']: service.cost_of(held)
                     for held in level.given}
            spent = sum(costs[unit['type']] for unit in formation['units'])
            assert level.budget - 10 < spent <= level.budget


# ------------------------------------------------------- what may be done

def test_an_exact_set_is_moved_and_neither_added_to_nor_taken_from(beginner):
    having_begun(beginner, 4)
    opened = beginner.formation(key(4))
    assert opened['exact'] is True
    names = [unit['name'] for unit in opened['units']]
    for change in (
            lambda: beginner.place(key(4), 'Pawn', 4, 12),
            lambda: beginner.take_back(key(4), 'pawn1'),
            lambda: beginner.arrange(key(4), [
                {'type': 'Pawn', 'x': 4, 'y': 12}], None),
            lambda: beginner.arrange(key(4), [
                dict(unit, type='Pawn') for unit in opened['units']],
                'pawn1')):
        with pytest.raises(GameError, match='every unit is fought with'):
            change()
    assert beginner.formation(key(4)) == opened
    beginner.move(key(4), 'pawn1', 4, 12)
    beginner.set_flag(key(4), 'keep1')
    kept = beginner.formation(key(4))
    assert kept['arranged'] and kept['flag'] == 'keep1'
    assert [unit['name'] for unit in kept['units']] == names
    with pytest.raises(GameError):
        beginner.move(key(4), 'pawn1', 0, 3)
    assert beginner.propose(key(4)) == opened == beginner.formation(key(4))


def test_a_roster_is_placed_taken_back_and_held_to_its_budget(beginner):
    having_begun(beginner, 6)
    opened = beginner.formation(key(6))
    assert opened['exact'] is False and opened['budget'] == 240
    beginner.take_back(key(6), 'line1')
    beginner.take_back(key(6), 'line2')
    now = beginner.place(key(6), 'Scout', 4, 12)
    assert now['cost'] == opened['cost'] - 50 + 30 == 181
    for x in range(4):
        now = beginner.place(key(6), 'Keep', x, 13)
    assert now['refusal'] == ('the formation costs 277 points, 37 more than '
                              'the 240 this fight allows')
    with pytest.raises(GameError, match='37 more than'):
        beginner.fight(key(6))
    with pytest.raises(GameError, match='gives no type called Heavy'):
        beginner.place(key(6), 'Heavy', 11, 12)
    assert beginner.propose(key(6)) == opened


def test_a_level_is_not_opened_before_the_one_before_is_won(beginner):
    having_begun(beginner, 3)
    for ahead, said in ((key(4), 'level 3 of Basics must be won first'),
                        ('1', 'level 8 of Basics must be won first'),
                        ('5', 'level 8 of Basics must be won first'),
                        ('doctrine-advance', 'once step 8 is won')):
        for ask in (beginner.fight, beginner.formation, beginner.propose):
            with pytest.raises(GameError, match=said):
                ask(ahead)
    with pytest.raises(GameError, match='winning level 8 of Basics opens'):
        beginner.add_type(RUNNER, FORWARD)
    assert beginner.army() == []


def test_the_third_level_of_basics_is_not_the_third_step(beginner):
    having_begun(beginner, 3)
    before = beginner.overview()['steps']
    service.with_reference(beginner, key(3))
    assert beginner.fight(key(3))['step'] is None
    assert beginner.overview()['steps'] == before
    assert beginner.read()['won'] == []
    past_basics(beginner)
    win(beginner, '1')
    basics = beginner.overview()['basics']
    win(beginner, '2')
    assert beginner.overview()['basics'] == basics


# ------------------------------------------------- the army is left alone

def test_a_given_type_and_the_armys_of_its_name_do_not_meet(tmp_path):
    campaign = having_won(past_basics(a_new_campaign(tmp_path)), 1, 2)
    campaign.add_type(RUNNER, FORWARD)
    opened = campaign.formation(key(2))
    service.with_reference(campaign, key(2))
    army_before = campaign.army_view()
    assert army_before['types'][0]['used_in'] == []
    proposed = campaign.formation('1')
    assert campaign.fight(key(2))['result'] == service.WON
    [_pawn, runner] = campaign.kept_fight(key(2), 'latest')['types']
    assert (runner['name'], runner['energy'], runner['compute']) == (
        'Runner', 10, 5)
    assert campaign.army_view() == army_before
    assert campaign.formation('1') == proposed

    # a kept formation of Basics is no use of the army's type: an edit makes
    # no version, and neither a rename nor a removal reaches it
    campaign.change_type('Runner', {'health': 6}, step='1')
    assert [held['name'] for held in campaign.army()] == ['Runner']
    kept = campaign.formation(key(2))
    campaign.change_type('Runner', {'name': 'Dasher'})
    assert campaign.remove_type('Dasher') == []
    assert campaign.formation(key(2)) == kept
    assert campaign.propose(key(2)) == opened


def test_a_given_type_cannot_be_changed(tmp_path):
    campaign = past_basics(a_new_campaign(tmp_path))
    campaign.add_type(RUNNER, FORWARD)
    before = campaign.read()
    for change in (
            lambda: campaign.change_type('Runner', {'health': 9},
                                         step=key(2)),
            lambda: campaign.change_type('Pawn', {'health': 9}, step=key(2)),
            lambda: campaign.remove_type('Runner', step=key(2))):
        with pytest.raises(GameError, match='are given, and cannot be'):
            change()
    assert campaign.read() == before


def test_a_rule_still_locked_is_read_and_fought_with(beginner):
    having_begun(beginner, 2)
    brief = beginner.briefing(key(2))
    runner = next(held for held in brief['given']
                  if held['name'] == 'Runner')
    assert any(rule['do']['id'] == 'to_enemy_flag'
               for rule in runner['rules'])
    assert any('towards the enemy flag' in said
               for said in runner['sentences'])
    assert beginner.unlocked() == set()
    beginner.fight(key(2))
    assert beginner.unlocked() == set()
    kept = beginner.kept_fight(key(2), 'latest')
    assert kept['types'][1]['sentences'] == runner['sentences']
    turn = beginner.kept_turn(key(2), 'latest', 2)
    assert turn['traces'] and all(trace['rules'] for trace in turn['traces'])
    assert beginner.kept_program(key(2), 'latest', 'Runner')['rules']


def test_a_level_has_as_many_stars_as_targets(beginner):
    service.with_reference(beginner, key(1))
    assert beginner.fight(key(1))['new_stars'] == ['turns', 'ticks']
    assert beginner.briefing(key(1))['stars'] == ['turns', 'ticks']
    assert set(beginner.briefing(key(1))['targets']) == {'turns', 'ticks'}
    having_begun(beginner, 5)
    service.with_reference(beginner, key(5))
    assert beginner.fight(key(5))['new_stars'] == ['points', 'turns',
                                                   'ticks']
    assert beginner.briefing(key(5))['targets']['points'] < 160


def accounts(campaign, number):
    """The accounts a level's latest fight carries, by turn."""
    kept = campaign.kept_fight(key(number), 'latest')
    turns = {turn: campaign.kept_turn(key(number), 'latest', turn)
             for turn in kept['turns']}
    return {turn: view['account'] for turn, view in turns.items()
            if 'account' in view}, turns


@pytest.mark.parametrize('backend', BACKENDS)
def test_the_first_attack_is_accounted_for(tmp_path, backend):
    beginner = a_new_campaign(tmp_path, backend)
    beginner.fight(key(1))
    held, _turns = accounts(beginner, 1)
    assert held == {9: {
        'compute': {'compute': 3, 'before': 84, 'ticks': 96, 'cap': 300,
                    'charged': 0, 'after': 180},
        'energy': {'before': 2, 'thinking': 0,
                   'step': {'fare': 1, 'ordered': True, 'paid': True},
                   'strike': {'cost': 1, 'paid': True},
                   'left': 0, 'rest': 2, 'rest_most': 2, 'after': 2,
                   'most': 2},
        'health': [
            {'player': 2, 'unit': 'pawn1', 'type': 'Pawn', 'before': 4,
             'after': 3, 'most': 4,
             'blows': [{'type': 'Stray', 'damage': 1}]},
            {'player': 1, 'unit': 'stray1', 'type': 'Stray', 'before': 2,
             'after': 1, 'most': 2,
             'blows': [{'type': 'Pawn', 'damage': 1}]}]}}
    # it is worked out as it is read, so a fight kept from before has it
    kept = beginner.read()['steps'][key(1)]['latest']
    assert 'account' not in str(kept) and 'explains' not in str(kept)


@pytest.mark.parametrize('backend', BACKENDS)
def test_healing_is_accounted_for(tmp_path, backend):
    """The first turn a hurt unit is too far from the flag to be healed, and
    the first on which one is healed."""
    campaign = a_new_campaign(tmp_path, backend)
    having_begun(campaign, 4)
    service.with_reference(campaign, key(4))
    campaign.fight(key(4))
    held, turns = accounts(campaign, 4)
    flag = {'player': 2, 'unit': 'keep1', 'type': 'Keep'}
    assert held == {
        7: {'healing': True, 'why': 'far', 'reach': 2, 'flag': flag,
            'hurt': {'player': 2, 'unit': 'pawn1', 'type': 'Pawn', 'away': 7,
                     'before': 4, 'after': 2, 'most': 4, 'gained': 0,
                     'blows': [2]},
            'count': 0, 'again': False,
            'supply': {'before': 9, 'after': 9, 'most': 9, 'refill': 16}},
        16: {'healing': True, 'why': 'healed', 'reach': 2, 'flag': flag,
             'hurt': {'player': 2, 'unit': 'keep2', 'type': 'Keep', 'away': 1,
                      'before': 6, 'after': 5, 'most': 10, 'gained': 1,
                      'blows': [2]},
             'count': 1, 'again': True,
             'supply': {'before': 9, 'after': 8, 'most': 9, 'refill': 16}}}
    # it says what the turn's own record does
    assert next(flag['supply'] for flag in turns[16]['flags']
                if flag['player'] == 2) == 8


@pytest.mark.parametrize('backend', BACKENDS)
def test_wider_sight_is_accounted_for(tmp_path, backend):
    """The first turn a unit sees an enemy further off than most can."""
    campaign = a_new_campaign(tmp_path, backend)
    having_begun(campaign, 6)
    service.with_reference(campaign, key(6))
    campaign.fight(key(6))
    held, turns = accounts(campaign, 6)
    assert held == {4: {
        'sight': 6, 'away': 6, 'usual': 1,
        'seer': {'player': 2, 'unit': 'scout1', 'type': 'Scout'},
        'seen': {'player': 1, 'unit': 'runner1', 'type': 'Runner'}}}
    at = {(unit['player'], unit['name']): (unit['x'], unit['y'])
          for unit in turns[4]['units']}
    (x, y), (to_x, to_y) = at[2, 'scout1'], at[1, 'runner1']
    assert max(abs(x - to_x), abs(y - to_y)) == 6


def test_no_other_level_has_a_turn_accounted_for(beginner):
    assert {level.key: level.explains for level in service.levels()
            if level.explains} == {
                key(1): 'first attack', key(4): 'healing', key(6): 'sight'}
    having_begun(beginner, 2)
    beginner.fight(key(2))
    held, turns = accounts(beginner, 2)
    assert not held
    assert any(event['kind'] == 'attacked'
               for view in turns.values() for event in view['events'])


def test_the_account_is_true_wherever_the_unit_began(tmp_path):
    campaign = a_new_campaign(tmp_path)
    ways = {}
    for y in campaign.formation(key(1))['rows']:
        for x in range(4, 12):
            unit = campaign.formation(key(1))['units'][0]
            if (unit['x'], unit['y']) != (x, y):
                campaign.move(key(1), 'pawn1', x, y)
            campaign.fight(key(1))
            held, turns = accounts(campaign, 1)
            [(turn, account)] = held.items()
            assert not any(event['kind'] == 'attacked'
                           for before in range(turn)
                           for event in turns[before]['events'])
            now, was = ({unit['player']: unit for unit in turns[each]['units']}
                        for each in (turn, turn - 1))
            compute, energy = account['compute'], account['energy']
            step, strike = energy['step'], energy['strike']
            assert compute['before'] + compute['ticks'] == (
                compute['cap'] * compute['charged'] + compute['after'])
            assert energy['before'] == was[2]['energy']
            assert energy['after'] == now[2]['energy']
            assert energy['left'] >= 0 and 0 <= energy['rest'] <= 2
            assert (energy['before'] - energy['thinking']
                    - step['fare'] * step['paid']
                    - strike['cost'] * strike['paid']
                    + energy['rest']) == energy['after']
            for told in account['health']:
                assert told['before'] == was[told['player']]['health']
                assert told['after'] == now[told['player']]['health']
                assert told['before'] - sum(
                    blow['damage'] for blow in told['blows']) == told['after']
            # nothing of how the opponent thinks, or what it paid
            assert set(account['health'][1]) == {
                'player', 'unit', 'type', 'before', 'after', 'most', 'blows'}
            way = (step['paid'], strike['paid'], energy['thinking'])
            ways[way] = ways.get(way, 0) + 1
    assert ways == {(True, True, 0): 27, (False, True, 0): 18,
                    (False, True, 1): 10, (True, False, 1): 9}


def test_what_a_level_explains_is_something_the_game_knows():
    first = content.read_basics(1)
    assert service.basics_from(first).explains == service.FIRST_ATTACK
    with pytest.raises(ValueError, match='explains .the weather.'):
        service.basics_from(dict(first, explains='the weather'))
    second = dict(content.read_basics(2), explains='first attack')
    with pytest.raises(ValueError, match='not one unit against one'):
        service.basics_from(second, service.basics()[0].given)


def test_what_follows_a_win(tmp_path):
    campaign = having_won(past_basics(a_new_campaign(tmp_path)),
                          *range(1, 8))
    assert win(campaign, '3')['next'] == '4'
    assert campaign.overview()['arrive'] == '8'
    last = win(campaign, '8')
    assert last['next'] == 'command-1' and last['finished']
    overview = campaign.overview()
    assert overview['arrive'] == 'command-1'
    assert [chapter['open'] for chapter in overview['chapters']] == [True] * 5
    # Freeplay is beaten in any order, and opens nothing
    fight = campaign.fight('doctrine-bulwark')
    assert fight['next'] is None and fight['step'] is None


def test_freeplay_begins_with_eight_doctrines_in_a_fixed_order():
    offered = service.doctrines()
    assert [each.number for each in offered] == list(EIGHT)
    names = [each.key.removeprefix(service.DOCTRINE) for each in offered]
    assert names == list(service.OPEN_FIGHTS)
    # Screen plays as Advance does, and the stock army is step eight's
    assert set(content.doctrine_names()) - set(names) == {
        'screen', service.LAST_OPPONENT}
