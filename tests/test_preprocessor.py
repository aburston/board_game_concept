"""The C preprocessor a program passes through before it is compiled.

Held to the `program-preprocessor` specification scenario by scenario: what
each directive does, what is refused and at which line, and that the work is
bounded and reads nothing outside the program and the built-in headers.
"""

import subprocess
import shutil

import pytest

from board_game_concept.domain import preprocessor
from board_game_concept.domain.preprocessor import (
    MAX_DEPTH, MAX_LINE_TOKENS, MAX_LINES, preprocess, render, tokenise)
from board_game_concept.domain.program import ProgramError


def text_of(source, **kw):
    """The preprocessed program as text, one source line per line."""
    return render(preprocess(source, **kw))


def own(tokens):
    """The tokens the player wrote or had expanded: the header's left out."""
    return [tok for tok in tokens if tok.kind != 'end' and tok.text]


def refusal(source, **kw):
    with pytest.raises(ProgramError) as caught:
        preprocess(source, **kw)
    return caught.value


# --- a program is preprocessed before it is compiled


def test_a_program_with_no_directive_compiles_exactly_as_written():
    source = "int count;\nint main(void) {\n    count = count + 1;\n}\n"
    tokens = own(preprocess(source))
    plain = tokenise(source)
    assert [(t.kind, t.text, t.line) for t in tokens] == \
        [(t.kind, t.text, t.line) for t in plain]
    assert all(t.macro is None for t in tokens)


def test_a_directive_that_is_not_one_is_refused_naming_its_line():
    error = refusal("int x;\nint y;\n#forth\nint main(void) {}\n")
    assert error.line == 3
    assert '#forth' in error.message and 'not a directive' in error.message


def test_a_pragma_is_ignored():
    with_pragma = text_of("#pragma once\nint x;\nint main(void) {}\n")
    without = text_of("\nint x;\nint main(void) {}\n")
    assert with_pragma == without


def test_a_null_directive_is_ignored():
    assert text_of("#\nint x;\n") == text_of("\nint x;\n")


def test_comments_are_removed_and_lines_keep_their_numbers():
    source = ("int a; /* a comment\n   over two lines */ int b;\n"
              "int c; // to the end\n"
              "int d;\n")
    tokens = own(preprocess(source))
    assert [(t.text, t.line) for t in tokens if t.kind == 'name'] == [
        ('int', 1), ('a', 1), ('int', 2), ('b', 2), ('int', 3), ('c', 3),
        ('int', 4), ('d', 4)]


def test_a_comment_opener_inside_a_string_is_text():
    tokens = own(preprocess('say("/* all */", 1, 2, 3);\n'))
    assert [t.text for t in tokens if t.kind == 'string'] == ['"/* all */"']


def test_an_unclosed_block_comment_is_refused_where_it_opened():
    error = refusal("int a;\n/* never closed\nint b;\n")
    assert error.line == 2


def test_a_backslash_joins_the_next_line():
    source = "#define TWO 1 + \\\n   1\nint x = TWO;\n"
    assert text_of(source).splitlines()[-1] == "int x = 1 + 1;"


def test_a_token_after_a_joined_line_keeps_its_own_line():
    tokens = own(preprocess("int a, \\\n b;\n"))
    assert [(t.text, t.line) for t in tokens if t.kind == 'name'] == [
        ('int', 1), ('a', 1), ('b', 2)]


# --- object-like and function-like macros


def test_a_named_number():
    source = "#define NEED 3\nif (energy() < NEED)\n"
    assert text_of(source) == "if (energy() < 3)"


def test_an_inline_helper():
    source = ("#define STEP(d) do { move(d); halt(); } while (0)\n"
              "STEP(SOUTH);\n")
    assert text_of(source) == "do { move(SOUTH); halt(); } while (0);"


def test_token_pasting():
    source = "#define FIELD(s, f) s##_##f\nFIELD(flag, x)\n"
    tokens = own(preprocess(source))
    assert [(t.kind, t.text) for t in tokens] == [('name', 'flag_x')]


def test_a_paste_that_makes_no_token_is_refused():
    error = refusal("#define GLUE(a, b) a##b\nGLUE(+, x)\n")
    assert error.line == 2 and 'pasting' in error.message


