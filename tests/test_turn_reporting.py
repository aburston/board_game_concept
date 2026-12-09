"""What a player is told about the turn the server just resolved.

Rejections used to cover only orders refused while they were being applied. A
move nobody could pay for, a move off the board, and a contest that decided
nothing were all dropped in silence, so "my unit didn't move" was
indistinguishable from "the server never got my order".
"""

from board_game_concept.domain import Player, UnitType

from game_harness import GameHarness
from c_programs import WALK_NORTH, WALK_SOUTH, program


def a_game(tmp_path, stats=(5, 5, 50), enemy=None, size=(4, 3)):
    harness = GameHarness(tmp_path)
    harness.create(size[0], size[1], [1, 2])
    harness.deploy(1, [('X', 'X', *stats)], [('X', 'x1', 1, 0)])
    harness.deploy(2, [('O', 'O', *(enemy or stats))], [('O', 'o1', 3, 2)])
    harness.resolve()
    return harness


def reasons(harness, player_number):
    return [entry['reason'] for entry in harness.rejections(player_number)]


def test_a_move_off_the_board_is_reported(tmp_path):
    harness = a_game(tmp_path)
    harness.turn({1: [('x1', UnitType.NORTH)], 2: []})
    assert reasons(harness, 1) == ['the move would leave the board']
    assert reasons(harness, 2) == []


def test_a_move_nobody_can_pay_for_is_reported(tmp_path):
    # x2 never moves and keeps its energy, so that player 1 is never in any
    # doubt of staying in the game (R7.1) while x1 is walked down
    harness = GameHarness(tmp_path)
    # four rows: player 1 owns rows 0 and 1, so the reserve waits on row 1
    # rather than on row 2, which is player 2's half now
    harness.create(4, 4, [1, 2], budget=Player.MAX_BUDGET)
    # ten health is a fare of three against two back a turn, so every
    # square walked costs x1 one net, and it reaches a point it cannot pay
    # the fare from
    harness.deploy(1, [('X', 'X', 5, 10, 50)],
                   [('X', 'x1', 1, 0), ('X', 'x2', 0, 1)])
    harness.deploy(2, [('O', 'O', 5, 5, 50)], [('O', 'o1', 3, 3)])
    harness.resolve()

    # walk x1 down to less than a square
    for _ in range(48):
        harness.turn({1: [('x1', UnitType.EAST if _ % 2 else UnitType.WEST)],
                      2: []})
    x1 = harness.units()['x1']
    assert x1.energy == 2 and x1.energy < x1.move_cost

    harness.turn({1: [('x1', UnitType.EAST)], 2: []})
    assert reasons(harness, 1) == ['not enough energy to move']


def test_an_undecided_contest_is_reported_to_both_owners(tmp_path):
    # attack 5 on energy 5, against a fare of 5: each can pay to step into the
    # same square and arrives with nothing, so neither can then pay to attack
    # and the contest decides nothing
    harness = GameHarness(tmp_path)
    # they meet on (1, 2): player 1's half is rows 0 and 1, player 2's is 2
    # and 3, so the square they both step into is the first of player 2's
    harness.create(4, 4, [1, 2])
    harness.deploy(1, [('X', 'X', 5, 5, 5)], [('X', 'x1', 1, 1)])
    harness.deploy(2, [('O', 'O', 5, 5, 5)], [('O', 'o1', 1, 3)])
    harness.resolve()

    harness.turn({1: [('x1', UnitType.SOUTH)], 2: [('o1', UnitType.NORTH)]})

    units = harness.units()
    assert (units['x1'].x, units['x1'].y) == (1, 1)
    assert (units['o1'].x, units['o1'].y) == (1, 3)
    for number in (1, 2):
        assert any('undecided' in reason for reason in reasons(harness, number)), \
            (number, reasons(harness, number))


def test_a_move_that_was_carried_out_reports_nothing(tmp_path):
    harness = a_game(tmp_path)
    harness.turn({1: [('x1', UnitType.EAST)], 2: []})
    assert reasons(harness, 1) == []


def test_a_player_is_told_nothing_about_a_namesake_they_do_not_own(tmp_path):
    """Two players, the same two names each, and one undecided contest.

    The stock army gives both players the same sixteen names, and the report
    used to match a rejection by name: whoever owned a `pawn1` was told about
    every `pawn1` in the contest, at their own unit's square, so a unit that
    did nothing was named as refused and a move was refused twice. Whose unit
    an entry is about is decided by its owner (`visibility`, R6.8).
    """
    harness = GameHarness(tmp_path)
    harness.create(4, 4, [1, 2])
    # the pawns walk at each other and meet on (1, 2) with too little energy
    # left to strike, so the contest decides nothing; the keeps never move
    harness.deploy(1, [('P', 'p', 5, 5, 5, 1, WALK_SOUTH),
                       ('K', 'k', 1, 10, 5)],
                   [('P', 'pawn1', 1, 1), ('K', 'keep1', 3, 0)],
                   flag='keep1')
    harness.deploy(2, [('P', 'q', 5, 5, 5, 1, WALK_NORTH),
                       ('K', 'j', 1, 10, 5)],
                   [('P', 'pawn1', 1, 3), ('K', 'keep1', 0, 3)],
                   flag='keep1')
    harness.resolve()                    # turn 1: the units are placed
    harness.resolve()                    # turn 2: the pawns step and meet

    for number, home in ((1, (1, 1)), (2, (1, 3))):
        rejected = harness.rejections(number)
        assert [(entry['unit'], entry['x'], entry['y'])
                for entry in rejected] == [('pawn1', *home)], (number, rejected)
        assert all('undecided' in entry['reason'] for entry in rejected)


