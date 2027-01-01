"""Sight, held to the `unit-sight` capability: a type's fifth statistic, what
a unit sees, what goes on its army's map, and what a type gives up to see.

The board's part is here: the statistic and its price, the squares seen, the
map, and the sentry, which is never moved. What a rule list becomes on a
sentry, what the stores keep and what a seat is told are held in
`test_sight_in_play.py`.
"""

import itertools
import random

import pytest

from board_game_concept.domain import Board, Player, UnitType
from board_game_concept.domain.army_map import ArmyMap, within
from board_game_concept.domain.program import (
    MAP_EMPTY, MAP_ENEMY, MAP_FRIEND, MAP_UNKNOWN)
from board_game_concept.domain.unit import SIGHT_PRICE

from c_programs import (HOLD, WALK_EAST, WALK_NORTH, WALK_SOUTH, WALK_WEST,
                        program, rest, say)
from test_think_phase import setup, unit

# the types the scenarios name
SCOUT = (0, 4, 6, 2)
WATCH_POST = (0, 1, 0, 0)
TURRET = (3, 6, 6, 0)
SENTRY = (1, 5, 5, 11)
WALL = (0, 10, 0, 0)
LANCE = (5, 8, 14, 8)


def a_type(name, statistics, text=None, sight=0):
    """A type of these four statistics, with a program where it thinks."""
    attack, health, energy, compute = statistics
    return UnitType(name, name[0].lower(), attack, health, energy, compute,
                    text if compute else None, sight=sight)


# something to stand far from everything, so that every army has a flag
FAR = UnitType('Far', 'f', 1, 4, 10, 5, HOLD)


def steps(way, when):
    """A program that steps that way on a turn when the condition, which is
    C, holds, and holds its square on every other."""
    return program(f'if ({when}) move({way});\nelse hold();')


def reads(x, y):
    """A program that writes what its army's map says of a square to its
    first four cells - the kind, the turn, the attack and the health - and
    where the nearest known enemy is to the three after."""
    return program(
        f'kind = map({x}, {y}).kind;\n'
        f'stamped = map({x}, {y}).turn;\n'
        f'attack = enemy_at({x}, {y}).attack;\n'
        f'left = enemy_at({x}, {y}).health;\n'
        'near_x = nearest_enemy().x;\n'
        'near_y = nearest_enemy().y;\n'
        'near_d = nearest_enemy().d;',
        'int kind;\nint stamped;\nint attack;\nint left;\n'
        'int near_x;\nint near_y;\nint near_d;')


def read_by(x, y, at=(7, 0)):
    """A unit of player 1's that reads that square, standing out of the way."""
    return (UnitType('Reader', 'r', 1, 4, 10, 5, reads(x, y)),
            [('reader', *at)])


def memory(board, players, number=1, name='reader'):
    held = unit(board, players, number, name).memory
    return [held.get(cell) for cell in range(7)]


# ------------------------------------------------- sight is a statistic

@pytest.mark.parametrize('sight', [0, 1, 2, 3])
def test_a_sight_from_none_to_three_is_accepted(sight):
    made = UnitType('Scout', 's', *SCOUT, sight=sight)
    assert made.type_sight == sight


@pytest.mark.parametrize('sight', [4, -1, 24, True, 1.0, '2', None])
def test_any_other_sight_is_refused(sight):
    with pytest.raises(AssertionError, match='sight must be'):
        UnitType('Scout', 's', *SCOUT, sight=sight)


def test_a_definition_that_names_no_sight_has_none():
    assert UnitType('Scout', 's', *SCOUT).type_sight == 0
    assert UnitType('Lance', 'l', *LANCE, HOLD).type_sight == 0


def test_every_unit_of_a_type_sees_as_far_as_its_type():
    scout = a_type('Scout', SCOUT, HOLD, sight=2)
    board, players = setup((1, [(scout, [('s1', 0, 0), ('s2', 5, 0)])]),
                           (2, [(FAR, [('far', 7, 7)])]))
    assert [each.type_sight for each in board.units[:2]] == [2, 2]
    # and it is the type's for good: nothing in play wears it down
    for turn in range(1, 6):
        board.commit(turn=turn)
    assert unit(board, players, 1, 's1').type_sight == 2


# -------------------------------------------------------- what it costs

def test_sight_is_priced_by_the_squares_it_reaches():
    """Each price is the number of squares within that many steps of a unit
    standing on an open board."""
    assert SIGHT_PRICE == (0, 4, 12, 24)
    for steps, price in enumerate(SIGHT_PRICE):
        assert len(within(20, 20, steps, 41, 41)) == price