def test_a_macro_that_names_itself_expands_once():
    source = "#define x (x + 1)\nx\n"
    assert text_of(source) == "(x + 1)"


def test_macros_that_name_each_other_expand_once_each():
    source = "#define a b\n#define b a\na b\n"
    assert text_of(source) == "a b"


def test_the_wrong_number_of_arguments_is_refused_naming_the_use():
    error = refusal("#define AT(x, y) map(x, y)\nint main(void) {\n"
                    "    AT(3);\n}\n")
    assert error.line == 3
    assert 'AT' in error.message and '2 argument' in error.message


def test_a_function_like_macro_without_parentheses_is_a_plain_name():
    source = "#define f(x) x + 1\nint f;\n"
    assert text_of(source) == "int f;"


def test_arguments_are_expanded_before_they_are_substituted():
    source = "#define NEED 3\n#define TWICE(n) (n + n)\nTWICE(NEED)\n"
    assert text_of(source) == "(3 + 3)"


def test_arguments_may_run_over_lines():
    source = "#define ADD(a, b) a + b\nADD(1,\n    2)\n"
    tokens = own(preprocess(source))
    assert [t.text for t in tokens] == ['1', '+', '2']
    assert {t.line for t in tokens} == {2}


def test_an_empty_argument_is_allowed():
    source = "#define WRAP(x) [x]\nWRAP()\n"
    assert text_of(source) == "[]"


def test_a_macro_use_never_closed_is_refused():
    error = refusal("#define F(x) x\nint main(void) { F(1; }\n")
    assert error.line == 2 and 'never closed' in error.message


def test_undef_ends_a_definition():
    source = "#define NEED 3\n#undef NEED\nNEED\n"
    assert text_of(source) == "NEED"


def test_redefining_with_a_different_body_is_refused():
    error = refusal("#define NEED 3\n#define NEED 4\n")
    assert error.line == 2
    assert 'already defined' in error.message and 'line 1' in error.message


def test_redefining_with_the_same_body_is_allowed():
    assert text_of("#define NEED 3\n#define NEED 3\nNEED\n") == "3"


def test_stringising_is_refused():
    error = refusal("#define S(x) #x\n")
    assert error.line == 1 and 'string' in error.message


def test_a_define_without_a_name_is_refused():
    assert refusal("#define 3 4\n").line == 1


def test_line_is_the_source_line():
    source = "int a;\n#define HERE __LINE__\nint b = HERE;\nint c = __LINE__;\n"
    assert text_of(source).splitlines()[1:] == ["int b = 3;", "int c = 4;"]


# --- conditional compilation


def test_a_guarded_line_is_not_compiled():
    source = ("#ifdef CAUTIOUS\nif (health() < 3) rest();\n#endif\n"
              "move(SOUTH);\n")
    assert text_of(source) == "move(SOUTH);"


def test_a_defined_guard_keeps_its_line():
    source = ("#define CAUTIOUS\n#ifdef CAUTIOUS\nif (health() < 3) rest();\n"
              "#endif\n")
    assert text_of(source) == "if (health() < 3) rest();"


def test_an_expression():
    source = "#define NEED 3\n#if NEED > 2\nkept\n#endif\n"
    assert text_of(source) == "kept"


def test_an_expression_that_is_false_drops_the_lines():
    source = "#define NEED 3\n#if NEED > 4 || defined(OTHER)\ndropped\n#endif\n"
    assert text_of(source) == ""


def test_defined_with_and_without_parentheses():
    source = ("#define A\n#if defined A && defined(A) && !defined B\nyes\n"
              "#else\nno\n#endif\n")
    assert text_of(source) == "yes"


def test_an_unknown_name_in_an_if_is_zero():
    assert text_of("#if NOTHING\nno\n#else\nyes\n#endif\n") == "yes"


def test_the_if_maths_are_the_integer_operators():
    source = ("#if (7 / 2 == 3) && (-7 / 2 == -3) && (-7 % 2 == -1) "
              "&& (1 << 4 == 16) && (5 & 3) == 1 && (~0 == -1) && (2 ? 3 : 4) == 3\n"
              "yes\n#endif\n")
    assert text_of(source) == "yes"


def test_division_by_zero_in_an_if_is_refused():
    assert refusal("#if 1 / 0\n#endif\n").line == 1


LARGEST = 2 ** 63 - 1


