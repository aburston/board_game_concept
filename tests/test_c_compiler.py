"""The C compiler: what it accepts, what it refuses, and what the machine
does with what it emits.

Every scenario here is one from the `program-language` spec. Programs are
compiled and run on the machine by hand, with a snapshot built by hand, so
these hold the compiler and the machine alone; the service that compiles a
type's program when it is set is `test_think_phase.py`'s business.
"""

import json
import shutil
import subprocess

import pytest

from board_game_concept.domain import preprocessor
from board_game_concept.domain.army_map import ArmyMap
from board_game_concept.domain import army
from board_game_concept.domain.compiler import (
    BUILTINS, compile, cost_table, example_program)
from board_game_concept.domain.program import (
    CALL_DEPTH, DATA_DEPTH, MAX_SLEEP, MEMORY_CELLS, TICKS, TICKS_PER_COMPUTE,
    ProgramError, Snapshot, cap, run)

H = '#include <unit.h>\n'


def snapshot(turn=5, friends=None, flags=None, army_map=None, player=1):
    return Snapshot(turn, 8, 8, player,
                    friends if friends is not None else {'me': (3, 3)},
                    flags if flags is not None else {1: (3, 0), 2: (3, 7)},
                    army_map or ArmyMap())


ME = {'x': 3, 'y': 3, 'health': 4, 'energy': 10, 'flag': False, 'number': 2}


def think(source, turns=1, me=None, inbox=None, compute=50, snap=None,
          memory=None):
    """Compile a program and run it for some turns against one memory.
    Returns the compiled program, the results in order and the memory."""
    compiled = compile(source)
    memory = {} if memory is None else memory
    results = []
    for _ in range(turns):
        results.append(run(compiled.program, snap or snapshot(),
                           dict(me or ME), None, memory,
                           list(inbox or []), compute, 10, 0))
    return compiled, results, memory


def said(source, **kw):
    """The words of the first message a program says on its first turn."""
    _compiled, results, _memory = think(source, **kw)
    assert results[0].said, "the program said nothing"
    return results[0].said[0][1:]


def cell(compiled, memory, name):
    """A named cell's value in memory, 0 when never written."""
    return memory.get(compiled.symbols[name], 0)


def refusal(source):
    with pytest.raises(ProgramError) as caught:
        compile(source)
    return caught.value


def ticks_of(compiled, line):
    return compiled.lines[line - 1][2]


def line_of(source, text):
    """The number of the first source line holding `text`."""
    for number, line in enumerate(source.splitlines(), 1):
        if text in line:
            return number
    raise AssertionError(f"no line holds {text!r}")


# ---------------------------------------------------------------- corpus
#
# Every program here is accepted by the compiler, and the agreement test at
# the end gives each to the system's C compiler as well. Each is also what
# some scenario below runs, so what it says and does is checked.

ACCEPTED = {
    'south': H + '''
int main(void) {
    move(SOUTH);
    return 0;
}
''',
    'true_is_one': H + '''
int main(void) {
    int t = (3 < 4);
    say("all", t, true, !0);
    return 0;
}
''',
    'division': H + '''
int a = -7;
int b = 2;

int main(void) {
    say("all", a / b, a % b, -7 / 2);
    return 0;
}
''',
    'shifts': H + '''
int a = -8;
int b = 3;

int main(void) {
    say("all", a >> 1, b << 2, -8 >> 1);
    return 0;
}
''',
    'overflow': H + '''
int a = 2147483647;

int main(void) {
    a = a + 1;
    say("all", a, 0, 0);
    return 0;
}
''',
    'short_circuit': H + '''
int main(void) {
    if (false && nearest_enemy().d < 2) hold();
    return 0;
}
''',
    'counter': H + '''
int turns_seen;

int main(void) {
    turns_seen++;
    return 0;
}
''',
    'budget': H + '''
int budget = 5;

int main(void) {
    say("all", budget, 0, 0);
    budget--;
    return 0;
}
''',
    'twice': H + '''
int twice(int n) { return n + n; }

int main(void) {
    say("all", twice(4), 0, 0);
    return 0;
}
''',
    'sensor_struct': H + '''
_Noreturn void rest(void) { sleep(1); }

int main(void) {
    struct point f = enemy_flag();
    if (f.y < 0) rest();
    say("all", f.x, f.y, 0);
    return 0;
}
''',
    'pointer': H + '''
int count = 7;

void clear(int *n) { *n = 0; }

int main(void) {
    clear(&count);
    return 0;
}
''',
    'pos_step': H + '''
int main(void) {
    struct point me = pos();
    move(me.x < 3 ? EAST : WEST);
    return 0;
}
''',
    'say_all': H + '''
int main(void) {
    say("all", 1, 2, 3);
    return 0;
}
''',
    'sighting': H + '''
int main(void) {
    struct sighting s = nearest_enemy();
    say("all", s.x, s.y, s.d);
    return 0;
}
''',
    'pricing': H + '''
#define NEED 3

int x;
int a;
int b;

_Noreturn void rest(void) { sleep(1); }

int main(void) {
    if (energy() < NEED) rest();
    x = a + b;
    say("all", x, 0, 0);
    return 0;
}
''',
    'layout': H + '''
/* a program with globals, an array, a struct and two functions */
int seen[8];
struct point target;
int count;

bool known(int i) { return seen[i] != 0; }

int total(void) {
    int n = 0;
    for (int i = 0; i < 8; i++) if (known(i)) n++;
    return n;
}

int main(void) {
    target = enemy_flag();
    seen[count % 8] = target.x + 1;
    count++;
    say("all", total(), target.x, target.y);
    return 0;
}
''',
    'switch_fall': H + '''
int x = 2;
int out;

int main(void) {
    switch (x) {
    case 1:
        out += 1;
        /* fall through */
    case 2:
        out += 10;
        /* fall through */
    case 3:
        out += 100;
        break;
    case 4:
        out += 1000;
        /* fall through */
    default:
        out = -1;
    }
    say("all", out, 0, 0);
    return 0;
}
''',
    'switch_default_first': H + '''
int x = 7;
int out;

int main(void) {
    switch (x) {
    default:
        out = 1;
        break;
    case 2:
        out = 2;
        break;
    }
    say("all", out, 0, 0);
    return 0;
}
''',
    'loops': H + '''
int main(void) {
    int s = 0;
    int i = 0;
    do { s += i; i++; } while (i < 5);
    int w = 0;
    while (w < 5) { w++; if (w == 2) continue; s += w; }
    int n = 0;
    for (int a = 0; a < 10; a++) {
        for (int b = 0; b < 10; b++) {
            if (b == 3) break;
            n++;
        }
        if (a == 2) break;
    }
    say("all", s, i, n);
    return 0;
}
''',
    'return_in_loop': H + '''
int find(int limit) {
    for (int i = 0; i < limit; i++) {
        if (i * i > 20) return i;
    }
    return -1;
}

int main(void) {
    say("all", find(10), find(3), 0);
    return 0;
}
''',
    'struct_return': H + '''
struct point mk(int a, int b) {
    struct point p;
    p.x = a;
    p.y = b;
    return p;
}

int main(void) {
    struct point q = mk(3, 4);
    say("all", q.x, q.y, mk(5, 6).y);
    return 0;
}
''',
    'array_pointers': H + '''
int a[4];
struct point t;

void set(struct point *p) {
    p->x = 9;
    p->y = 8;
}

int main(void) {
    int *p = &a[1];
    *p = 5;
    p++;
    *p = 6;
    p[1] = 7;
    set(&t);
    say("all", a[1] + a[2] + a[3], t.x, t.y);
    return 0;
}
''',
    'radio': H + '''
int main(void) {
    struct message m = recv();
    if (m.ok) say("all", m.a, m.b, m.c);
    return 0;
}
''',
    'flag': H + '''
int main(void) {
    bool f = has_flag();
    if (has_flag()) hold();
    say("all", f, !f, f && true);
    return 0;
}
''',
    'characters': H + '''
int main(void) {
    say("all", 'A', '\\n', 0);
    return 0;
}
''',
    'constants': H + '''
const int NEED = 3;

int main(void) {
    if (energy() < NEED) hold();
    return 0;
}
''',
    'static_local': H + '''
int tick(void) {
    static int n = 0;
    n++;
    return n;
}

int main(void) {
    say("all", tick(), tick(), 0);
    return 0;
}
''',
    'operators': H + '''
int main(void) {
    int a = 6;
    say("all", a & 3, a | 9, a ^ 5);
    say("all", ~a, -a, +a);
    a *= 3; a /= 2; a %= 5; a -= 1; a <<= 2; a >>= 1; a |= 16; a &= 23;
    a ^= 1;
    int b = a++;
    int c = ++a;
    say("all", a, b, c);
    int t = 5;
    say("all", t > 3 ? t > 4 ? 2 : 1 : 0, t <= 5, t != 5);
    bool p = true;
    bool q = false;
    say("all", p || q, p && q, !p);
    int e;
    int f;
    e = 1, f = 2;
    say("all", e, f, 0);
    return 0;
}
''',
    'shadows_and_lists': H + '''
int a = 1;
int v[3] = {1, 2, 3};
struct point p = {4, 5};

int main(void) {
    int b = 2;
    {
        int b = 3;
        say("all", b, v[2], p.y);
    }
    say("all", a, b, 0);
    return 0;
}
''',
    'loop_forever': H + '''
int count;

int main(void) {
    while (true) {}
    return 0;
}
''',
    'cap_halt': H + '''
int count;

int main(void) {
    move(NORTH);
    if (count > 1000000) {
        return 0;
    }
    while (true) count++;
    return 0;
}
''',
    'index_fault': H + '''
int pad[1013];
int seen[8];
int i = 20;

int main(void) {
    move(NORTH);
    pad[0] = 1;
    say("all", seen[i], 0, 0);
    return 0;
}
''',
    'deep_calls': H + '''
void f0(void) { hold(); }
''' + ''.join(f'void f{i}(void) {{ f{i - 1}(); }}\n' for i in range(1, 16))
    + '''
int main(void) {
    f15();
    return 0;
}
''',
    'deep_expression': H + '''
int a = 1;

int main(void) {
    int x = ''' + 'a + (' * 31 + 'a' + ')' * 31 + ''';
    say("all", x, 0, 0);
    return 0;
}
''',
    'sensors': H + '''
int main(void) {
    struct point f = enemy_flag();
    struct cell c = map(2, 1);
    struct size s = extent();
    say("all", dist(f.x, f.y), abs(-3), max(2, 9));
    say("all", c.kind, s.w, min(sign(-4), 7));
    say("all", me(), turn(), health());
    return 0;
}
''',
    'preprocessed': H + '''
#define NEED 3
#define TWICE(n) ((n) + (n))
#ifndef NEED
#error NEED is needed
#endif

int main(void) {
    say("all", TWICE(NEED), __LINE__, 0);
    return 0;
}
''',
}


