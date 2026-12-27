"""Keeping campaigns: three saves for each account, a document for each.

A campaign is small - an army of types with their rules, a formation for
each step, what has been won and the best scores - and it is read and
written whole, so its store has two words, `read` and `write`, and a third
for taking turns. It is kept in the backend the deployment keeps its
accounts and games in: `campaign.yaml` or `campaign.sqlite3`, inside
`<base>/campaigns/<account>/`.

The fight games an account's campaign keeps live beside the document, under
`<base>/campaigns/<account>/games/`, as ordinary games in an ordinary
repository. The registry lists `<base>/games` and so never sees them; nothing
has to be told to hide them.

An account has several campaigns, its saves. Each has an id, given once and
never again, and an index says which id each save's number holds and which
number is being played: `saves.yaml` or `saves.sqlite3`, beside the first
campaign and apart from it, so that damage to one save does not take the
others with it. The campaign with id 1 is kept where an account's one campaign
was before there were saves, and an account with no index has that one and no
other; any other id has a directory of its own, `saves/<id>/`, laid out alike.
A store is of one save, the first unless `at` was asked for another, and the
lock and the index are the account's whichever it is.
"""

import copy
import json
import os
import re
import shutil
import sqlite3

import yaml

from ..service.errors import GameDataError
from . import lock

_DUMPER = getattr(yaml, 'CSafeDumper', yaml.SafeDumper)
_LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

# the directory campaigns live under, beside `games`
DIRECTORY = 'campaigns'

# the directory every save but the first has its own under
SAVES = 'saves'

# the save that is where a campaign was before there were several
FIRST = 1

# what an account with no index has: the campaign it may have from before
UNINDEXED = {'version': 1, 'playing': 1, 'next': 2, 'saves': {'1': FIRST}}

# what an account may be called on disk. Account identifiers are made by the
# account store and are numbers; this is the edge that stops anything else
# becoming a path
_ACCOUNT = re.compile(r'^[A-Za-z0-9_-]+$')


class UnreadableCampaign(GameDataError):
    """A campaign's document is there and cannot be read."""


def _names_in(directory):
    try:
        return sorted(os.listdir(directory))
    except FileNotFoundError:
        return []


class CampaignStore:
    """Where campaigns are kept. Subclasses say how a document is stored."""

    backend = None

    # what the files a document is kept in end with
    suffix = None

    def __init__(self, base_path=None, save=FIRST):
        self.save = int(save)
        if base_path is None:
            # imported here rather than at the top: `cli.session` imports
            # the storage modules, so a module-level import would be a cycle
            from .deployment import default_base_path
            base_path = default_base_path()
        self.base_path = base_path

    def at(self, save):
        """This store, of the save with this id."""
        return type(self)(self.base_path, save)

    # --- where an account's campaign lives

    def account_root(self, account_id):
        """The directory of all this account's saves, their index and the
        lock on them."""
        name = str(account_id)
        if not _ACCOUNT.match(name):
            raise ValueError(f'not an account a campaign can be kept for: '
                             f'{account_id!r}')
        return os.path.join(self.base_path, DIRECTORY, name)

    def root(self, account_id):
        """The directory of this account's campaign: its document, and the
        `games` directory its fights are kept under. It is also the base
        path a repository for one of those fights is made with."""
        root = self.account_root(account_id)
        if self.save == FIRST:
            return root
        return os.path.join(root, SAVES, str(self.save))

    def _path(self, account_id):
        return os.path.join(self.root(account_id), f'campaign.{self.suffix}')

    def _index_path(self, account_id):
        return os.path.join(self.account_root(account_id),
                            f'saves.{self.suffix}')

    # --- taking turns

    def held(self, account_id):
        """Hold this account's campaign while it is changed or fought.

        Used as a context manager, around a read and the write that follows
        from it, so that two requests changing one campaign are applied one
        after the other. Another account's campaign is not held by it, and
        this account's other saves are. Not re-entrant: a caller holds a
        campaign once.
        """
        root = self.account_root(account_id)
        os.makedirs(root, exist_ok=True)
        return lock.Holding(os.path.join(root, '.lock')).take()

    # --- the document

    def read(self, account_id):
        """This account's campaign as plain data, or None if it has none."""
        return self._read(self._path(account_id))

    def write(self, account_id, document):
        """Replace this account's campaign, whole or not at all."""
        os.makedirs(self.root(account_id), exist_ok=True)
        self._write(self._path(account_id), document)

    def _read(self, path):
        """The document kept in this file, or None if there is no file."""
        raise NotImplementedError

    def _write(self, path, document):
        """Replace the document kept in this file, whole or not at all."""
        raise NotImplementedError

    # --- which saves there are

    def read_index(self, account_id):
        """Which id each save's number holds, the number being played, and
        the id the next new save is given."""
        return (self._read(self._index_path(account_id))
                or copy.deepcopy(UNINDEXED))

    def write_index(self, account_id, index):
        """Replace the index, whole or not at all. What it no longer names
        is not a save from then on, and `sweep` takes it away."""
        os.makedirs(self.account_root(account_id), exist_ok=True)
        self._write(self._index_path(account_id), index)

    def sweep(self, account_id):
        """Delete every campaign the index does not name, with its fights:
        those just cleared, and any whose clearing was interrupted here."""
        root = self.account_root(account_id)
        named = {int(save) for save
                 in self.read_index(account_id)['saves'].values()}
        if FIRST not in named:
            # its directory holds the others too, and stays
            for name in _names_in(root):
                if name.startswith('campaign.'):
                    os.remove(os.path.join(root, name))
            shutil.rmtree(os.path.join(root, 'games'), ignore_errors=True)
        saves = os.path.join(root, SAVES)
        for name in _names_in(saves):
            if not name.isdigit() or int(name) not in named:
                shutil.rmtree(os.path.join(saves, name), ignore_errors=True)

    # --- the fights kept beside it

    def fights(self, account_id):
        """The names of the fight games kept for this account, in order."""
        entries = _names_in(os.path.join(self.root(account_id), 'games'))
        return sorted(entry[1:] for entry in entries if entry.startswith('_'))

    def remove_fight(self, account_id, fight):
        """Delete one fight's game. Removing one that is not there is not an
        error: it is what was wanted."""
        name = str(fight)
        if not _ACCOUNT.match(name):
            raise ValueError(f'not a fight: {fight!r}')
        shutil.rmtree(os.path.join(self.root(account_id), 'games',
                                   f'_{name}'), ignore_errors=True)