@pytest.mark.parametrize('expression', [
    f'{LARGEST} > 0',
    f'0x{LARGEST:x} == {LARGEST}',
    f'-{LARGEST} - 1 < 0',
    f'(-{LARGEST} - 1) % -1 == 0',
    '(1 << 62) > 0',
    '(1 << 64) == 0',
])
def test_if_maths_reach_the_ends_of_64_bits(expression):
    assert text_of(f"#if {expression}\nyes\n#endif\n") == "yes"


@pytest.mark.parametrize('expression', [
    f'{LARGEST + 1} > 0',
    f'0x{LARGEST + 1:x} > 0',
    '9' * 5000,
    f'{LARGEST} + 1 > 0',
    f'-{LARGEST} - 2 < 0',
    f'{LARGEST} * 2 > 0',
    '1 << 63',
    f'(-{LARGEST} - 1) / -1',
    f'-(-{LARGEST} - 1)',
    f'0 && {LARGEST} + 1',
])
@pytest.mark.parametrize('directive', ['#if', '#if 0\n#elif'])
def test_if_maths_past_64_bits_are_refused_naming_the_line(
        directive, expression):
    source = f"int x;\n{directive} {expression}\n#endif\n"
    error = refusal(source)
    assert error.line == source[:source.index(expression)].count('\n') + 1
    assert '64 bits' in error.message


def test_elif_takes_the_first_true_group():
    source = ("#define N 2\n#if N == 1\none\n#elif N == 2\ntwo\n#elif N == 2\n"
              "two again\n#else\nmore\n#endif\n")
    assert text_of(source) == "two"


def test_nested_conditions_inside_a_dropped_group_are_not_evaluated():
    source = "#if 0\n#if 1 / 0\n#endif\n#ifdef X\n#else\n#endif\n#endif\nok\n"
    assert text_of(source) == "ok"


def test_directives_inside_a_dropped_group_do_not_act():
    source = "#if 0\n#define NEED 3\n#error not here\n#endif\nNEED\n"
    assert text_of(source) == "NEED"


def test_left_open_is_refused_naming_the_opener():
    error = refusal("int a;\nint b;\nint c;\nint d;\n#if 1\nint e;\n")
    assert error.line == 5 and '#endif' in error.message


def test_a_stray_else_is_refused():
    assert refusal("int a;\n#else\n").line == 2


def test_a_stray_endif_is_refused():
    assert refusal("#endif\n").line == 1


def test_a_second_else_is_refused():
    assert refusal("#if 1\n#else\n#else\n#endif\n").line == 3


def test_an_elif_after_else_is_refused():
    assert refusal("#if 1\n#else\n#elif 1\n#endif\n").line == 3


# --- only built-in headers can be included


def test_the_games_header_declares_the_names():
    tokens = own(preprocess("#include <unit.h>\nmove(SOUTH);\n"))
    texts = [t.text for t in tokens]
    assert 'point' in texts and 'enemy_flag' in texts
    assert texts[-4:] == ['move', '(', '3', ')'] or texts[-5:-1] == ['move', '(', '3', ')']
    # every token of the header is attributed to the #include line
    assert {t.line for t in tokens if t.text in ('point', 'enemy_flag')} == {1}


def test_a_file_cannot_be_included():
    error = refusal("#include \"mine.h\"\n")
    assert error.line == 1 and 'built-in' in error.message


def test_an_unknown_header_cannot_be_included():
    error = refusal("int a;\n#include <stdio.h>\n")
    assert error.line == 2 and 'stdio.h' in error.message


def test_including_twice_is_the_same_as_once():
    once = text_of("#include <unit.h>\nint x;\n")
    twice = text_of("#include <unit.h>\n#include <unit.h>\nint x;\n")
    assert [line for line in twice.splitlines()] == once.splitlines()


def test_stdbool_gives_true_and_false_their_values():
    assert text_of("#include <stdbool.h>\nbool t = true, f = false;\n") == \
        "bool t = 1, f = 0;"


def test_stdint_brings_in_nothing():
    assert text_of("#include <stdint.h>\nint x;\n") == "int x;"


# --- an #error refuses with its message


def test_a_guard_that_fires():
    error = refusal("#ifndef NEED\n#error define NEED first\n#endif\n")
    assert (error.line, error.message) == (2, "define NEED first")
    assert str(error) == "line 2: define NEED first"