def test_costing_a_type_that_sees():
    assert a_type('Scout', SCOUT, HOLD, sight=2).cost == 24
    assert a_type('Post', WATCH_POST, sight=1).cost == 5
    assert a_type('Wall', WALL, sight=1).cost == 14


def test_each_further_step_of_sight_costs_more():
    plain = a_type('Scout', SCOUT, HOLD).cost
    assert [a_type('Scout', SCOUT, HOLD, sight=sight).cost - plain
            for sight in (1, 2, 3)] == [4, 12, 24]


@pytest.mark.parametrize('statistics, cost', [
    ((1, 10, 10, 4), 25), ((1, 1, 1, 0), 3), ((10, 10, 100, 10), 130),
    (WALL, 10), (SCOUT, 12), (TURRET, 15)])
def test_a_type_with_no_sight_costs_what_it_cost(statistics, cost):
    assert a_type('Type', statistics, HOLD).cost == cost


def test_a_worn_unit_that_sees_costs_what_its_type_cost():
    scout = a_type('Scout', SCOUT, WALK_SOUTH, sight=2)
    board, players = setup((1, [(scout, [('s1', 0, 0)])]),
                           (2, [(FAR, [('far', 7, 7)])]))
    board.commit(turn=1)
    worn = unit(board, players, 1, 's1')
    worn.setEnergy(1)
    worn.setHealth(2)
    board.commit(turn=2)
    assert (worn.health, worn.energy) == (2, 2) and worn.cost == 24


# ------------------------------------------- what a type gives up to see

def test_a_scout_that_sees_moves_thinks_and_lands_nothing():
    scout = a_type('Scout', SCOUT, WALK_SOUTH, sight=3)
    keep = UnitType('Keep', 'k', 2, 10, 5, 0)
    board, players = setup((1, [(scout, [('s1', 0, 0)])]),
                           (2, [(keep, [('k1', 0, 2)])]))
    board.commit(turn=1)
    assert unit(board, players, 1, 's1').y == 1
    events = board.commit(turn=2)          # it steps onto the keep
    struck = [event.detail for event in events if event.kind == 'attacked']
    assert [blow['unit'] for blow in struck] == ['k1']
    assert unit(board, players, 2, 'k1').health == 10
    assert not scout.sentry


def test_a_watch_post_stands_where_it_was_placed_and_sees():
    post = a_type('Post', WATCH_POST, sight=1)
    walker = UnitType('Walker', 'w', 1, 4, 20, 5, WALK_NORTH)
    board, players = setup((1, [(post, [('p1', 3, 3)]), (FAR, [('far', 7, 0)])]),
                           (2, [(walker, [('w1', 3, 7)])]), )
    for turn in range(1, 4):
        board.commit(turn=turn)            # the walker comes up to (3, 4)
    assert (unit(board, players, 1, 'p1').x,
            unit(board, players, 1, 'p1').y) == (3, 3)
    assert unit(board, players, 1, 'p1').trace is None
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 3, -1, -1)
    assert not post.sentry


def test_a_turret_that_sees_is_never_ordered_strikes_back_and_sees():
    turret = a_type('Turret', TURRET, sight=2)
    walker = UnitType('Walker', 'w', 1, 10, 20, 5, WALK_NORTH)
    board, players = setup((1, [(turret, [('t1', 3, 3)])]),
                           (2, [(walker, [('w1', 3, 6)])]))
    board.commit(turn=1)                   # the walker is at (3, 5): seen
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 1, -1, -1)
    board.commit(turn=2)
    events = board.commit(turn=3)          # and steps onto the turret
    struck = {event.detail['unit']: event.detail['damage']
              for event in events if event.kind == 'attacked'}
    assert struck == {'t1': 3, 'w1': 1}
    assert (unit(board, players, 1, 't1').x,
            unit(board, players, 1, 't1').y) == (3, 3)
    assert unit(board, players, 1, 't1').trace is None
    assert not turret.sentry


def test_a_wall_that_sees_stands_and_falls_as_a_wall_does():
    wall = a_type('Wall', WALL, sight=1)
    lance = UnitType('Lance', 'l', 10, 8, 40, 5, WALK_NORTH)
    board, players = setup((1, [(wall, [('w1', 3, 3)]), (FAR, [('far', 7, 0)])]),
                           (2, [(lance, [('l1', 3, 5)])]))
    board.commit(turn=1)
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 1, -1, -1)
    events = board.commit(turn=2)          # the lance steps onto the wall
    assert [event.detail['unit'] for event in events
            if event.kind == 'attacked'] == ['l1']
    assert unit(board, players, 1, 'w1').destroyed
    assert unit(board, players, 1, 'w1').energy == 0


