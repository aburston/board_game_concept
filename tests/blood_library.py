"""The Blood compiler, as a test asks it: its library, and the same answer
taken from the Python compiler to hold it to.

The library is built by `python blood/build.py` and is not in the repository.
"""

import json
import pathlib
import sys

from board_game_concept.domain import blood
from board_game_concept.domain.compiler import _Compiler
from board_game_concept.domain.preprocessor import preprocess
from board_game_concept.domain.program import ProgramError

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'blood'))

import build  # noqa: E402


def path():
    """The library built for this machine, or None."""
    if (build.platform.system(), build.platform.machine()) not in build.HOSTS:
        return None
    made = build.library()
    return made if made.exists() else None


class Library:
    """The library, loaded, and asked as the game asks it."""

    def __init__(self, where):
        self.held = blood._Library(where)

    def compile(self, source, room=1 << 16):
        """The answer for a program: what it compiled to, or its refusal."""
        return json.loads(self.held.call(
            self.held.compile, source.encode('utf-8'), room))

    def preprocess(self, source, room=1 << 16):
        """A program's tokens as the compiler reads them, or its refusal."""
        return json.loads(self.held.call(
            self.held.preprocess, source.encode('utf-8'), room))


def expected_tokens(source):
    """What the Blood preprocessor is to answer, taken from the Python one."""
    try:
        return [list(token) for token in preprocess(source)]
    except ProgramError as refusal:
        return {'line': refusal.line, 'message': refusal.message}


def expected(source):
    """What the Blood compiler is to answer, taken from the Python one."""
    compiler = _Compiler(source)
    try:
        made = compiler.compile()
    except ProgramError as refusal:
        return {'line': refusal.line, 'message': refusal.message}
    return {
        'machine': made.machine,
        'line_map': list(made.line_map),
        'symbols': made.symbols,
        'functions': {name: [compiler.functions[name].forth, line]
                      for name, (line, _total) in made.functions.items()},
        'cells': made.cells,
    }
