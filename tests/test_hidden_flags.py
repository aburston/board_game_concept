"""A flag that has to be found: who is told where it is, when, and for how
long.

A flag is found by seeing its square or by fighting its carrier, the whole army
knows at once, and what it knows is where the flag was last found. Everybody is
told that a flag stands and that it has fallen.
"""

from board_game_concept.domain import Board, Player, UnitType
from board_game_concept.domain.program import Snapshot
from board_game_concept.service import registry

from c_programs import HALT, HOLD, WALK_EAST, WALK_SOUTH, program
from game_harness import GameHarness

# what a unit may ask of the flags, kept where a test can read it
READS = program('found_x = enemy_flag().x;\nfound_y = enemy_flag().y;\n'
                'left = flags_left();',
                'int found_x;\nint found_y;\nint left;')


def kind(name, sight=1, compute=0, code=None, health=9, attack=2):
    return UnitType(name, name[0].lower(), attack, health, 20, compute, code,
                    sight=sight)


def board_of(*armies, hidden=True):
    """Each army is `(number, [(type, name, x, y), ...])`, the first unit of
    each carrying its flag."""
    board = Board(16, 16)
    board.flags_hidden = hidden
    players = {}
    for number, units in armies:
        players[number] = Player(number)
        for at, (made, name, x, y) in enumerate(units):
            board.add(players[number], x, y, name, made)
            board.findUnit(name, players[number]).flag = at == 0
    board.commit(turn=0)
    return board, players


def memory(board, players, number, name):
    unit = board.findUnit(name, players[number])
    return [value - (1 << 32) if value > 1 << 31 else value
            for value in (unit.memory.get(at, 0) for at in range(3))]


KEEP = kind('Keep')
READER = kind('Reader', compute=8, code=READS)


def test_a_flag_is_found_when_its_square_is_seen_and_the_army_is_told():
    board, players = board_of(
        (1, [(KEEP, 'home', 0, 0), (kind('Scout', sight=6), 's', 4, 8),
             (READER, 'r', 0, 15)]),
        (2, [(kind('Keep', compute=5, code=program(
            'if (turn() == 1) move(WEST);')), 'theirs', 11, 8)]))
    assert board.knownFlags(1) == {}
    board.commit(turn=1)                 # steps to (10, 8), six squares off
    assert memory(board, players, 1, 'r') == [-1, -1, 1]
    assert board.knownFlags(1) == {2: (10, 8)}
    # and not the other way about: the scout is not seen, nor the flag at home
    assert board.knownFlags(2) == {}
    board.commit(turn=2)
    assert memory(board, players, 1, 'r') == [10, 8, 1]


def test_it_is_found_by_fighting_its_carrier():
    walker = kind('Walker', compute=5, code=WALK_EAST)
    board, _players = board_of(
        (1, [(KEEP, 'home', 0, 0), (walker, 'w', 4, 8)]),
        (2, [(KEEP, 'theirs', 5, 8)]))
    board.maps[1].flags.clear()
    board.commit(turn=1)
    assert board.knownFlags(1) == {2: (5, 8)}


def test_it_is_remembered_though_whoever_found_it_is_gone():
    board, players = board_of(
        (1, [(KEEP, 'home', 0, 0), (kind('Scout', sight=6), 's', 4, 8)]),
        (2, [(KEEP, 'theirs', 10, 8)]))
    scout = board.findUnit('s', players[1])
    scout.destroyed, scout.on_board = True, False
    board.commit(turn=1)
    assert board.knownFlags(1) == {2: (10, 8)}


def test_one_that_has_moved_is_where_it_was_until_that_square_is_seen():
    away = kind('Away', compute=5, code=program(
        'if (turn() < 4) move(SOUTH);'))
    scout = kind('Scout', sight=3, compute=5, code=program(
        'if (turn() == 5) move(EAST);'))
    board, _players = board_of(
        (1, [(KEEP, 'home', 0, 0), (scout, 's', 7, 7)]),
        (2, [(away, 'theirs', 10, 9)]))
    board.commit(turn=1)                 # seen at (10, 10)
    assert board.knownFlags(1) == {2: (10, 10)}
    board.commit(turn=2)                 # (10, 11), four rows off: but its
    assert board.knownFlags(1) == {}     # old square is seen, and is empty
    board, _players = board_of(
        (1, [(KEEP, 'home', 0, 0), (kind('Scout', sight=3), 's', 7, 7)]),
        (2, [(KEEP, 'theirs', 14, 14)]))
    board.maps[1].flags[2] = (12, 7, 1)  # found there once, and out of sight
    board.commit(turn=1)
    assert board.knownFlags(1) == {2: (12, 7)}
    board.maps[1].flags[2] = (10, 7, 1)
    board.commit(turn=2)
    assert board.knownFlags(1) == {}


def test_of_three_players_each_knows_what_it_found_and_all_hear_of_a_fall():
    board, players = board_of(
        (1, [(KEEP, 'home', 0, 0), (kind('Scout', sight=6), 's', 4, 8),
             (READER, 'r', 0, 2)]),
        (2, [(KEEP, 'theirs', 10, 8)]),
        (3, [(READER, 'third', 15, 0)]))
    board.commit(turn=1)
    assert board.knownFlags(1) == {2: (10, 8)}
    assert board.knownFlags(3) == {}
    assert memory(board, players, 3, 'third') == [-1, -1, 2]
    fallen = board.findUnit('theirs', players[2])
    fallen.destroyed, fallen.on_board = True, False
    board.commit(turn=2)
    board.commit(turn=3)
    assert board.knownFlags(1) == {}
    # the one left has still to be found, and there is one fewer
    assert memory(board, players, 1, 'r') == [-1, -1, 1]
    assert memory(board, players, 3, 'third') == [-1, -1, 1]


