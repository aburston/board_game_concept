"""Which lines of its program a controller ran, kept with its trace.

A trace said what a run came to - its ticks, its order, where it halted -
and nothing of the way it went. The machine now keeps the source line of
every word it charges, and the board stores them with the trace as `ran`.

The one thing that must stay true is that keeping them changes nothing:
the machine is the game's rules, and a record of where a run went may not
be part of what the run does. These hold it to that at the machine, where
a run is one call, and over a whole game, where a difference would show.
"""

import copy

import pytest

from board_game_concept.domain import army, program as machine
from board_game_concept.domain.army_map import ArmyMap
from board_game_concept.domain.compiler import compile
from board_game_concept.domain.program import Snapshot, run

from game_harness import GameHarness


# three programs whose path depends on what the unit is: a branch taken or
# not, a loop that runs as often as the unit has energy, and a call made on
# one side of a condition only

BRANCH = """\
#include <unit.h>
int main(void) {
    if (energy() < 3) {
        sleep(1);
    } else {
        move(NORTH);
    }
}
"""

LOOP = """\
#include <unit.h>
int count;
int main(void) {
    int i;
    for (i = 0; i < energy(); i++) {
        count = count + 1;
    }
    hold();
}
"""

CALL = """\
#include <unit.h>
int seen;
void note(int what) {
    seen = seen + what;
}
int main(void) {
    if (has_flag()) {
        note(7);
        hold();
    } else {
        note(1);
        say("all", 1, 2, 3);
        move(SOUTH);
    }
}
"""


def stock_programs():
    for name, record in army.types().items():
        if record['program'] is not None:
            yield name, record['program'], record['compute']


def cases():
    for name, source, compute in stock_programs():
        for energy in (0, 1, 3, 12):
            yield f'{name} at {energy}', source, compute, energy
    for name, source in (('branch', BRANCH), ('loop', LOOP), ('call', CALL)):
        for energy in (1, 2, 5, 9):
            yield f'{name} at {energy}', source, 3, energy


def a_run(source, compute, energy, record, flag=False):
    """One run of a program and everything it left behind."""
    snap = Snapshot(4, 8, 8, 1,
                    {'me': (3, 2), 'friend': (3, 3), 'other': (5, 1)},
                    {1: (5, 1), 2: (3, 7)}, ArmyMap())
    me = {'x': 3, 'y': 2, 'health': 4, 'energy': energy, 'flag': flag,
          'number': 1}
    memory = {}
    inbox = [(1, 2, 3), (4, 5, 6)]
    result = run(compile(source).program, snap, me, None, memory, inbox,
                 compute, energy, 0, record=record)
    return result, memory, inbox


def everything_but_the_lines(result, memory, inbox):
    return (result.order, result.said, result.sleep, result.ticks,
            result.halted, result.halted_word, result.charged, result.meter,
            sorted(memory.items()), list(inbox))


@pytest.mark.parametrize('name,source,compute,energy',
                         list(cases()), ids=[c[0] for c in cases()])
def test_keeping_the_lines_changes_nothing_a_run_does(name, source, compute,
                                                      energy):
    kept = a_run(source, compute, energy, record=True)
    not_kept = a_run(source, compute, energy, record=False)
    assert everything_but_the_lines(*kept) == everything_but_the_lines(
        *not_kept)
    assert not not_kept[0].ran


def test_a_run_keeps_the_lines_it_went_through():
    """The branch taken is among the lines and the one not taken is not."""
    lines = BRANCH.splitlines()
    sleeping = lines.index('        sleep(1);') + 1
    moving = lines.index('        move(NORTH);') + 1

    tired, _memory, _inbox = a_run(BRANCH, 3, 1, record=True)
    assert tired.sleep == 1
    assert sleeping in tired.ran and moving not in tired.ran

    fresh, _memory, _inbox = a_run(BRANCH, 3, 9, record=True)
    assert fresh.order is not None
    assert moving in fresh.ran and sleeping not in fresh.ran


def test_every_line_kept_is_a_line_of_the_source():
    for _name, source, compute in stock_programs():
        result, _memory, _inbox = a_run(source, compute, 12, record=True)
        assert result.ran, source
        count = len(source.splitlines())
        assert all(isinstance(line, int) and 1 <= line <= count
                   for line in result.ran)


def test_a_function_that_was_not_called_is_not_among_the_lines():
    lines = CALL.splitlines()
    body = lines.index('    seen = seen + what;') + 1
    carrying = lines.index('        note(7);') + 1
    walking = lines.index('        note(1);') + 1

    walker, _memory, _inbox = a_run(CALL, 3, 9, record=True)
    assert body in walker.ran
    assert walking in walker.ran and carrying not in walker.ran

    carrier, _memory, _inbox = a_run(CALL, 3, 9, record=True, flag=True)
    assert carrying in carrier.ran and walking not in carrier.ran


