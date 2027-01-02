"""The rule language: a controller as an ordered list of rules.

`rule-programs` says what a rule list is, what each condition and action
means, what it becomes and what it costs. These hold `domain/rule_program.py`
to it: the vocabulary as data, what is refused, the C a list becomes, how a
turn goes through the rules, the prices, the stock doctrines as rule lists,
and the reading of a run back off the lines it went through.

Most of them run one program once against a snapshot built by hand, which
is the machine's own interface and says exactly what the unit knew. The
ones about more than a turn play a board.
"""

import shutil
import subprocess

import pytest

from board_game_concept.domain import Board, Player, UnitType, army
from board_game_concept.domain import preprocessor
from board_game_concept.domain import rule_program as rules_of
from board_game_concept.domain.army_map import ArmyMap
from board_game_concept.domain.compiler import compile
from board_game_concept.domain.program import MAX_SLEEP, Snapshot, cap, run
from board_game_concept.domain.rule_program import (
    ACTED_ON, HALTED_HERE, NOT_REACHED, PASSED_ON, PASSED_OVER, RuleError)

NORTH, EAST, SOUTH, WEST = 1, 2, 3, 4

# a type the named amounts are easy to read off: a step costs 1 and a step
# and a strike 3
RUNNER = {'attack': 2, 'health': 4, 'energy': 10, 'compute': 5}


def rule(when, do, when_value=None, do_value=None):
    made = {'when': {'id': when}, 'do': {'id': do}}
    if when_value is not None:
        made['when']['value'] = when_value
    if do_value is not None:
        made['do']['value'] = do_value
    return made


def a_value(entry):
    """An argument an entry accepts, where it takes one."""
    argument = entry.argument
    if argument is None:
        return None
    if argument.kind == rules_of.SIGNAL:
        return rules_of.SIGNALS[0]
    return argument.high


def with_every_condition():
    return [rule(entry.id, 'hold', when_value=a_value(entry))
            for entry in rules_of.VOCABULARY
            if entry.kind == rules_of.CONDITION]


def with_every_action():
    return [rule('always', entry.id, do_value=a_value(entry))
            for entry in rules_of.VOCABULARY
            if entry.kind == rules_of.ACTION]


def forced(made):
    return made['do']['id'].startswith('force_')


def largest_program(twins=False):
    """Sixteen rules that between them use every helper there is but the
    forced twins of the moves, or, with `twins`, every one but the plain
    moves."""
    chosen = [made for made in with_every_action()
              if made['do']['id'] != 'hold' and forced(made) == twins]
    chosen += [made for made in with_every_condition()
               if rules_of.CONDITIONS[made['when']['id']].needs]
    chosen += with_every_condition()
    return chosen[:rules_of.MAX_RULES]


# --- 2.1 the vocabulary

# the design's table: every entry and the step that unlocks it
PUBLISHED = {
    ('condition', 'always'): 1,
    ('action', 'step forward, not onto my own'): 1,
    ('condition', 'my energy is below'): 1,
    ('action', 'sleep'): 1,
    ('action', 'hold'): 2,
    ('action', 'step forward, even onto my own'): 2,
    ('action', 'step towards the enemy flag, not onto my own'): 3,
    ('action', 'step towards the enemy flag, even onto my own'): 3,
    ('action', 'step left, not onto my own'): 3,
    ('action', 'step left, even onto my own'): 3,
    ('action', 'step right, not onto my own'): 3,
    ('action', 'step right, even onto my own'): 3,
    ('condition', 'no enemy flag is left'): 3,
    ('condition', 'I carry the flag'): 4,
    ('condition', 'I fought last turn'): 4,
    ('action', 'sleep as long as I may'): 4,
    ('action', 'step towards my flag, not onto my own'): 4,
    ('action', 'step towards my flag, even onto my own'): 4,
    ('condition', 'one of my own is ahead of me'): 5,
    ('condition', 'I am number of my type'): 5,
    ('condition', "my flag's supply is below"): 4,
    ('condition', 'my health is below'): 5,
    ('action', 'step back, not onto my own'): 5,
    ('action', 'step back, even onto my own'): 5,
    ('action', 'explore, not onto my own'): 6,
    ('action', 'explore, even onto my own'): 6,
    ('condition', 'nothing unknown is left'): 6,
    ('condition', 'no enemy flag has been found'): 6,
    ('condition', 'an enemy is known within squares'): 6,
    ('condition', 'the enemy flag is within squares'): 6,
    ('action', 'step towards the nearest known enemy, not onto my own'): 6,
    ('action', 'step towards the nearest known enemy, even onto my own'): 6,
    ('action', 'step away from the nearest known enemy, not onto my own'): 6,
    ('action', 'step away from the nearest known enemy, even onto my own'): 6,
    ('action', 'tell everyone'): 7,
    ('condition', 'I heard'): 7,
}


def test_the_vocabulary_is_the_published_table():
    found = {}
    for entry in rules_of.VOCABULARY:
        bare = ' '.join(entry.words.replace('{}', '').split())
        key = (entry.kind, bare)
        assert key not in found, f"{key} is in the vocabulary twice"
        found[key] = entry.step
    assert found == PUBLISHED


def test_no_identifier_is_used_twice():
    ids = [entry.id for entry in rules_of.VOCABULARY]
    assert len(ids) == len(set(ids)) == len(PUBLISHED)
    # the cards of Command are a table of their own, and share no name either
    commanding = [entry.id for entry in rules_of.COMMAND]
    assert len(ids + commanding) == len(set(ids + commanding))
    assert set(rules_of.CONDITIONS) | set(rules_of.ACTIONS) == set(
        ids + commanding)


def test_every_entry_is_unlocked_by_the_last_step():
    assert rules_of.unlocked_by(rules_of.LAST_STEP) == {
        entry.id for entry in rules_of.VOCABULARY}
    assert rules_of.unlocked_by(1) == {'always', 'forward', 'energy_below',
                                       'sleep'}
    # what a step unlocks is unlocked from then on
    for step in range(1, rules_of.LAST_STEP):
        assert rules_of.unlocked_by(step) <= rules_of.unlocked_by(step + 1)


def test_an_argument_has_a_kind_and_a_range():
    assert rules_of.CONDITIONS['energy_below'].argument == (
        rules_of.AMOUNT, 1, 100)
    assert rules_of.ACTIONS['sleep'].argument == (
        rules_of.NUMBER, 1, MAX_SLEEP)
    assert rules_of.CONDITIONS['health_below'].argument.high == 10
    assert rules_of.ACTIONS['tell'].argument.kind == rules_of.SIGNAL
    assert rules_of.ACTIONS['hold'].argument is None