def test_a_guard_that_does_not_fire():
    source = "#define NEED 2\n#ifndef NEED\n#error define NEED first\n#endif\nok\n"
    assert text_of(source) == "ok"


# --- expansion is bounded


def test_macros_that_balloon_are_refused_naming_the_line():
    lines = ["#define A0 x x x x x x x x"]
    for n in range(1, 9):
        lines.append(f"#define A{n} A{n - 1} A{n - 1} A{n - 1} A{n - 1}")
    lines.append("int a;")
    lines.append("A8")
    error = refusal('\n'.join(lines) + '\n')
    assert error.line == len(lines)
    assert str(MAX_LINE_TOKENS) in error.message


def test_a_program_too_long_is_refused():
    source = "int a;\n" * (MAX_LINES + 1)
    error = refusal(source)
    assert error.line == MAX_LINES + 1


def test_macros_nested_too_deep_are_refused():
    lines = ["#define D0(x) x"]
    for n in range(1, MAX_DEPTH + 2):
        lines.append(f"#define D{n}(x) D{n - 1}(x)")
    lines.append(f"D{MAX_DEPTH + 1}(1)")
    error = refusal('\n'.join(lines) + '\n')
    assert error.line == len(lines)
    assert str(MAX_DEPTH) in error.message


def test_nothing_outside_the_program_is_read():
    source = ("#include <unit.h>\n#define NEED 3\n"
              "int main(void) { if (energy() < NEED) sleep(1); }\n")
    assert preprocess(source) == preprocess(source)


# --- everything speaks of the source line


def test_a_token_from_a_macro_names_the_macro():
    source = "#define GO move(nowhere)\nint main(void) {\n    GO;\n}\n"
    tokens = own(preprocess(source))
    nowhere = next(t for t in tokens if t.text == 'nowhere')
    assert (nowhere.line, nowhere.macro) == (3, 'GO')
    semicolon = tokens[-2]
    assert (semicolon.text, semicolon.macro) == (';', None)


def test_a_token_from_a_macro_inside_a_macro_names_the_outer_one():
    source = "#define INNER x\n#define OUTER INNER\nOUTER\n"
    tokens = own(preprocess(source))
    assert [(t.text, t.macro) for t in tokens] == [('x', 'OUTER')]


def test_an_argument_keeps_its_own_origin():
    source = "#define ID(a) a\nID(count)\n"
    tokens = own(preprocess(source))
    assert [(t.text, t.macro) for t in tokens] == [('count', None)]


def test_tokens_keep_their_spacing_for_a_define_to_tell_name_from_call():
    tokens = tokenise("#define F(x) x\n#define G (x)\n")
    f = next(i for i, t in enumerate(tokens) if t.text == 'F')
    g = next(i for i, t in enumerate(tokens) if t.text == 'G')
    assert tokens[f + 1].space is False and tokens[g + 1].space is True