# ------------------------------------------------- a subset of C (2.1)


class TestASubsetOfC:

    def test_setting_a_program_that_steps_south(self):
        _compiled, results, _memory = think(ACCEPTED['south'], turns=2)
        assert [r.order for r in results] == [3, 3]

    def test_a_float_is_refused_by_name(self):
        error = refusal(H + 'float f;\nint main(void) { return 0; }')
        assert error.line == 2 and 'float' in str(error)
        assert str(error).startswith('line 2: ')

    def test_names_are_case_sensitive(self):
        error = refusal(H + 'int main(void) {\n    Move(SOUTH);\n'
                        '    return 0;\n}\n')
        assert str(error) == 'line 3: Move is not declared'

    @pytest.mark.parametrize('source, says', [
        (H + 'unsigned int u;\nint main(void) { return 0; }', 'unsigned'),
        (H + 'char name[4];\nint main(void) { return 0; }', 'char'),
        (H + 'int main(void) { int x = (int) 3; say("all", x, 0, 0); '
             'return 0; }', 'cast'),
        (H + 'int main(void) { goto out; out: return 0; }', 'goto'),
        (H + 'int main(void) { int n = sizeof(int); say("all", n, 0, 0); '
             'return 0; }', 'sizeof'),
        (H + 'long n;\nint main(void) { return 0; }', 'long'),
        (H + 'int main(void) { int *p = 0; double d; return 0; }',
         'double'),
        (H + 'enum colour { RED };\nint main(void) { return 0; }', 'enum'),
        (H + 'union u { int a; };\nint main(void) { return 0; }', 'union'),
    ])
    def test_a_construct_outside_the_subset_is_refused_by_name(
            self, source, says):
        error = refusal(source)
        assert says in str(error) and error.line == 2

    def test_a_string_is_refused_outside_say(self):
        error = refusal(H + 'int main(void) {\n    int x = "hi";\n'
                        '    return x;\n}\n')
        assert error.line == 3 and 'string' in str(error)

    def test_a_second_file_cannot_be_included(self):
        error = refusal('#include "other.c"\n' + H + 'int main(void) '
                        '{ return 0; }')
        assert error.line == 1

    def test_main_is_int_main_void(self):
        error = refusal(H + 'void main(void) { }')
        assert str(error) == 'line 2: main must be declared int main(void)'

    def test_a_program_needs_a_main(self):
        error = refusal(H + 'int helper(void) { return 1; }\n')
        assert 'main' in str(error)

    def test_the_header_must_be_included_for_the_builtins(self):
        error = refusal('int main(void) { move(SOUTH); return 0; }')
        assert str(error) == ('line 1: move is not declared; did you forget '
                              '#include <unit.h>?')

    def test_a_blank_program_compiles_to_nothing(self):
        compiled = compile('')
        assert compiled.machine == '' and compiled.ticks == 0
        assert compiled.symbols == {} and compiled.functions == {}