def test_a_rule_reads_as_a_sentence():
    assert rules_of.sentence(rule('energy_below', 'hold', 3)) == (
        'when my energy is below 3, hold')
    assert rules_of.sentence(rule('always', 'forward')) == (
        'always, step forward, not onto my own')
    assert rules_of.sentence(
        rule('energy_below', 'sleep', rules_of.STEP_AND_STRIKE, 1)) == (
        'when my energy is below a step and a strike, sleep 1 turn')
    assert rules_of.sentence(rule('heard', 'sleep', 'alarm', 3)) == (
        'when I heard alarm, sleep 3 turns')
    assert rules_of.sentence(rule('number_of_type', 'tell', 2, 'rally')) == (
        'when I am number 2 of my type, tell everyone rally')


# --- 2.2 what is refused


def test_sixteen_rules_are_accepted_and_seventeen_refused():
    sixteen = [rule('always', 'hold')] * 16
    assert len(rules_of.normalise(sixteen)) == 16
    with pytest.raises(RuleError) as refused:
        rules_of.normalise(sixteen + [rule('always', 'hold')])
    assert str(refused.value) == (
        'a program holds sixteen rules at most; this one has 17')


def test_an_empty_program_is_a_program():
    assert rules_of.normalise([]) == []
    assert rules_of.normalise(None) == []


def test_a_locked_entry_is_refused_naming_it_and_its_step():
    program = [rule('always', 'forward'), rule('always', 'explore')]
    assert rules_of.normalise(program, rules_of.unlocked_by(6))
    with pytest.raises(RuleError) as refused:
        rules_of.normalise(program, rules_of.unlocked_by(1))
    assert str(refused.value) == (
        'rule 2: `explore, not onto my own` is not unlocked yet; step 6 unlocks it')
    assert refused.value.rule == 2
    assert refused.value.entry.id == 'explore'


def test_an_argument_out_of_range_is_refused_naming_the_rule():
    for bad, said in (
            (rule('health_below', 'hold', 11),
             'rule 1: `my health is below` takes a number from 1 to 10, '
             'not 11'),
            (rule('always', 'sleep', do_value=0),
             'rule 1: `sleep` takes a number from 1 to 100, not 0'),
            (rule('always', 'sleep'),
             'rule 1: `sleep` takes a number from 1 to 100'),
            (rule('energy_below', 'hold', 'a lot'),
             'rule 1: `my energy is below` takes a number from 1 to 100'),
            (rule('always', 'tell', do_value='charge'),
             'rule 1: `tell everyone` takes a signal - one of alarm, '
             'advance, retreat, rally'),
            (rule('always', 'hold', do_value=3),
             'rule 1: `hold` takes nothing after it')):
        with pytest.raises(RuleError) as refused:
            rules_of.normalise([bad])
        assert str(refused.value) == said


def test_an_entry_the_vocabulary_does_not_hold_is_refused():
    with pytest.raises(RuleError) as refused:
        rules_of.normalise([rule('always', 'fly')])
    assert str(refused.value) == 'rule 1: there is no action called fly'
    with pytest.raises(RuleError) as refused:
        rules_of.normalise([rule('sunny', 'hold')])
    assert str(refused.value) == 'rule 1: there is no condition called sunny'
    # an action is not a condition
    with pytest.raises(RuleError):
        rules_of.normalise([rule('hold', 'hold')])
    with pytest.raises(RuleError) as refused:
        rules_of.normalise([{'when': {'id': 'always'}}])
    assert str(refused.value) == 'rule 1 needs an action'


def test_a_named_amount_is_kept_as_its_name():
    [kept] = rules_of.normalise(
        [rule('energy_below', 'hold', rules_of.STEP_AND_STRIKE)])
    assert kept['when'] == {'id': 'energy_below',
                            'value': rules_of.STEP_AND_STRIKE}
    # a bare id stands for an entry that takes nothing
    [bare] = rules_of.normalise([{'when': 'always', 'do': 'hold'}])
    assert bare == rule('always', 'hold')


# --- 2.3 what a rule list becomes


def test_the_same_rules_become_the_same_c():
    first = rules_of.generate(RUNNER, rules_of.doctrine('hunter'))
    second = rules_of.generate(dict(RUNNER), rules_of.doctrine('hunter'))
    assert first.source == second.source
    assert first.lines == second.lines and first.end == second.end


def test_a_rule_is_a_testing_line_and_an_acting_line_with_its_words():
    generated = rules_of.generate(RUNNER, [
        rule('energy_below', 'sleep', rules_of.STEP_AND_STRIKE, 1),
        rule('always', 'to_enemy_flag')])
    lines = generated.source.splitlines()
    assert lines[0] == '#include <unit.h>'
    first, second = generated.lines
    assert lines[first['test'] - 1].split() == (
        'if (energy() < 3) { /* 1: when my energy is below a step and a '
        'strike */'.split())
    assert lines[first['act'] - 1].split() == (
        'sleep(1); /* sleep 1 turn */'.split())
    assert first['act'] == first['test'] + 1
    assert lines[second['test'] - 1].split() == (
        'if (true) { /* 2: always */'.split())
    assert lines[second['act'] - 1].split() == (
        'to_enemy_flag(); /* step towards the enemy flag, not onto my own */'.split())
    assert lines[generated.end - 1].split()[0] == 'halt();'
    assert lines[-1] == '}'


def test_the_amounts_are_worked_out_from_the_type():
    heavy = {'attack': 5, 'health': 10, 'energy': 15, 'compute': 4}
    for design, step, strike in ((RUNNER, 1, 3), (heavy, 3, 8)):
        source = rules_of.generate(design, [
            rule('energy_below', 'hold', rules_of.STEP),
            rule('energy_below', 'hold', rules_of.STEP_AND_STRIKE),
            rule('energy_below', 'hold', 7)]).source
        assert f'if (energy() < {step}) {{' in source
        assert f'if (energy() < {strike}) {{' in source
        assert 'if (energy() < 7) {' in source


def test_only_the_helpers_a_program_uses_are_written():
    small = rules_of.generate(RUNNER, [rule('always', 'hold')]).source
    assert 'void stay(void)' in small
    for absent in ('walk_at', 'explore', 'scout_step', 'listen', 'facing',
                   'fight_step'):
        assert absent not in small
    walking = rules_of.generate(RUNNER, [rule('always', 'forward')]).source
    assert 'int ahead;' in walking and 'int facing(void)' in walking
    assert 'void fight_step(' in walking and 'walk_at' not in walking


@pytest.mark.parametrize('twins', [False, True])
def test_nothing_a_rule_list_becomes_holds_a_loop(twins):
    source = rules_of.generate(RUNNER, largest_program(twins)).source
    code = '\n'.join(line.split('/*')[0] for line in source.splitlines())
    for word in ('for', 'while', 'do', 'goto'):
        assert f'{word} ' not in code and f'{word}(' not in code
    # and so none of the compiled branches goes backward
    program = compile(source).program
    for address, item in enumerate(program.code):
        if item.op in ('branch', '0branch'):
            assert item.arg > address


def test_an_empty_program_compiles_and_gives_no_order():
    result, _memory = think([], RUNNER)
    assert result.order is None and result.sleep is None
    assert result.halted is None


