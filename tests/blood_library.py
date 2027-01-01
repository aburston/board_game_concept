"""The Blood compiler, as a test asks it: its library, and the same answer
taken from the Python compiler to hold it to.

The library is built by `python blood/build.py` and is not in the repository.
"""

import ctypes
import json
import pathlib
import sys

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
    """The library, loaded."""

    def __init__(self, where):
        self._held = ctypes.CDLL(str(where))
        size = ctypes.c_size_t
        for asked in (self._held.bgc_compile, self._held.bgc_preprocess):
            asked.argtypes = [ctypes.c_char_p, size, ctypes.c_char_p, size]
            asked.restype = ctypes.c_uint64
        self._held.blood_last_trap_msg.restype = ctypes.c_char_p

    def _asked(self, function, text, out, size):
        length = function(text, len(text), out, size)
        if self._held.blood_last_trap_code():
            raise AssertionError(
                self._held.blood_last_trap_msg().decode('utf-8', 'replace'))
        return length

    def _answer(self, function, source, room):
        text = source.encode('utf-8')
        out = ctypes.create_string_buffer(room)
        length = self._asked(function, text, out, room)
        if length > room:
            out = ctypes.create_string_buffer(length)
            assert self._asked(function, text, out, length) == length
        return json.loads(out.raw[:length])

    def compile(self, source, room=1 << 16):
        """The answer for a program: what it compiled to, or its refusal."""
        return self._answer(self._held.bgc_compile, source, room)

    def preprocess(self, source, room=1 << 16):
        """A program's tokens as the compiler reads them, or its refusal."""
        return self._answer(self._held.bgc_preprocess, source, room)


def expected_tokens(source):
    """What the Blood preprocessor is to answer, taken from the Python one."""
    try:
        return [list(token) for token in preprocess(source)]
    except ProgramError as refusal:
        return {'line': refusal.line, 'message': refusal.message}


def expected(source):
    """What the Blood compiler is to answer, taken from the Python one. None
    for a program the Python one fails on rather than answers."""
    compiler = _Compiler(source)
    try:
        made = compiler.compile()
    except ProgramError as refusal:
        return {'line': refusal.line, 'message': refusal.message}
    except (RecursionError, ValueError):
        return None
    return {
        'machine': made.machine,
        'line_map': list(made.line_map),
        'symbols': made.symbols,
        'functions': {name: [compiler.functions[name].forth, line]
                      for name, (line, _total) in made.functions.items()},
        'cells': made.cells,
    }
