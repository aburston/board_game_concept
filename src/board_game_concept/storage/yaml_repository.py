"""Keeping a game as YAML files under a directory.

The layout `game-persistence` describes: shared game data under `data`,
per-player files under `players`, one directory per game number. This is the
only module that knows any of those names.
"""

import json
import os
import re

import yaml

# libyaml's emitter and parser where the interpreter has them: a game is
# resolved to its end writing a feed and a record every turn, and the pure
# Python emitter spent most of a game's time on them. Both write and read
# the same documents
_DUMPER = getattr(yaml, 'CSafeDumper', yaml.SafeDumper)
_LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

from ..domain.events import record as event_record
from ..service.errors import UnreadableGame
from . import lock
from .repository import GameRepository


# how many turns of feed a file keeps. A game runs for tens of turns, not
# thousands, and a file nobody can read is worse than a short memory
HISTORY_TURNS = 40


class YamlGameRepository(GameRepository):

    def __init__(self, gameno, base_path=None):
        # where games live is given, not discovered: reading it from the
        # process working directory made the caller's current directory part
        # of the storage contract
        if base_path is None:
            # imported here rather than at the top: `cli.session` imports
            # this module, so a module-level import would be a cycle
            from .deployment import default_base_path
            base_path = default_base_path()
        self.gameno = gameno
        # the feeds this repository last wrote, by path, with the stamp the
        # file had once written: a game resolved to its end writes a feed
        # every turn, and reading the whole file back before each write made
        # a game of sixty turns take twenty seconds. The stamp is what keeps
        # a feed another writer changed from being read from memory
        self._feeds = {}
        self.root = os.path.join(base_path, 'games', f'_{gameno}')
        self.data_path = os.path.join(self.root, 'data')
        self.player_path = os.path.join(self.root, 'players')
        # in the game's root rather than beside the files that are listed:
        # `player_numbers`, `committed_players` and `clear_orders` all classify
        # by name, and the root is listed by nothing at all
        self.lock_path = os.path.join(self.root, '.lock')
        self._holding = lock.Holding(self.lock_path)

    # --- the game itself

    def ensure(self):
        for path in (self.data_path, self.player_path):
            if not os.path.exists(path):
                os.makedirs(path)

    # --- holding a game while it is used

    def held(self, read=False):
        self.ensure()
        return self._holding.take(read=read)

    # --- writing

    def _replace(self, path):
        """Write a file by replacing it, rather than by emptying and refilling.

        A reader sees the previous contents or the new ones and never part of
        either, and a process that dies part way through leaves the previous
        contents readable rather than a half-written file.

        The temporary lives in the same directory as its target, because a
        rename is only atomic within one filesystem. Its name carries a suffix
        after the extension so that the three places which classify a game's
        files by name - `player_numbers`, `committed_players` and
        `clear_orders` - all skip it.
        """
        return _Replacement(path)

    def _read_yaml(self, path, what):
        try:
            with open(path) as f:
                return yaml.load(f, Loader=_LOADER)
        except FileNotFoundError:
            return None
        except yaml.YAMLError as e:
            raise UnreadableGame(f"could not read {what} at {path}", e) from e

    def read_board(self):
        board_meta_data = self._read_yaml(
            os.path.join(self.data_path, 'board.yaml'), 'the board')
        if board_meta_data is None:
            return None
        return (board_meta_data['board']['size_x'],
                board_meta_data['board']['size_y'])

    def write_board(self, size_x, size_y):
        self.ensure()
        with self._replace(os.path.join(self.data_path, 'board.yaml')) as file:
            yaml.dump({'board': {'size_x': size_x, 'size_y': size_y}}, file, Dumper=_DUMPER)

    def _marks(self):
        return self._read_yaml(
            os.path.join(self.data_path, 'marks.yaml'),
            "the game's marks") or {}

    def _mark(self, name):
        self.ensure()
        marks = {**self._marks(), name: True}
        with self._replace(os.path.join(self.data_path, 'marks.yaml')) as file:
            yaml.dump(marks, file, Dumper=_DUMPER)

    def is_campaign(self):
        return bool(self._marks().get('campaign'))

    def mark_campaign(self):
        self._mark('campaign')

    def hides_flags(self):
        return bool(self._marks().get('hidden_flags'))

    def hide_flags(self):
        self._mark('hidden_flags')

    def read_progress(self):
        return self._read_yaml(
            os.path.join(self.data_path, 'progress.yaml'), 'the game progress')

    def write_progress(self, progress):
        self.ensure()
        with self._replace(os.path.join(self.data_path, 'progress.yaml')) as file:
            yaml.dump(progress, file, Dumper=_DUMPER)

    def read_units(self):
        units = self._read_yaml(
            os.path.join(self.data_path, 'units.yaml'), 'the units')
        if units is None:
            return []
        # a board holding no units is written as the string, not as null
        listed = units['units']
        return [] if listed == 'None' or not listed else listed

    def write_units(self, document):
        with self._replace(os.path.join(self.data_path, 'units.yaml')) as file:
            file.write(dump_units(document))

    # --- players

    def _player_file(self, number):
        return os.path.join(self.player_path, f'{number}.yaml')

    def player_numbers(self):
        if not os.path.exists(self.player_path):
            return []
        numbers = []
        for name in os.listdir(self.player_path):
            stem, extension = os.path.splitext(name)
            if extension == '.yaml' and stem.isdigit():
                numbers.append(int(stem))
        return sorted(numbers)

    def read_player(self, number):
        record = self._read_yaml(self._player_file(number),
                                 f'the file for player {number}')
        if record is None:
            return None
        if record.get('budget') is None:
            # a record this repository wrote always carries one, so a record
            # without one was written by another version or edited by hand.
            # Either way the game is about to be played by rules it was not
            # set up under, which is not something to default past
            raise UnreadableGame(
                f"the file for player {number} at "
                f"{self._player_file(number)} carries no point budget")
        return record

    def write_player(self, number, types, budget):
        with self._replace(self._player_file(number)) as file:
            yaml.dump(
                {'number': number, 'budget': budget, 'types': types}, file,
                Dumper=_DUMPER)

    # --- what a player can see

    def _view_file(self, number):
        return os.path.join(self.player_path, f'{number}_units_seen.yaml')

    def read_view(self, number):
        view = self._read_yaml(self._view_file(number),
                               f'the view for player {number}')
        if view is None:
            return None
        listed = view['units']
        return [] if listed == 'None' or not listed else listed

    def write_view(self, number, document):
        with self._replace(self._view_file(number)) as file:
            file.write(dump_units(document))

    # --- orders, and the commit barrier they signal

    def _orders_file(self, number):
        return os.path.join(self.player_path, f'{number}_units.yaml')

    def has_orders(self, number):
        return os.path.exists(self._orders_file(number))

    def read_orders(self, number):
        return self._read_yaml(self._orders_file(number),
                               f'the orders published by player {number}')

    def write_orders(self, number, document):
        with self._replace(self._orders_file(number)) as file:
            file.write(dump_units(document))

    def clear_orders(self):
        for name in os.listdir(self.player_path):
            if name.endswith('_units.yaml') and not name.endswith('_units_seen.yaml'):
                try:
                    os.remove(os.path.join(self.player_path, name))
                except FileNotFoundError:
                    pass

    def committed_players(self, turn=None):
        """The players whose commit stands for the turn now open.

        Read from the commit markers rather than by listing order files. That
        an order file exists means "committed for this turn" only because the
        server deletes it when it resolves one - the fact was encoded in the
        absence of a deletion, which is not a thing to ask a question of.
        """
        if not os.path.exists(self.player_path):
            return []
        numbers = []
        for name in os.listdir(self.player_path):
            if not name.startswith('commit_'):
                continue
            stem = name[len('commit_'):]
            if not stem.isdigit():
                continue
            if turn is not None and self._committed_turn(int(stem)) != turn:
                continue
            numbers.append(int(stem))
        return sorted(numbers)

    def _commit_marker(self, number):
        return os.path.join(self.player_path, f'commit_{number}')

    def _committed_turn(self, number):
        """The turn this player's commit was for, or None if it does not say.

        A marker written before commits recorded a turn is empty. It still
        means the player has committed at least once, which is all it ever
        meant, so it is read as belonging to no particular turn rather than
        as a game that cannot be opened.
        """
        recorded = self._read_yaml(self._commit_marker(number),
                                   f'the commit by player {number}')
        if not isinstance(recorded, dict):
            return None
        return recorded.get('turn')

    def mark_committed(self, number, turn=None):
        with self._replace(self._commit_marker(number)) as file:
            yaml.dump({'turn': turn}, file, Dumper=_DUMPER)

    def has_committed(self, number):
        return os.path.exists(self._commit_marker(number))

    def clear_commits(self):
        # the marker stays, because it is also the record that this player has
        # committed at some point, which is what ends setup for them. What is
        # spent is the turn it was committed for
        for number in self.committed_players():
            self.mark_committed(number, None)

    # --- work a session has not committed yet

    def _draft_file(self, number):
        return os.path.join(self.player_path, f'{number}_draft.yaml')

    def read_draft(self, number):
        return self._read_yaml(self._draft_file(number),
                               f'the draft held by session {number}')

    def write_draft(self, number, draft):
        with self._replace(self._draft_file(number)) as file:
            yaml.dump(draft, file, Dumper=_DUMPER)

    def clear_draft(self, number):
        # a draft that is not there has already been discarded, which is what
        # was being asked for
        try:
            os.remove(self._draft_file(number))
        except FileNotFoundError:
            pass

    # --- refused orders

    def _rejections_file(self, number):
        return os.path.join(self.player_path, f'{number}_rejected.yaml')

    def read_rejections(self, number):
        rejected = self._read_yaml(self._rejections_file(number),
                                   f'the orders refused for player {number}')
        if rejected is None:
            return []
        return rejected.get('rejected') or []

    def write_rejections(self, number, rejected, turn=None):
        with self._replace(self._rejections_file(number)) as file:
            yaml.dump({'turn': turn, 'rejected': rejected}, file, Dumper=_DUMPER)

    # --- what the turns did
    #
    # One file for the whole log and one per seat, each a list of turns
    # oldest first. Trimmed to the last `HISTORY_TURNS`, because a file an
    # operator is meant to be able to read is one that has to stay readable.

    def _events_file(self, number=None):
        if number is None:
            return os.path.join(self.data_path, 'events.yaml')
        return os.path.join(self.player_path, f'{number}_events.yaml')

    def read_turn_events(self, since=None):
        return self._read_events(self._events_file(), since,
                                 'the log of what the turns did')

    def write_turn_events(self, turn, entries):
        self._write_events(self._events_file(), turn, entries)

    def read_events(self, number, since=None):
        return self._read_events(self._events_file(number), since,
                                 f'what player {number} was told')

    def write_events(self, number, turn, entries):
        self._write_events(self._events_file(number), turn, entries)

    # --- where the flags are

    def _flags_file(self):
        return os.path.join(self.data_path, 'flags.yaml')

    def read_flags(self):
        stored = self._read_yaml(self._flags_file(), 'where the flags are')
        return (stored or {}).get('flags') or []

    def write_flags(self, entries):
        with self._replace(self._flags_file()) as file:
            yaml.dump({'flags': list(entries or [])}, file, Dumper=_DUMPER)

    # --- what a seat has met

    # --- the record of every turn

    def _turn_file(self, turn):
        return os.path.join(self.data_path, 'turns', f'turn_{int(turn)}.yaml')

    def read_turn(self, turn):
        path = self._turn_file(turn)
        if not os.path.exists(path):
            return None
        return self._read_yaml(path, f'the record of turn {turn}')

    def write_turn(self, turn, record):
        path = self._turn_file(turn)
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with self._replace(path) as file:
            yaml.dump(record, file, sort_keys=False, Dumper=_DUMPER)

    def turn_numbers(self):
        folder = os.path.join(self.data_path, 'turns')
        if not os.path.exists(folder):
            return []
        found = []
        for name in os.listdir(folder):
            match = re.match(r'^turn_(\d+)\.yaml$', name)
            if match:
                found.append(int(match.group(1)))
        return sorted(found)

    def _known_types_file(self, number):
        return os.path.join(self.player_path, f'{number}_types_seen.yaml')

    def read_known_types(self, number):
        stored = self._read_yaml(self._known_types_file(number),
                                 f'the types player {number} has met')
        return (stored or {}).get('types') or []

    def write_known_types(self, number, entries):
        with self._replace(self._known_types_file(number)) as file:
            yaml.dump({'types': list(entries or [])}, file, Dumper=_DUMPER)

    def _read_events(self, path, since, what):
        stored = self._read_yaml(path, what)
        turns = (stored or {}).get('turns') or []
        made = []
        for held in turns:
            turn = held.get('turn')
            if since is not None and turn is not None and turn < since:
                continue
            for entry in held.get('events') or []:
                made.append({'turn': turn,
                             **event_record(entry.get('kind'),
                                            entry.get('detail'))})
        return made

    def _stamp(self, path):
        try:
            stat = os.stat(path)
        except FileNotFoundError:
            return None
        return (stat.st_mtime_ns, stat.st_size, stat.st_ino)

    def _feed_turns(self, path):
        """The turns a feed file holds, from memory where the file is the one
        this repository wrote last."""
        cached = self._feeds.get(path)
        if cached is not None and cached[0] == self._stamp(path):
            return list(cached[1])
        stored = self._read_yaml(path, 'a stored feed') or {}
        return list(stored.get('turns') or [])

    def _write_events(self, path, turn, entries):
        turns = [held for held in self._feed_turns(path)
                 if held.get('turn') != turn]
        turns.append({
            'turn': turn,
            # the wording is not stored: it is the domain's, worked out on
            # the way back out, so an old file reads the way the game reads
            'events': [{'kind': _kind_of(entry),
                        'detail': _detail_of(entry)}
                       for entry in entries or []],
        })
        turns.sort(key=lambda held: (held.get('turn') is None,
                                     held.get('turn')))
        kept = turns[-HISTORY_TURNS:]
        with self._replace(path) as file:
            yaml.dump({'turns': kept}, file, Dumper=_DUMPER)
        self._feeds[path] = (self._stamp(path), kept)