def test_a_sentry_is_a_type_that_sees_strikes_and_thinks():
    assert a_type('Sentry', SENTRY, HOLD, sight=2).sentry
    # and a type is one only with all three
    assert not a_type('Sentry', SENTRY, HOLD).sentry
    assert not a_type('Scout', SCOUT, HOLD, sight=2).sentry
    assert not a_type('Turret', TURRET, sight=2).sentry
    assert not a_type('Post', WATCH_POST, sight=3).sentry


def test_a_type_with_no_sight_learns_of_an_enemy_only_by_meeting_it():
    lance = a_type('Lance', LANCE, HOLD)
    keep = UnitType('Keep', 'k', 2, 10, 5, 0)
    board, players = setup((1, [(lance, [('l1', 3, 3)])]),
                           (2, [(keep, [('k1', 3, 4)])]))
    for turn in range(1, 4):
        board.commit(turn=turn)
    assert board.maps[1].at(3, 4)[0] == MAP_UNKNOWN
    assert board.maps[1].record() == {'visited': [[3, 3, 3]], 'enemies': []}


# ---------------------------------------------------- the squares seen

def test_the_squares_seen():
    seen = within(3, 3, 2, 8, 8)
    assert {(3, 5), (4, 4), (1, 3)} <= set(seen)
    assert not {(5, 4), (3, 6), (3, 3)} & set(seen)
    assert len(seen) == len(set(seen)) == 12


def test_at_the_edge_of_the_board_nothing_off_it_is_seen():
    seen = within(0, 0, 3, 8, 8)
    assert len(seen) == 9
    assert all(0 <= x < 8 and 0 <= y < 8 for x, y in seen)
    assert sorted(within(7, 7, 1, 8, 8)) == [(6, 7), (7, 6)]


def test_the_squares_seen_are_counted_in_steps():
    for steps in range(4):
        assert set(within(4, 4, steps, 10, 10)) == {
            (x, y) for x in range(10) for y in range(10)
            if 0 < abs(x - 4) + abs(y - 4) <= steps}


def test_a_unit_sees_every_square_within_its_sight():
    post = a_type('Post', WATCH_POST, sight=2)
    board, players = setup((1, [(post, [('p1', 3, 3)])]),
                           (2, [(FAR, [('far', 7, 7)])]))
    army = board.maps[1]
    for x, y in itertools.product(range(8), range(8)):
        near = abs(x - 3) + abs(y - 3) <= 2
        assert (army.at(x, y)[0] == MAP_EMPTY) == near, (x, y)


def test_nothing_blocks_sight():
    post = a_type('Post', WATCH_POST, sight=2)
    block = UnitType('Block', 'b', 0, 10, 0, 0)
    keep = UnitType('Keep', 'k', 2, 10, 5, 0)
    # one of its own between them, and then one of the enemy's
    for between in (1, 2):
        armies = {1: [(post, [('p1', 3, 3)])],
                  2: [(keep, [('k1', 3, 5)])]}
        armies[between].append((block, [('b1', 3, 4)]))
        board, _players = setup(*armies.items())
        assert board.maps[1].at(3, 5) == (MAP_ENEMY, 0, -1, -1)


def test_a_sleeper_sees_and_pays_nothing_for_it():
    def asleep(sight):
        scout = a_type('Scout', SCOUT, rest(9), sight=sight)
        walker = UnitType('Walker', 'w', 1, 4, 20, 5, WALK_NORTH)
        board, players = setup((1, [(scout, [('s1', 3, 3)])]),
                               (2, [(walker, [('w1', 3, 7)])]))
        for turn in range(1, 3):
            board.commit(turn=turn)
        return board, unit(board, players, 1, 's1')

    board, sleeper = asleep(2)
    _board, blind = asleep(0)
    assert sleeper.asleep > 0
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 2, -1, -1)
    assert (sleeper.energy, sleeper.meter) == (blind.energy, blind.meter)


def test_a_unit_with_no_energy_left_sees():
    turret = UnitType('Turret', 't', 3, 6, 3, 0, sight=2)
    walker = UnitType('Walker', 'w', 1, 4, 20, 5, WALK_NORTH)
    board, players = setup((1, [(turret, [('t1', 3, 3)])]),
                           (2, [(walker, [('w1', 3, 7)])]))
    for turn in range(1, 3):
        # nothing is left when the turn is resolved, which is when it sees
        unit(board, players, 1, 't1').setEnergy(0)
        events = board.commit(turn=turn)
        assert [event.detail['energy'] for event in events
                if event.kind == 'rested'
                and event.detail['unit'] == 't1'] == [UnitType.REST_GAIN]
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 2, -1, -1)


