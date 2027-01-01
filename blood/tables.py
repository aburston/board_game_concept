#!/usr/bin/env python3
"""Writes `tables.blood`: what the compiler shares with the rest of the game.

The machine's words, its limits and the text of `unit.h` are stated in Python,
in `domain/program.py`, `domain/preprocessor.py` and `domain/unit.h`, and
nowhere else. The Blood compiler reads them from the file this writes, which is
committed so that reading or building the Blood needs no Python.
`tests/test_blood_library.py` fails while the two disagree.

    python blood/tables.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'src'))

from board_game_concept.domain import compiler, preprocessor, program  # noqa: E402

WRITTEN = HERE / 'tables.blood'

LIMITS = [
    ('i64', 'CELL_MIN', program.CELL_MIN),
    ('i64', 'CELL_MAX', program.CELL_MAX),
    ('u64', 'MEMORY_CELLS', program.MEMORY_CELLS),
    ('u64', 'DATA_DEPTH', program.DATA_DEPTH),
    ('u64', 'CALL_DEPTH', program.CALL_DEPTH),
    ('u64', 'MAX_LINES', preprocessor.MAX_LINES),
    ('u64', 'MAX_LINE_TOKENS', preprocessor.MAX_LINE_TOKENS),
    ('u64', 'MAX_DEPTH', preprocessor.MAX_DEPTH),
    ('u64', 'MAX_LINE_WORK', preprocessor.MAX_LINE_WORK),
    ('u64', 'MAX_WORK', preprocessor.MAX_WORK),
    ('u64', 'MAX_IF_DEPTH', preprocessor.MAX_IF_DEPTH),
    ('u64', 'MAX_NEST', compiler.MAX_NEST),
    ('u64', 'MAX_TALL', compiler.MAX_TALL),
    ('u64', 'MAX_ELSE_IFS', compiler.MAX_ELSE_IFS),
    ('u64', 'MAX_CELLS', compiler.MAX_CELLS),
    ('u64', 'MAX_WORDS', compiler.MAX_WORDS),
    ('u64', 'WIDTH', compiler._WIDTH),
]


def text(value):
    """A string as Blood spells it. `$` begins an interpolation there."""
    return json.dumps(value).replace('$', '$$')


def chosen(about, name, answers, otherwise, kind):
    """A function from a name to what is held for it."""
    return ['', f'/// {about}', f'priv fn {name}(name: str) -> {kind} {{',
            '    match name {',
            *(f'        {text(key)} => {answer},' for key, answer in answers),
            f'        _ => {otherwise},', '    }', '}']


def tables():
    """The whole of `tables.blood`."""
    lines = ['/// Written by tables.py from the Python. Do not edit.',
             'namespace bgc', '']
    lines += [f'pub const {name}: {kind} = {value}'
              for kind, name, value in LIMITS]
    words = [*program.TICKS, *program.CONSTANTS]
    lines += ['', '/// Names a program\'s own may not take in the machine.',
              f'pub const WORDS: [str; {len(words)}] = [']
    lines += [f'    {text(word)},' for word in words]
    lines += [']', '', '/// The headers `#include` may name.']
    lines += [f'pub const {name.upper().replace(".", "_")}: str = {text(held)}'
              for name, held in preprocessor.HEADERS.items()]
    lines += ['', '/// The text of a header, by the name `#include` gives it.',
              'priv fn header(name: str) -> Option<str> {']
    lines += [f'    if name == {text(name)} {{ return .Some('
              f'{name.upper().replace(".", "_")}.clone()) }}'
              for name in preprocessor.HEADERS]
    lines += ['    .None', '}']
    lines += chosen(
        'The word of the machine a function of `unit.h` is.', 'builtin',
        [(name, f'.Some({text(word)})')
         for name, word in compiler.BUILTINS.items()], '.None', 'Option<str>')
    lines += chosen(
        'How many cells a word of the machine takes, and how many it leaves.',
        'effect', [(word, f'({takes}, {leaves})') for word, (takes, leaves)
                   in compiler.EFFECTS.items()], '(0, 0)', '(i64, i64)')
    lines += chosen(
        'What is said of a keyword of C that the language does not have.',
        'unsupported', [(word, f'.Some({text(says)})') for word, says
                        in compiler.UNSUPPORTED.items()], '.None',
        'Option<str>')
    words = sorted(compiler.KEYWORDS - set(compiler.UNSUPPORTED))
    lines += chosen(
        'Whether a name is a keyword the language has.', 'supported',
        [(word, 'true') for word in words], 'false', 'bool')
    return '\n'.join(lines + [''])


if __name__ == '__main__':
    WRITTEN.write_text(tables(), encoding='utf-8')
