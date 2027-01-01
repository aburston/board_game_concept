"""What a unit sees: the eight squares around it, at the end of each turn.

Seeing an enemy discloses it as fighting it does, and teaches the army's map.
It is not a fight: it strikes nothing, wakes nobody and is no event.
"""

import pytest

from board_game_concept.domain import UnitType
from board_game_concept.domain.program import MAP_EMPTY, MAP_ENEMY, MAP_UNKNOWN
from board_game_concept.service import replay
from board_game_concept.storage.serialise import units_document

from c_programs import (
    HALT, HOLD, WALK_EAST, WALK_NORTH, WALK_SOUTH, program)
from game_harness import GameHarness
from test_think_phase import setup, unit


def quiet(name, compute=0, code=None):
    return UnitType(name, name[0].lower(), 2, 9, 20, compute, code)


def facing(mine, theirs, my_type=None, their_type=None):
    """One unit of each of two players, standing since before the turn."""
    return setup((1, [(my_type or quiet('Mine'), [('m1', *mine)])]),
                 (2, [(their_type or quiet('Theirs'), [('t1', *theirs)])]))


def shown(board, players, number):
    return {each['name'] for each
            in units_document(board, players[number], turn=1)['units']}


@pytest.mark.parametrize('theirs, seen', [
    ((4, 3), True), ((3, 4), True), ((2, 3), True), ((3, 2), True),
    ((4, 4), True), ((2, 2), True), ((4, 2), True), ((2, 4), True),
    ((5, 3), False), ((3, 1), False), ((5, 5), False), ((5, 4), False)])
def test_a_unit_sees_the_eight_squares_around_it(theirs, seen):
    board, players = facing((3, 3), theirs)
    board.commit(turn=1)
    # and each sees the other
    assert ('t1' in shown(board, players, 1)) is seen
    assert ('m1' in shown(board, players, 2)) is seen
    kind, *_ = board.maps[1].at(*theirs)
    assert kind == (MAP_ENEMY if seen else MAP_UNKNOWN)


def test_it_sees_no_further_than_the_edge_of_the_board():
    board, players = facing((0, 0), (7, 7))
    board.commit(turn=1)
    assert board.seenBy(1) == {(0, 0), (1, 0), (0, 1), (1, 1)}
    assert sorted(board.maps[1].visited) == [(0, 0), (0, 1), (1, 0), (1, 1)]


def test_a_wall_keeps_watch():
    wall = UnitType('Wall', 'W', 0, 10, 0, 0)
    board, players = facing((3, 3), (3, 4), my_type=wall)
    board.commit(turn=1)
    assert shown(board, players, 1) == {'m1', 't1'}


def test_an_enemy_is_lost_from_view_when_it_passes_on():
    walker = quiet('Theirs', 5, WALK_SOUTH)
    board, players = facing((3, 3), (4, 3), their_type=walker)
    board.commit(turn=1)                 # at (4, 4), a corner
    assert 't1' in shown(board, players, 1)
    board.commit(turn=2)                 # at (4, 5), two rows off
    assert 't1' not in shown(board, players, 1)
    # where it was is empty for all to see only where somebody can see it
    assert board.maps[1].at(4, 4)[:2] == (MAP_EMPTY, 2)
    assert board.maps[1].at(4, 5)[0] == MAP_UNKNOWN


def test_two_that_step_onto_the_square_between_them_meet_unseen():
    board, players = facing((3, 1), (3, 3), quiet('Mine', 5, WALK_SOUTH),
                            quiet('Theirs', 5, WALK_NORTH))
    board.settle()
    assert shown(board, players, 1) == {'m1'}
    board.commit(turn=1)
    assert [each.name for each in unit(board, players, 1, 'm1').seen_by] \
        == ['t1']


def test_two_squares_between_them_is_a_sighting_first():
    board, players = facing((3, 0), (3, 3), quiet('Mine', 5, WALK_SOUTH),
                            quiet('Theirs', 5, WALK_NORTH))
    events = board.commit(turn=1)
    assert shown(board, players, 1) == {'m1', 't1'}
    assert not unit(board, players, 1, 'm1').seen_by
    assert not {event.kind for event in events} & {
        'contested', 'engaged', 'attacked', 'struck', 'woken'}


def test_an_enemy_that_has_gone_is_cleared_from_the_map_by_sight():
    board, players = facing((3, 3), (7, 7))
    board.commit(turn=1)
    board.maps[1].enemies[(3, 4)] = (1, 5, 5)
    board.maps[1].enemies[(3, 5)] = (1, 5, 5)
    board.commit(turn=2)
    assert board.maps[1].at(3, 4)[:2] == (MAP_EMPTY, 2)
    assert board.maps[1].at(3, 5)[0] == MAP_ENEMY


