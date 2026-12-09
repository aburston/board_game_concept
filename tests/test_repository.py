"""Where a game is kept, and the fact that only one module knows.

The repository reads and writes; it holds no rules. These tests are about the
shape of what it stores and about the seam itself - that a game can be put
somewhere chosen by the caller, rather than wherever the process happens to be
running.
"""

import os

import pytest

from board_game_concept import Game, YamlGameRepository
from board_game_concept.domain import Board, Player, UnitType
from board_game_concept.service.errors import UnreadableGame
from board_game_concept.storage.repository import GameRepository

# this file is about the YAML backend specifically: the directory layout,
# the file names, and what a partial implementation of the port fails
# loudly about. `test_sqlite_repository.py` covers the SQLite backend the
# same way
pytestmark = pytest.mark.backend('yaml')


def test_a_game_is_kept_where_it_is_told(tmp_path):
    # the base path used to be read from the process working directory, which
    # made the caller's current directory part of the storage contract
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    assert os.path.isdir(tmp_path / 'games' / '_one' / 'data')
    assert os.path.isdir(tmp_path / 'games' / '_one' / 'players')


def test_games_are_kept_apart_by_number(tmp_path):
    for number in ('one', 'two'):
        YamlGameRepository(number, base_path=str(tmp_path)).ensure()
    assert sorted(os.listdir(tmp_path / 'games')) == ['_one', '_two']