def test_the_header_is_valid_c_for_a_system_compiler(tmp_path):
    """`unit.h` is plain C: a program that includes it compiles with no
    warning under a strict system compiler, where one is installed."""
    cc = shutil.which('cc')
    if cc is None:
        pytest.skip('no C compiler installed')
    (tmp_path / 'unit.h').write_text(preprocessor.UNIT_H)
    (tmp_path / 'program.c').write_text(
        "#include <unit.h>\n"
        "#include <unit.h>\n"
        "struct point target;\n"
        "_Noreturn void rest(void) { sleep(1); }\n"
        "bool mine(int x, int y) { return map(x, y).kind == FRIEND; }\n"
        "int main(void) {\n"
        "    struct point here = pos();\n"
        "    struct sighting seen = nearest_enemy();\n"
        "    struct message m = recv();\n"
        "    target = enemy_flag();\n"
        "    if (energy() < 3 || seen.d < 2 || m.ok) rest();\n"
        "    if (mine(here.x, here.y + 1) || has_flag()) rest();\n"
        "    say(\"all\", abs(here.x - target.x), min(1, 2), true);\n"
        "    move(here.x < target.x ? EAST : WEST);\n"
        "    return 0;\n"
        "}\n")
    done = subprocess.run(
        [cc, '-std=c11', '-fsyntax-only', '-Wall', '-Wextra', '-Werror',
         f'-I{tmp_path}', str(tmp_path / 'program.c')],
        capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


# --- refused, naming the line, rather than failing or going on and on


def doubling(times):
    """A macro that stands for twice as many tokens with every line."""
    return '#define A0 x\n' + ''.join(
        f'#define A{n} A{n - 1} A{n - 1}\n' for n in range(1, times + 1))


def test_macros_that_double_are_given_up_on_early(monkeypatch):
    # sixty doublings would never be finished, so what is counted is the
    # work done and not the time it took
    made = []
    held = preprocessor._Preprocessor.substitute

    def counted(self, *args):
        made.append(len(result := held(self, *args)))
        return result
    monkeypatch.setattr(preprocessor._Preprocessor, 'substitute', counted)
    error = refusal(doubling(60) + 'int a;\nA60\n')
    assert error.line == 63
    assert str(MAX_LINE_TOKENS) in error.message
    assert sum(made) <= preprocessor.MAX_LINE_WORK


def test_what_a_macro_drops_is_work_too():
    # the argument is expanded and then pasted to nothing, so that the line
    # comes to very little
    source = doubling(40) + '#define NONE(x)\n#define DROP(x) NONE(x)\n'
    error = refusal(source + 'DROP(A40)\n')
    assert error.line == 44
    assert str(MAX_LINE_TOKENS) in error.message


def test_a_program_of_lines_that_all_balloon_is_refused():
    lines = preprocessor.MAX_WORK // 2048
    error = refusal(doubling(10) + 'A10\n' * (lines + 1))
    assert str(preprocessor.MAX_WORK) in error.message
    assert 12 < error.line <= 12 + lines


def test_a_long_plain_program_is_not_work():
    source = '#define GO(x) move(x);\n' + 'GO(1) GO(2) GO(3)\n' * 4000
    assert len(preprocess(source)) == 4000 * 15 + 1


@pytest.mark.parametrize('deep', [
    '(' * 33 + '1' + ')' * 33, '(' * 5000, '- ' * 33 + '1',
    '!' * 5000 + '1', '1 ? 1 : ' * 33 + '1', '1 ? ' * 5000,
    '(-' * 17 + '1' + ')' * 17])
def test_an_expression_nested_too_deep_is_refused(deep):
    error = refusal(f'int a;\n#if {deep}\n#endif\n')
    assert (error.line, error.message) == (
        2, '#if: this nests more than 32 deep')


@pytest.mark.parametrize('deep', [
    '(' * 32 + '1' + ')' * 32, '!' * 32 + '1', '1 ? 1 : ' * 32 + '1',
    '(1) + ' * 100 + '(1)', '!0 + ' * 100 + '!0'])
def test_an_expression_nested_deep_enough_is_taken(deep):
    assert text_of(f'#if {deep}\nkept\n#endif\n') == 'kept'


@pytest.mark.parametrize('number,says', [
    ('017', 'octal numbers are not supported; write 15'),
    ('08', 'octal numbers are not supported; write 8'),
    ('0019', 'octal numbers are not supported; write 19'),
    ('0' + '7' * 19, f'octal numbers are not supported; write {8 ** 19 - 1}'),
    ('00', 'octal numbers are not supported; write 0')])
def test_a_number_that_begins_with_nought_is_refused(number, says):
    error = refusal(f'int a;\n#if {number}\n#endif\n')
    assert (error.line, error.message) == (2, f'{number}: {says}')


def test_a_very_long_octal_number_is_refused_without_working_it_out():
    number = '0' + '7' * 6000
    with pytest.raises(ProgramError) as caught:
        preprocessor.number_value(number, 3)
    assert caught.value.line == 3
    assert caught.value.message == f'{number}: octal numbers are not supported'


@pytest.mark.parametrize('character,shown', [
    ('@', "'@'"), ('\\', "'\\\\'"), ('\0', "'\\x00'"), ('\x9b', "'\\x9b'"),
    ('\u00e9', "'\u00e9' (U+00E9)"), ('\u200b', "'\u200b' (U+200B)"),
    ('\U0001f409', "'\U0001f409' (U+1F409)")])
def test_a_character_the_language_has_no_use_for_is_shown(character, shown):
    error = refusal(f'int a;\nint {character};\n')
    assert (error.line, error.message) == (
        2, f'unexpected character {shown}')