def test_seeing_costs_no_energy_and_no_ticks():
    def thought(sight):
        scout = a_type('Scout', SCOUT, HOLD, sight=sight)
        walker = UnitType('Walker', 'w', 1, 4, 20, 5, WALK_NORTH)
        board, players = setup((1, [(scout, [('s1', 3, 3)])]),
                               (2, [(walker, [('w1', 3, 7)])]))
        spent = []
        for turn in range(1, 4):
            board.commit(turn=turn)
            me = unit(board, players, 1, 's1')
            spent.append((me.energy, me.meter, me.trace['ticks'],
                          me.trace['energy']))
        return spent

    assert thought(3) == thought(0)


def test_a_unit_that_falls_sees_nothing_in_the_turn_it_falls():
    post = a_type('Post', WATCH_POST, sight=2)
    lance = UnitType('Lance', 'l', 10, 8, 40, 5, WALK_NORTH)
    keep = UnitType('Keep', 'k', 2, 10, 5, 0)
    board, players = setup(
        (1, [(FAR, [('far', 7, 0)]), (post, [('p1', 3, 3)])]),
        (2, [(lance, [('l1', 3, 4)]), (keep, [('k1', 4, 6)])]))
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 0, -1, -1)
    # the keep is three steps off, and would be two from (3, 4) - but it is
    # the post's square that counts, and the post is struck down this turn
    keep_square = board.maps[1].at(4, 6)
    board.commit(turn=1)
    assert unit(board, players, 1, 'p1').destroyed
    army = board.maps[1]
    assert army.at(4, 6) == keep_square == (MAP_UNKNOWN, -1, -1, -1)
    # nothing it saw was stamped on the turn it fell, and what it knew is
    # kept: the one that struck it down is held where it was last seen
    assert all(army.visited.get(square) == 0 or square == (3, 4)
               for square in within(3, 3, 2, 8, 8))
    assert army.at(3, 4) == (MAP_ENEMY, 0, -1, -1)


# ------------------------------------------- what is seen goes on the map

def test_an_enemy_comes_into_sight():
    post = a_type('Post', WATCH_POST, sight=2)
    walker = UnitType('Walker', 'w', 1, 4, 30, 5,
                      steps('NORTH', 'pos().y > 5'))
    board, players = setup(
        (1, [read_by(3, 5), (post, [('p1', 3, 3)])]),
        (2, [(walker, [('w1', 3, 7)])]))
    board.commit(turn=1)                   # the walker ends at (3, 6)
    assert board.maps[1].at(3, 5) == (MAP_EMPTY, 1, -1, -1)
    board.commit(turn=2)                   # and at (3, 5): in sight
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 2, -1, -1)
    # read as the turn began, so not on the turn it came into sight
    assert memory(board, players)[:2] == [MAP_EMPTY, 1]
    board.commit(turn=3)
    assert memory(board, players) == [MAP_ENEMY, 2, -1, -1, 3, 5, 9]
    # it met nothing, and nothing met it
    assert unit(board, players, 2, 'w1').seen_by == []


def test_an_empty_square_that_is_seen_is_known_empty():
    post = a_type('Post', WATCH_POST, sight=2)
    board, players = setup(
        (1, [read_by(4, 4), (post, [('p1', 3, 3)])]),
        (2, [(FAR, [('far', 7, 7)])]))
    board.commit(turn=1)
    assert memory(board, players)[:2] == [MAP_EMPTY, 0]
    board.commit(turn=2)
    assert memory(board, players)[:4] == [MAP_EMPTY, 1, -1, -1]
    # and a square one step further is not known
    assert board.maps[1].at(5, 4)[0] == MAP_UNKNOWN


def test_an_enemy_that_moves_while_it_is_watched():
    post = a_type('Post', WATCH_POST, sight=2)
    walker = UnitType('Walker', 'w', 1, 4, 30, 5, WALK_WEST)
    board, _players = setup((1, [(post, [('p1', 3, 3)])]),
                            (2, [(walker, [('w1', 5, 4)]),
                                 (FAR, [('far', 7, 7)])]))
    board.commit(turn=1)                   # to (4, 4): seen
    assert board.maps[1].at(4, 4) == (MAP_ENEMY, 1, -1, -1)
    board.commit(turn=2)                   # to (3, 4): seen
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 2, -1, -1)
    assert board.maps[1].at(4, 4) == (MAP_EMPTY, 2, -1, -1)
    assert board.maps[1].enemy_squares() == [(3, 4)]