def _kind_of(entry):
    """The kind of an entry, whether it arrived as a record or an `Event`."""
    return getattr(entry, 'kind', None) or entry.get('kind')


def _detail_of(entry):
    detail = getattr(entry, 'detail', None)
    if detail is None:
        detail = entry.get('detail') or {}
    return detail


def dump_units(document):
    """A units document as the hand-crafted YAML text the files hold.

    The file layout is a `board` mapping, a `turn` and `player` scalar (each
    either a number or `None`), and a `units` sequence of flow mappings. The
    empty case writes `units: None` rather than `units: []`, because that is
    what the files already held and everything that reads them handles that
    string. Byte-identical with what `serialise_units` used to produce.
    """
    board = document.get('board') or {}
    size_x = board.get('size_x')
    size_y = board.get('size_y')
    text = "board: {" + f" size_x: {size_x}, size_y: {size_y}" + "}\n"
    turn = document.get('turn')
    if turn is not None:
        text += f"turn: {turn}\n"
    text += f"player: {document.get('player')}\n"

    units = document.get('units') or []
    if not units:
        text += "units: None\n"
        return text

    text += "units:\n"
    for unit in units:
        text += "  - { " + _unit_line(unit) + " }\n"
    return text


def _unit_line(unit):
    """One unit as the body of a YAML flow mapping, without the braces."""
    # numbers stay as numbers so a player number that went out as text does
    # not come back as text and no longer match the integer the rest of the
    # game knew the player by
    return (
        f"id: {unit.get('id')}, "
        f"player: {unit.get('player')}, "
        f'type: "{unit.get("type")}", '
        f'name: "{unit.get("name")}", '
        f'symbol: "{unit.get("symbol")}", '
        # left out where there is none to write, so that a reader sees a
        # record with no sprite rather than one called "None"
        + (f'sprite: "{unit["sprite"]}", ' if unit.get('sprite') else '') +
        f"attack: {unit.get('attack')}, "
        f"health: {unit.get('health')}, "
        f"energy: {unit.get('energy')}, "
        # the design, so that a type learned by contact is the type as its
        # owner built it and not the state the unit was in when it was met
        f"type_attack: {unit.get('type_attack')}, "
        f"type_health: {unit.get('type_health')}, "
        f"type_energy: {unit.get('type_energy')}, "
        f"type_sight: {unit.get('type_sight') or 1}, "
        f"x: {unit.get('x')}, y: {unit.get('y')}, "
        f"state: {unit.get('state')}, direction: {unit.get('direction')}, "
        f"destroyed: {unit.get('destroyed')}, on_board: {unit.get('on_board')}"
        # written for every unit, not only the carrier: a record that says
        # nothing about the flag is a record every reader has to guess at,
        # and the two other booleans beside it are always written too
        f", flag: {bool(unit.get('flag'))}"
        # the controller's state, where the reader is entitled to it: a view
        # written for a seat carries none of it for the other seats' units
        + (_controller_line(unit) if 'type_compute' in unit else '')
    )


