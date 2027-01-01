"""The army's map: what its units have stood on, seen and fought, shared for
free. What they see is `test_sight.py`'s."""

from board_game_concept.domain import UnitType
from board_game_concept.domain.army_map import ArmyMap
from board_game_concept.domain.program import (
    MAP_EMPTY, MAP_ENEMY, MAP_UNKNOWN)

from c_programs import HOLD, WALK_NORTH, WALK_SOUTH, program
from test_think_phase import setup, unit


def test_a_square_walked_on_is_known_empty_next_turn():
    walker = UnitType('W', 'w', 1, 4, 10, 5, WALK_SOUTH)
    quiet = UnitType('Q', 'q', 1, 4, 10, 5, HOLD)
    board, players = setup((1, [(walker, [('w1', 0, 0)])]),
                           (2, [(quiet, [('q1', 7, 7)])]))
    board.commit(turn=1)
    army = board.maps[1]
    assert army.at(0, 0)[:2] == (MAP_EMPTY, 1)      # behind it, and in sight
    assert army.at(0, 1)[:2] == (MAP_EMPTY, 1)
    assert army.at(0, 2)[:2] == (MAP_EMPTY, 1)      # one square ahead
    assert army.at(0, 3)[0] == MAP_UNKNOWN
    assert 2 not in board.maps or board.maps[2].at(0, 1)[0] == MAP_UNKNOWN


def test_an_enemy_met_by_one_unit_is_known_to_all():
    hunter = UnitType('H', 'h', 1, 10, 10, 5, WALK_SOUTH)
    # what the map says of (0, 2), in the first four cells: the kind and the
    # turn it was stamped, then the enemy's attack and health
    reader = UnitType('R', 'r', 1, 4, 10, 5, program(
        'kind = map(0, 2).kind;\n'
        'stamped = map(0, 2).turn;\n'
        'attack = enemy_at(0, 2).attack;\n'
        'left = enemy_at(0, 2).health;',
        'int kind;\nint stamped;\nint attack;\nint left;'))
    keep = UnitType('K', 'k', 2, 10, 5, 0)
    board, players = setup(
        (1, [(hunter, [('h1', 0, 0)]), (reader, [('r1', 7, 0)])]),
        (2, [(keep, [('k1', 0, 2)])]))
    board.commit(turn=1)                 # h1 steps up to k1, and sees it
    army = board.maps[1]
    assert army.at(0, 2) == (MAP_ENEMY, 1, 2, 10)
    assert unit(board, players, 1, 'r1').memory[0] == MAP_UNKNOWN
    board.commit(turn=2)                 # read as the turn began: known now
    assert unit(board, players, 1, 'r1').memory == {0: MAP_ENEMY, 1: 1,
                                                      2: 2, 3: 10}


def test_the_map_has_nothing_from_beyond_sight():
    quiet = UnitType('Q', 'q', 1, 4, 10, 5, HOLD)
    board, players = setup((1, [(quiet, [('q1', 0, 0)])]),
                           (2, [(quiet, [('q2', 0, 2)])]))
    board.commit(turn=1)
    assert board.maps[1].at(0, 2)[0] == MAP_UNKNOWN


def test_stale_knowledge_stays_stamped():
    army = ArmyMap()
    army.enemies[(3, 3)] = (2, 5, 10)
    assert army.at(3, 3, turn=7) == (MAP_ENEMY, 2, 5, 10)


def test_a_friend_standing_on_a_square_clears_an_enemy_once_met_there():
    army = ArmyMap()
    army.enemies[(3, 3)] = (2, 5, 10)

    class Stand:
        def __init__(self, number, x, y):
            self.player = type('P', (), {'number': number})()
            self.x, self.y = x, y
            self.destroyed, self.on_board = False, True
            self.seen_by = self.sighted_by = []
    army.observe([Stand(1, 3, 3)], 1, 5)
    assert army.at(3, 3)[:2] == (MAP_EMPTY, 5)


def test_a_turret_feeds_the_map_and_reads_nothing():
    turret = UnitType('T', 't', 3, 6, 6, 0)
    hunter = UnitType('H', 'h', 1, 10, 10, 5, WALK_NORTH)
    board, players = setup((1, [(turret, [('t1', 0, 0)])]),
                           (2, [(hunter, [('h1', 0, 1)])]))
    board.commit(turn=1)                 # h1 walks into the turret
    assert board.maps[1].at(0, 1) == (MAP_ENEMY, 1, 1, 10)
    assert unit(board, players, 1, 't1').trace is None


def test_the_record_round_trips():
    army = ArmyMap()
    army.visited[(1, 2)] = 3
    army.enemies[(4, 5)] = (6, 7, 8)
    again = ArmyMap.from_record(army.record())
    assert again.record() == army.record()
    assert again.record() == {'visited': [[1, 2, 3]],
                              'enemies': [[4, 5, 6, 7, 8]]}


def test_a_fallen_unit_reports_nothing_more():
    """A destroyed unit's contacts are never cleared, and it used to go on
    re-stamping the enemy that killed it every turn."""
    from board_game_concept.domain.army_map import ArmyMap
    from test_think_phase import setup, unit

    lance = UnitType('L', 'l', 10, 4, 40, 1, WALK_SOUTH)
    keep = UnitType('K', 'k', 10, 10, 50)
    board, players = setup((1, [(lance, [('l1', 0, 1)])]),
                           (2, [(keep, [('k1', 0, 2)])]))
    board.commit(turn=1)
    board.commit(turn=2)                 # l1 walks in and is struck down
    me = unit(board, players, 1, 'l1')
    assert me.destroyed
    stamped = board.maps[1].at(0, 2)
    board.commit(turn=3)
    board.commit(turn=4)
    assert board.maps[1].at(0, 2) == stamped


def test_two_units_that_cannot_strike_still_meet():
    """Two Scouts step into each other: no blow is landed, since neither
    has an attack, but each has met the other and the map says so. Without
    this an army learned nothing from a collision and walked its Scout into
    the same enemy every turn it could afford to."""
    scout = UnitType('S', 's', 0, 2, 12, 6, WALK_SOUTH)
    other = UnitType('T', 't', 0, 2, 12, 6, WALK_NORTH)
    board, players = setup(
        (1, [(scout, [('s1', 0, 1)])]),
        (2, [(other, [('t1', 0, 2)])]))
    board.commit(turn=1)                 # the two collide between the rows
    assert board.maps[1].at(0, 2)[0] == MAP_ENEMY
    assert board.maps[2].at(0, 1)[0] == MAP_ENEMY
    s1 = unit(board, players, 1, 's1')
    assert [seen.name for seen in s1.seen_by] == ['t1']
