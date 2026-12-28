"""The server inside an app: started by a host process, for one player.

`bgcapiserver` is a program somebody runs in a terminal; this is the same
Flask app started on a thread of a program that is something else - the
Android app under `android/`, whose one screen is a browser pointed at it.
Everything about that which is not Android is here, so it can be tested
without a phone.

The app is one person's, so there is one player account, made the first time
and signed in to every time. It is an ordinary player account: nothing about
the server behaves differently for being in here, and there is no switch that
turns signing in off. The page is told there is only the one, and shows no name
and no way to sign out, as nobody could sign in again. What the host has that a browser does not is the store
itself, which it mints a token from.

Loopback keeps the network out and not the phone's other apps, and the
served contract answers some requests with no account: it has to, to give
anybody one. So here everything is behind a key that only the host is given,
which it puts in its browser as the `APP_COOKIE` cookie.
"""

import errno
import secrets
import socket
import threading

from werkzeug.http import parse_cookie
from werkzeug.serving import make_server
from werkzeug.wrappers import Response

from ..service import accounts
from ..service.errors import GameError
from ..storage.account_store import make_account_store
from ..storage.sqlite_account_store import new_token, session_expiry
from .app import create_app


HOST = '127.0.0.1'

# fixed, because what the page keeps in the browser is kept by address and an
# address includes the port: another port each time would forget the volume
# each time. Not `bgcapiserver`'s, which may be running on the same phone
PORT = 45679

PLAYER = 'player'

# the app is the campaign alone for now: its page is told to offer no games
# against other players. Making this true is all it takes to offer them again
MULTIPLAYER = False

# what proves that a request is from the host's own page. Not the session's
# cookie, which signing out takes away from a page that has still to work
APP_COOKIE = 'bgc_app'

# the backend is named rather than left to the environment: what an app was
# given yesterday has to be found where it was put
BACKEND = 'sqlite'

# what the tokens made here are labelled, so the next start can end them
_LABEL = 'app'

_starting = threading.Lock()
# by home, the server and its key
_running = {}


def start(home, port=PORT):
    """Serve the game kept in `home`, and return `(url, token, key)`.

    `token` proves the one player; a browser sends it as the
    `auth.SESSION_COOKIE` cookie. `key` proves the browser is the host's, and
    goes in the `APP_COOKIE` cookie; without it nothing is answered. Asked
    again in the same process - Android makes a screen again without starting
    the process again - it answers with the server already running, its key,
    and a fresh token.
    """
    with _starting:
        if home not in _running:
            listening = _listen(port)
            try:
                key = secrets.token_urlsafe(32)
                app = _only_for(
                    key, create_app(base_path=home, backend=BACKEND,
                                    multiplayer=MULTIPLAYER,
                                    one_player=True))
                # the socket is handed over rather than named: given an
                # address in use, `make_server` prints and exits the process,
                # which here is the whole app
                server = make_server(HOST, listening.getsockname()[1], app,
                                     threaded=True, fd=listening.fileno())
            finally:
                # `make_server` serves a duplicate of it
                listening.close()
            threading.Thread(target=server.serve_forever, daemon=True,
                             name='board-game-server').start()
            _running[home] = server, key
        server, key = _running[home]
        return f'http://{HOST}:{server.port}/', _token(home), key


def stop(home):
    """Stop serving `home`. For a test; an app is stopped by its system."""
    with _starting:
        server, _key = _running.pop(home)
        server.shutdown()
        server.server_close()


def _only_for(key, app):
    """`app`, for requests that carry `key`; an empty 403 for any other.

    Around the app rather than in it, so that a page, a file, a route that
    is not written yet and a path that is not there are all behind it, and so
    that a server anybody else runs has no such thing to turn on.
    """
    wanted = key.encode()

    def guarded(environ, start_response):
        given = parse_cookie(environ).get(APP_COOKIE, '')
        if secrets.compare_digest(given.encode('utf-8', 'replace'), wanted):
            return app(environ, start_response)
        return Response(status=403)(environ, start_response)
    return guarded


def _listen(port):
    listening = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listening.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listening.bind((HOST, port))
        listening.listen()
    except OSError as error:
        listening.close()
        if error.errno == errno.EADDRINUSE:
            raise GameError(
                f'port {port} on this device is already in use by another '
                'app; close it and try again') from error
        raise
    return listening


def _token(home):
    """A token for the one player, who is made if this is the first time."""
    store = make_account_store(BACKEND, home)
    _close_the_front_door(store)
    account = store.read_account_by_name(PLAYER)
    if account is None:
        # nobody is told this password, because nobody is asked for it
        account = accounts.register(store, PLAYER, secrets.token_urlsafe(32))
    for session in store.sessions_of(account.account_id):
        if session['label'] == _LABEL:
            store.delete_session(session['token'])
    token = new_token()
    store.create_session(account.account_id, token,
                         session_expiry(minted=True), label=_LABEL)
    return token


def _close_the_front_door(store):
    """Give the accounts every store is made with passwords nobody knows.

    `admin` and `observer` are made with passwords the README prints, for an
    operator to change. There is no operator here, and any other app on the
    phone can reach a loopback port.
    """
    for account in store.accounts():
        if account.must_change:
            store.set_password(account.account_id, accounts.hash_password(
                secrets.token_urlsafe(32)))