def test_a_halted_run_keeps_the_lines_before_the_halt():
    """The word a run halts at is not charged, so its line is among the
    lines only if an earlier word of that line ran."""
    spin = """\
#include <unit.h>
int main(void) {
    int i;
    i = 0;
    while (true) {
        i = i + 1;
    }
    hold();
}
"""
    result, _memory, _inbox = a_run(spin, 1, 9, record=True)
    assert result.halted is not None
    lines = spin.splitlines()
    assert lines.index('        i = i + 1;') + 1 in result.ran
    assert lines.index('    hold();') + 1 not in result.ran


# --- in a game


def a_stock_game(tmp_path, name):
    harness = GameHarness(tmp_path / name)
    harness.create(army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
    assert harness.session(1).clientSave()
    assert harness.session(2).clientSave()
    harness.play()
    return harness


def records(harness):
    repository = harness.repository()
    return [repository.read_turn(turn) for turn in repository.turn_numbers()]


def without_the_lines(record):
    """A turn's record with `ran` taken out of every trace, which is the
    only place it is kept."""
    record = copy.deepcopy(record)
    for trace in record.get('traces') or []:
        trace.pop('ran', None)
    return record


def test_the_lines_are_kept_once_a_unit_and_not_in_the_events(tmp_path):
    """A `thought` event repeats its trace for the turn's story; where the
    run went is not part of the story and is not stored twice."""
    harness = a_stock_game(tmp_path, 'stock')
    thoughts = [event for record in records(harness)
                for event in record['events'] if event['kind'] == 'thought']
    assert thoughts
    assert not any('ran' in event['detail'] for event in thoughts)


def test_a_game_goes_the_same_way_with_the_lines_kept_and_without(
        tmp_path, monkeypatch):
    kept = records(a_stock_game(tmp_path, 'kept'))

    real = machine.run

    def run_without(*args, **kwargs):
        kwargs['record'] = False
        return real(*args, **kwargs)

    from board_game_concept.domain import board
    monkeypatch.setattr(board.controller, 'run', run_without)
    not_kept = records(a_stock_game(tmp_path, 'not_kept'))

    assert len(kept) == len(not_kept) > 2
    assert any(trace['ran'] for record in kept for trace in record['traces'])
    assert not any(trace['ran'] for record in not_kept
                   for trace in record['traces'])
    for with_lines, without_lines in zip(kept, not_kept):
        assert without_the_lines(with_lines) == without_the_lines(
            without_lines), with_lines['turn']


def test_every_trace_of_a_game_says_what_ran(tmp_path):
    """A unit that thought has lines, sorted and each once; a unit that
    slept through the turn has none."""
    harness = a_stock_game(tmp_path, 'stock')
    sources = {name: record['program']
               for name, record in army.types().items()}
    type_of = {name: type_name for _depth, _x, type_name, name in army.ARRAY}
    thought = slept = 0
    for record in records(harness):
        for trace in record['traces']:
            assert 'ran' in trace, (record['turn'], trace)
            ran = trace['ran']
            assert ran == sorted(set(ran))
            if trace['slept']:
                assert ran == []
                slept += 1
                continue
            count = len(sources[type_of[trace['unit']]].splitlines())
            assert all(1 <= line <= count for line in ran)
            if trace['ticks']:
                assert ran
                thought += 1
    assert thought and slept


def test_a_branch_not_taken_is_absent_from_a_game_s_trace(tmp_path):
    """The hunter sleeps when it cannot afford a step and a strike and walks
    when it can: on a turn it walked, the line that sleeps for want of
    energy did not run."""
    harness = a_stock_game(tmp_path, 'stock')
    source = army.types()['Runner']['program'].splitlines()
    type_of = {name: type_name for _depth, _x, type_name, name in army.ARRAY}
    walked = None
    for record in records(harness):
        for trace in record['traces']:
            if (type_of[trace['unit']] == 'Runner'
                    and trace['order'] not in (None, 'hold')):
                walked = trace
                break
        if walked:
            break
    assert walked is not None
    never = [number for number, _text in enumerate(source, 1)
             if number not in walked['ran']]
    assert never, "a run that walked went through every line of the hunter"
    resting = [number for number, text in enumerate(source, 1)
               if 'sleep(' in text]
    assert any(number not in walked['ran'] for number in resting)
