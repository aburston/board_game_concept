"""Keeping a game as a SQLite database, one file per game.

The port is the same one `YamlGameRepository` implements; where that backend
writes YAML files under `games/_<gameno>/`, this one writes rows into
`games/_<gameno>/game.sqlite3`. The visible shape of a game directory does
not change - an operator still copies, backs up and deletes a directory -
but the contents are one file and a lock table rather than a dozen small
YAML files.

Two things the schema knows that the file layout could not:

- A view is a query. `read_view(n)` joins `units` against `sightings` for
  that viewer, so what a player is entitled to see is computed rather than
  materialised.
- The combat log is a table. `write_units` alone leaves `turn_events`
  untouched; a caller that wants events recorded writes them through
  `write_turn_events`.
"""

import json
import os
import re
import sqlite3
import time

from ..domain.events import record as event_record
from ..service.errors import UnreadableGame
from .lock import RETRY_INTERVAL, TIMEOUT, GameIsBusy
from .repository import GameRepository


# columns of `units` (and, in the same order, of `orders` after
# `player_number` and `id`). Kept as one list so any drift between the schema
# and the code is one edit rather than several
_UNIT_COLUMNS = (
    'owner', 'name', 'type_name', 'symbol',
    'attack', 'health', 'energy',
    'type_attack', 'type_health', 'type_energy',
    'x', 'y', 'state', 'direction', 'destroyed', 'on_board', 'flag',
    'type_compute', 'meter', 'asleep', 'controller', 'sprite', 'type_sight',
)

# columns a table has gained since games were first kept in it, all of them
# ones a row may lack. `CREATE TABLE IF NOT EXISTS` adds a table to an older
# database and never a column to a table it has, so these are added when one is
# opened. Only what a game can be played without belongs here: a database with
# no `compute` was played by other rules and is refused, not repaired. One
# with no sight was played before anything saw, and a row that holds none is
# a type, a unit or a design with no sight, which is what it was
_ADDED_COLUMNS = {
    'unit_types': ('sprite', 'sight'),
    'units': ('sprite', 'type_sight'),
    'orders': ('sprite', 'type_sight'),
    'known_types': ('sprite', 'sight'),
    'drafts': ('sprites',),
}

# what each of those columns holds, where it is not text
_ADDED_AS = {'sight': 'INTEGER', 'type_sight': 'INTEGER'}


def _schema_path():
    return os.path.join(os.path.dirname(__file__), 'schema.sql')


