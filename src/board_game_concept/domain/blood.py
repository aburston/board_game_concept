"""The compiler written in Blood, where this machine has it.

`compiler.compile` asks here first. The library is `compiler.py` over again,
built from `blood/` by `python blood/build.py`, and the two give the same
answer for every program, so which of them answered is never to be seen in a
game. `BOARD_GAME_COMPILER` chooses:

    unset     the library if there is one, and the Python compiler if not
    python    the Python compiler
    blood     the library, and an error if it cannot be used

The library hands back text and never a compiled program, and is allowed no
file, clock or network of its machine's.
"""

import ctypes
import functools
import json
import os
import pathlib
import sys

from .program import ProgramError


COMPILER_ENV = 'BOARD_GAME_COMPILER'
COMPILERS = ('blood', 'python')
# the library's own place, for one that is kept anywhere but the three below
LIBRARY_ENV = 'BOARD_GAME_BLOOD_LIBRARY'

NAME = 'libbgc_compiler.' + ('dylib' if sys.platform == 'darwin' else 'so')

# a checkout of the game, where `blood/build.py` leaves what it builds
_CHECKOUT = pathlib.Path(__file__).resolve().parents[3]

# what an answer is first given room for. Most are smaller, and one that is
# not is asked for again
_ROOM = 1 << 16


class CompilerFault(RuntimeError):
    """The compiler itself failed, or cannot be used. Never a mistake in a
    program, so not a `ProgramError`, and no part of it is for the player."""


def using():
    """The name of the compiler programs are compiled with."""
    return 'python' if _chosen() is None else 'blood'


def answer(source):
    """What the Blood compiler says of a program: the fields of what it
    compiled to, or a `ProgramError`. None where Python is to answer."""
    held = _chosen()
    if held is None:
        return None
    try:
        text = source.encode('utf-8')
    except UnicodeEncodeError:
        # half of a pair, which UTF-8 has no way to write
        return None
    said = json.loads(held.call(held.compile, text))
    if 'message' in said:
        raise ProgramError(said['line'], said['message'])
    return said


def _chosen():
    """The library to ask, or None for the Python compiler."""
    wanted = os.environ.get(COMPILER_ENV) or None
    if wanted not in (None, *COMPILERS):
        raise CompilerFault(f'{COMPILER_ENV} is {wanted}; it may be blood or '
                            f'python, or not set')
    if wanted == 'python':
        return None
    held, why = _load(os.environ.get(LIBRARY_ENV) or None)
    if held is None and wanted == 'blood':
        raise CompilerFault(f'{COMPILER_ENV} is blood, and {why}')
    return held


@functools.lru_cache(maxsize=None)
def _load(named):
    """The library and None, or None and why there is none. Looked for once
    in a process."""
    if named is not None:
        where = named
    else:
        where, why = _find()
        if where is None:
            return None, why
    try:
        return _Library(where), None
    except (OSError, AttributeError) as error:
        return None, f'the library cannot be used: {error}'


def _find():
    """Where the library is, and None; or None and why it is not to be used."""
    beside = pathlib.Path(__file__).with_name(NAME)
    if beside.exists():
        return beside, None
    sources = list((_CHECKOUT / 'blood').glob('*.blood'))
    built = [path for path in _CHECKOUT.glob(f'build/blood/*/{NAME}')
             if path.parent.name == _target()]
    if sources and built:
        changed = max(path.stat().st_mtime for path in sources)
        if built[0].stat().st_mtime < changed:
            return None, ('the library is older than its source; run python '
                          'blood/build.py')
        return built[0], None
    if hasattr(sys, 'getandroidapilevel'):
        # Android finds it among the app's own by its name alone
        return NAME, None
    return None, 'there is no library; run python blood/build.py'


def _target():
    """What `blood/build.py` calls this machine."""
    machine = os.uname() if hasattr(os, 'uname') else None
    if machine is None:
        return None
    kind = {'x86_64': 'x64', 'aarch64': 'arm64'}.get(
        machine.machine, machine.machine)
    return {'Linux': 'linux', 'Darwin': 'macos'}.get(
        machine.sysname, machine.sysname) + '-' + kind


class _Library:
    """The library, loaded."""

    def __init__(self, where):
        held = ctypes.CDLL(str(where))
        size = ctypes.c_size_t
        for function in (held.bgc_compile, held.bgc_preprocess,
                         held.bgc_fault):
            function.argtypes = [ctypes.c_char_p, size, ctypes.c_char_p, size]
            function.restype = ctypes.c_uint64
        held.blood_last_trap_code.restype = ctypes.c_int32
        held.blood_last_trap_msg.restype = ctypes.c_char_p
        self.compile = held.bgc_compile
        self.preprocess = held.bgc_preprocess
        self.fault = held.bgc_fault
        self._code = held.blood_last_trap_code
        self._message = held.blood_last_trap_msg

    def call(self, function, text, room=_ROOM):
        """One of its functions' answer to `text`, as bytes."""
        out = ctypes.create_string_buffer(room)
        length = self._called(function, text, out, room)
        if length > room:
            out = ctypes.create_string_buffer(length)
            length = self._called(function, text, out, length)
        return ctypes.string_at(out, length)

    def _called(self, function, text, out, room):
        length = function(text, len(text), out, room)
        # a fault in Blood ends the call and not the process. It is asked
        # after at once, on the same thread, as the next call forgets it
        if self._code():
            raise CompilerFault('the Blood compiler failed: '
                                + self._message().decode('utf-8', 'replace'))
        return length