def test_a_game_that_shows_flags_tells_every_one():
    board, players = board_of(
        (1, [(READER, 'home', 0, 0)]), (2, [(KEEP, 'theirs', 10, 8)]),
        hidden=False)
    board.commit(turn=1)
    assert board.knownFlags(1) == {2: (10, 8)}
    assert memory(board, players, 1, 'home') == [10, 8, 1]


def test_a_snapshot_told_of_no_known_flags_takes_every_one_as_known():
    shown = Snapshot(1, 8, 8, 1, {}, {1: (0, 0), 2: (4, 7)}, None)
    hidden = Snapshot(1, 8, 8, 1, {}, {1: (0, 0), 2: (4, 7)}, None,
                      known_flags={})
    assert (shown.known_flags, shown.flags_left) == ({2: (4, 7)}, 1)
    assert (hidden.known_flags, hidden.flags_left) == ({}, 1)


# --- through the service, on whichever backend this run is for

def deployed(harness, number, x, y, code=HALT):
    return harness.deploy(number, [('Base', 'B', 1, 4, 10, 2, code)],
                          [('Base', f'base{number}', x, y)])


def told(harness, number):
    return {flag['player']: flag for flag in harness.session(number).flags()}


def hiding(tmp_path, size=8):
    """A game between two people."""
    harness = GameHarness(tmp_path)
    harness.create(size, size, [1, 2], default_army=False)
    return harness


def test_a_new_game_hides_them_and_keeps_to_it(tmp_path):
    """Made at the administrator's prompt, or in the lobby."""
    harness = hiding(tmp_path)
    for number in (0, 1, 2):
        assert harness.session(number).hidesFlags()
    for backend in ('yaml', 'sqlite'):
        registry.create('7', backend=backend, base_path=str(tmp_path / backend))
        assert GameHarness(tmp_path / backend, '7',
                           backend).repository().hides_flags()


def test_a_game_that_says_nothing_shows_them(tmp_path):
    """One from before flags could be hidden, which has a board and no word of
    them, is played as it was set up."""
    harness = GameHarness(tmp_path)
    harness.repository().write_board(16, 16)
    harness.create(16, 16, [1, 2], default_army=False)
    assert not harness.session(1).hidesFlags()
    deployed(harness, 1, 0, 0)
    deployed(harness, 2, 15, 15)
    harness.play()
    record = harness.repository().read_turn(1)
    assert record['flags_hidden'] is False
    for flags in record['known_flags'].values():
        assert all(flag['found'] and flag['x'] is not None for flag in flags)


def test_the_record_tells_each_seat_only_what_it_found(tmp_path):
    """Two flags that stay at home and a Guard that walks: the seat it belongs
    to finds the other's flag on the turn it has it in sight."""
    harness = hiding(tmp_path)
    harness.deploy(1, [('Base', 'B', 1, 4, 10, 2, HOLD),
                       ('Walker', 'W', 1, 1, 10, 2, WALK_SOUTH)],
                   [('Base', 'base1', 0, 0), ('Walker', 'w', 4, 3)])
    harness.deploy(2, [('Base', 'B', 1, 4, 10, 2, HOLD)],
                   [('Base', 'base2', 5, 7)])
    harness.play()
    repository = harness.repository()
    first = None
    for turn in repository.turn_numbers()[1:]:
        record = repository.read_turn(turn)
        mine = {flag['player']: flag for flag in record['known_flags']['1']}
        theirs = {flag['player']: flag for flag in record['known_flags']['2']}
        assert mine[1]['found'] and mine[1]['supply'] == 9
        assert not theirs[1]['found'] and theirs[1]['x'] is None
        if mine[2]['found'] and first is None:
            first = turn
            assert (mine[2]['x'], mine[2]['y']) == (5, 7)
    assert first == 4                    # at (4, 6), a corner away
    # resolved, each is told of every flag
    assert told(harness, 2)[1]['x'] == 0


def test_a_seat_is_told_an_enemys_supply_only_in_contact(tmp_path):
    harness = hiding(tmp_path)
    there_and_back = program(
        'move(turn() < 5 ? SOUTH : NORTH);')
    harness.deploy(1, [('Base', 'B', 1, 4, 10, 2, HOLD),
                       ('Walker', 'W', 1, 1, 10, 3, there_and_back)],
                   [('Base', 'base1', 0, 0), ('Walker', 'w', 4, 3)])
    harness.deploy(2, [('Base', 'B', 1, 4, 10, 2, HOLD)],
                   [('Base', 'base2', 5, 7)])
    harness.play()
    repository = harness.repository()
    seen = {}
    for turn in range(1, 7):
        flags = repository.read_turn(turn)['known_flags']['1']
        seen[turn] = next((flag['found'], flag['supply']) for flag in flags
                          if flag['player'] == 2)
    assert seen[3] == (False, None)
    assert seen[4] == (True, 9)
    assert seen[6] == (True, None)       # remembered, and out of contact