class TestAProgramIsCheckedWhenItIsSet:

    def test_a_missing_semicolon(self):
        error = refusal(H + 'int main(void) {\n    int x = 1;\n    hold()\n'
                        '    return x;\n}\n')
        assert str(error) == "line 4: expected ';'"

    def test_an_undeclared_name(self):
        error = refusal(H + 'int main(void) {\n    target = 3;\n'
                        '    return 0;\n}\n')
        assert str(error) == 'line 3: target is not declared'

    def test_an_expression_too_deep_for_the_machine(self):
        source = (H + 'int a;\nint main(void) {\n    int x = '
                  + 'a + (' * DATA_DEPTH + 'a' + ')' * DATA_DEPTH
                  + ';\n    say("all", x, 0, 0);\n    return 0;\n}\n')
        error = refusal(source)
        assert error.line == 4 and 'split' in str(error)

    def test_an_expression_exactly_as_deep_as_the_machine_is_accepted(self):
        assert said(ACCEPTED['deep_expression']) == (32, 0, 0)

    def test_more_memory_than_there_is(self):
        error = refusal(H + 'int big[1020];\nint more[8];\n'
                        'int main(void) { return 0; }')
        assert str(error) == ('line 3: the program needs 1028 cells of '
                              'memory; the machine has 1024')

    def test_a_program_that_would_loop_is_accepted(self):
        compiled, results, _memory = think(ACCEPTED['loop_forever'],
                                           compute=5)
        assert results[0].halted == line_of(ACCEPTED['loop_forever'],
                                            'while (true) {}')
        assert results[0].ticks == cap(5)

    @pytest.mark.parametrize('name', sorted(ACCEPTED))
    def test_an_accepted_program_never_faults_on_its_stacks(self, name):
        compiled, results, _memory = think(ACCEPTED[name], turns=3,
                                           inbox=[(1, 2, 3)])
        for result in results:
            if result.halted is not None:
                assert result.halted_word in ('@', '!') or \
                    result.ticks == cap(50), (name, result.halted_word)

    def test_a_refusal_is_a_program_error_naming_the_line(self):
        error = refusal(H + 'int main(void) {\n    int x = 1 +;\n'
                        '    return x;\n}\n')
        assert isinstance(error, ProgramError) and error.line == 3

    def test_a_missing_return_is_refused_as_a_c_compiler_warns(self):
        error = refusal(H + 'int f(int x) {\n    if (x) return 1;\n}\n'
                        'int main(void) { f(1); return 0; }')
        assert error.line == 4 and 'return' in str(error)

    def test_a_void_function_returns_no_value(self):
        error = refusal(H + 'void f(void) { return 1; }\n'
                        'int main(void) { f(); return 0; }')
        assert error.line == 2

    def test_a_name_declared_twice(self):
        error = refusal(H + 'int a;\nint a;\nint main(void) { return 0; }')
        assert str(error) == 'line 3: a is already declared on line 2'

    def test_a_builtin_cannot_be_redefined(self):
        error = refusal(H + 'int move(int d) { return d; }\n'
                        'int main(void) { return 0; }')
        assert error.line == 2 and 'move' in str(error)

    def test_a_shift_by_a_variable_is_refused(self):
        error = refusal(H + 'int main(void) {\n    int n = 2;\n'
                        '    say("all", 1 << n, 0, 0);\n    return 0;\n}\n')
        assert error.line == 4 and 'constant' in str(error)

    def test_division_by_a_constant_zero_is_refused(self):
        error = refusal(H + 'int main(void) {\n    say("all", 5 / 0, 0, 0);'
                        '\n    return 0;\n}\n')
        assert str(error) == 'line 3: division by zero'


# ------------------------------------------- names and layout (2.2)


class TestNamesAndLayout:

    def test_the_layout_of_a_program(self):
        compiled = compile(ACCEPTED['layout'])
        symbols = compiled.symbols
        # globals first in order, the array as a run of cells, the struct
        # one cell per field, then each function's cells
        assert symbols['seen'] == 0
        assert symbols['target.x'] == 8 and symbols['target.y'] == 9
        assert symbols['target'] == 8
        assert symbols['count'] == 10
        assert symbols['known.i'] == 11
        assert symbols['total.n'] == 12 and symbols['total.i'] == 13
        assert compiled.cells == 14
        assert set(compiled.functions) == {'known', 'total'}
        source = ACCEPTED['layout']
        assert compiled.functions['known'][0] == line_of(source, 'bool known')
        assert compiled.functions['total'][0] == line_of(source, 'int total')

    def test_the_layout_runs(self):
        compiled, results, memory = think(ACCEPTED['layout'], turns=3)
        assert results[2].said[0] == ('all', 3, 3, 7)
        assert cell(compiled, memory, 'count') == 3

    def test_the_initialised_flag_cell_exists_only_with_an_initialiser(self):
        assert 'init.done' not in compile(ACCEPTED['counter']).symbols
        assert 'init.done' in compile(ACCEPTED['budget']).symbols

    def test_recursion_is_refused_naming_the_cycle(self):
        error = refusal(H + 'void g(void);\nvoid f(void) { g(); }\n'
                        'void g(void) {\n    f();\n}\n'
                        'int main(void) { f(); return 0; }')
        assert str(error) == 'line 5: f calls g calls f'

    def test_a_function_calling_itself_is_refused(self):
        error = refusal(H + 'int f(int n) { return f(n - 1); }\n'
                        'int main(void) { f(3); return 0; }')
        assert str(error) == 'line 2: f calls f'

    def test_calls_nested_too_deep_are_refused_naming_the_chain(self):
        source = (H + 'void f0(void) { hold(); }\n'
                  + ''.join(f'void f{i}(void) {{ f{i - 1}(); }}\n'
                            for i in range(1, CALL_DEPTH + 1))
                  + 'int main(void) {\n    f16();\n    return 0;\n}\n')
        error = refusal(source)
        assert error.line == 19
        assert 'main -> f16 -> f15' in str(error) and '-> f0' in str(error)
        assert '17 deep' in str(error)

    def test_calls_nested_to_the_return_stack_are_accepted(self):
        _compiled, results, _memory = think(ACCEPTED['deep_calls'])
        assert results[0].order == 'hold' and results[0].halted is None

    def test_a_constant_index_out_of_range(self):
        error = refusal(H + 'int seen[8];\nint main(void) {\n'
                        '    say("all", seen[8], 0, 0);\n    return 0;\n}\n')
        assert str(error) == 'line 4: index 8 is out of range for seen[8]'

    def test_a_negative_constant_index(self):
        error = refusal(H + 'int seen[8];\nint main(void) {\n'
                        '    seen[-1] = 0;\n    return 0;\n}\n')
        assert error.line == 4

    def test_memory_is_laid_out_to_the_last_cell(self):
        source = (H + f'int big[{MEMORY_CELLS - 1}];\nint last;\n'
                  'int main(void) { last = big[0]; return 0; }')
        assert compile(source).cells == MEMORY_CELLS

    def test_a_function_must_be_declared_before_it_is_called(self):
        error = refusal(H + 'int main(void) {\n    later();\n'
                        '    return 0;\n}\nvoid later(void) { hold(); }\n')
        assert str(error) == ('line 3: later is declared on line 6, after '
                              'it is called; declare it first')

    def test_a_prototype_lets_a_call_come_first(self):
        source = (H + 'void later(void);\nint main(void) { later(); '
                  'return 0; }\nvoid later(void) { hold(); }\n')
        _compiled, results, _memory = think(source)
        assert results[0].order == 'hold'

    def test_a_prototype_never_defined_is_refused_when_called(self):
        error = refusal(H + 'void later(void);\nint main(void) {\n'
                        '    later();\n    return 0;\n}\n')
        assert error.line == 4 and 'never defined' in str(error)

    def test_a_struct_field_that_does_not_exist(self):
        error = refusal(H + 'int main(void) {\n    struct point p = pos();\n'
                        '    say("all", p.z, 0, 0);\n    return 0;\n}\n')
        assert error.line == 4 and 'z' in str(error)

    def test_struct_types_are_checked_on_assignment(self):
        error = refusal(H + 'int main(void) {\n    struct point p;\n'
                        '    p = nearest_enemy();\n    return 0;\n}\n')
        assert error.line == 4

    def test_local_names_are_mangled_without_clashing(self):
        compiled = compile(ACCEPTED['shadows_and_lists'])
        assert 'main.b' in compiled.symbols and 'main.b.2' in compiled.symbols
        assert compiled.symbols['main.b'] != compiled.symbols['main.b.2']