class SqliteGameRepository(GameRepository):

    def __init__(self, gameno, base_path=None):
        if base_path is None:
            # imported here rather than at the top: `cli.session` imports
            # this module, so a module-level import would be a cycle
            from .deployment import default_base_path
            base_path = default_base_path()
        self.gameno = gameno
        self.root = os.path.join(base_path, 'games', f'_{gameno}')
        # `data_path` is what Game reads for the notifier and for error
        # messages that name where a game lives. The FIFOs still land under
        # it, the same as with the YAML backend
        self.data_path = os.path.join(self.root, 'data')
        self.db_path = os.path.join(self.root, 'game.sqlite3')
        self._connection = None
        # nested `held()` calls increment the depth rather than opening a
        # second transaction. That is what the YAML backend's advisory lock
        # does, and this matches
        self._depth = 0

    # --- the game itself

    def ensure(self):
        if not os.path.exists(self.root):
            os.makedirs(self.root)
        if not os.path.exists(self.data_path):
            os.makedirs(self.data_path)
        self._connect()
        # apply the schema once per connection, not once per write. Running
        # `executescript` mid-transaction would commit the transaction the
        # caller is inside; and the sentinel row is written by the same
        # first-time-only path, so ensure() called on an already-set-up
        # database does not take a write lock
        if not self._has_schema():
            self._apply_schema()
            self._connection.execute(
                'INSERT OR IGNORE INTO games (id) VALUES (1)')

    def _connect(self):
        if self._connection is not None:
            return
        # isolation_level=None puts the connection in autocommit mode and
        # lets `held()` open the transaction it wants; the default would open
        # one implicitly on the first data statement and get in the way
        #
        # The last connection to close holds the whole file while it tidies
        # up, so opening one waits for that; once open it holds the file
        # itself, and `_begin` does whatever waiting there is after
        self._connection = sqlite3.connect(self.db_path, isolation_level=None,
                                           timeout=TIMEOUT)
        self._connection.row_factory = sqlite3.Row
        # WAL so a reader does not block a writer, foreign keys so the schema
        # is trustworthy
        self._connection.execute('PRAGMA journal_mode=WAL')
        self._connection.execute('PRAGMA foreign_keys=ON')
        self._add_missing_columns()
        self._connection.execute('PRAGMA busy_timeout=0')

    def _missing_columns(self):
        """What an older database's tables lack, as (table, column) pairs. A
        table that is not there at all is the schema's to create."""
        missing = []
        for table, columns in _ADDED_COLUMNS.items():
            present = {row['name'] for row in self._connection.execute(
                f'PRAGMA table_info({table})')}
            if present:
                missing += [(table, column) for column in columns
                            if column not in present]
        return missing

    def _add_missing_columns(self):
        """Give an older database the columns it was written before.

        Asked again once the write lock is held, because two sessions may
        open one game at the same moment and only one of them is to add it.
        """
        if not self._missing_columns():
            return
        self._begin(read=False)
        try:
            for table, column in self._missing_columns():
                self._connection.execute(
                    f'ALTER TABLE {table} ADD COLUMN {column} '
                    f'{_ADDED_AS.get(column, "TEXT")}')
        except BaseException:
            self._connection.execute('ROLLBACK')
            raise
        self._connection.execute('COMMIT')

    def _apply_schema(self):
        with open(_schema_path(), encoding='utf-8') as file:
            self._connection.executescript(file.read())

    # --- holding a game while it is used

    def held(self, read=False):
        # matches the YAML backend: `ensure` is what makes the schema exist
        # at all, so `held()` calling it first means the transaction is
        # opened over a database that has tables
        self.ensure()
        return _Transaction(self, read)

    # the transaction owns the connection; nested `held()` re-enters the
    # same one
    def _enter(self, read):
        if self._depth == 0:
            self._begin(read)
        self._depth += 1

    def _begin(self, read):
        """Open the transaction, waiting for it as the file lock does.

        The connection is left with no wait of its own, so SQLite gives up on a
        held lock at once. That is right for the statement level and wrong
        here: the YAML backend's lock waits up to `TIMEOUT` before it calls a
        game busy, and two backends that disagree about how long "in use"
        lasts are two different games. A browser opening a screen asks for
        several views at once, and the first of them to write would otherwise
        make the rest fail rather than queue.
        """
        statement = 'BEGIN DEFERRED' if read else 'BEGIN IMMEDIATE'
        deadline = time.monotonic() + TIMEOUT
        while True:
            try:
                self._connection.execute(statement)
                return
            except sqlite3.OperationalError as error:
                if not ('locked' in str(error) or 'busy' in str(error)):
                    raise
                if time.monotonic() >= deadline:
                    raise GameIsBusy(
                        f"the game at {self.data_path} is in use") from error
                time.sleep(RETRY_INTERVAL)

    def _leave(self, failed):
        self._depth -= 1
        if self._depth != 0:
            return
        if failed:
            self._connection.execute('ROLLBACK')
        else:
            self._connection.execute('COMMIT')

    def _has_schema(self):
        """Whether this database has every table the schema describes.

        Asking only whether `games` existed made the schema a thing applied
        once, at creation, and never again: a game opened by a build that
        knew about a table added since found the table missing and failed on
        the first write to it - which is what happened when the feed of what
        a turn did was added to a schema games already existed under.

        Every statement in the file is `IF NOT EXISTS`, so re-running it on a
        database that is only missing the new tables adds those and touches
        nothing else. A table that changed shape rather than being added is
        not this, and would need a migration.
        """
        present = {row['name'] for row in self._connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        return _schema_tables() <= present

    # --- the board

    def read_board(self):
        if not self._db_ready():
            return None
        row = self._get(
            'SELECT size_x, size_y FROM games WHERE id=1').fetchone()
        if row is None or row['size_x'] is None:
            return None
        return row['size_x'], row['size_y']

    def write_board(self, size_x, size_y):
        self.ensure()
        connection = self._get()
        connection.execute(
            'INSERT INTO games (id, size_x, size_y) VALUES (1, ?, ?) '
            'ON CONFLICT(id) DO UPDATE SET size_x=excluded.size_x, '
            'size_y=excluded.size_y',
            (int(size_x), int(size_y)))

    # --- what kind of game it is

    # the marks a game carries are a table of their own, made when a game is
    # first marked and not by `schema.sql`: a table added there is one every
    # database made before it lacks, and a database lacking a schema table
    # reads as empty until it is next written. No game made before campaigns
    # is a campaign fight, so for those the table's absence is the answer.

    def is_campaign(self):
        if not self._db_ready():
            return False
        try:
            row = self._get(
                "SELECT 1 FROM marks WHERE name='campaign'").fetchone()
        except sqlite3.OperationalError:
            return False
        return row is not None

    def mark_campaign(self):
        self.ensure()
        connection = self._get()
        connection.execute(
            'CREATE TABLE IF NOT EXISTS marks (name TEXT PRIMARY KEY)')
        connection.execute(
            "INSERT OR IGNORE INTO marks (name) VALUES ('campaign')")

    # --- progress

    def read_progress(self):
        if not self._db_ready():
            return None
        row = self._get(
            'SELECT turn_no, outcome FROM games WHERE id=1').fetchone()
        if row is None:
            return None
        # a game whose progress has never been written has no progress record,
        # which is what the YAML backend answers by having no file. The two
        # must agree, because a session reads the absence of a record as a
        # setup that has not been committed
        if row['turn_no'] is None:
            return None
        progress = {
            'turn': row['turn_no'] or 0,
            'eliminated': self._eliminated(),
        }
        if row['outcome'] is not None:
            # `outcome` is a dict `{decided, winner, turn}`, kept as JSON in
            # the column so the schema does not have to describe it
            progress['outcome'] = json.loads(row['outcome'])
        return progress

    def _eliminated(self):
        rows = self._get(
            'SELECT player_number FROM eliminated '
            'ORDER BY player_number').fetchall()
        return [row['player_number'] for row in rows]

    def write_progress(self, progress):
        self.ensure()
        turn = int(progress.get('turn', 0))
        outcome = progress.get('outcome')
        connection = self._get()
        connection.execute(
            'UPDATE games SET turn_no=?, outcome=? WHERE id=1',
            (turn, None if outcome is None else json.dumps(outcome)))
        connection.execute('DELETE FROM eliminated')
        for number in progress.get('eliminated') or []:
            connection.execute(
                'INSERT INTO eliminated (player_number) VALUES (?)',
                (int(number),))

    # --- units (the authoritative board)

    def read_units(self):
        if not self._db_ready():
            return []
        return [_unit_row_to_dict(row) for row in self._get(
            f"SELECT id, {', '.join(_UNIT_COLUMNS)} "
            "FROM units ORDER BY id").fetchall()]

    def write_units(self, document):
        self.ensure()
        units = document.get('units') or []
        connection = self._get()
        # a fresh list per write, so nothing left over from a turn ago
        # can outlive the turn that ends here. `sightings` cascades on
        # `units.id`
        connection.execute('DELETE FROM units')
        for unit in units:
            _insert_unit(connection, unit)

    # --- players

    def player_numbers(self):
        if not self._db_ready():
            return []
        rows = self._get(
            'SELECT player_number FROM memberships '
            'ORDER BY player_number').fetchall()
        return [row['player_number'] for row in rows]

    def read_player(self, number):
        if not self._db_ready():
            return None
        try:
            rows = self._get(
                'SELECT name, symbol, attack, health, energy, compute, '
                'program, machine, sprite, sight FROM unit_types '
                'WHERE player_number=? ORDER BY name',
                (int(number),)).fetchall()
        except sqlite3.OperationalError as e:
            # a database written before units had controllers has no such
            # columns, and the game it holds was played by hand
            raise UnreadableGame(
                f"the types for player {number} in {self.db_path} carry no "
                f"compute: this game was set up before units ran programs "
                f"and cannot be opened", e) from e
        try:
            row = self._get(
                'SELECT player_number, budget FROM memberships '
                'WHERE player_number=?',
                (int(number),)).fetchone()
        except sqlite3.OperationalError as e:
            # a database written before budgets existed has no such column.
            # `CREATE TABLE IF NOT EXISTS` does not add one to a table that is
            # already there, and this change carries no migration, so the game
            # is refused the same way a YAML record with no budget is
            raise UnreadableGame(
                f"the record for player {number} in {self.db_path} "
                f"carries no point budget", e) from e
        if row is None and not rows:
            return None
        types = {}
        for r in rows:
            types[r['name']] = {
                'name': r['name'], 'symbol': r['symbol'],
                'attack': r['attack'], 'health': r['health'],
                'energy': r['energy'], 'compute': r['compute'],
                'program': r['program'],
                'sprite': r['sprite'],
                'machine': (json.loads(r['machine']) if r['machine']
                            else None),
                # held only where the type sees, as the other store holds it
                **({'sight': int(r['sight'])} if r['sight'] else {}),
            }
        budget = None if row is None else row['budget']
        if budget is None:
            # written by another version, or by hand. A budget is a rule the
            # game was set up under, so a record without one is refused rather
            # than defaulted past
            raise UnreadableGame(
                f"the record for player {number} in {self.db_path} "
                f"carries no point budget")
        return {'number': int(number), 'budget': int(budget), 'types': types}

    def write_player(self, number, types, budget):
        self.ensure()
        connection = self._get()
        connection.execute(
            'INSERT INTO memberships (player_number, budget) VALUES (?, ?) '
            'ON CONFLICT(player_number) DO UPDATE SET budget=excluded.budget',
            (int(number), int(budget)))
        connection.execute(
            'DELETE FROM unit_types WHERE player_number=?',
            (int(number),))
        for name, type_data in (types or {}).items():
            machine = type_data.get('machine') or None
            connection.execute(
                'INSERT INTO unit_types (player_number, name, symbol, '
                'attack, health, energy, compute, program, machine, '
                'sprite, sight) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (int(number), name, type_data['symbol'],
                 int(type_data['attack']), int(type_data['health']),
                 int(type_data['energy']),
                 int(type_data.get('compute') or 0),
                 type_data.get('program') or None,
                 json.dumps(machine) if machine else None,
                 type_data.get('sprite'),
                 int(type_data.get('sight') or 0) or None))

    # --- what a player can see

    def read_view(self, number):
        # `_restore` treats None and [] the same (both mean "nothing to
        # restore"), so the SQLite backend does not carry a "has ever had a
        # view" bit. The join is what a caller was reading from the
        # materialised file, produced fresh from the source every read
        if not self._db_ready():
            return []
        units = [_unit_row_to_dict(row) for row in self._get(
            f"SELECT units.id, {', '.join('units.' + c for c in _UNIT_COLUMNS)} "
            "FROM units JOIN sightings ON sightings.seen_unit_id=units.id "
            "WHERE sightings.viewer=? ORDER BY units.id",
            (int(number),)).fetchall()]
        # a seat is entitled to its own units' controllers and nobody
        # else's: an enemy's compute, meter, memory and inbox are not in the
        # view a seat is handed
        for unit in units:
            if int(unit['player']) != int(number):
                for key in ('type_compute', 'meter', 'asleep', 'memory',
                            'inbox'):
                    unit.pop(key, None)
        return units

    def write_view(self, number, document):
        self.ensure()
        connection = self._get()
        connection.execute('DELETE FROM sightings WHERE viewer=?',
                           (int(number),))
        for unit in document.get('units') or []:
            # `id` in the document is the caller's index; on the SQLite
            # side, sightings reference `units.id`, which is the same
            # index because `write_units` inserts them in that order
            # into a table whose primary key follows that order
            connection.execute(
                'INSERT OR IGNORE INTO sightings '
                '(viewer, seen_unit_id) VALUES (?, ?)',
                (int(number), int(unit['id'])))

    # --- orders and the commit barrier

    def has_orders(self, number):
        if not self._db_ready():
            return False
        row = self._get(
            'SELECT 1 FROM orders WHERE player_number=? LIMIT 1',
            (int(number),)).fetchone()
        return row is not None

    def read_orders(self, number):
        if not self._db_ready():
            return None
        rows = self._get(
            f"SELECT id, {', '.join(_UNIT_COLUMNS)} FROM orders "
            "WHERE player_number=? ORDER BY id",
            (int(number),)).fetchall()
        if not rows:
            return None
        return {'units': [_unit_row_to_dict(row) for row in rows]}

    def write_orders(self, number, document):
        self.ensure()
        units = document.get('units') or []
        connection = self._get()
        connection.execute('DELETE FROM orders WHERE player_number=?',
                           (int(number),))
        for index, unit in enumerate(units):
            _insert_order(connection, int(number), index, unit)

    def clear_orders(self):
        connection = self._get()
        connection.execute('DELETE FROM orders')

    def committed_players(self, turn=None):
        if not self._db_ready():
            return []
        if turn is None:
            rows = self._get(
                'SELECT player_number FROM commits '
                'ORDER BY player_number').fetchall()
        else:
            rows = self._get(
                'SELECT player_number FROM commits WHERE turn_no=? '
                'ORDER BY player_number',
                (int(turn),)).fetchall()
        return [row['player_number'] for row in rows]

    def mark_committed(self, number, turn=None):
        self.ensure()
        connection = self._get()
        connection.execute(
            'INSERT INTO commits (player_number, turn_no) VALUES (?, ?) '
            'ON CONFLICT(player_number) DO UPDATE SET '
            'turn_no=excluded.turn_no',
            (int(number), None if turn is None else int(turn)))

    def has_committed(self, number):
        if not self._db_ready():
            return False
        row = self._get(
            'SELECT 1 FROM commits WHERE player_number=?',
            (int(number),)).fetchone()
        return row is not None

    def clear_commits(self):
        connection = self._get()
        # matches the YAML backend: the marker survives, only the turn is
        # spent. `has_committed` still answers True after this
        connection.execute('UPDATE commits SET turn_no=NULL')

    # --- drafts

    def read_draft(self, number):
        if not self._db_ready():
            return None
        row = self._get(
            'SELECT turn_no, commands, sprites FROM drafts WHERE player_number=?',
            (int(number),)).fetchone()
        if row is None:
            return None
        try:
            commands = json.loads(row['commands'])
            sprites = json.loads(row['sprites'] or 'null')
        except (TypeError, ValueError) as error:
            raise UnreadableGame(
                f"the draft held by session {number} could not be read: "
                f"{error}") from error
        draft = {'turn': row['turn_no'], 'commands': commands}
        if sprites:
            draft['sprites'] = sprites
        return draft

    def write_draft(self, number, draft):
        self.ensure()
        connection = self._get()
        connection.execute(
            'INSERT INTO drafts (player_number, turn_no, commands, sprites) '
            'VALUES (?, ?, ?, ?) ON CONFLICT(player_number) DO UPDATE SET '
            'turn_no=excluded.turn_no, commands=excluded.commands, '
            'sprites=excluded.sprites',
            (int(number), int(draft.get('turn', 0)),
             json.dumps(draft.get('commands') or []),
             json.dumps(draft['sprites']) if draft.get('sprites') else None))

    def clear_draft(self, number):
        connection = self._get()
        connection.execute('DELETE FROM drafts WHERE player_number=?',
                           (int(number),))

    # --- rejections

    def read_rejections(self, number):
        if not self._db_ready():
            return []
        rows = self._get(
            'SELECT unit, type_name, x, y, reason FROM rejections '
            'WHERE player_number=? ORDER BY rowid',
            (int(number),)).fetchall()
        return [{'unit': row['unit'], 'type': row['type_name'],
                 'x': row['x'], 'y': row['y'], 'reason': row['reason']}
                for row in rows]

    def write_rejections(self, number, rejected, turn=None):
        self.ensure()
        connection = self._get()
        connection.execute(
            'DELETE FROM rejections WHERE player_number=?',
            (int(number),))
        for record in rejected or []:
            connection.execute(
                'INSERT INTO rejections (player_number, turn_no, unit, '
                'type_name, x, y, reason) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (int(number),
                 0 if turn is None else int(turn),
                 record.get('unit'), record.get('type'),
                 record.get('x'), record.get('y'), record.get('reason')))

    # --- what the turns did

    def read_turn_events(self, since=None):
        if not self._db_ready():
            return []
        where, values = ('WHERE turn_no >= ?', (int(since),)) \
            if since is not None else ('', ())
        rows = self._get(
            f'SELECT turn_no, kind, payload FROM turn_events {where} '
            'ORDER BY turn_no, seq', values).fetchall()
        return [_entry(row['turn_no'], row['kind'], row['payload'])
                for row in rows]

    def write_turn_events(self, turn, entries):
        """Record what one resolution did, replacing that turn's entries."""
        self.ensure()
        connection = self._get()
        connection.execute('DELETE FROM turn_events WHERE turn_no=?',
                           (int(turn),))
        for seq, entry in enumerate(entries or []):
            connection.execute(
                'INSERT INTO turn_events (turn_no, seq, kind, payload) '
                'VALUES (?, ?, ?, ?)',
                (int(turn), seq, _kind_of(entry),
                 json.dumps(_detail_of(entry))))

    def read_events(self, number, since=None):
        if not self._db_ready():
            return []
        values = [int(number)]
        where = ''
        if since is not None:
            where = 'AND turn_no >= ?'
            values.append(int(since))
        rows = self._get(
            f'SELECT turn_no, kind, payload FROM player_events '
            f'WHERE player_number=? {where} ORDER BY turn_no, seq',
            tuple(values)).fetchall()
        return [_entry(row['turn_no'], row['kind'], row['payload'])
                for row in rows]

    def write_events(self, number, turn, entries):
        self.ensure()
        connection = self._get()
        connection.execute(
            'DELETE FROM player_events WHERE player_number=? AND turn_no=?',
            (int(number), int(turn)))
        for seq, entry in enumerate(entries or []):
            connection.execute(
                'INSERT INTO player_events (player_number, turn_no, seq, '
                'kind, payload) VALUES (?, ?, ?, ?, ?)',
                (int(number), int(turn), seq, _kind_of(entry),
                 json.dumps(_detail_of(entry))))

    # --- where the flags are

    def read_flags(self):
        if not self._db_ready():
            return []
        rows = self._get(
            'SELECT player_number, x, y, standing FROM flags '
            'ORDER BY player_number').fetchall()
        return [{'player': row['player_number'], 'x': row['x'],
                 'y': row['y'], 'standing': bool(row['standing'])}
                for row in rows]

    def write_flags(self, entries):
        self.ensure()
        connection = self._get()
        connection.execute('DELETE FROM flags')
        for entry in entries or []:
            connection.execute(
                'INSERT INTO flags (player_number, x, y, standing) '
                'VALUES (?, ?, ?, ?)',
                (int(entry['player']),
                 None if entry.get('x') is None else int(entry['x']),
                 None if entry.get('y') is None else int(entry['y']),
                 int(bool(entry.get('standing')))))

    # --- the record of every turn

    def read_turn(self, turn):
        if not self._db_ready():
            return None
        row = self._get('SELECT record FROM turns WHERE turn_no=?',
                        (int(turn),)).fetchone()
        return None if row is None else json.loads(row['record'])

    def write_turn(self, turn, record):
        self.ensure()
        self._get().execute(
            'INSERT INTO turns (turn_no, record) VALUES (?, ?) '
            'ON CONFLICT(turn_no) DO UPDATE SET record=excluded.record',
            (int(turn), json.dumps(record, sort_keys=True)))

    def turn_numbers(self):
        if not self._db_ready():
            return []
        return [row['turn_no'] for row in self._get(
            'SELECT turn_no FROM turns ORDER BY turn_no').fetchall()]

    # --- what a seat has met

    def read_known_types(self, number):
        if not self._db_ready():
            return []
        rows = self._get(
            'SELECT owner, name, symbol, attack, health, energy, '
            'sprite, first_seen, last_seen, sight FROM known_types '
            'WHERE player_number=? '
            'ORDER BY first_seen, owner, name', (int(number),)).fetchall()
        # a design's sight is held only where it has some, as it is written
        return [{key: row[key] for key in row.keys()
                 if key != 'sight' or row[key]} for row in rows]

    def write_known_types(self, number, entries):
        self.ensure()
        connection = self._get()
        connection.execute('DELETE FROM known_types WHERE player_number=?',
                           (int(number),))
        for entry in entries or []:
            connection.execute(
                'INSERT INTO known_types (player_number, owner, name, '
                'symbol, attack, health, energy, first_seen, last_seen, '
                'sprite, sight) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (int(number), int(entry['owner']), entry['name'],
                 entry['symbol'], int(entry['attack']), int(entry['health']),
                 int(entry['energy']), entry.get('first_seen'),
                 entry.get('last_seen'), entry.get('sprite'),
                 int(entry.get('sight') or 0) or None))

    # --- private helpers

    def _db_ready(self):
        """Whether the database has been opened and its schema applied.

        A caller may `read_*` a game that does not exist yet; the answer is
        "nothing", not an error, the same way it was on the YAML backend.
        """
        if self._connection is None:
            if not os.path.exists(self.db_path):
                return False
            self._connect()
        return self._has_schema()

    def _get(self, *args):
        """The connection, with a query passed through when one is given.

        A statement outside a `held()` block still needs a connection, and
        every read reaches here rather than `self._connection` so that the
        connection is opened lazily.
        """
        if self._connection is None:
            self._connect()
        if not args:
            return self._connection
        return self._connection.execute(*args)