class YamlCampaignStore(CampaignStore):
    """A campaign as `campaign.yaml`, replaced by a rename."""

    backend = 'yaml'
    suffix = 'yaml'

    def _read(self, path):
        try:
            with open(path, encoding='utf-8') as file:
                return yaml.load(file, Loader=_LOADER)
        except FileNotFoundError:
            return None
        except (yaml.YAMLError, UnicodeDecodeError) as error:
            raise UnreadableCampaign(
                f'could not read the campaign at {path}') from error

    def _write(self, path, document):
        # written beside its target and renamed into place, so that a reader
        # sees the campaign as it was or as it is and a writer that dies
        # leaves the one that was
        temporary = f'{path}.writing-{os.getpid()}'
        try:
            with open(temporary, 'w', encoding='utf-8') as file:
                yaml.dump(document, file, Dumper=_DUMPER, sort_keys=True)
            os.replace(temporary, path)
        except BaseException:
            try:
                os.remove(temporary)
            except OSError:
                pass
            raise


class SqliteCampaignStore(CampaignStore):
    """A campaign as one row of `campaign.sqlite3`, replaced in a
    transaction."""

    backend = 'sqlite'
    suffix = 'sqlite3'

    @staticmethod
    def _table(connection):
        connection.execute(
            'CREATE TABLE IF NOT EXISTS campaign ('
            'id INTEGER PRIMARY KEY CHECK (id = 1), document TEXT NOT NULL)')

    def _read(self, path):
        if not os.path.exists(path):
            return None
        connection = sqlite3.connect(path, timeout=lock.TIMEOUT)
        try:
            self._table(connection)
            row = connection.execute(
                'SELECT document FROM campaign WHERE id = 1').fetchone()
        except sqlite3.DatabaseError as error:
            raise UnreadableCampaign(
                f'could not read the campaign at {path}') from error
        finally:
            connection.close()
        if row is None:
            return None
        try:
            return json.loads(row[0])
        except ValueError as error:
            raise UnreadableCampaign(
                f'could not read the campaign at {path}') from error

    def _write(self, path, document):
        text = json.dumps(document, sort_keys=True)
        connection = sqlite3.connect(path, timeout=lock.TIMEOUT)
        try:
            self._table(connection)
            with connection:
                connection.execute(
                    'INSERT INTO campaign (id, document) VALUES (1, ?) '
                    'ON CONFLICT(id) DO UPDATE SET document=excluded.document',
                    (text,))
        finally:
            connection.close()


def make_campaign_store(backend=None, base_path=None):
    """The campaign store for this backend: the one that drives the
    deployment's games and accounts drives its campaigns."""
    if backend is None:
        from .deployment import default_backend
        backend = default_backend()
    if backend == 'yaml':
        return YamlCampaignStore(base_path)
    if backend == 'sqlite':
        return SqliteCampaignStore(base_path)
    raise ValueError(f'unknown backend: {backend}')