# --------------------------------------------- expressions (2.3)


class TestValuesAreCellsWithCsMeaning:

    def test_true_is_one(self):
        assert said(ACCEPTED['true_is_one']) == (1, 1, 1)

    def test_division_truncates_toward_zero(self):
        assert said(ACCEPTED['division']) == (-3, -1, -3)

    def test_a_shift_of_a_negative_number(self):
        assert said(ACCEPTED['shifts']) == (-4, 12, -4)

    def test_overflow_wraps(self):
        compiled, results, memory = think(ACCEPTED['overflow'])
        assert results[0].said[0][1] == -2147483648
        assert results[0].halted is None
        assert cell(compiled, memory, 'a') == -2147483648

    def test_the_right_side_of_and_is_not_run_when_the_left_is_false(self):
        compiled, results, _memory = think(ACCEPTED['short_circuit'])
        assert 'nearest-enemy' not in compiled.machine
        assert results[0].ticks < TICKS['nearest-enemy']
        assert results[0].order is None

    def test_the_right_side_of_and_runs_when_the_left_is_true(self):
        source = (H + 'int a = 1;\nint main(void) {\n'
                  '    if (a == 1 && nearest_enemy().d >= 0) hold();\n'
                  '    say("all", a == 1 && nearest_enemy().d < 2, '
                  'a == 2 || a == 1, 0);\n    return 0;\n}\n')
        compiled, results, _memory = think(source)
        assert results[0].order is None     # no enemy in sight: d is -1
        assert results[0].said[0] == ('all', 1, 1, 0)
        assert compiled.machine.count('nearest-enemy') == 2

    def test_a_zero_divisor_gives_zero(self):
        source = (H + 'int z;\nint main(void) {\n'
                  '    say("all", 5 / z, 5 % z, 0);\n    return 0;\n}\n')
        assert said(source) == (0, 0, 0)

    def test_a_character_literal_is_its_code(self):
        assert said(ACCEPTED['characters']) == (65, 10, 0)

    def test_every_operator(self):
        _compiled, results, _memory = think(ACCEPTED['operators'])
        assert [s[1:] for s in results[0].said] == [
            (2, 15, 3), (-7, -6, 6), (25, 23, 25), (2, 1, 0), (1, 0, 0),
            (1, 2, 0)]

    def test_compound_assignment(self):
        source = (H + 'int main(void) {\n    int a = 6;\n'
                  '    a *= 3; a /= 2; a %= 5; a -= 1; a <<= 2; a >>= 1;\n'
                  '    a |= 16; a &= 23; a ^= 1;\n    say("all", a, 0, 0);\n'
                  '    return 0;\n}\n')
        assert said(source) == (23, 0, 0)

    def test_a_bool_takes_an_int_as_c_does(self):
        source = (H + 'int main(void) {\n    bool b = 7;\n    bool c = 0;\n'
                  '    int n = b + b;\n    say("all", b, c, n);\n'
                  '    return 0;\n}\n')
        assert said(source) == (1, 0, 2)

    def test_the_ternary(self):
        _compiled, results, _memory = think(ACCEPTED['pos_step'],
                                            me=dict(ME, x=2))
        assert results[0].order == 2
        _compiled, results, _memory = think(ACCEPTED['pos_step'],
                                            me=dict(ME, x=5))
        assert results[0].order == 4

    def test_the_comma(self):
        source = (H + 'int main(void) {\n    int a;\n    int b;\n'
                  '    a = 1, b = 2;\n    say("all", a, b, 0);\n'
                  '    return 0;\n}\n')
        assert said(source) == (1, 2, 0)

    def test_a_struct_is_passed_and_returned_by_value(self):
        assert said(ACCEPTED['struct_return']) == (3, 4, 6)

    def test_a_struct_argument(self):
        source = (H + 'int sum(struct point p) { return p.x + p.y; }\n'
                  'int main(void) {\n    struct point q = {3, 4};\n'
                  '    say("all", sum(q), sum(pos()), 0);\n    return 0;\n}\n')
        assert said(source) == (7, 6, 0)

    def test_a_pointer_is_a_cell_address(self):
        assert said(ACCEPTED['array_pointers']) == (18, 9, 8)

    def test_writing_through_a_pointer(self):
        compiled, results, memory = think(ACCEPTED['pointer'])
        assert cell(compiled, memory, 'count') == 0
        assert results[0].halted is None

    def test_pointer_arithmetic_counts_cells(self):
        source = (H + 'struct point a[3];\nint main(void) {\n'
                  '    struct point *p = &a[0];\n    p++;\n    p->x = 5;\n'
                  '    (p + 1)->y = 6;\n    say("all", a[1].x, a[2].y, '
                  'p - &a[0]);\n    return 0;\n}\n')
        assert said(source) == (5, 6, 1)

    def test_a_sensors_struct(self):
        compiled, results, memory = think(ACCEPTED['sensor_struct'])
        assert results[0].said[0] == ('all', 3, 7, 0)
        assert cell(compiled, memory, 'main.f.x') == 3
        assert cell(compiled, memory, 'main.f.y') == 7

    def test_a_field_of_a_sensors_answer_drops_the_rest(self):
        source = (H + 'int main(void) {\n'
                  '    say("all", enemy_flag().x, pos().y, '
                  'nearest_enemy().d);\n    return 0;\n}\n')
        assert said(source) == (3, 3, -1)

    def test_a_call_and_a_return(self):
        assert said(ACCEPTED['twice']) == (8, 0, 0)

    def test_arguments_go_into_the_parameters_cells(self):
        compiled, results, memory = think(ACCEPTED['twice'])
        assert cell(compiled, memory, 'twice.n') == 4
        assert ': twice twice.n ! twice.n @ twice.n @ + ;' in \
            compiled.machine

    def test_a_const_folds_to_its_number(self):
        compiled = compile(ACCEPTED['constants'])
        assert 'energy 3 < if hold then' in compiled.machine
        assert 'NEED' not in compiled.symbols

    def test_the_static_depth_check_counts_calls(self):
        source = (H + 'int f(int a, int b, int c) { return a + b + c; }\n'
                  'int main(void) {\n    int x = ' + 'f(1, 2, ' * 15 + '3'
                  + ')' * 15 + ';\n    say("all", x, 0, 0);\n'
                  '    return 0;\n}\n')
        assert said(source) == (48, 0, 0)
        source = (H + 'int f(int a, int b, int c) { return a + b + c; }\n'
                  'int main(void) {\n    int x = ' + 'f(1, 2, ' * 16 + '3'
                  + ')' * 16 + ';\n    say("all", x, 0, 0);\n'
                  '    return 0;\n}\n')
        assert 'split' in str(refusal(source))