class _Transaction:
    """The context manager `held()` returns."""

    def __init__(self, repository, read):
        self._repository = repository
        self._read = read

    def __enter__(self):
        self._repository._enter(self._read)
        return self

    def __exit__(self, kind, value, traceback):
        self._repository._leave(failed=kind is not None)
        return False


def _unit_row_to_dict(row):
    """One `units` (or `orders`) row as the dict the service layer expects."""
    controller = json.loads(row['controller']) if row['controller'] else {}
    made = {
        'id': row['id'],
        'player': row['owner'],
        'type': row['type_name'],
        'name': row['name'],
        'symbol': row['symbol'],
        'sprite': row['sprite'],
        'attack': row['attack'],
        'health': row['health'],
        'energy': row['energy'],
        'type_attack': row['type_attack'],
        'type_health': row['type_health'],
        'type_energy': row['type_energy'],
        # where the other store writes it, and only where there is some
        **({'type_sight': int(row['type_sight'])} if row['type_sight']
           else {}),
        'x': row['x'], 'y': row['y'],
        'state': row['state'], 'direction': row['direction'],
        'destroyed': bool(row['destroyed']),
        'on_board': bool(row['on_board']),
        'flag': bool(row['flag']),
    }
    if row['type_compute'] is not None:
        made['type_compute'] = row['type_compute']
        made['meter'] = row['meter'] or 0
        made['asleep'] = row['asleep'] or 0
        made['memory'] = controller.get('memory') or []
        made['inbox'] = controller.get('inbox') or []
    return made


