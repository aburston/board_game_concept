"""Pytest wiring shared by the suite.

The `backend` marker names which of the two storage backends a test is
about. A test that reaches into `data/*.yaml` files, reads
`repository.player_path`, or otherwise depends on the YAML file layout is
marked `@pytest.mark.backend('yaml')`; one that asserts on rows or on
`SqliteGameRepository` state is marked `@pytest.mark.backend('sqlite')`.
An unmarked test is meant to pass on either backend.

The active backend comes from the `BOARD_GAME_BACKEND` environment
variable (default: `yaml`, so `pytest` on its own runs the same suite it
always ran). A test whose marker names another backend is skipped for
this run.
"""

import os


BACKEND_ENV = 'BOARD_GAME_BACKEND'
ACTIVE_BACKEND = os.environ.get(BACKEND_ENV, 'yaml')


def pytest_configure(config):
    config.addinivalue_line(
        'markers',
        "backend(name): the storage backend this test is about "
        "('yaml' or 'sqlite'). An unmarked test runs on either backend.")
    config.addinivalue_line(
        'markers',
        "slow: plays a game through the real roles; run with `-m slow`, "
        "left out of a plain run.")


def pytest_collection_modifyitems(config, items):
    import pytest
    if 'slow' not in (config.getoption('-m') or ''):
        for item in items:
            if item.get_closest_marker('slow'):
                item.add_marker(pytest.mark.skip(
                    reason='a slow test: run with `pytest -m slow`'))

    for item in items:
        marker = item.get_closest_marker('backend')
        if marker is None:
            continue
        pinned = marker.args[0] if marker.args else marker.kwargs.get('name')
        if pinned != ACTIVE_BACKEND:
            item.add_marker(pytest.mark.skip(
                reason=f"pinned to {pinned!r}; running under "
                       f"{ACTIVE_BACKEND!r}"))


# --- authenticating against the HTTP tier
#
# Every suite that drives the served game needs an account now, so the
# machinery for making one lives here rather than in each of them. The point
# is that a suite changes by asking for a fixture, not by being rewritten.

import pytest  # noqa: E402


ADMIN_PASSWORD = 'admin-secret'
OBSERVER_PASSWORD = 'observer-secret'
PLAYER_PASSWORD = 'player-secret'


def _store_of(app):
    """A store for the test's own thread.

    The app builds one per request for thread-safety, so a test that reaches
    round the outside builds its own the same way rather than borrowing a
    connection that belongs to a request.
    """
    return app.config['ACCOUNT_STORE_FACTORY']()


def make_admin(app, password=ADMIN_PASSWORD):
    """The administrator, with its password changed so it may act.

    A store creates `admin` needing a change, and an account needing one may
    do nothing but change it - so every suite that acts as the administrator
    has to get past that first.
    """
    from board_game_concept.service import accounts

    store = _store_of(app)
    administrator = store.read_account_by_name('admin')
    if administrator.must_change:
        accounts.change_password(store, administrator, 'admin', password)
    return store.read_account_by_name('admin')


def make_observer(app, password=OBSERVER_PASSWORD):
    """The observer, with its password changed so it may act."""
    from board_game_concept.service import accounts

    store = _store_of(app)
    observer = store.read_account_by_name('observer')
    if observer.must_change:
        accounts.change_password(store, observer, 'observer', password)
    return store.read_account_by_name('observer')


def make_player(app, username, password=PLAYER_PASSWORD):
    """A registered account, or the one already registered under that name."""
    from board_game_concept.service import accounts

    store = _store_of(app)
    existing = store.read_account_by_name(username)
    if existing is not None:
        return existing
    return accounts.register(store, username, password)


def token_for(app, account, label=None):
    """A token identifying this account."""
    from board_game_concept.service import accounts

    return accounts.mint_token(_store_of(app), account, label=label)


def authorise(app, gameno, number, username=None, holder=None):
    """Bearer headers for an account entitled to act as this number.

    0 is the administrator and 1000 the observer, each with its password
    changed; anything else is a registered account holding that seat. The
    seat is claimed directly through the store rather than through
    `service.accounts.claim_seat`, so that a suite can set up a game that has
    already started - which claiming would rightly refuse.

    After this returns, the named account holds the seat: that is what every
    caller assumes of it, so it is made true rather than left to whatever the
    store happened to hold already.

    `holder` names which account should hold a player seat: `'admin'` for the
    administrator, anything else for the registered player made today. A seat
    is a membership row and the row does not record what kind of account holds
    it, so the administrator holding one is arranged exactly as a player
    holding one is - which is the point of being able to ask for it here.
    """
    from board_game_concept.service import identity

    if number == identity.ADMINISTRATOR:
        account = make_admin(app)
    elif number == identity.OBSERVER:
        account = make_observer(app)
    else:
        account = (make_admin(app) if holder == 'admin'
                   else make_player(app, username or f'player{number}'))
        store = _store_of(app)
        # the seat is made to be this account's, rather than claimed only when
        # nobody holds it. Skipping the claim for a seat somebody else held
        # handed back a token that could not act as the seat, and the test
        # failed on entitlement instead of on what it was testing
        held_by = store.read_membership(str(gameno), number)
        if held_by != account.account_id:
            if held_by is not None:
                store.release_seat(str(gameno), number)
            store.claim_seat(str(gameno), number, account.account_id)
    return {'Authorization': f'Bearer {token_for(app, account)}'}


@pytest.fixture(name='authorise')
def _authorise():
    """`authorise(app, gameno, number)` -> headers proving that identity."""
    return authorise