def _controller_line(unit):
    """A unit's controller state as the tail of its flow mapping.

    Memory and the inbox are lists of lists, written as JSON, which YAML
    reads as flow sequences.
    """
    return (
        f", type_compute: {unit.get('type_compute')}"
        f", meter: {unit.get('meter') or 0}"
        f", asleep: {unit.get('asleep') or 0}"
        f", memory: {json.dumps(unit.get('memory') or [])}"
        f", inbox: {json.dumps(unit.get('inbox') or [])}"
    )


class _Replacement:
    """A file being written under a temporary name, to be renamed into place.

    Renamed only when the body finishes without raising: a write that fails
    part way leaves the target as it was and the temporary behind, which
    nothing lists and nothing reads.
    """

    def __init__(self, path):
        self.path = path
        # the process number keeps two writers of the same file from sharing a
        # temporary; the suffix after `.yaml` is what makes it invisible to
        # everything that classifies a game's files by name
        self.temporary = f'{path}.writing-{os.getpid()}'
        self.file = None

    def __enter__(self):
        self.file = open(self.temporary, 'w', encoding='utf-8')
        return self.file

    def __exit__(self, kind, value, traceback):
        self.file.close()
        if kind is None:
            os.replace(self.temporary, self.path)
            return False
        try:
            os.remove(self.temporary)
        except OSError:
            pass
        return False