def test_an_enemy_that_leaves_sight_is_held_where_it_was_last_seen():
    post = a_type('Post', WATCH_POST, sight=1)
    walker = UnitType('Walker', 'w', 1, 4, 30, 5, WALK_SOUTH)
    board, _players = setup((1, [(post, [('p1', 3, 3)])]),
                            (2, [(walker, [('w1', 3, 4)]),
                                 (FAR, [('far', 7, 7)])]))
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 0, -1, -1)
    board.commit(turn=1)                   # to (3, 5): out of sight
    # the square it left is seen empty, and it is not seen where it went
    assert board.maps[1].at(3, 4) == (MAP_EMPTY, 1, -1, -1)
    assert board.maps[1].at(3, 5)[0] == MAP_UNKNOWN


def test_an_enemy_no_longer_seen_keeps_the_turn_it_was_last_seen():
    scout = a_type('Scout', SCOUT, steps('NORTH', 'turn() == 2'), sight=1)
    board, _players = setup((1, [(scout, [('s1', 3, 3)])]),
                            (2, [(UnitType('Keep', 'k', 2, 10, 5, 0),
                                  [('k1', 3, 4)])]))
    for turn in range(1, 6):
        board.commit(turn=turn)            # the scout steps away on turn 2
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 1, -1, -1)


def test_a_watch_post_feeds_the_map_and_reads_nothing():
    post = a_type('Post', WATCH_POST, sight=2)
    keep = UnitType('Keep', 'k', 2, 10, 5, 0)
    board, players = setup((1, [read_by(3, 5), (post, [('p1', 3, 3)])]),
                           (2, [(keep, [('k1', 3, 5)])]))
    board.commit(turn=1)
    assert memory(board, players)[:2] == [MAP_ENEMY, 0]
    watcher = unit(board, players, 1, 'p1')
    assert watcher.trace is None and watcher.memory == {}


def test_the_map_keeps_what_a_fallen_watcher_saw():
    post = a_type('Post', WATCH_POST, sight=2)
    lance = UnitType('Lance', 'l', 10, 8, 40, 5,
                     steps('NORTH', 'turn() == 3'))
    keep = UnitType('Keep', 'k', 2, 10, 5, 0)
    board, players = setup(
        (1, [(FAR, [('far', 7, 0)]), (post, [('p1', 3, 3)])]),
        (2, [(lance, [('l1', 3, 4)]), (keep, [('k1', 4, 4)])]))
    for turn in range(1, 6):
        board.commit(turn=turn)            # the post falls on turn 3
    assert unit(board, players, 1, 'p1').destroyed
    assert board.maps[1].at(4, 4) == (MAP_ENEMY, 2, -1, -1)


def test_a_friend_in_sight_is_the_boards_to_say():
    post = a_type('Post', WATCH_POST, sight=2)
    board, players = setup(
        (1, [read_by(3, 3, at=(3, 4)), (post, [('p1', 3, 3)])]),
        (2, [(FAR, [('far', 7, 7)])]))
    board.commit(turn=1)
    assert memory(board, players)[0] == MAP_FRIEND
    assert (3, 4) not in board.maps[1].enemies


# --------------------------- seeing tells where, and fighting tells what

RUNNER = UnitType('Runner', 'n', 2, 6, 20, 5, HOLD)
OTHER = UnitType('Other', 'o', 4, 3, 20, 5, HOLD)


def test_a_type_never_met_is_an_enemy_of_unknown_design():
    post = a_type('Post', WATCH_POST, sight=2)
    board, players = setup((1, [read_by(3, 5), (post, [('p1', 3, 3)])]),
                           (2, [(RUNNER, [('n1', 3, 5)])]))
    board.commit(turn=1)
    assert memory(board, players)[:4] == [MAP_ENEMY, 0, -1, -1]
    assert 'met' not in board.maps[1].record()


def test_a_type_met_before_is_seen_with_its_design():
    post = a_type('Post', WATCH_POST, sight=2)
    hunter = UnitType('Hunter', 'h', 1, 10, 20, 5,
                      steps('SOUTH', 'turn() == 1'))
    late = UnitType('Runner', 'n', 2, 6, 20, 5,
                    steps('NORTH', 'turn() == 3 && me() == 1'))
    board, players = setup(
        (1, [read_by(3, 5), (post, [('p1', 3, 3)]),
             (hunter, [('h1', 7, 5)])]),
        (2, [(late, [('n1', 7, 6), ('n2', 3, 6)])]))
    board.commit(turn=1)                   # the hunter steps onto n1
    assert board.maps[1].record()['met'] == [[2, 'Runner']]
    assert board.maps[1].at(3, 5) == (MAP_EMPTY, 1, -1, -1)
    board.commit(turn=2)
    board.commit(turn=3)                   # n2 steps into sight
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 3, 2, 6)
    board.commit(turn=4)
    assert memory(board, players)[:4] == [MAP_ENEMY, 3, 2, 6]