def test_the_layout_is_the_one_the_spec_describes(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_board(4, 5)
    repository.write_player(1, {'Cross': {'name': 'Cross', 'symbol': 'X',
                                          'attack': 1, 'health': 1,
                                          'energy': 10, 'compute': 0,
                                          'program': None}}, 100)
    repository.mark_committed(1)
    repository.write_orders(1, {'units': None})
    repository.write_rejections(1, [])
    repository.write_view(1, {'units': None})
    repository.write_units({'units': None})

    data = sorted(os.listdir(tmp_path / 'games' / '_one' / 'data'))
    players = sorted(os.listdir(tmp_path / 'games' / '_one' / 'players'))
    assert data == ['board.yaml', 'units.yaml']
    assert players == ['1.yaml', '1_rejected.yaml', '1_units.yaml',
                       '1_units_seen.yaml', 'commit_1']


def test_what_goes_in_comes_back(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()

    assert repository.read_board() is None
    repository.write_board(4, 5)
    assert repository.read_board() == (4, 5)

    assert repository.player_numbers() == []
    repository.write_player(2, {}, 100)
    assert repository.player_numbers() == [2]
    assert repository.read_player(2)['number'] == 2

    assert repository.has_committed(2) is False
    repository.mark_committed(2)
    assert repository.has_committed(2) is True

    assert repository.read_rejections(2) == []
    repository.write_rejections(2, [{'unit': 'x1', 'reason': 'occupied'}])
    assert repository.read_rejections(2)[0]['unit'] == 'x1'


def test_orders_are_consumed_once(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_orders(1, {'units': None})
    repository.write_orders(2, {'units': None})
    repository.write_view(1, {'units': None})

    assert repository.has_orders(1) is True

    repository.clear_orders()
    assert repository.has_orders(1) is False
    # a player's view is not an order, and survives the turn
    assert repository.read_view(1) == []


def test_committing_is_recorded_rather_than_inferred(tmp_path):
    """Publishing orders is not what makes a player committed.

    It used to be: `committed_players` listed the order files, so that a file
    existing meant "committed for this turn" only because the server deletes
    it when it resolves one. The fact lived in the absence of a deletion.
    """
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_orders(1, {'units': None})

    assert repository.committed_players() == []

    repository.mark_committed(1, turn=3)
    assert repository.committed_players() == [1]
    assert repository.committed_players(3) == [1]


def test_a_commit_belongs_to_the_turn_it_was_made_for(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.mark_committed(1, turn=3)
    repository.mark_committed(2, turn=4)

    assert repository.committed_players(4) == [2]
    # and having ever committed is still a question that can be asked
    assert repository.has_committed(1) is True
    assert repository.committed_players() == [1, 2]


def test_a_marker_written_before_commits_recorded_a_turn(tmp_path):
    """A game set up by an older version still opens and still resolves."""
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    with open(repository._commit_marker(1), 'w') as file:
        file.write('')

    assert repository.has_committed(1) is True
    assert repository.committed_players() == [1]
    assert repository.committed_players(0) == []


def test_a_view_is_not_mistaken_for_an_order(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_view(11, {'units': None})
    assert repository.committed_players() == []


def test_a_player_number_is_matched_exactly(tmp_path):
    # a substring match let commit_1 match commit_11
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.mark_committed(11)
    assert repository.has_committed(11) is True
    assert repository.has_committed(1) is False


def test_a_game_survives_being_written_and_read_again(tmp_path):
    """The whole round trip, through the layer that stores it."""
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    game = Game(repository, 0)
    game.load()

    game.setBoard(Board(4, 4))
    game.getPlayers()[1] = {'number': 1, 'obj': Player(1), 'types': {}}
    unit_type = UnitType('Cross', 'X', 1, 5, 10)
    game.getPlayers()[1]['types']['Cross'] = {
        'name': 'Cross', 'symbol': 'X', 'attack': 1, 'health': 5,
        'energy': 10, 'compute': 0, 'program': None, 'obj': unit_type}
    game.getBoard().add(Player(1), 2, 3, 'x1', unit_type)
    game.getBoard().commit()
    assert game.serverSave() is True

    reopened = Game(YamlGameRepository('one', base_path=str(tmp_path)), 0)
    reopened.load()
    assert reopened.getSizeX() == 4 and reopened.getSizeY() == 4
    assert list(reopened.getPlayers()) == [1]
    restored = reopened.getBoard().getUnitByName('x1')[0]
    assert (restored.x, restored.y) == (2, 3)
    assert restored.health == 5
    assert restored.energy == 10


def test_the_port_says_what_an_implementation_owes(tmp_path):
    # a partial implementation fails loudly rather than silently
    class Half(GameRepository):
        pass

    with pytest.raises(NotImplementedError):
        Half().read_board()


# --- work a session has not committed yet


def test_a_draft_round_trips(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    draft = {'turn': 2, 'commands': [{'kind': 'move', 'unit': 'x1',
                                      'direction': 1}]}

    repository.write_draft(1, draft)

    assert repository.read_draft(1) == draft


def test_a_draft_that_was_never_written_reads_as_nothing(tmp_path):
    """An absent draft is a session with no work outstanding, not an error."""
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()

    assert repository.read_draft(1) is None


def test_a_draft_can_be_cleared_twice(tmp_path):
    # committing clears a draft, and so does abandoning one. Neither has to
    # know whether the other happened first
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_draft(1, {'turn': 0, 'commands': []})

    repository.clear_draft(1)
    repository.clear_draft(1)

    assert repository.read_draft(1) is None


def test_each_session_holds_its_own_draft(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()

    repository.write_draft(1, {'turn': 0, 'commands': [{'kind': 'commit'}]})
    repository.write_draft(2, {'turn': 0, 'commands': []})

    assert repository.read_draft(1)['commands'] == [{'kind': 'commit'}]
    assert repository.read_draft(2)['commands'] == []


def test_a_draft_is_not_mistaken_for_a_player(tmp_path):
    """The two places that classify a player file by its name must skip it.

    Reading a file by guessing at its name is what produced divergence 10 in
    `SPEC_COVERAGE.md`, so a new file beside the player files is held to it
    rather than left to inspection.
    """
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_player(1, {}, 100)
    repository.write_draft(1, {'turn': 0, 'commands': []})

    assert repository.player_numbers() == [1]


def test_a_draft_is_not_mistaken_for_published_orders(tmp_path):
    """A player who has drafted and not committed has not committed."""
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_draft(1, {'turn': 0, 'commands': []})

    assert repository.committed_players() == []
    assert repository.has_orders(1) is False


def test_a_budget_round_trips(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_player(1, {}, 150)
    assert repository.read_player(1)['budget'] == 150


def test_a_record_written_without_a_budget_is_refused(tmp_path):
    # a file written by another version, or edited by hand. A budget is a rule
    # the game was set up under, so the game is refused rather than defaulted
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_player(1, {}, 100)
    path = tmp_path / 'games' / '_one' / 'players' / '1.yaml'
    path.write_text('number: 1\ntypes: {}\n')
    with pytest.raises(UnreadableGame) as raised:
        repository.read_player(1)
    assert 'budget' in str(raised.value)


# --- the record of every turn


def a_turn_record(turn):
    return {
        'turn': turn,
        'board': {'size_x': 4, 'size_y': 4},
        'units': [{'id': 0, 'player': 1, 'name': 'x1', 'type': 'Cross',
                   'x': 2, 'y': 3, 'health': 5, 'energy': 9,
                   'type_compute': 3, 'meter': 7, 'asleep': 0,
                   'memory': [[0, 4]], 'inbox': [[1, 2, 3]]}],
        'flags': [{'player': 1, 'x': 2, 'y': 3, 'standing': True}],
        'events': [{'kind': 'thought', 'detail': {'unit': 'x1', 'ticks': 4},
                    'text': 'x1 thinks', 'fighting': False}],
        'maps': {'1': {'visited': [[2, 3, turn]], 'enemies': []}},
        'traces': [{'unit': 'x1', 'player': 1, 'ticks': 4, 'energy': 0,
                    'order': 3, 'said': [], 'dropped': [], 'slept': False,
                    'woken': False, 'sleep': None, 'halted': None}],
        'progress': {'turn': turn, 'eliminated': []},
    }


def test_a_turn_record_round_trips(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    for turn in (1, 2, 3):
        repository.write_turn(turn, a_turn_record(turn))
    assert repository.turn_numbers() == [1, 2, 3]
    assert repository.read_turn(2) == a_turn_record(2)
    assert repository.read_turn(9) is None
    assert os.path.exists(tmp_path / 'games' / '_one' / 'data' / 'turns'
                          / 'turn_2.yaml')


def test_a_turn_record_is_replaced_not_added_to(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_turn(1, a_turn_record(1))
    changed = a_turn_record(1)
    changed['progress']['outcome'] = {'decided': False, 'reason': 'cap'}
    repository.write_turn(1, changed)
    assert repository.turn_numbers() == [1]
    assert repository.read_turn(1)['progress']['outcome']['reason'] == 'cap'


def test_a_type_with_a_program_round_trips(tmp_path):
    """The source, and the machine code it compiled to when it was set -
    the text and the map from its lines to the source's - come back as
    they were written."""
    from board_game_concept.domain.compiler import compile
    from c_programs import WALK_SOUTH
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    compiled = compile(WALK_SOUTH)
    machine = {'text': compiled.machine, 'lines': list(compiled.line_map)}
    repository.write_player(1, {'Runner': {
        'name': 'Runner', 'symbol': 'r', 'attack': 2, 'health': 4,
        'energy': 10, 'compute': 5, 'program': WALK_SOUTH,
        'machine': machine}}, 320)
    read = repository.read_player(1)['types']['Runner']
    assert read['compute'] == 5
    assert read['program'] == WALK_SOUTH
    assert read['machine'] == machine
    assert read['machine']['lines'] == compiled.line_map
    assert read['machine']['text'].startswith('\\ ')


def test_a_type_without_a_program_has_no_machine_code(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    repository.write_player(1, {'Wall': {
        'name': 'Wall', 'symbol': 'W', 'attack': 0, 'health': 10,
        'energy': 0, 'compute': 0, 'program': None, 'machine': None}}, 320)
    read = repository.read_player(1)['types']['Wall']
    assert read['program'] is None and read['machine'] is None


def test_a_units_controller_state_round_trips(tmp_path):
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    record = a_turn_record(1)['units'][0]
    record.update({'symbol': 'X', 'attack': 1, 'type_attack': 1,
                   'type_health': 5, 'type_energy': 10, 'state': 2,
                   'direction': 0, 'destroyed': False, 'on_board': True,
                   'flag': True})
    repository.write_units({'board': {'size_x': 4, 'size_y': 4},
                            'turn': 1, 'player': None, 'units': [record]})
    read = repository.read_units()[0]
    assert read['type_compute'] == 3
    assert read['meter'] == 7
    assert read['memory'] == [[0, 4]]
    assert read['inbox'] == [[1, 2, 3]]


def test_a_units_memory_round_trips_as_the_cells_it_wrote(tmp_path):
    """Memory is 1024 cells held sparsely: a unit that wrote cells 0 and
    1000 is saved and reloaded with exactly those two pairs, and a cell it
    never wrote reads 0 when its program fetches it."""
    from types import SimpleNamespace
    from board_game_concept.domain.army_map import ArmyMap
    from board_game_concept.domain.program import Program, Snapshot, run
    from board_game_concept.storage.serialise import restore_controller
    repository = YamlGameRepository('one', base_path=str(tmp_path))
    repository.ensure()
    record = a_turn_record(1)['units'][0]
    record.update({'symbol': 'X', 'attack': 1, 'type_attack': 1,
                   'type_health': 5, 'type_energy': 10, 'state': 2,
                   'direction': 0, 'destroyed': False, 'on_board': True,
                   'flag': True, 'memory': [[0, 4], [1000, -7]]})
    repository.write_units({'board': {'size_x': 4, 'size_y': 4},
                            'turn': 1, 'player': None, 'units': [record]})
    read = repository.read_units()[0]
    assert read['memory'] == [[0, 4], [1000, -7]]
    unit = SimpleNamespace()
    restore_controller(unit, read)
    assert unit.memory == {0: 4, 1000: -7}
    snap = Snapshot(1, 4, 4, 1, {'x1': (2, 3)}, {1: (2, 3)}, ArmyMap())
    me = {'x': 2, 'y': 3, 'health': 5, 'energy': 9, 'flag': True,
          'number': 0}
    result = run(Program('1023 @ 1 !  1000 @ 2 !'), snap, me, None,
                 unit.memory, [], 3, 9, 0)
    assert result.halted is None
    assert unit.memory == {0: 4, 1: 0, 2: -7, 1000: -7}
