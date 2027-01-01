"""A pytest plugin that writes down every program the tests it runs compile.

    PROGRAMS_TO=programs.json pytest -p program_recorder tests/test_c_compiler.py

So the programs the Python compiler is tested with are the ones the Blood
compiler is compared on, with no second copy of them to fall behind.
"""

import json
import os

from board_game_concept.domain import compiler, preprocessor

_found = {}


def _noting(held, name):
    """Have a method note the text it is given, its first argument."""
    was = getattr(held, name)

    def noted(self, text, *rest, **named):
        if isinstance(text, str):
            _found[text] = None
        return was(self, text, *rest, **named)
    setattr(held, name, noted)


_noting(compiler._Compiler, '__init__')
_noting(preprocessor._Preprocessor, 'text')


def pytest_sessionfinish():
    with open(os.environ['PROGRAMS_TO'], 'w', encoding='utf-8') as out:
        json.dump(list(_found), out)