def test_a_type_met_and_seen_on_the_same_turn_is_known():
    post = a_type('Post', WATCH_POST, sight=2)
    hunter = UnitType('Hunter', 'h', 1, 10, 20, 5, WALK_SOUTH)
    runner = UnitType('Runner', 'n', 2, 6, 20, 5,
                      steps('NORTH', 'me() == 1'))
    board, _players = setup(
        (1, [(post, [('p1', 3, 3)]), (hunter, [('h1', 7, 5)])]),
        (2, [(runner, [('n1', 7, 6), ('n2', 3, 6)])]))
    assert board.maps[1].at(3, 5) == (MAP_EMPTY, 0, -1, -1)
    assert board.maps[1].met == set()
    board.commit(turn=1)                   # h1 meets n1 as n2 comes in sight
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 1, 2, 6)


def test_a_decoy_reads_as_any_enemy_never_met_does():
    post = a_type('Post', WATCH_POST, sight=2)
    board, _players = setup(
        (1, [(post, [('p1', 3, 3)])]),
        (2, [(RUNNER, [('n1', 3, 5)]), (OTHER, [('o1', 5, 3)])]))
    assert board.maps[1].at(3, 5)[2:] == board.maps[1].at(5, 3)[2:] == (-1, -1)
    assert board.maps[1].at(3, 5)[0] == board.maps[1].at(5, 3)[0] == MAP_ENEMY


def test_what_was_seen_before_the_type_was_met_stays_unknown():
    scout = a_type('Scout', SCOUT, steps('NORTH', 'turn() == 1'), sight=1)
    hunter = UnitType('Hunter', 'h', 1, 10, 20, 5,
                      steps('SOUTH', 'turn() == 2'))
    board, _players = setup(
        (1, [(scout, [('s1', 3, 3)]), (hunter, [('h1', 7, 5)])]),
        (2, [(RUNNER, [('n1', 7, 6), ('n2', 3, 4)])]))
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 0, -1, -1)
    board.commit(turn=1)                   # the scout steps out of sight
    board.commit(turn=2)                   # and the hunter meets a Runner
    assert board.maps[1].record()['met'] == [[2, 'Runner']]
    assert board.maps[1].at(3, 4) == (MAP_ENEMY, 0, -1, -1)


def test_a_type_is_met_by_fighting_it_whoever_is_left():
    post = a_type('Post', WATCH_POST, sight=2)
    weak = UnitType('Weak', 'w', 1, 1, 20, 5, steps('SOUTH', 'turn() == 1'))
    strong = UnitType('Runner', 'n', 9, 6, 20, 5,
                      steps('NORTH', 'turn() == 3 && me() == 1'))
    board, players = setup(
        (1, [(post, [('p1', 3, 3)]), (weak, [('w1', 7, 5)])]),
        (2, [(strong, [('n1', 7, 6), ('n2', 3, 6)])]))
    board.commit(turn=1)                   # my own falls to the first Runner
    assert unit(board, players, 1, 'w1').destroyed
    board.commit(turn=2)
    board.commit(turn=3)
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 3, 9, 6)


def test_a_sleeper_is_not_woken_by_what_it_sees():
    scout = a_type('Scout', SCOUT, rest(9), sight=2)
    walker = UnitType('Walker', 'w', 1, 4, 20, 5,
                      steps('NORTH', 'pos().y > 4'))
    board, players = setup((1, [(scout, [('s1', 3, 3)])]),
                           (2, [(walker, [('w1', 3, 6)])]))
    slept = []
    for turn in range(1, 6):
        events = board.commit(turn=turn)
        slept.append(unit(board, players, 1, 's1').asleep)
        assert not [event for event in events if event.kind == 'woken']
    assert board.maps[1].at(3, 4)[0] == MAP_ENEMY
    assert slept == sorted(slept, reverse=True) and slept[-1] > 0


def test_nothing_that_is_seen_is_a_contact():
    post = a_type('Post', WATCH_POST, sight=3)
    board, players = setup((1, [(post, [('p1', 3, 3)])]),
                           (2, [(RUNNER, [('n1', 3, 5)])]))
    for turn in range(1, 4):
        board.commit(turn=turn)
    assert unit(board, players, 1, 'p1').seen_by == []
    assert unit(board, players, 2, 'n1').seen_by == []
    # and the army that is seen learns nothing of who saw it
    assert board.maps[2].record() == {'visited': [[3, 5, 3]], 'enemies': []}