# --- 2.4 every entry compiles, under both compilers


def everything_the_vocabulary_allows():
    for made in with_every_condition():
        yield f"when {made['when']['id']}", [made]
    for made in with_every_action():
        yield f"do {made['do']['id']}", [made]
    for entry in rules_of.VOCABULARY:
        if entry.argument and entry.argument.kind != rules_of.SIGNAL:
            low = (rule(entry.id, 'hold', entry.argument.low)
                   if entry.kind == 'condition'
                   else rule('always', entry.id, do_value=entry.argument.low))
            yield f"{entry.id} at its least", [low]
    for signal in rules_of.SIGNALS:
        yield f"signal {signal}", [rule('heard', 'tell', signal, signal)]
    yield 'the largest program', largest_program()
    yield 'the largest forced program', largest_program(twins=True)
    yield 'an empty program', []
    for name, _says, listed in rules_of.DOCTRINES:
        yield f'the {name}', list(listed)


CASES = list(everything_the_vocabulary_allows())


@pytest.mark.parametrize('name,listed', CASES, ids=[c[0] for c in CASES])
def test_the_games_compiler_accepts_it(name, listed):
    generated = rules_of.generate(RUNNER, listed)
    compiled = compile(generated.source)
    count = len(generated.source.splitlines())
    assert all(item.line is None or 1 <= item.line <= count
               for item in compiled.program.code)
    assert compiled.cells < 1024


def test_the_largest_programs_use_every_helper():
    source = '\n'.join(rules_of.generate(RUNNER, largest_program(twins)).source
                       for twins in (False, True))
    for helper in rules_of._HELPERS:
        if helper.text:
            assert f' {helper.name}(' in source, helper.name
    assert 'void scout_step(' in source and 'void scout_step_forced(' in source


CC = shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')