def test_seeing_is_not_fighting():
    """`contact()` is the enemy I fought and nothing else, while the map has
    the one beside me."""
    reader = quiet('Mine', 8, program(
        'if (turn() == 1) { sleep(1); halt(); }\n'
        'fought = contact().x;\nnear_x = nearest_enemy().x;\n'
        'near_y = nearest_enemy().y;',
        'int fought;\nint near_x;\nint near_y;'))
    board, players = facing((3, 3), (4, 4), my_type=reader)
    for turn in (1, 2, 3):
        events = board.commit(turn=turn)
        assert not [event for event in events if event.kind == 'woken']
    me = unit(board, players, 1, 'm1')
    memory = [value - (1 << 32) if value > 1 << 31 else value
              for value in (me.memory.get(at, 0) for at in range(3))]
    assert memory == [-1, 4, 4]


def test_a_sleeper_sleeps_on():
    sleeper = quiet('Mine', 5, program('sleep(50);'))
    board, players = facing((3, 3), (4, 3), my_type=sleeper)
    board.commit(turn=1)
    board.commit(turn=2)
    me = unit(board, players, 1, 'm1')
    assert me.asleep == 49 and me.trace['slept']
    assert shown(board, players, 1) == {'m1', 't1'}


def test_what_is_seen_does_not_depend_on_the_order_units_are_held_in():
    def views(turned):
        board, players = setup(
            (1, [(quiet('Mine'), [('m1', 3, 3), ('m2', 5, 3)])]),
            (2, [(quiet('Theirs'), [('t1', 4, 3), ('t2', 4, 4)])]))
        if turned:
            board.units.reverse()
        board.commit(turn=1)
        return (sorted(shown(board, players, 1)), board.maps[1].record())
    assert views(False) == views(True)


# --- through the service, on whichever backend this run is for


def played(tmp_path, code=HALT, other=HALT, theirs=(1, 3), turns=None):
    harness = GameHarness(tmp_path)
    harness.create(4, 6, [1, 2], default_army=False)
    harness.deploy(1, [('X', 'X', 1, 4, 10, 2, code)], [('X', 'x1', 1, 2)])
    harness.deploy(2, [('O', 'O', 1, 4, 10, 2, other)], [('O', 'o1', *theirs)])
    return harness, harness.play()


def test_two_that_stand_side_by_side_stop_as_a_repeated_state(tmp_path):
    _harness, server = played(tmp_path)
    outcome = server.getOutcome()
    assert outcome['reason'] == 'repeated'
    assert outcome['turn'] == 2


def test_the_view_the_types_met_and_the_record_hold_what_was_seen(tmp_path):
    harness, _server = played(tmp_path, theirs=(1, 3), code=HOLD,
                              other=WALK_EAST)
    repository = harness.repository()
    records = {turn: repository.read_turn(turn)
               for turn in repository.turn_numbers()}
    first = records[1]
    assert first['contacts'] == {'1': [[2, 'o1']], '2': [[1, 'x1']]}
    assert {each['player'] for each
            in replay.seat_view(first, 1)['units']} == {1, 2}
    assert [met['name'] for met
            in replay.enemies_met(list(records.values()), 1)] == ['o1']
    # it has walked off, and its design is still known
    assert [each['name'] for each
            in repository.read_view(1)] == ['x1']
    assert [each['name'] for each in repository.read_known_types(1)] == ['O']


def test_a_players_type_list_has_who_is_in_sight_and_no_longer(tmp_path):
    """On the command line's own view: the unit, its type and its design."""
    from board_game_concept.domain import Player
    harness = GameHarness(tmp_path)
    harness.create(4, 6, [1, 2], default_army=False, budget=Player.MAX_BUDGET)
    harness.deploy(1, [('X', 'X', 1, 1, 50)], [('X', 'x1', 1, 2)])
    harness.deploy(2, [('O', 'O', 2, 7, 9)], [('O', 'o1', 2, 3)])
    harness.resolve()
    seen = harness.session(1)
    assert sorted(unit.name for unit in seen.getBoard().units) == ['o1', 'x1']
    assert seen.getPlayers()[2]['types']['O']['attack'] == 2
    harness.turn({1: [('x1', UnitType.NORTH)], 2: []})
    gone = harness.session(1)
    assert [unit.name for unit in gone.getBoard().units] == ['x1']
    assert 'O' not in gone.getPlayers().get(2, {}).get('types', {})
    assert [met['name'] for met
            in harness.repository().read_known_types(1)] == ['O']