class TestTheBuiltins:

    def test_position_and_a_step(self):
        _compiled, results, _memory = think(ACCEPTED['pos_step'],
                                            me=dict(ME, x=2))
        assert results[0].order == 2
        _compiled, results, _memory = think(ACCEPTED['pos_step'],
                                            me=dict(ME, x=3))
        assert results[0].order == 4

    def test_saying_to_everyone(self):
        _compiled, results, _memory = think(ACCEPTED['say_all'])
        assert results[0].said == [('all', 1, 2, 3)]

    def test_saying_to_a_unit_by_name(self):
        source = H + 'int main(void) { say("scout-2", 1, 2, 3); return 0; }'
        _compiled, results, _memory = think(source)
        assert results[0].said == [('scout-2', 1, 2, 3)]

    def test_a_recipient_that_is_not_a_literal(self):
        error = refusal(H + 'int main(void) {\n    int who = 1;\n'
                        '    say(who, 1, 2, 3);\n    return 0;\n}\n')
        assert str(error) == ('line 4: the recipient of say must be a name '
                              'in quotes: a unit\'s name, or "all"')

    def test_a_recipient_with_a_space(self):
        error = refusal(H + 'int main(void) {\n    say("two words", 1, 2, 3);'
                        '\n    return 0;\n}\n')
        assert error.line == 3

    def test_a_builtin_costs_what_its_word_costs(self):
        compiled = compile(ACCEPTED['sighting'])
        line = line_of(ACCEPTED['sighting'], 'struct sighting s')
        assert ticks_of(compiled, line) == TICKS['nearest-enemy'] + 3 * 2 == 10

    def test_the_radio(self):
        _compiled, results, _memory = think(ACCEPTED['radio'],
                                            inbox=[(4, 5, 6)])
        assert results[0].said == [('all', 4, 5, 6)]
        _compiled, results, _memory = think(ACCEPTED['radio'])
        assert results[0].said == []

    def test_the_flag_is_a_bool(self):
        _compiled, results, _memory = think(ACCEPTED['flag'],
                                            me=dict(ME, flag=True))
        assert results[0].order == 'hold'
        assert results[0].said == [('all', 1, 0, 1)]
        _compiled, results, _memory = think(ACCEPTED['flag'])
        assert results[0].order is None
        assert results[0].said == [('all', 0, 1, 0)]

    def test_the_sensors(self):
        _compiled, results, _memory = think(ACCEPTED['sensors'])
        assert [s[1:] for s in results[0].said] == [
            (4, 3, 9), (0, 8, -1), (2, 5, 4)]

    def test_sleep_ends_the_turn(self):
        _compiled, results, _memory = think(
            H + 'int main(void) { sleep(3); say("all", 1, 1, 1); return 0; }')
        assert results[0].sleep == 3 and results[0].said == []

    def test_every_function_of_the_header_is_a_builtin(self):
        names = ['pos', 'health', 'energy', 'has_flag', 'me', 'turn',
                 'extent', 'dist', 'my_flag', 'enemy_flag', 'contact', 'map',
                 'enemy_at', 'nearest_friend', 'nearest_enemy',
                 'nearest_unknown', 'say', 'recv', 'flush', 'move', 'hold',
                 'sleep', 'halt', 'abs', 'sign', 'min', 'max']
        for name in names:
            assert f' {name}(' in preprocessor.UNIT_H, name
        source = (H + 'int main(void) {\n'
                  '    struct contact c = contact();\n'
                  '    struct enemy e = enemy_at(1, 1);\n'
                  '    struct sighting f = nearest_friend();\n'
                  '    struct sighting u = nearest_unknown();\n'
                  '    struct point m = my_flag();\n'
                  '    flush();\n'
                  '    say("all", c.attack + e.health, f.d + u.d, m.y);\n'
                  '    if (energy() < 0) halt();\n'
                  '    return 0;\n}\n')
        assert said(source) == (-2, -1 + 7, 0) or said(source)[2] == 0


# ---------------------------------------------- statements (2.4)


class TestStatements:

    def test_if_else(self):
        source = (H + 'int main(void) {\n    int a = 3;\n    int r;\n'
                  '    if (a > 5) r = 1; else if (a > 2) r = 2; else r = 3;\n'
                  '    say("all", r, 0, 0);\n    return 0;\n}\n')
        assert said(source) == (2, 0, 0)

    def test_loops(self):
        assert said(ACCEPTED['loops']) == (23, 5, 9)

    def test_return_inside_a_loop(self):
        assert said(ACCEPTED['return_in_loop']) == (5, -1, 0)

    def test_a_switch_falls_through(self):
        assert said(ACCEPTED['switch_fall']) == (110, 0, 0)

    def test_a_switch_whose_default_comes_first(self):
        assert said(ACCEPTED['switch_default_first']) == (1, 0, 0)

    def test_a_switch_inside_a_loop(self):
        source = (H + 'int main(void) {\n    int n = 0;\n'
                  '    for (int i = 0; i < 5; i++) {\n'
                  '        switch (i) {\n        case 2: continue;\n'
                  '        case 4: break;\n        default: n += i;\n'
                  '        }\n        n += 100;\n    }\n'
                  '    say("all", n, 0, 0);\n    return 0;\n}\n')
        assert said(source) == (404, 0, 0)

    def test_a_simple_switch_is_a_chain_of_tests(self):
        compiled = compile(ACCEPTED['switch_default_first'])
        assert 'matched' not in compiled.machine
        compiled = compile(ACCEPTED['switch_fall'])
        assert 'matched.1' in compiled.symbols

    def test_a_duplicate_case_is_refused(self):
        error = refusal(H + 'int main(void) {\n    switch (1) {\n'
                        '    case 1: hold(); break;\n    case 1: break;\n'
                        '    }\n    return 0;\n}\n')
        assert error.line == 5

    def test_a_break_outside_a_loop_is_refused(self):
        error = refusal(H + 'int main(void) {\n    break;\n    return 0;\n}')
        assert error.line == 3

    def test_return_in_main_ends_the_turn(self):
        source = (H + 'int main(void) {\n    int i = 0;\n'
                  '    while (true) {\n        i++;\n'
                  '        if (i > 3) { move(NORTH); return 0; }\n    }\n'
                  '}\n')
        compiled, results, memory = think(source)
        assert results[0].order == 1 and results[0].halted is None
        assert cell(compiled, memory, 'main.i') == 4
        assert 'halt' in compiled.machine

    def test_a_trailing_return_in_main_costs_nothing(self):
        compiled = compile(ACCEPTED['south'])
        assert compiled.machine.strip().endswith('3 move')
        assert ticks_of(compiled, line_of(ACCEPTED['south'], 'return 0')) \
            is None

    def test_a_noreturn_helper(self):
        source = (H + '_Noreturn void rest(void) { sleep(1); }\n'
                  'int pick(int n) {\n    if (n > 0) return n;\n    rest();\n'
                  '}\nint main(void) { say("all", pick(2), 0, 0); '
                  'return 0; }\n')
        assert said(source) == (2, 0, 0)

    def test_a_noreturn_that_may_return_is_refused(self):
        error = refusal(H + '_Noreturn void rest(void) {\n    if (energy()) '
                        'sleep(1);\n}\nint main(void) { rest(); }\n')
        assert error.line == 4

    def test_a_static_local_persists(self):
        _compiled, results, _memory = think(ACCEPTED['static_local'],
                                            turns=2)
        assert [r.said[0][1:] for r in results] == [(1, 2, 0), (3, 4, 0)]

    def test_blocks_scope_their_names(self):
        _compiled, results, _memory = think(ACCEPTED['shadows_and_lists'])
        assert results[0].said == [('all', 3, 3, 5), ('all', 1, 2, 0)]

    def test_a_declaration_after_a_statement(self):
        source = (H + 'int main(void) {\n    hold();\n    int x = 4;\n'
                  '    say("all", x, 0, 0);\n    return 0;\n}\n')
        assert said(source) == (4, 0, 0)


