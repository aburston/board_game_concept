"""Where a deployment keeps its things, and on which backend.

Two answers, each taken from the environment when the caller gives none: the
directory `games/` and the accounts live under, and which backend keeps them.
The roles and the server both ask, so the answers live below both. They were
in `cli/session.py`, which made the server import the command line and, with
it, the HTTP client only the command line uses.
"""

import os

from .sqlite_repository import SqliteGameRepository
from .yaml_repository import YamlGameRepository


# the compiled-in default is SQLite. `BOARD_GAME_BACKEND` overrides it so
# the test suite can run the roles under either backend without every test
# having to pass `--backend` through its subprocess call
BACKEND_ENV = 'BOARD_GAME_BACKEND'
COMPILED_DEFAULT_BACKEND = 'sqlite'


def default_backend():
    """The backend a caller who named none gets."""
    return os.environ.get(BACKEND_ENV, COMPILED_DEFAULT_BACKEND)


def make_repository(gameno, backend=None, base_path=None):
    """The repository a game is kept in, on the backend asked for.

    The roles and the server both call this rather than picking a class
    themselves, so a backend added here reaches them all in one edit.
    Default is SQLite; a caller who wants the YAML directory layout asks
    for it by name (or through the `BOARD_GAME_BACKEND` env var).

    `base_path` names the directory `games/` lives under; the CLI binaries
    let it default to the process working directory, and the HTTP tier
    passes the base path it was configured for.
    """
    if backend is None:
        backend = default_backend()
    if backend == 'sqlite':
        return SqliteGameRepository(gameno, base_path=base_path)
    if backend == 'yaml':
        return YamlGameRepository(gameno, base_path=base_path)
    raise ValueError(f"unknown backend: {backend}")


# where games and accounts are kept. The directory the caller is in, unless
# they name one - which is what `bgcapiserver` needs, because an installed
# command is run from wherever the operator happens to be and would otherwise
# put a credentials database there, and a different one tomorrow
HOME_ENV = 'BOARD_GAME_HOME'


def default_base_path():
    """Where games and accounts live when nobody has said.

    `$BOARD_GAME_HOME` if it is set, and the working directory otherwise -
    so the behaviour every role has always had is unchanged until somebody
    asks for something else, and one setting moves all of it together.
    """
    return os.environ.get(HOME_ENV) or os.getcwd()