# --- the report is read from the record, a turn at a time


def test_the_record_holds_what_each_player_was_told(tmp_path):
    """What a player is shown for a turn of the replay is what the resolution
    told them when it ran: the same refusals, read from the turn's record,
    each the player's own unit and nobody else's."""
    from board_game_concept.service import replay

    harness = GameHarness(tmp_path)
    harness.create(4, 4, [1, 2])
    harness.deploy(1, [('P', 'p', 5, 5, 5, 1, WALK_SOUTH),
                       ('K', 'k', 1, 10, 5)],
                   [('P', 'pawn1', 1, 1), ('K', 'keep1', 3, 0)],
                   flag='keep1')
    harness.deploy(2, [('P', 'q', 5, 5, 5, 1, WALK_NORTH),
                       ('K', 'j', 1, 10, 5)],
                   [('P', 'pawn1', 1, 3), ('K', 'keep1', 0, 3)],
                   flag='keep1')
    harness.resolve()
    harness.resolve()                    # turn 2: the undecided contest

    record = harness.turn_record(2)
    for number in (1, 2):
        told = [(entry['unit'], entry['x'], entry['y'], entry['reason'])
                for entry in harness.rejections(number)]
        read = [(entry['unit'], entry['x'], entry['y'], entry['reason'])
                for entry in replay.rejections_in(record, number)]
        assert read == told, number
        assert len(read) == 1 and read[0][0] == 'pawn1'
    # a session entitled to the whole game reads every player's
    everyone = replay.rejections_in(record, 0, sees_everything=True)
    assert sorted(entry['player'] for entry in everyone) == [1, 2]
    # and a turn on which nothing was refused holds no refusals
    assert replay.rejections_in(harness.turn_record(1), 1) == []


def test_a_turns_rejections_are_that_turns_alone(tmp_path):
    """Turn 2's refusal is not shown with turn 3's, and a unit destroyed is
    reported on no later turn."""
    from board_game_concept.service import replay

    harness = GameHarness(tmp_path)
    harness.create(4, 4, [1, 2])
    # a pawn that walks off the top of the board on turn 2 and is refused
    # for it, and a lance that walks south into the keep and kills it on
    # turn 3, taking the game: the keep is destroyed and reported no more
    harness.deploy(1, [('P', 'p', 1, 4, 10, 1, WALK_NORTH),
                       ('L', 'l', 10, 4, 40, 1, WALK_SOUTH),
                       ('K', 'k', 1, 10, 5)],
                   [('P', 'pawn1', 3, 0), ('L', 'lance1', 0, 1),
                    ('K', 'keep1', 2, 0)],
                   flag='keep1')
    harness.deploy(2, [('K', 'j', 1, 10, 5)],
                   [('K', 'keep1', 0, 3)], flag='keep1')
    server = harness.play()
    assert server.getOutcome()['winner'] == 1

    second = replay.rejections_in(harness.turn_record(2), 1)
    assert [entry['unit'] for entry in second] == ['pawn1']
    assert 'leave the board' in second[0]['reason']
    third = replay.rejections_in(harness.turn_record(3), 1)
    assert [entry['unit'] for entry in third] == ['pawn1'], (
        "turn 3's own refusal, and not turn 2's as well")
    # player 2's keep fell on the turn the game ended; nothing is reported
    # about it to player 2 on that turn, and there are no later turns
    final = harness.turn_record(server.getTurnNumber())
    assert replay.rejections_in(final, 2) == []


# --- a halt is reported at the line of the program


def test_a_halt_is_read_back_at_its_source_line(tmp_path, capsys):
    """A controller that runs out of ticks is traced at the line of C it was
    on, and that is what the record keeps and what a player is shown: the
    machine's own word is kept for whoever asks for the machine code, and
    appears in no report."""
    from board_game_concept.cli import render
    from board_game_concept.service import replay

    looper = program('count++;\nwhile (true) count++;', 'int count;')
    assert looper.splitlines()[6] == '    while (true) count++;'
    harness = GameHarness(tmp_path)
    harness.create(4, 4, [1, 2])
    harness.deploy(1, [('L', 'l', 1, 4, 10, 1, looper)], [('L', 'l1', 0, 0)])
    harness.deploy(2, [('K', 'k', 1, 10, 5)], [('K', 'k1', 3, 3)])
    harness.resolve()                    # turn 1 places the units
    harness.resolve()                    # turn 2: the controllers think

    record = harness.turn_record(2)
    trace = next(t for t in record['traces'] if t['unit'] == 'l1')
    assert trace['ticks'] == 100, 'compute 1 buys 100 ticks'
    assert trace['halted'] == 7
    view = replay.turn_view(record, 1, False)
    assert [t['halted'] for t in view['traces']] == [7]
    assert render.halt_text(trace) == 'line 7'
    render.print_turn(view)
    out = capsys.readouterr().out
    assert 'line 7' in out
    for word in ('again', '1+', ' @ ', ' ! ', 'count.'):
        assert word not in out, word