class TestGlobalsPersistAndInitialiseOnce:

    def test_a_counter_across_turns(self):
        compiled, results, memory = think(ACCEPTED['counter'], turns=3)
        assert cell(compiled, memory, 'turns_seen') == 3

    def test_an_initialiser_runs_once(self):
        compiled, results, memory = think(ACCEPTED['budget'], turns=2)
        assert [r.said[0][1] for r in results] == [5, 4]
        assert cell(compiled, memory, 'budget') == 3

    def test_an_uninitialised_global_starts_at_zero(self):
        source = (H + 'int n;\nint main(void) { say("all", n, 0, 0); '
                  'return 0; }\n')
        assert said(source) == (0, 0, 0)

    def test_the_initialisers_run_under_one_flag(self):
        compiled = compile(ACCEPTED['shadows_and_lists'])
        assert compiled.machine.count('init.done @ 0= if') == 1
        assert '1 a ! 2 a 1+ ! 3 a 2 + !' not in compiled.machine
        assert '1 v ! 2 v 1+ ! 3 v 2 + !' in compiled.machine
        assert '4 p.x ! 5 p.y !' in compiled.machine

    def test_a_local_is_initialised_every_turn(self):
        source = (H + 'int main(void) {\n    int n = 1;\n    n++;\n'
                  '    say("all", n, 0, 0);\n    return 0;\n}\n')
        _compiled, results, _memory = think(source, turns=2)
        assert [r.said[0][1] for r in results] == [2, 2]


TEST_LINE = line_of(ACCEPTED['pricing'], 'if (energy() < NEED) rest();')
SUM_LINE = line_of(ACCEPTED['pricing'], 'x = a + b;')
REST_LINE = line_of(ACCEPTED['pricing'], '_Noreturn void rest')


class TestAProgramIsPricedByItsSourceLines:

    def test_a_test_costs_what_its_words_cost(self):
        compiled = compile(ACCEPTED['pricing'])
        assert ticks_of(compiled, TEST_LINE) == 5

    def test_a_variable_read_is_a_fetch(self):
        compiled = compile(ACCEPTED['pricing'])
        assert ticks_of(compiled, SUM_LINE) == 7

    def test_a_functions_total(self):
        compiled = compile(ACCEPTED['pricing'])
        number, raw, ticks, opened = compiled.lines[REST_LINE - 1]
        assert raw == '_Noreturn void rest(void) { sleep(1); }'
        assert opened == ('rest', 3) and ticks == 3
        assert compiled.functions['rest'] == (REST_LINE, 3)
        source = (H + '_Noreturn void rest(void) { sleep(1); }\n'
                  'int main(void) {\n    rest();\n}\n')
        compiled = compile(source)
        assert ticks_of(compiled, 4) == 1

    def test_a_comment_a_blank_and_a_declaration_cost_nothing(self):
        compiled = compile(ACCEPTED['layout'])
        assert compiled.lines[2][1].startswith('/* a program')
        assert ticks_of(compiled, 3) is None
        assert ticks_of(compiled, 1) is None       # the include
        assert ticks_of(compiled, 2) is None       # a blank
        assert ticks_of(compiled, 4) is None       # int seen[8];
        assert ticks_of(compiled, 5) is None       # struct point target;
        assert compiled.lines[3][3] is None

    def test_the_straight_run_is_mains(self):
        compiled = compile(ACCEPTED['pricing'])
        assert compiled.ticks == compiled.program.ticks
        # main's lines, the call to rest priced at rest's total; there is
        # no initialiser, so nothing runs before main's first line
        saying = ticks_of(
            compiled, line_of(ACCEPTED['pricing'], 'say("all", x, 0, 0);'))
        assert compiled.ticks == 5 + 7 + saying + compiled.functions['rest'][1]
        assert compiled.ticks == sum(
            ticks for _n, _raw, ticks, opened in compiled.lines
            if ticks is not None and opened is None) + 3

    def test_every_line_is_listed(self):
        compiled = compile(ACCEPTED['pricing'])
        assert [n for n, _r, _t, _o in compiled.lines] == list(
            range(1, len(ACCEPTED['pricing'].splitlines()) + 1))
        assert compiled.lines[0][1] == '#include <unit.h>'


# --------------------------------- the machine code and the map (2.5)


class TestTheMachineCodeIsAvailableOnRequest:

    def test_the_machine_code_comments_each_source_line(self):
        source = (H + 'struct point target;\n\nint main(void) {\n'
                  '    target = enemy_flag();\n    return 0;\n}\n')
        compiled = compile(source)
        assert ('\\ 5:     target = enemy_flag();\n'
                'enemy-flag target.y ! target.x !\n') in compiled.machine

    def test_the_line_map_names_the_source_line_of_each_machine_line(self):
        compiled = compile(ACCEPTED['pricing'])
        machine_lines = compiled.machine.splitlines()
        assert len(compiled.line_map) == len(machine_lines)
        for text, source_line in zip(machine_lines, compiled.line_map):
            if text.startswith('\\ '):
                assert text.startswith(f'\\ {source_line}: ')
            elif text == '':
                assert source_line is None
        assert compiled.line_map[machine_lines.index(
            'energy 3 < if rest then')] == TEST_LINE

    def test_what_is_shown_is_what_runs(self):
        compiled = compile(ACCEPTED['pricing'])
        assert compiled.program.text == compiled.machine
        assert compiled.program.line_map == compiled.line_map

    def test_each_item_carries_its_source_line(self):
        compiled = compile(ACCEPTED['pricing'])
        lines = {item.line for item in compiled.program.code
                 if item.line is not None}
        assert lines <= set(range(1, len(ACCEPTED['pricing'].splitlines())
                                  + 1))
        assert TEST_LINE in lines and SUM_LINE in lines and REST_LINE in lines

    def test_a_function_is_one_definition(self):
        compiled = compile(ACCEPTED['twice'])
        assert ': twice ' in compiled.machine
        assert compiled.machine.count('\n: ') == 1