@pytest.fixture(name='make_token')
def _make_token():
    """`make_token(app, gameno, number)` -> a bare token for a subprocess.

    What the end-to-end suites need: they run a role as a subprocess with
    `BOARD_GAME_TOKEN` in its environment rather than making requests
    themselves.
    """
    def make(app, gameno, number, username=None, holder=None):
        headers = authorise(app, gameno, number, username=username,
                            holder=holder)
        return headers['Authorization'].split(' ', 1)[1]
    return make


class _AuthorisingClient:
    """A test client that proves whatever identity the path names.

    The number a request is for is already in the path - which is the whole
    reason the guard checks it rather than looking it up - so a client can
    read it back out and present a credential for it. That keeps a suite
    about the game about the game: it makes the same calls it always made,
    and the entitlement it needs is arranged around it.

    Whether the guard actually refuses is not this client's business and is
    not tested through it. `test_http_auth.py` drives the raw client for
    that, and each suite that uses this one keeps a case proving its own
    surface is guarded.
    """

    _PATH = None  # set below, once `re` is imported

    def __init__(self, app):
        self._app = app
        self._client = app.test_client()

    def _headers_for(self, path, given):
        import re

        headers = dict(given or {})
        if 'Authorization' in headers:
            return headers
        match = re.match(r'/games/([^/]+)/players/(\d+)(/|$)', path)
        if match is None:
            # a route that names no number still needs an account; the
            # administrator is the identity entitled to every game
            match_game = re.match(r'/games/([^/]+)', path)
            if match_game is None:
                return headers
            headers.update(authorise(self._app, match_game.group(1), 0))
            return headers
        gameno, number = match.group(1), int(match.group(2))
        headers.update(authorise(self._app, gameno, number))
        return headers

    def _call(self, method, path, **kwargs):
        kwargs['headers'] = self._headers_for(path, kwargs.get('headers'))
        return getattr(self._client, method)(path, **kwargs)

    def get(self, path, **kwargs):
        return self._call('get', path, **kwargs)

    def post(self, path, **kwargs):
        return self._call('post', path, **kwargs)

    def delete(self, path, **kwargs):
        return self._call('delete', path, **kwargs)

    def put(self, path, **kwargs):
        return self._call('put', path, **kwargs)

    @property
    def raw(self):
        """The unauthenticated client, for testing that the guard refuses."""
        return self._client

    @property
    def app(self):
        return self._app


def authorising_client(app):
    """A test client that carries the entitlement each path calls for."""
    return _AuthorisingClient(app)


@pytest.fixture(name='authorising_client')
def _authorising_client():
    return authorising_client


def make_token_for(app, gameno, number, username=None, holder=None):
    """A bare token proving this identity, for a subprocess or a session.

    The same arrangement `authorise` makes, handed back as the token string
    rather than as a header - which is what a role reads from
    `BOARD_GAME_TOKEN`, and what `HttpSession` takes directly.
    """
    return authorise(app, gameno, number, username=username,
                     holder=holder)['Authorization'].split(' ', 1)[1]


def past_basics(campaign):
    """Say a campaign has won Basics, without the fights: for a test about
    Workshop or Freeplay, which begin there."""
    from board_game_concept.service.campaign import basics

    document = campaign.read()
    for level in basics():
        kept = document['steps'].setdefault(level.key, {})
        kept.setdefault('fought', 1)
        kept.setdefault('won', 1)
    campaign.store.write(campaign.account_id, document)
    return campaign


def past_workshop(campaign, command=0):
    """The same of Workshop as well, and of so many levels of Command."""
    from board_game_concept.service.campaign import command_levels, last_step

    past_basics(campaign)
    document = campaign.read()
    document['won'] = list(range(1, last_step() + 1))
    for level in command_levels()[:command]:
        document['steps'].setdefault(level.key, {}).update(fought=1, won=1)
    campaign.store.write(campaign.account_id, document)
    return campaign


def past_hacker(campaign, levels):
    """Say a campaign has won so many levels of Hacker, without the fights.
    Each holds what the first is given, or what was made of it."""
    from board_game_concept.service.campaign import hacker_levels

    document = campaign.read()
    for level in hacker_levels()[:levels]:
        document['steps'].setdefault(level.key, {}).update(fought=1, won=1)
    campaign.store.write(campaign.account_id, document)
    return campaign


# --- what judges balance, and what does not

# The levels, their targets, their reference armies and the programs they are
# played with were measured on a board of 8 by 8 where nothing was seen before
# it was fought. They are to be tuned again once the larger board and sight
# have been played by hand. Until then a test of whether a level is won, by
# whom, how fast or how often may fail; nothing else may be marked with this
retuning = pytest.mark.xfail(strict=False, reason=(
    'the campaign is not yet retuned for the 16 by 16 board and sight'))


@pytest.fixture
def easy_targets(monkeypatch):
    """Every level's targets for turns and ticks out of the way, for a test
    of how stars are earned, kept and told and not of how well a level is
    won. Those for points stand: a budget does not depend on the board."""
    from board_game_concept.service import campaign as service
    for level in service.levels():
        if level.targets:
            monkeypatch.setattr(level, 'targets', dict(
                level.targets, turns=999, ticks=999999))


@pytest.fixture
def winnable(monkeypatch, easy_targets):
    """Basics as it can be won from end to end, for the walks that are of the
    screens and need the next level open. The army level six ships with does
    not win on the larger board; with one Line further forward it does."""
    from board_game_concept.service import campaign as service
    sixth = service.basics()[5]
    monkeypatch.setattr(sixth, 'reference', dict(
        sixth.reference, units=[
            dict(unit, y=12) if unit['name'] == 'line3' else unit
            for unit in sixth.reference['units']]))