def test_an_army_with_nothing_that_sees_keeps_no_list_of_what_it_met():
    hunter = UnitType('Hunter', 'h', 1, 10, 20, 5, WALK_SOUTH)
    keep = UnitType('Keep', 'k', 2, 10, 5, 0)
    board, _players = setup((1, [(hunter, [('h1', 0, 1)])]),
                            (2, [(keep, [('k1', 0, 2)])]))
    board.commit(turn=1)
    assert board.maps[1].at(0, 2) == (MAP_ENEMY, 1, 2, 10)
    assert board.maps[1].met == set()
    assert sorted(board.maps[1].record()) == ['enemies', 'visited']


def test_the_record_round_trips_with_what_was_met():
    army = ArmyMap()
    army.visited[(1, 2)] = 3
    army.enemies[(4, 5)] = (6, -1, -1)
    army.met.update({(2, 'Runner'), (2, 'Keep')})
    record = army.record()
    assert record == {'visited': [[1, 2, 3]], 'enemies': [[4, 5, 6, -1, -1]],
                      'met': [[2, 'Keep'], [2, 'Runner']]}
    again = ArmyMap.from_record(record)
    assert again.record() == record and again.met == army.met
    # a record from before there was sight holds none, and reads as none
    assert ArmyMap.from_record({'visited': [[1, 2, 3]],
                                'enemies': []}).met == set()


# ------------------------------------------------------------ the sentry

def a_sentry(text, sight=2):
    return a_type('Sentry', SENTRY, text, sight=sight)


def test_a_sentry_ordered_to_move_is_where_it_was_and_pays_no_fare():
    def ordered(sight):
        sentry = a_sentry(WALK_SOUTH, sight)
        board, players = setup((1, [(sentry, [('s1', 3, 3)])]),
                               (2, [(FAR, [('far', 7, 7)])]))
        unit(board, players, 1, 's1').setEnergy(3)
        events = board.commit(turn=1)
        return unit(board, players, 1, 's1'), events

    sentry, events = ordered(2)
    moved, _events = ordered(0)
    assert (sentry.x, sentry.y) == (3, 3) and (moved.x, moved.y) == (3, 4)
    # it paid for its thinking as the one that moved did, and no fare: the
    # fare of a type of health 5 is 2, which is what a turn's rest gives
    assert sentry.trace['energy'] == moved.trace['energy']
    assert sentry.trace['ticks'] == moved.trace['ticks']
    assert moved.move_cost == UnitType.REST_GAIN == 2
    assert moved.energy == 3 - moved.trace['energy']
    assert sentry.energy == 3 - sentry.trace['energy'] + 2
    assert not [event for event in events if event.kind == 'moved']


def test_a_sentrys_trace_says_the_order_was_dropped_and_why():
    sentry = a_sentry(WALK_SOUTH)
    board, players = setup((1, [(sentry, [('s1', 3, 3)])]),
                           (2, [(FAR, [('far', 7, 7)])]))
    events = board.commit(turn=1)
    trace = unit(board, players, 1, 's1').trace
    assert trace['order'] is None and trace['unmoved'] == UnitType.SOUTH
    said = [str(event) for event in events
            if event.kind == 'thought' and event.detail['unit'] == 's1']
    assert said == [
        f"s1 thinks for {trace['ticks']} ticks, pays {trace['energy']}, "
        f"holds, and its order to move south is dropped: a unit that sees, "
        f"strikes and thinks is never moved"]


def test_a_trace_says_nothing_of_it_where_no_order_was_dropped():
    sentry = a_sentry(HOLD)
    plain = a_type('Plain', SENTRY, WALK_SOUTH)
    board, players = setup(
        (1, [(sentry, [('s1', 3, 3)]), (plain, [('p1', 5, 3)])]),
        (2, [(FAR, [('far', 7, 7)])]))
    board.commit(turn=1)
    assert 'unmoved' not in unit(board, players, 1, 's1').trace
    assert unit(board, players, 1, 's1').trace['order'] == 'hold'
    assert 'unmoved' not in unit(board, players, 1, 'p1').trace
    assert unit(board, players, 1, 'p1').trace['order'] == UnitType.SOUTH


def test_a_sentry_strikes_back_at_what_contests_its_square():
    sentry = a_sentry(HOLD)
    walker = UnitType('Walker', 'w', 2, 10, 20, 5, WALK_NORTH)
    board, players = setup((1, [(sentry, [('s1', 3, 3)])]),
                           (2, [(walker, [('w1', 3, 4)])]))
    events = board.commit(turn=1)
    struck = {event.detail['unit']: event.detail['damage']
              for event in events if event.kind == 'attacked'}
    assert struck == {'s1': 1, 'w1': 2}
    assert unit(board, players, 1, 's1').health == 3
    assert unit(board, players, 2, 'w1').health == 9