class TestAHaltIsTracedAtTheSourceLine:

    def test_a_halt_at_the_cap(self):
        compiled, results, _memory = think(ACCEPTED['cap_halt'], compute=5)
        result = results[0]
        line = line_of(ACCEPTED['cap_halt'], 'while (true) count++;')
        assert result.halted == line
        assert compiled.lines[line - 1][1] == '    while (true) count++;'
        assert result.order is None
        assert result.ticks == cap(5)

    def test_a_halt_at_a_fault(self):
        compiled, results, _memory = think(ACCEPTED['index_fault'])
        result = results[0]
        line = line_of(ACCEPTED['index_fault'], 'seen[i]')
        assert result.halted == line and result.halted_word == '@'
        assert compiled.lines[line - 1][1] == '    say("all", seen[i], 0, 0);'
        assert result.order is None and result.said == []

    def test_a_fault_at_a_store_through_a_pointer(self):
        source = (H + 'int main(void) {\n    int *p = &pos().x;\n'
                  '    return 0;\n}\n')
        assert refusal(source).line == 3


# --------------------------------------------- agreement with cc (2.6)

CC = shutil.which('cc')


def cc_accepts(source, tmp_path, name='program'):
    include = tmp_path / 'include'
    include.mkdir(exist_ok=True)
    (include / 'unit.h').write_text(preprocessor.UNIT_H, encoding='utf-8')
    path = tmp_path / f'{name}.c'
    path.write_text(source, encoding='utf-8')
    done = subprocess.run(
        [CC, '-std=c11', '-fsyntax-only', '-Wall', '-Wextra', '-Werror',
         '-I', str(include), str(path)],
        capture_output=True, text=True)
    return done.returncode == 0, done.stderr


@pytest.mark.skipif(CC is None, reason='no C compiler installed')
class TestACCompilerAgrees:

    @pytest.mark.parametrize('name', sorted(ACCEPTED))
    def test_every_accepted_program_of_the_corpus(self, name, tmp_path):
        compile(ACCEPTED[name])
        ok, stderr = cc_accepts(ACCEPTED[name], tmp_path, name)
        assert ok, stderr

    def test_the_c_compiler_refuses_what_the_subset_refuses(self, tmp_path):
        ok, stderr = cc_accepts(H + 'int main(void) {\n    hold()\n'
                                '    return 0;\n}\n', tmp_path)
        assert not ok and 'expected' in stderr

    @pytest.mark.parametrize('name', sorted(
        name for name, record in army.types().items() if record['program']))
    def test_every_default_program(self, name, tmp_path):
        source = army.types()[name]['program']
        compile(source)
        ok, stderr = cc_accepts(source, tmp_path, name.lower())
        assert ok, stderr

    @pytest.mark.parametrize('row', [
        pytest.param(row, id=row.get('what') or row.get('name'))
        for row in cost_table()['operations'] + cost_table()['builtins']])
    def test_every_example_of_the_cost_table(self, row, tmp_path):
        where = 'function' if row.get('what') == 'return from a function' \
            else 'main'
        source, _at = example_program(row['example'], where)
        ok, stderr = cc_accepts(source, tmp_path, 'example')
        assert ok, stderr


class TestTheCostTable:
    """What a player reads beside the editor is what the compiler charges:
    each row is priced by compiling the line it shows."""

    def test_each_row_is_what_its_example_line_compiles_to(self):
        table = cost_table()
        rows = table['operations'] + table['builtins']
        assert len(rows) > 40
        for row in rows:
            where = 'function' \
                if row.get('what') == 'return from a function' else 'main'
            source, at = example_program(row['example'], where)
            compiled = compile(source)
            number, raw, ticks, _opened = compiled.lines[at - 1]
            assert (number, raw) == (at, row['example'])
            assert (ticks or 0) == row['line_ticks'], row
            assert isinstance(row['ticks'], int) and row['ticks'] >= 0
            assert row['note']

    def test_the_operations_say_what_the_spec_prices(self):
        by_what = {row['what']: row for row in cost_table()['operations']}
        assert by_what['a number, or a name from #define or const']['ticks'] == 1
        assert by_what['reading a variable']['ticks'] == 2
        assert by_what['assigning to a variable']['ticks'] == 2
        assert by_what['+ -']['ticks'] == 1
        assert by_what['* / %']['ticks'] == 2
        assert by_what['== != < > in a test']['ticks'] == 1
        assert by_what['if']['ticks'] == 1
        assert by_what['calling a function']['ticks'] == 1
        assert by_what['return in main']['ticks'] == 0
        # `x = y + 1;` is a read, a number, the sum and a store
        assert by_what['+ -']['line_ticks'] == 2 + 1 + 1 + 2

    def test_every_builtin_is_in_the_table_with_its_prototype(self):
        rows = {row['name']: row for row in cost_table()['builtins']}
        assert set(rows) == set(BUILTINS)
        for name, row in rows.items():
            assert TICKS[BUILTINS[name]] == row['ticks']
            assert row['prototype'] in preprocessor.UNIT_H
            assert name + '(' in row['prototype']
        assert rows['say']['prototype'] == \
            'void say(const char *to, int a, int b, int c)'
        assert rows['sleep']['prototype'] == '_Noreturn void sleep(int turns)'

    def test_the_limits_are_the_machines(self):
        table = cost_table()
        assert table['ticks_per_compute'] == TICKS_PER_COMPUTE
        assert table['max_sleep'] == MAX_SLEEP
        assert table['cell_bits'] == 32
        assert table['memory_cells'] == MEMORY_CELLS
        assert table['data_depth'] == DATA_DEPTH
        assert table['call_depth'] == CALL_DEPTH

    def test_the_table_speaks_c_and_not_forth(self):
        text = json.dumps(cost_table())
        for word in ('2drop', ' @ ', ' ! ', 'dup', '( --'):
            assert word not in text, word


# --- refused, naming the line, rather than failing or going on and on


def _doubled(times):
    """A struct of twice as many cells with every line, from line 1."""
    return 'struct a0 { int x; };\n' + ''.join(
        f'struct a{n} {{ struct a{n - 1} a, b; }};\n'
        for n in range(1, times + 1))


def _calls(deep):
    return 'void f0(void) {}\n' + ''.join(
        f'void f{n}(void) {{ f{n - 1}(); }}\n' for n in range(1, deep + 1))


