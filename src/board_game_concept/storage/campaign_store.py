"""Keeping a campaign: one document for each account.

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
"""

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

# what an account may be called on disk. Account identifiers are made by the
# account store and are numbers; this is the edge that stops anything else
# becoming a path
_ACCOUNT = re.compile(r'^[A-Za-z0-9_-]+$')


class UnreadableCampaign(GameDataError):
    """A campaign's document is there and cannot be read."""


class CampaignStore:
    """Where campaigns are kept. Subclasses say how a document is stored."""

    backend = None

    def __init__(self, base_path=None):
        if base_path is None:
            # imported here rather than at the top: `cli.session` imports
            # the storage modules, so a module-level import would be a cycle
            from ..cli.session import default_base_path
            base_path = default_base_path()
        self.base_path = base_path

    # --- where an account's campaign lives

    def root(self, account_id):
        """The directory of this account's campaign: its document, and the
        `games` directory its fights are kept under. It is also the base
        path a repository for one of those fights is made with."""
        name = str(account_id)
        if not _ACCOUNT.match(name):
            raise ValueError(f'not an account a campaign can be kept for: '
                             f'{account_id!r}')
        return os.path.join(self.base_path, DIRECTORY, name)

    def _ensure(self, account_id):
        root = self.root(account_id)
        os.makedirs(root, exist_ok=True)
        return root

    # --- taking turns

    def held(self, account_id):
        """Hold this account's campaign while it is changed or fought.

        Used as a context manager, around a read and the write that follows
        from it, so that two requests changing one campaign are applied one
        after the other. Another account's campaign is not held by it. Not
        re-entrant: a caller holds a campaign once.
        """
        root = self._ensure(account_id)
        return lock.Holding(os.path.join(root, '.lock')).take()

    # --- the document

    def read(self, account_id):
        """This account's campaign as plain data, or None if it has none."""
        raise NotImplementedError

    def write(self, account_id, document):
        """Replace this account's campaign, whole or not at all."""
        raise NotImplementedError

    # --- the fights kept beside it

    def fights(self, account_id):
        """The names of the fight games kept for this account, in order."""
        try:
            entries = os.listdir(os.path.join(self.root(account_id), 'games'))
        except FileNotFoundError:
            return []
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

    def _path(self, account_id):
        return os.path.join(self.root(account_id), 'campaign.yaml')

    def read(self, account_id):
        path = self._path(account_id)
        try:
            with open(path, encoding='utf-8') as file:
                return yaml.load(file, Loader=_LOADER)
        except FileNotFoundError:
            return None
        except yaml.YAMLError as error:
            raise UnreadableCampaign(
                f'could not read the campaign at {path}') from error

    def write(self, account_id, document):
        self._ensure(account_id)
        path = self._path(account_id)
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

    def _path(self, account_id):
        return os.path.join(self.root(account_id), 'campaign.sqlite3')

    def _connect(self, account_id):
        connection = sqlite3.connect(self._path(account_id),
                                     timeout=lock.TIMEOUT)
        connection.execute(
            'CREATE TABLE IF NOT EXISTS campaign ('
            'id INTEGER PRIMARY KEY CHECK (id = 1), document TEXT NOT NULL)')
        return connection

    def read(self, account_id):
        path = self._path(account_id)
        if not os.path.exists(path):
            return None
        connection = self._connect(account_id)
        try:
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

    def write(self, account_id, document):
        self._ensure(account_id)
        text = json.dumps(document, sort_keys=True)
        connection = self._connect(account_id)
        try:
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
        from ..cli.session import default_backend
        backend = default_backend()
    if backend == 'yaml':
        return YamlCampaignStore(base_path)
    if backend == 'sqlite':
        return SqliteCampaignStore(base_path)
    raise ValueError(f'unknown backend: {backend}')