def test_a_sentry_says_and_hears_messages():
    sentry = a_sentry(say('all', 7, 8, 9))
    hears = UnitType('Hears', 'h', 1, 4, 10, 5, program(
        'heard = recv().a;\nhold();', 'int heard;'))
    listens = a_type('Listens', SENTRY, program(
        'heard = recv().a;\nhold();', 'int heard;'), sight=1)
    board, players = setup(
        (1, [(sentry, [('s1', 3, 3)]), (hears, [('h1', 5, 0)]),
             (listens, [('l1', 0, 0)])]),
        (2, [(FAR, [('far', 7, 7)])]))
    board.commit(turn=1)
    board.commit(turn=2)
    assert unit(board, players, 1, 'h1').memory[0] == 7
    assert unit(board, players, 1, 'l1').memory[0] == 7


def test_a_sentry_sleeps_and_rests():
    sentry = a_sentry(rest(3))
    board, players = setup((1, [(sentry, [('s1', 3, 3)])]),
                           (2, [(FAR, [('far', 7, 7)])]))
    unit(board, players, 1, 's1').setEnergy(1)
    board.commit(turn=1)
    me = unit(board, players, 1, 's1')
    assert me.asleep > 0
    energies = [me.energy]
    for turn in range(2, 4):
        board.commit(turn=turn)
        energies.append(unit(board, players, 1, 's1').energy)
    assert energies == sorted(energies) and energies[-1] > energies[0]


def test_hand_written_c_may_order_a_sentry_any_way_and_it_stays():
    for way in (WALK_NORTH, WALK_EAST, WALK_SOUTH, WALK_WEST):
        sentry = a_sentry(way)
        board, players = setup((1, [(sentry, [('s1', 3, 3)])]),
                               (2, [(FAR, [('far', 7, 7)])]))
        for turn in range(1, 5):
            board.commit(turn=turn)
        assert (unit(board, players, 1, 's1').x,
                unit(board, players, 1, 's1').y) == (3, 3)


def _drawn_type(draw, name):
    """A type drawn at random, which the game accepts: half of them see."""
    sight = draw.choice((0, 0, 0, 1, 2, 3))
    attack = draw.choice((0, 0, 1, 3, 5, 10))
    compute = draw.choice((0, 3, 6))
    health = draw.randint(1, 10)
    energy = draw.randint(3, 30) if attack or compute else draw.choice((0, 9))
    if compute and not energy:
        compute = 0
    way = draw.choice(('NORTH', 'EAST', 'SOUTH', 'WEST'))
    other = draw.choice(('NORTH', 'EAST', 'SOUTH', 'WEST'))
    text = program(f'if (turn() % 2 == me() % 2) move({way});\n'
                   f'move({other});')
    return UnitType(name, name[0].lower(), attack, health, energy, compute,
                    text if compute else None, sight=sight)


def test_no_unit_that_sees_carries_a_fight_to_another_square():
    """Over a thousand games drawn at random: no unit of a type with sight
    lands a blow on a square it stepped onto."""
    draw = random.Random(20270101)
    seers = stepped_and_struck = seers_stepped = seers_struck = 0
    for game in range(1000):
        armies = []
        squares = draw.sample(
            [(x, y) for x in range(4) for y in range(4)], 6)
        for number in (1, 2):
            armies.append((number, [
                (_drawn_type(draw, f'T{number}{index}'),
                 [(f'u{number}{index}', *squares.pop())])
                for index in range(3)]))
        board, _players = setup(*armies, size=(4, 4))
        sighted = {each.name for each in board.units if each.type_sight}
        seers += len(sighted)
        for turn in range(1, 9):
            events = board.commit(turn=turn)
            stepped = {event.detail['unit'] for event in events
                       if event.kind in ('moved', 'joined', 'engaged',
                                         'retreated', 'collided')}
            struck = {event.detail['unit'] for event in events
                      if event.kind == 'attacked'}
            assert not sighted & stepped & struck, (game, turn)
            stepped_and_struck += len(stepped & struck)
            seers_stepped += len(sighted & stepped)
            seers_struck += len(sighted & struck)
    # the games are ones in which that could have happened: units that see
    # stood in them, stepped in them and struck in them, and units that do
    # not see stepped and struck on one turn
    assert seers > 2000 and stepped_and_struck > 500
    assert seers_stepped > 500 and seers_struck > 500
