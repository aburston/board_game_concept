"""The SQLite backend's `held()` as a transaction.

`test_storage_safety.py` is about the YAML backend's tempfile-and-rename and
its advisory `flock`. This is the SQLite equivalent: `held()` is a
transaction, and the same word does what the file lock did.
"""

import sqlite3
import threading

import pytest

from board_game_concept.storage.lock import GameIsBusy
from board_game_concept.storage.sqlite_repository import SqliteGameRepository

pytestmark = pytest.mark.backend('sqlite')


def _repository(tmp_path, gameno='one'):
    made = SqliteGameRepository(gameno, base_path=str(tmp_path))
    made.ensure()
    return made


def test_a_write_is_atomic(tmp_path):
    """A committed transaction is what the read sees, and only that."""
    made = _repository(tmp_path)
    made.write_board(4, 4)
    assert made.read_board() == (4, 4)

    try:
        with made.held():
            made.write_board(5, 5)
            raise RuntimeError('the process ended here')
    except RuntimeError:
        pass

    # rolled back rather than committed: the board is still what it was
    reader = SqliteGameRepository('one', base_path=str(tmp_path))
    assert reader.read_board() == (4, 4)


def test_a_second_writer_gets_gameisbusy(tmp_path):
    """`BEGIN IMMEDIATE` is what makes two writers serial."""
    first = _repository(tmp_path)
    with first.held():
        second = SqliteGameRepository('one', base_path=str(tmp_path))
        with pytest.raises(GameIsBusy):
            with second.held():
                pass


def test_a_reader_does_not_block_a_writer(tmp_path):
    """WAL lets a reader through while a writer holds the write lock."""
    writer = _repository(tmp_path)
    writer.write_board(4, 4)
    with writer.held():
        writer.write_board(5, 5)  # inside the transaction

        # a separate connection reads through the WAL snapshot: the write in
        # flight is not visible, but the connection is not blocked
        reader = SqliteGameRepository('one', base_path=str(tmp_path))
        with reader.held(read=True):
            assert reader.read_board() == (4, 4)


def test_nested_held_is_one_transaction(tmp_path):
    """A caller inside a `held()` that calls it again does not open a
    second transaction; the outer one covers both."""
    made = _repository(tmp_path)
    made.write_board(3, 3)

    try:
        with made.held():
            made.write_board(4, 4)
            with made.held():
                made.write_board(5, 5)
            raise RuntimeError('the process ended here')
    except RuntimeError:
        pass

    # the outer transaction rolled back, so the inner writes are gone too
    reader = SqliteGameRepository('one', base_path=str(tmp_path))
    assert reader.read_board() == (3, 3)


def test_opening_a_game_waits_for_one_that_is_closing(tmp_path):
    """The last connection to close holds the whole file while it tidies up.
    A browser reading several turns at once opens and closes the game as many
    times over, and one of them must not fail for meeting another."""
    made = _repository(tmp_path)
    made.write_board(4, 4)
    made._connection.close()
    closing = sqlite3.connect(made.db_path, isolation_level=None,
                              check_same_thread=False)
    closing.execute('PRAGMA locking_mode=EXCLUSIVE')
    closing.execute('BEGIN EXCLUSIVE')
    closing.execute('COMMIT')
    opened = SqliteGameRepository('one', base_path=str(tmp_path))
    closes = threading.Timer(0.3, closing.close)
    closes.start()
    try:
        assert opened.read_board() == (4, 4)
    finally:
        closes.join()
    # and once it is open, whether to wait is the caller's to say again
    assert opened._connection.execute(
        'PRAGMA busy_timeout').fetchone()[0] == 0