def _controller_columns(unit):
    """The controller's four columns from a unit record, or nulls where the
    record carries none."""
    if 'type_compute' not in unit:
        return (None, None, None, None)
    return (int(unit['type_compute']), int(unit.get('meter') or 0),
            int(unit.get('asleep') or 0),
            json.dumps({'memory': unit.get('memory') or [],
                        'inbox': unit.get('inbox') or []}))


def _insert_unit(connection, unit):
    connection.execute(
        f"INSERT INTO units (id, {', '.join(_UNIT_COLUMNS)}) "
        f"VALUES ({', '.join(['?'] * (1 + len(_UNIT_COLUMNS)))})",
        (int(unit['id']), int(unit['player']),
         unit['name'], unit['type'], unit['symbol'],
         int(unit['attack']), int(unit['health']), int(unit['energy']),
         int(unit['type_attack']), int(unit['type_health']),
         int(unit['type_energy']),
         int(unit['x']), int(unit['y']),
         int(unit['state']), int(unit['direction']),
         int(bool(unit['destroyed'])), int(bool(unit['on_board'])),
         int(bool(unit['flag'])),
         *_controller_columns(unit), unit.get('sprite'),
         int(unit.get('type_sight') or 0) or None))


def _insert_order(connection, player_number, index, unit):
    connection.execute(
        f"INSERT INTO orders (player_number, id, {', '.join(_UNIT_COLUMNS)}) "
        f"VALUES ({', '.join(['?'] * (2 + len(_UNIT_COLUMNS)))})",
        (player_number, index, int(unit['player']),
         unit['name'], unit['type'], unit['symbol'],
         int(unit['attack']), int(unit['health']), int(unit['energy']),
         int(unit['type_attack']), int(unit['type_health']),
         int(unit['type_energy']),
         int(unit['x']), int(unit['y']),
         int(unit['state']), int(unit['direction']),
         int(bool(unit['destroyed'])), int(bool(unit['on_board'])),
         int(bool(unit['flag'])),
         *_controller_columns(unit), unit.get('sprite'),
         int(unit.get('type_sight') or 0) or None))


# every table `schema.sql` creates, read once and kept
_TABLES = None


def _schema_tables():
    """Every table `schema.sql` creates, read from the file itself.

    Held to the file rather than to a list here, so a table added to the
    schema is a table an existing database is given.
    """
    global _TABLES
    if _TABLES is None:
        with open(_schema_path(), encoding='utf-8') as file:
            _TABLES = frozenset(re.findall(
                r'CREATE TABLE IF NOT EXISTS\s+(\w+)', file.read()))
    return _TABLES


def _kind_of(entry):
    """The kind of an entry, whether it arrived as a record or an `Event`."""
    return getattr(entry, 'kind', None) or entry.get('kind')


def _detail_of(entry):
    detail = getattr(entry, 'detail', None)
    if detail is None:
        detail = entry.get('detail') or {}
    return detail


def _entry(turn, kind, payload):
    """One stored event as the record every layer above passes around."""
    return {'turn': turn, **event_record(kind, json.loads(payload))}