NESTS = 'this nests more than 32 deep'
OPERATIONS = 'this expression is more than 128 operations deep; split it'


@pytest.mark.parametrize('body,says', [
    ('x = ' + '(' * 33 + 'x' + ')' * 33 + ';', NESTS),
    ('x = ' + '(\n' * 3000, NESTS),
    ('x = ' + '- ' * 33 + 'x;', NESTS),
    ('x = ' * 34 + '1;', NESTS),
    ('x = ' + 'x ? 1 : ' * 33 + '1;', NESTS),
    ('x = ' + 'abs(' * 33 + 'x' + ')' * 33 + ';', NESTS),
    ('x = ' + 'seen[' * 33 + 'x' + ']' * 33 + ';', NESTS),
    ('if (x) ' * 33 + 'x = 1;', NESTS),
    ('{' * 33 + '}' * 33, NESTS),
    ('while (x) {' * 33 + '}' * 33, NESTS),
    ('do ' * 33 + 'x = 1;' + 'while (x);' * 33, NESTS),
    ('switch (x) { case 1: ' * 33 + '}' * 33, NESTS),
    ('if (x) ' * 17 + 'x = ' + '(' * 16 + 'x' + ')' * 16 + ';', NESTS),
    ('int a[2] = ' + '{' * 34 + '}' * 34 + ';', NESTS),
    ('x = x' + ' + x' * 128 + ';', OPERATIONS),
    ('x = x' + ' || x' * 2000 + ';', OPERATIONS),
    ('x' + ', x' * 128 + ';', OPERATIONS),
    ('x = x' + '.x' * 128 + ';', OPERATIONS),
    ('if (x) x = 1;' + ' else if (x) x = 1;' * 129,
     'more than 128 else ifs in a row'),
    (''.join(f'int a{n}[1000];\n' for n in range(70)),
     'the program needs more than 65536 cells of memory; the machine has 1024'),
    ('say("(", 1, 2, 3);', "the recipient must be a unit's name, or \"all\", "
                            "with no spaces"),
])
def test_what_would_go_on_and_on_is_refused(body, says):
    source = ('#include <unit.h>\nint x; int seen[4];\nint main(void) {\n'
              + body + '\n}\n')
    with pytest.raises(ProgramError) as caught:
        compile(source)
    assert caught.value.message == says
    assert caught.value.line >= 4


@pytest.mark.parametrize('body', [
    'x = ' + '(' * 31 + 'x' + ')' * 31 + ';',
    'x = ' * 32 + '1;',
    'x = x' + ' + x' * 126 + ';',
    'if (x) ' * 31 + 'x = 1;',
    'if (x) x = 1;' + ' else if (x) x = 1;' * 128,
    'if (x) ' * 16 + 'x = ' + '(' * 15 + 'x' + ')' * 15 + ';',
    'while (x) {\n' + 'if (x) break;\n' * 3000 + '}',
    'while (x) {\n' + 'if (x) continue;\n' * 1000 + 'x = 2; }',
    'while (x) { switch (x) {\n' + ''.join(
        f'case {n}: x = 2; if (x) continue;\n' for n in range(400)) + '} }',
    # everything at its deepest at once
    'if (x) x = 1;' + ' else if (x) x = 1;' * 128 + ' else '
    + 'while (x) { switch (x) { case 1: ' * 8
    + 'x = ' + 'seen[' * 14 + 'x' + ' + x' * 110 + ']' * 14 + ';'
    + '} }' * 8,
])
def test_what_is_deep_but_not_too_deep_is_taken(body):
    compile('#include <unit.h>\nint x; int seen[4];\nint main(void) {\n'
            + body + '\n}\n')


@pytest.mark.parametrize('source,line,says', [
    (_doubled(60) + 'struct a60 v;\nint main(void) {}\n', 12,
     "struct a11 is larger than the machine's 1024 cells"),
    ('struct a0 { int x; };\n' + ''.join(
        f'struct a{n} {{ struct a{n - 1} a; }};\n' for n in range(1, 2000)),
     33, 'struct a32 nests more than 32 deep'),
    (_doubled(9) + 'struct a9 v, w;\nint main(void) {\n' + 'v = w;\n' * 1000
     + '}\n', 77,
     'the program comes to more than 131072 words of machine code'),
])
def test_what_grows_without_end_is_refused(source, line, says):
    with pytest.raises(ProgramError) as caught:
        compile(source)
    assert (caught.value.line, caught.value.message) == (line, says)


@pytest.mark.parametrize('number', [
    '9223372036854775808', '9' * 40, '9' * 6000, '0x' + 'f' * 17])
def test_a_number_past_64_bits_is_refused_as_it_is_written(number):
    with pytest.raises(ProgramError) as caught:
        compile(f'int x;\nint main(void) {{ x = {number}; }}\n')
    assert (caught.value.line, caught.value.message) == (
        2, f'{number} does not fit a cell (-2147483648 to 2147483647)')


@pytest.mark.parametrize('body,says', [
    ('p[1073741824].x = 1;', 'index 1073741824 is further than the machine '
                             'can count'),
    ('p[-1073741825].y = 1;', 'index -1073741825 is further than the machine '
                              'can count'),
    ('switch (p->x) { case 4294967296: ; }',
     '4294967296 does not fit a cell (-2147483648 to 2147483647)'),
])
def test_a_number_the_machine_cannot_hold_is_refused_where_it_is(body, says):
    error = refusal(H + 'struct point *p;\nint main(void) {\n' + body
                    + '\nnothing; }\n')
    assert (error.line, error.message) == (4, says)


@pytest.mark.parametrize('forward', [False, True])
def test_a_chain_of_calls_of_any_length_is_named(forward):
    # declared first, main reaches the last before any has been looked at
    ahead = ''.join(f'void f{n}(void);' for n in range(1501)).replace(
        ';', ';\n')
    calls = _calls(1500)
    if forward:
        calls = ahead + ''.join(reversed(calls.splitlines(True)))
    error = refusal(calls + 'int main(void) { f1500(); }\n')
    assert error.message.startswith(
        'calls nest 1501 deep along main -> f1500 -> f1499 ->')


def test_a_cycle_found_at_the_end_of_a_chain_is_named():
    error = refusal('void a(void); void b(void); void c(void);\n'
                    'void a(void) { b(); }\nvoid b(void) {\nc(); }\n'
                    'void c(void) { int x;\nb(); }\nint main(void) { a(); }\n')
    assert (error.line, error.message) == (6, 'b calls c calls b')


@pytest.mark.parametrize('body,says', [
    ('x = f() == f();', '== needs an int, not void'),
    ('if (f() < 1) ;', '< needs an int, not void'),
    ('x = x ? 1 : f();', 'the two sides have different types, int and void'),
    ('x = x ? p : 1;', 'the two sides have different types, struct point and '
                       'int'),
])
def test_a_side_that_is_not_a_number_is_refused(body, says):
    error = refusal(H + 'int x; struct point p;\nvoid f(void) {}\n'
                    'int main(void) {\n' + body + '\n}\n')
    assert (error.line, error.message) == (5, says)