@pytest.mark.skipif(CC is None, reason='no C compiler installed')
@pytest.mark.parametrize('name,listed', CASES, ids=[c[0] for c in CASES])
def test_a_c_compiler_accepts_it_without_a_warning(name, listed, tmp_path):
    include = tmp_path / 'include'
    include.mkdir()
    (include / 'unit.h').write_text(preprocessor.UNIT_H, encoding='utf-8')
    path = tmp_path / 'program.c'
    path.write_text(rules_of.generate(RUNNER, listed).source,
                    encoding='utf-8')
    done = subprocess.run(
        [CC, '-std=c11', '-fsyntax-only', '-Wall', '-Wextra', '-Werror',
         '-I', str(include), str(path)],
        capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr


# --- 2.5 how a turn goes through the rules


def think(listed, design=RUNNER, at=(3, 6), energy=None, health=None,
          friends=None, flags=None, known=None, contact=None, memory=None,
          inbox=None, number=0, flag=False, player=2, turn=5, compute=None,
          size=(8, 8)):
    """One run of a rule program for a unit at `at`, as player 2 by default:
    the seat at the bottom of the board, whose enemy's edge is row 0."""
    generated = rules_of.generate(design, listed)
    squares = {'me': at}
    squares.update(friends or {})
    snap = Snapshot(turn, size[0], size[1], player, squares,
                    flags if flags is not None else {1: (3, 0), 2: at},
                    known or ArmyMap(),
                    edge=size[1] - 1 if player == 2 else 0)
    energy = design['energy'] if energy is None else energy
    me = {'x': at[0], 'y': at[1],
          'health': design['health'] if health is None else health,
          'energy': energy, 'flag': flag, 'number': number}
    memory = memory if memory is not None else {}
    result = run(compile(generated.source).program, snap, me, contact,
                 memory, inbox if inbox is not None else [],
                 design['compute'] if compute is None else compute, energy, 0)
    result.generated = generated
    return result, memory


def read(result):
    return rules_of.statuses(result.generated.lines, result.generated.end,
                             sorted(result.ran), result.halted)


HOLD_WHEN_TIRED = [rule('energy_below', 'hold', 3), rule('always', 'forward'),
                   rule('always', 'hold')]


def test_the_first_rule_that_holds_acts_and_no_later_rule_is_paid_for():
    tired, _memory = think(HOLD_WHEN_TIRED[:2], energy=1)
    assert tired.order == 'hold'
    assert read(tired) == [ACTED_ON, NOT_REACHED]
    fresh, _memory = think(HOLD_WHEN_TIRED[:2], energy=5)
    assert fresh.order == NORTH
    assert read(fresh) == [PASSED_OVER, ACTED_ON]
    # the tired run stopped at its first rule and paid for nothing after it
    alone, _memory = think(HOLD_WHEN_TIRED[:1], energy=1)
    assert tired.ticks == alone.ticks < fresh.ticks


def test_nothing_settles_the_turn_and_the_unit_gives_no_order():
    result, _memory = think([rule('energy_below', 'hold', 3),
                             rule('carry_flag', 'hold')], energy=9)
    assert result.order is None and result.sleep is None
    assert result.halted is None
    assert read(result) == [PASSED_OVER, PASSED_OVER]


def test_a_blocked_step_passes_on_to_the_next_rule():
    listed = [rule('always', 'forward'), rule('always', 'hold')]
    clear, _memory = think(listed)
    assert clear.order == NORTH and read(clear) == [ACTED_ON, NOT_REACHED]
    blocked, _memory = think(listed, friends={'own': (3, 5)})
    assert blocked.order == 'hold'
    assert read(blocked) == [PASSED_ON, ACTED_ON]


def test_a_forced_step_goes_onto_one_of_my_own_and_only_the_edge_stops_it():
    listed = [rule('always', 'force_forward'), rule('always', 'hold')]
    clear, _memory = think(listed)
    assert clear.order == NORTH and read(clear) == [ACTED_ON, NOT_REACHED]
    # the friend ahead does not stop it, as it stops a step forward
    crowded, _memory = think(listed, friends={'own': (3, 5)})
    assert crowded.order == NORTH and read(crowded) == [ACTED_ON, NOT_REACHED]
    # it does not go off the board: the edge passes it on
    facing_north = {}
    think(listed, at=(3, 6), memory=facing_north)
    at_the_edge, _memory = think(listed, at=(3, 0), memory=facing_north)
    assert at_the_edge.order == 'hold'
    assert read(at_the_edge) == [PASSED_ON, ACTED_ON]


MOVES = ['forward', 'back', 'left', 'right', 'to_enemy_flag', 'to_my_flag',
         'to_enemy', 'from_enemy', 'explore']


def test_every_move_has_a_forced_twin_that_reads_as_its_mirror():
    moves = [entry for entry in rules_of.VOCABULARY
             if entry.kind == rules_of.ACTION
             and entry.words.endswith(', not onto my own')]
    assert sorted(entry.id for entry in moves) == sorted(MOVES)
    for entry in moves:
        twin = rules_of.ACTIONS['force_' + entry.id]
        assert twin.words == entry.words.replace('not onto my own',
                                                 'even onto my own')
        assert twin.step == max(entry.step, 2)
    twins = {entry.id for entry in rules_of.VOCABULARY
             if 'even onto my own' in entry.words}
    assert twins == {'force_' + move for move in MOVES}


def situations():
    """Where a unit might stand and what its army might know: both seats,
    the middle and the edges, an enemy known and not."""
    for player, at in ((2, (3, 6)), (2, (0, 3)), (2, (7, 1)), (1, (3, 1)),
                       (1, (6, 5))):
        for known in (ArmyMap(), a_map(visited=[(3, 3), (4, 4)],
                                       enemies=[(1, 2), (5, 5)])):
            yield player, at, known


@pytest.mark.parametrize('move', MOVES)
def test_a_twin_does_what_its_move_does_where_none_of_my_own_is_in_the_way(
        move):
    for player, at, known in situations():
        orders = []
        for id_ in (move, 'force_' + move):
            result, _memory = think([rule('always', id_),
                                     rule('always', 'hold')],
                                    at=at, player=player, known=known,
                                    flags={1: (2, 0), 2: (5, 7)},
                                    memory={})
            orders.append((result.order, result.sleep, read(result)))
        assert orders[0] == orders[1], (move, player, at)


@pytest.mark.parametrize('move,way', [('forward', (0, -1)), ('back', (0, 1)),
                                      ('left', (-1, 0)), ('right', (1, 0))])
def test_only_the_twin_steps_onto_one_of_my_own(move, way):
    listed = [rule('always', move), rule('always', 'hold')]
    forced = [rule('always', 'force_' + move), rule('always', 'hold')]
    friend = {'own': (3 + way[0], 4 + way[1])}
    plain, _memory = think(listed, at=(3, 4), friends=friend,
                           memory={'ahead': -1})
    twin, _memory = think(forced, at=(3, 4), friends=friend,
                          memory={'ahead': -1})
    assert plain.order == 'hold' and read(plain) == [PASSED_ON, ACTED_ON]
    step = {(0, -1): NORTH, (0, 1): SOUTH, (-1, 0): WEST, (1, 0): EAST}[way]
    assert twin.order == step and read(twin) == [ACTED_ON, NOT_REACHED]


def test_left_and_right_are_as_the_unit_faces():
    # the bottom seat faces north: its left is west
    left, _memory = think([rule('always', 'left')], at=(3, 6))
    right, _memory = think([rule('always', 'right')], at=(3, 6))
    assert (left.order, right.order) == (WEST, EAST)
    # the top seat faces south: its left is east
    left, _memory = think([rule('always', 'left')], at=(3, 1), player=1,
                          flags={1: (3, 1), 2: (3, 7)})
    right, _memory = think([rule('always', 'right')], at=(3, 1), player=1,
                           flags={1: (3, 1), 2: (3, 7)})
    assert (left.order, right.order) == (EAST, WEST)


def test_a_forced_step_towards_a_flag_goes_through_its_own():
    # one of my own on the longer way: the move goes round, the twin through
    listed = [rule('always', 'to_enemy_flag')]
    forced = [rule('always', 'force_to_enemy_flag')]
    friend = {'own': (3, 5)}
    plain, _memory = think(listed, at=(3, 6), friends=friend,
                           flags={1: (2, 0), 2: (3, 6)})
    twin, _memory = think(forced, at=(3, 6), friends=friend,
                          flags={1: (2, 0), 2: (3, 6)})
    assert plain.order == WEST and twin.order == NORTH
    # straight down a column, no gap across: neither steps aside, onto itself
    level, _memory = think(forced, at=(3, 6), flags={1: (3, 0), 2: (3, 6)})
    assert level.order == NORTH


def test_every_step_that_will_not_go_onto_one_of_my_own_says_so():
    careful = set(MOVES)
    for entry in rules_of.VOCABULARY:
        if entry.id in careful:
            assert entry.words.endswith(', not onto my own'), entry.id
    assert rules_of.ACTIONS['force_forward'].words == \
        'step forward, even onto my own'


def test_a_step_off_the_board_passes_on():
    at_the_edge, _memory = think([rule('always', 'forward'),
                                  rule('always', 'hold')], at=(3, 0),
                                 memory={})
    # deployed at row 0 it would face south; a unit of the bottom seat that
    # has walked there remembers which way it was going
    facing_north = {}
    think([rule('always', 'forward')], at=(3, 6), memory=facing_north)
    walked, _memory = think([rule('always', 'forward'),
                             rule('always', 'hold')], at=(3, 0),
                            memory=facing_north)
    assert walked.order == 'hold'
    assert at_the_edge.order == SOUTH


def test_telling_never_settles_the_turn():
    result, _memory = think([rule('fought', 'tell', do_value='alarm'),
                             rule('always', 'hold')],
                            contact=(3, 5, 1, 4))
    assert [list(said) for said in result.said] == [['all', 1, 0, 0]]
    assert result.order == 'hold'
    assert read(result) == [PASSED_ON, ACTED_ON]
    # telling as the last rule: said, and no order
    last, _memory = think([rule('always', 'tell', do_value='rally')])
    assert [list(said) for said in last.said] == [['all', 8, 0, 0]]
    assert last.order is None and read(last) == [PASSED_ON]


# --- conditions about the unit itself


def test_a_named_amount_follows_the_type():
    line = {'attack': 3, 'health': 6, 'energy': 12, 'compute': 4}
    listed = [rule('energy_below', 'hold', rules_of.STEP_AND_STRIKE)]
    assert rules_of.amount(rules_of.STEP, line) == 2
    assert rules_of.amount(rules_of.STEP_AND_STRIKE, line) == 5
    held, _memory = think(listed, line, energy=4)
    assert held.order == 'hold'
    passed, _memory = think(listed, line, energy=5)
    assert passed.order is None


def test_the_conditions_about_the_unit():
    def holds(when, value=None, **unit):
        result, _memory = think([rule(when, 'hold', value)], **unit)
        return result.order == 'hold'

    assert holds('always')
    assert holds('health_below', 3, health=2)
    assert not holds('health_below', 3, health=3)
    assert holds('carry_flag', flag=True) and not holds('carry_flag')
    assert holds('fought', contact=(3, 5, 1, 4)) and not holds('fought')
    # numbered from 1 in name order: the machine counts from 0
    assert holds('number_of_type', 1, number=0)
    assert holds('number_of_type', 3, number=2)
    assert not holds('number_of_type', 1, number=1)


# --- conditions about what the army knows


def a_map(visited=(), enemies=()):
    known = ArmyMap()
    for square in visited:
        known.visited[square] = 1
    for square in enemies:
        known.enemies[square] = (4, 2, 4)     # the turn, its attack, health
    return known


def test_a_friend_ahead_is_towards_the_enemys_edge_for_either_seat():
    listed = [rule('friend_ahead', 'hold')]
    bottom, _memory = think(listed, at=(3, 6), friends={'own': (3, 5)})
    assert bottom.order == 'hold'
    behind, _memory = think(listed, at=(3, 6), friends={'own': (3, 7)})
    assert behind.order is None
    top, _memory = think(listed, at=(3, 1), friends={'own': (3, 2)},
                         player=1, flags={1: (3, 1), 2: (3, 7)})
    assert top.order == 'hold'


def test_only_a_known_enemy_counts():
    listed = [rule('enemy_within', 'hold', 3)]
    unmet, _memory = think(listed)
    assert unmet.order is None
    near, _memory = think(listed, known=a_map(enemies=[(3, 4)]))
    assert near.order == 'hold'
    far, _memory = think(listed, known=a_map(enemies=[(3, 2)]))
    assert far.order is None


def test_the_flag_is_always_known():
    listed = [rule('flag_within', 'hold', 4)]
    four_away, _memory = think(listed, at=(3, 6), flags={1: (3, 2), 2: (0, 7)})
    assert four_away.order == 'hold'
    five_away, _memory = think(listed, at=(3, 6), flags={1: (3, 1), 2: (0, 7)})
    assert five_away.order is None
    gone, _memory = think(listed, at=(3, 6), flags={2: (0, 7)})
    assert gone.order is None


def test_no_flag_left_and_nothing_unknown():
    no_flag = [rule('no_enemy_flag', 'hold')]
    assert think(no_flag, flags={2: (3, 6)})[0].order == 'hold'
    assert think(no_flag)[0].order is None
    nothing = [rule('nothing_unknown', 'hold')]
    everything = a_map(visited=[(x, y) for x in range(8) for y in range(8)])
    assert think(nothing, known=everything)[0].order == 'hold'
    assert think(nothing)[0].order is None


# --- steps that fight


def test_forward_is_towards_the_enemys_edge_for_both_seats():
    listed = [rule('always', 'forward')]
    bottom, _memory = think(listed, at=(3, 6))
    assert bottom.order == NORTH
    top, _memory = think(listed, at=(3, 1), player=1,
                         flags={1: (3, 1), 2: (3, 7)})
    assert top.order == SOUTH
    back, _memory = think([rule('always', 'back')], at=(3, 6))
    assert back.order == SOUTH


def test_which_way_is_forward_is_remembered_across_the_middle():
    memory = {}
    listed = [rule('always', 'forward')]
    think(listed, at=(3, 6), memory=memory)
    crossed, _memory = think(listed, at=(3, 2), memory=memory)
    assert crossed.order == NORTH


def test_a_step_towards_the_flag_takes_the_longer_gap_first():
    listed = [rule('always', 'to_enemy_flag')]
    down_the_column, _memory = think(listed, at=(2, 6),
                                     flags={1: (3, 0), 2: (0, 7)})
    assert down_the_column.order == NORTH
    along_the_row, _memory = think(listed, at=(0, 1),
                                   flags={1: (5, 0), 2: (0, 7)})
    assert along_the_row.order == EAST


def test_a_step_towards_the_flag_goes_round_its_own():
    listed = [rule('always', 'to_enemy_flag'), rule('always', 'sleep',
                                                    do_value=1)]
    round_it, _memory = think(listed, at=(2, 6), friends={'own': (2, 5)},
                              flags={1: (3, 0), 2: (0, 7)})
    assert round_it.order == EAST
    # one of its own both ways round: the step passes on, and it rests
    boxed, _memory = think(listed, at=(2, 6),
                           friends={'own': (2, 5), 'other': (3, 6)},
                           flags={1: (3, 0), 2: (0, 7)})
    assert boxed.order is None and boxed.sleep == 1
    assert read(boxed) == [PASSED_ON, ACTED_ON]


def test_a_step_is_taken_onto_a_known_enemy():
    result, _memory = think([rule('always', 'to_enemy_flag')], at=(3, 6),
                            known=a_map(enemies=[(3, 5)]))
    assert result.order == NORTH


def test_a_step_towards_a_flag_that_is_gone_passes_on():
    result, _memory = think([rule('always', 'to_enemy_flag'),
                             rule('always', 'hold')], flags={2: (3, 6)})
    assert result.order == 'hold'
    assert read(result) == [PASSED_ON, ACTED_ON]


def test_steps_towards_my_flag_and_the_nearest_enemy():
    home, _memory = think([rule('always', 'to_my_flag')], at=(3, 3),
                          flags={1: (3, 0), 2: (3, 7)})
    assert home.order == SOUTH
    # the carrier's own flag is where it stands: nowhere to step
    carrier, _memory = think([rule('always', 'to_my_flag'),
                              rule('always', 'hold')], at=(3, 7), flag=True,
                             flags={1: (3, 0), 2: (3, 7)})
    assert carrier.order == 'hold'
    at_them, _memory = think([rule('always', 'to_enemy')], at=(3, 6),
                             known=a_map(enemies=[(6, 6)]))
    assert at_them.order == EAST
    nobody, _memory = think([rule('always', 'to_enemy'),
                             rule('always', 'hold')])
    assert nobody.order == 'hold'


# --- steps that avoid


def test_explore_steps_at_the_nearest_unknown_and_never_onto_an_enemy():
    listed = [rule('always', 'explore')]
    # everything behind and beside is known; the unknown is ahead
    known = a_map(visited=[(x, y) for x in range(8) for y in range(6, 8)])
    ahead, _memory = think(listed, at=(3, 6), known=known)
    assert ahead.order == NORTH
    # an enemy it knows of stands on the way: it tries another square
    known = a_map(visited=[(x, y) for x in range(8) for y in range(5, 8)
                           if (x, y) != (3, 5)],
                  enemies=[(3, 5)])
    aside, _memory = think(listed, at=(3, 6), known=known)
    assert aside.order in (EAST, WEST)


def test_explore_sleeps_when_nothing_is_left_to_find():
    everything = a_map(visited=[(x, y) for x in range(8) for y in range(8)])
    result, _memory = think([rule('always', 'explore'),
                             rule('always', 'hold')], known=everything)
    assert result.sleep == MAX_SLEEP and result.order is None


def test_explore_gives_up_after_twenty_turns_no_nearer():
    """Boxed in by its own, an explorer cannot step; twenty turns no nearer
    and it sleeps as long as it may rather than try for ever."""
    listed = [rule('always', 'explore'), rule('always', 'hold')]
    boxed = {'n': (3, 5), 'e': (4, 6), 'w': (2, 6), 's': (3, 7)}
    memory = {}
    orders = []
    for turn in range(1, 24):
        result, _memory = think(listed, friends=boxed, memory=memory,
                                turn=turn)
        orders.append((result.order, result.sleep))
    # the first turn sets how near it is; twenty more bring it no nearer
    assert orders[:21] == [('hold', None)] * 21
    assert orders[21] == (None, MAX_SLEEP)


def test_a_careful_step_away_from_an_enemy():
    listed = [rule('always', 'from_enemy'), rule('always', 'hold')]
    fled, _memory = think(listed, at=(3, 4), known=a_map(enemies=[(3, 2)]))
    assert fled.order == SOUTH
    # the square directly away holds another enemy it knows of, which is
    # further off: it is not stepped onto
    cornered, _memory = think(
        listed, at=(3, 4), known=a_map(enemies=[(3, 3), (3, 5)]))
    assert cornered.order == 'hold'
    # an enemy beside it: away along the row
    aside, _memory = think(listed, at=(3, 4), known=a_map(enemies=[(2, 4)]))
    assert aside.order == EAST
    nobody, _memory = think(listed, at=(3, 4))
    assert nobody.order == 'hold'


# --- waiting and sleeping


def test_hold_and_the_two_sleeps():
    assert think([rule('always', 'hold')])[0].order == 'hold'
    slept, _memory = think([rule('always', 'sleep', do_value=3)])
    assert (slept.order, slept.sleep) == (None, 3)
    long, _memory = think([rule('always', 'sleep_long')])
    assert long.sleep == MAX_SLEEP


def setup(*armies, size=(8, 8)):
    """A board with each army deployed and the setup turn resolved. The
    first unit named for each player carries the flag."""
    board = Board(*size)
    players = {}
    for number, specs in armies:
        players[number] = Player(number)
        first = True
        for unit_type, units in specs:
            for name, x, y in units:
                board.add(players[number], x, y, name, unit_type)
                if first:
                    board.findUnit(name, players[number]).flag = True
                    first = False
    board.commit(turn=0)
    return board, players


def a_type(name, listed, attack=1, health=4, energy=10, compute=5):
    design = {'attack': attack, 'health': health, 'energy': energy,
              'compute': compute}
    return UnitType(name, name[0], attack, health, energy, compute,
                    rules_of.generate(design, listed).source)


KEEP = UnitType('Keep', 'K', 1, 10, 5, 0)


def play(board, turns):
    """Play some turns and hand back every trace by unit, in turn order."""
    told = {}
    for turn in range(1, turns + 1):
        board.commit(turn=turn)
        for trace in board.traces:
            told.setdefault(trace['unit'], []).append(trace)
    return told


def test_a_sleeper_does_not_think_and_a_holder_does():
    sleeper = a_type('Sleeper', [rule('always', 'sleep', do_value=3)])
    holder = a_type('Holder', [rule('always', 'hold')])
    board, _players = setup(
        (1, [(KEEP, [('k1', 0, 0)])]),
        (2, [(sleeper, [('s1', 0, 7)]), (holder, [('h1', 7, 7)])]))
    told = play(board, 5)
    assert [trace['slept'] for trace in told['s1']] == [
        False, True, True, True, False]
    assert [trace['slept'] for trace in told['h1']] == [False] * 5
    assert all(trace['order'] == 'hold' for trace in told['h1'])


# --- signals


def test_a_signal_is_heard_once_from_the_messages_that_were_waiting():
    listed = [rule('heard', 'hold', 'alarm')]
    inbox = [(1, 0, 0)]
    heard, memory = think(listed, inbox=inbox)
    assert heard.order == 'hold' and inbox == []
    again, _memory = think(listed, inbox=inbox, memory=memory)
    assert again.order is None
    # another signal is not this one, and both may be waiting at once
    other, _memory = think(listed, inbox=[(2, 0, 0)])
    assert other.order is None
    both, _memory = think(listed, inbox=[(2, 0, 0), (1, 0, 0)])
    assert both.order == 'hold'


def test_a_program_that_listens_empties_its_inbox_every_turn_it_runs():
    """Even on a turn an earlier rule settles, so that a signal a unit did
    not get as far as asking about is not heard a turn late."""
    listed = [rule('always', 'hold'), rule('heard', 'forward', 'alarm')]
    inbox = [(1, 0, 0)] * 3 + [(4, 0, 0)] * 20
    result, _memory = think(listed, inbox=inbox)
    assert result.order == 'hold'
    assert inbox == []


def test_the_first_eight_messages_waiting_are_heard_and_no_more():
    """A program holds no loop, so it reads eight messages written out: a
    signal among them is heard, one only among later messages is not, and
    the inbox is empty either way."""
    listed = [rule('heard', 'hold', 'alarm')]
    eighth = [(2, 0, 0)] * (rules_of.HEARS - 1) + [(1, 0, 0)]
    result, _memory = think(listed, inbox=eighth)
    assert result.order == 'hold' and eighth == []
    ninth = [(2, 0, 0)] * rules_of.HEARS + [(1, 0, 0)]
    result, memory = think(listed, inbox=ninth)
    assert result.order is None and ninth == []
    later, _memory = think(listed, inbox=ninth, memory=memory)
    assert later.order is None


def test_a_signal_is_heard_the_next_turn_and_not_the_turn_after():
    teller = a_type('Teller', [rule('always', 'tell', do_value='alarm'),
                               rule('always', 'sleep_long')])
    hearer = a_type('Hearer', [rule('heard', 'forward', 'alarm'),
                               rule('always', 'hold')])
    board, _players = setup(
        (1, [(KEEP, [('k1', 0, 0)])]),
        (2, [(teller, [('t1', 0, 7)]), (hearer, [('h1', 7, 7)])]))
    told = play(board, 3)
    assert [list(said) for said in told['t1'][0]['said']] == [
        ['all', 1, 0, 0]]
    assert [trace['order'] for trace in told['h1']] == ['hold', NORTH, 'hold']


def test_a_sleeper_is_not_woken_by_a_signal_and_hears_it_on_waking():
    teller = a_type('Teller', [rule('always', 'tell', do_value='alarm'),
                               rule('always', 'sleep_long')])
    sleeper = a_type('Sleeper', [rule('heard', 'forward', 'alarm'),
                                 rule('always', 'sleep', do_value=3)])
    board, _players = setup(
        (1, [(KEEP, [('k1', 0, 0)])]),
        (2, [(teller, [('t1', 0, 7)]), (sleeper, [('s1', 7, 7)])]))
    told = play(board, 5)
    traces = told['s1']
    assert [trace['slept'] for trace in traces] == [
        False, True, True, True, False]
    assert not any(trace['woken'] for trace in traces)
    assert traces[4]['order'] == NORTH


def test_a_fight_is_remembered_for_one_turn():
    """A unit that walked into an enemy on one turn finds `I fought last
    turn` holding on the next, and not on the one after."""
    brawler = a_type('Brawler', [rule('fought', 'tell', do_value='alarm'),
                                 rule('fought', 'hold'),
                                 rule('always', 'forward')], attack=1)
    # the Keep has no controller and a great deal of health: it is walked
    # into, strikes back, and stands
    board, _players = setup(
        (1, [(KEEP, [('k0', 0, 0), ('k1', 3, 5)])]),
        (2, [(brawler, [('b0', 7, 7), ('b1', 3, 6)])]))
    told = play(board, 3)['b1']
    assert [trace['order'] for trace in told] == [NORTH, 'hold', NORTH]
    assert [[list(said) for said in trace['said']] for trace in told] == [
        [], [['all', 1, 0, 0]], []]


# --- 2.6 what a program costs


def test_each_rule_is_priced_by_its_test_and_its_action():
    priced = rules_of.price(RUNNER, HOLD_WHEN_TIRED)
    assert [entry['sentence'] for entry in priced['rules']] == [
        'when my energy is below 3, hold', 'always, step forward, not onto my own',
        'always, hold']
    for entry in priced['rules']:
        assert entry['test'] > 0 and entry['act'] > 0
    # a step forward looks at the map and a hold does not
    assert priced['rules'][1]['act'] > priced['rules'][2]['act']
    assert priced['cap'] == cap(RUNNER['compute']) == 500
    assert priced['fits'] is True


def test_the_most_a_turn_can_cost_is_the_dearest_way_through():
    """Every condition tested and every action that can pass on tried,
    until the last settles: more than any one rule, and no more than all of
    them together."""
    listed = [rule('energy_below', 'tell', 3, 'alarm'),
              rule('always', 'forward'), rule('always', 'to_enemy_flag'),
              rule('always', 'hold')]
    priced = rules_of.price(RUNNER, listed)
    each = [entry['test'] + entry['act'] for entry in priced['rules']]
    assert max(each) < priced['most'] <= sum(each)
    # a rule after one that always settles adds nothing to the most
    settled = rules_of.price(RUNNER, [rule('always', 'hold'),
                                      rule('always', 'to_enemy_flag')])
    assert settled['most'] == rules_of.price(
        RUNNER, [rule('always', 'hold')])['most']


def test_a_turn_pays_for_a_flag_that_is_known_or_for_looking_and_not_both():
    """The army either knows where an enemy flag is or it does not, all turn
    long, so the walk to one and the search for it are never both paid for."""
    def most(*actions):
        return rules_of.price(RUNNER, [*actions, rule('always', 'hold')])[
            'most']
    walk = rule('always', 'to_enemy_flag')
    look = rule('flag_not_found', 'explore')
    assert max(most(walk), most(look)) <= most(walk, look)
    assert most(walk, look) < most(walk, rule('always', 'explore'))
    # and the stock hunter, which does both, fits the compute of every type
    # that carries it
    hunter = rules_of.doctrine('hunter')
    for name, record in army.types().items():
        if hunter == stock_rules(name) and record['compute']:
            design = dict(RUNNER, **{each: record[each] for each in (
                'attack', 'health', 'energy', 'compute')})
            assert rules_of.price(design, hunter)['fits'], name


def test_a_program_too_dear_for_its_compute_says_what_would_carry_it():
    slow = dict(RUNNER, compute=1)
    priced = rules_of.price(slow, rules_of.doctrine('explorer'))
    assert priced['cap'] == 100 < priced['most']
    assert priced['fits'] is False
    assert priced['compute_needed'] == -(-priced['most'] // 100)
    assert cap(priced['compute_needed']) >= priced['most']
    assert rules_of.price(RUNNER, [])['most'] == 0


def test_no_run_costs_more_than_the_most_it_was_said_to():
    """Every situation above, and a few made to be dear, against the figure
    the program was priced at."""
    crowded = {'n': (3, 5), 'e': (4, 6), 'w': (2, 6), 's': (3, 7)}
    programs = [list(listed) for _name, _says, listed in rules_of.DOCTRINES]
    programs += [largest_program(), largest_program(twins=True),
                 [made for made in with_every_action() if not forced(made)],
                 [made for made in with_every_action() if forced(made)],
                 with_every_condition()[:16]]
    for listed in programs:
        most = rules_of.price(dict(RUNNER, compute=10), listed)['most']
        for friends in ({}, crowded):
            for known in (ArmyMap(), a_map(enemies=[(3, 4), (5, 6)])):
                for inbox in ([], [(1, 0, 0)] * 12):
                    for energy in (0, 2, 50):
                        result, _memory = think(
                            listed, dict(RUNNER, compute=10), energy=energy,
                            friends=friends, known=known, inbox=list(inbox),
                            contact=(3, 5, 1, 4))
                        assert result.ticks <= most, (listed, result.ticks)


# --- 2.7 the stock doctrines as rule lists


def test_the_four_doctrines_are_offered_once_they_are_unlocked():
    names = [name for name, _says, _rules in rules_of.DOCTRINES]
    assert names == ['hunter', 'explorer', 'vanguard', 'warden']
    assert [offer['name'] for offer in rules_of.doctrines()] == names
    def offered(step):
        return [offer['name']
                for offer in rules_of.doctrines(rules_of.unlocked_by(step))]
    assert offered(1) == [] and offered(2) == []
    assert offered(3) == ['hunter']
    assert offered(4) == ['hunter', 'warden']
    assert offered(5) == ['hunter', 'vanguard', 'warden']
    assert offered(6) == names


def test_a_doctrine_handed_out_is_a_copy_to_change():
    mine = rules_of.doctrine('vanguard')
    del mine[1]
    mine[0]['do']['value'] = 9
    again = rules_of.doctrine('vanguard')
    assert len(again) == 4 and again[0]['do']['value'] == 1


def stock_rules(type_name):
    doctrine_of = {'Scout': 'explorer', 'Pawn': 'vanguard', 'Keep': 'warden'}
    return rules_of.doctrine(doctrine_of.get(type_name, 'hunter'))


def test_the_hunter_walks_at_the_flag_round_its_own():
    hunter = rules_of.doctrine('hunter')
    # me at (2, 7) as the bottom seat, the flag at (3, 0): the column is the
    # longer gap and is blocked, so it goes along the row
    round_it, _memory = think(hunter, at=(2, 7), friends={'wall': (2, 6)},
                              flags={1: (3, 0), 2: (0, 7)})
    assert round_it.order == EAST


def test_the_hunter_rests_when_it_cannot_afford_a_step_and_a_strike():
    hunter = rules_of.doctrine('hunter')
    tired, _memory = think(hunter, energy=2)
    assert (tired.order, tired.sleep) == (None, 1)
    able, _memory = think(hunter, energy=3)
    assert able.order == NORTH


def test_the_hunter_blocked_both_ways_sleeps_rather_than_holds():
    hunter = rules_of.doctrine('hunter')
    boxed, _memory = think(hunter, at=(2, 7),
                           friends={'wall': (2, 6), 'keep': (3, 7)},
                           flags={1: (3, 0), 2: (0, 7)})
    assert (boxed.order, boxed.sleep) == (None, 1)
    no_flag, _memory = think(hunter, flags={2: (3, 6)})
    assert (no_flag.order, no_flag.sleep) == (None, 1)


def test_the_vanguard_never_steps_onto_its_own():
    vanguard = rules_of.doctrine('vanguard')
    pawn = {'attack': 1, 'health': 4, 'energy': 2, 'compute': 3}
    waits, _memory = think(vanguard, pawn, friends={'own': (3, 5)})
    assert (waits.order, waits.sleep) == (None, 1)
    steps, _memory = think(vanguard, pawn)
    assert steps.order == NORTH
    # a step and a strike cost 2: with 1 it rests
    tired, _memory = think(vanguard, pawn, energy=1)
    assert (tired.order, tired.sleep) == (None, 1)


def test_the_warden_holds_its_square_asleep_and_strikes_back():
    warden = rules_of.doctrine('warden')
    result, _memory = think(warden)
    assert (result.order, result.sleep) == (None, MAX_SLEEP)
    # struck, it is woken and the blow is answered: combat's doing
    keep = a_type('Keep', warden, attack=1, health=10, energy=5, compute=1)
    raider = a_type('Raider', [rule('always', 'forward')], attack=1,
                    health=4, energy=10)
    board, players = setup(
        (1, [(keep, [('k1', 3, 5)])]),
        (2, [(raider, [('r1', 3, 6), ('r2', 0, 7)])]))
    board.findUnit('r1', players[2]).flag = False
    board.findUnit('r2', players[2]).flag = True
    told = play(board, 2)
    assert told['k1'][0]['sleep'] == MAX_SLEEP
    assert told['k1'][1]['woken'] is True
    assert board.findUnit('r1', players[2]).health < 4
    assert (board.findUnit('k1', players[1]).x,
            board.findUnit('k1', players[1]).y) == (3, 5)


def test_the_explorer_leaves_nothing_it_can_reach_unknown():
    """A lone explorer on a small board walks until its army's map has no
    unknown square left, and then sleeps as long as it may."""
    scout = a_type('Scout', rules_of.doctrine('explorer'), attack=0,
                   health=2, energy=12, compute=6)
    # the enemy strikes nothing, so walking into it is a contest without a
    # blow: the Scout learns what stands there and lives to go on
    post = UnitType('Post', 'P', 0, 10, 0, 0)
    board, players = setup((1, [(post, [('p1', 0, 0)])]),
                           (2, [(scout, [('s1', 4, 4)])]), size=(5, 5))
    told = play(board, 120)
    last = told['s1'][-1]
    known = board.maps[2]
    unknown = [(x, y) for x in range(5) for y in range(5)
               if known.at(x, y, 120)[0] == 0
               and (x, y) != (board.findUnit('s1', players[2]).x,
                              board.findUnit('s1', players[2]).y)]
    assert unknown == []
    assert any(trace['sleep'] == MAX_SLEEP for trace in told['s1'])
    assert last['slept'] or last['sleep'] == MAX_SLEEP


def test_a_whole_game_of_rule_programs_stays_inside_its_prices(tmp_path):
    """Two stock arrays whose every thinking type runs its doctrine as a
    rule list: the armies get out, and no turn of any unit costs more than
    the most its program was said to."""
    import os
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from game_harness import GameHarness
    from board_game_concept.service import games
    from board_game_concept.service.commands import AddType

    harness = GameHarness(tmp_path)
    harness.create(army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
    most = {}
    for number in (1, 2):
        client = harness.session(number)
        for name, record in army.types().items():
            if not record['compute']:
                continue
            design = {key: record[key]
                      for key in ('attack', 'health', 'energy', 'compute')}
            listed = stock_rules(name)
            most[name] = rules_of.price(design, listed)
            games.define_type(client, AddType(
                name=name, symbol=record['symbol'],
                program=rules_of.generate(design, listed).source, **design))
        assert client.clientSave()
    harness.play()

    assert all(priced['fits'] for priced in most.values())
    type_of = {name: type_name for _depth, _x, type_name, name in army.ARRAY}
    repository = harness.repository()
    turns = repository.turn_numbers()
    assert len(turns) > 10
    seeded = {(unit['player'], unit['name']): (unit['x'], unit['y'])
              for unit in repository.read_turn(1)['units']}
    moved = set()
    for turn in turns:
        record = repository.read_turn(turn)
        for trace in record['traces']:
            priced = most[type_of[trace['unit']]]
            assert trace['ticks'] <= priced['most'], (turn, trace)
            assert trace['halted'] is None, (turn, trace)
        for unit in record['units']:
            key = (unit['player'], unit['name'])
            if key in seeded and (unit['x'], unit['y']) != seeded[key]:
                moved.add(key)
    walkers = {(player, name) for player in (1, 2)
               for _depth, _x, type_name, name in army.ARRAY
               if type_name in ('Runner', 'Line', 'Heavy', 'Pawn')}
    assert walkers <= moved, sorted(walkers - moved)


# --- 2.8 what a turn did with each rule


def test_reading_a_turn():
    result, _memory = think(HOLD_WHEN_TIRED, energy=5)
    assert read(result) == [PASSED_OVER, ACTED_ON, NOT_REACHED]


def test_a_rule_that_could_not_act():
    result, _memory = think(HOLD_WHEN_TIRED, energy=5,
                            friends={'own': (3, 5)})
    assert read(result) == [PASSED_OVER, PASSED_ON, ACTED_ON]


def test_a_halt_names_the_rule_it_halted_in():
    listed = [rule('always', 'tell', do_value='alarm'),
              rule('always', 'tell', do_value='rally'),
              rule('always', 'to_enemy_flag'), rule('always', 'hold')]
    priced = rules_of.price(RUNNER, listed)
    assert priced['rules'][2]['act'] > 100
    result, _memory = think(listed, compute=1)
    assert result.halted is not None and result.order is None
    assert read(result) == [PASSED_ON, PASSED_ON, HALTED_HERE, NOT_REACHED]


def test_a_halt_on_a_rules_own_line_names_that_rule():
    lines = [{'test': 10, 'act': 11}, {'test': 13, 'act': 14}]
    assert rules_of.statuses(lines, 16, [10], halted=13) == [
        PASSED_OVER, HALTED_HERE]
    assert rules_of.statuses(lines, 16, [10, 11, 13], halted=14) == [
        PASSED_ON, HALTED_HERE]


def test_a_unit_that_slept_reached_no_rule():
    lines = rules_of.generate(RUNNER, HOLD_WHEN_TIRED).lines
    assert rules_of.statuses(lines, 99, []) == [NOT_REACHED] * 3
    assert rules_of.statuses(lines, 99, None) == [NOT_REACHED] * 3


def test_a_halt_before_any_rule_names_none():
    """Out of ticks while listening: no rule was being tried."""
    listed = [rule('heard', 'hold', 'alarm'), rule('always', 'hold')]
    result, _memory = think(listed, inbox=[(1, 0, 0)] * 8, compute=1)
    assert result.halted is not None
    assert read(result) == [NOT_REACHED, NOT_REACHED]
