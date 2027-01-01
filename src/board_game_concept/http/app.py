"""The Flask app that serves the read side.

Reads only. `POST` and long-poll are later steps. Each read is one request;
each request opens a `Game` for its player, calls `load()`, and returns the
JSON view - no app-level cache to disagree with the game.

The route paths carry the player number because that is what `Game(
repository, number)` takes today. When authentication lands, the identity
moves to a token and the path stops carrying it.
"""

import time

from flask import Flask, jsonify, request

from ..domain import blood
from ..domain.blood import CompilerFault
from ..storage import deployment
from ..service import games as game_ops
from ..service import identity, replay
from ..service.commands import as_record as _AS_RECORD, from_record
from ..service.errors import (AccountError, GameDataError, GameError,
                              NoSuchGame, NoSuchPlayer, SaveChanged,
                              UnreadableGame)
from ..service.turn import _awaited_players
from ..storage.lock import GameIsBusy
from ..storage.account_store import make_account_store
from .. import Game
from . import auth as auth_module
from . import campaign_routes as campaign_module
from . import registry as registry_module
from . import sessions as sessions_module
from . import seats as seats_module
from . import views as views_module
from .auth import acts_as_number, authenticated


# the long-poll wait budget: short enough to keep a proxy happy, long
# enough that a client is not making a fresh request every second.
# `POLL_INTERVAL` matches `notify.py`'s FIFO cadence so latency is the same
# across transports. Tests override `WAIT_BUDGET` down to something small
WAIT_BUDGET = 25.0
POLL_INTERVAL = 0.2


VIEW_BUILDERS = {
    'board': lambda data: views_module.board_view(
        data.getBoard(), flags=data.repository.read_flags()),
    'units': lambda data: views_module.units_view(
        data.getBoard(), seat=(None if data.sees_everything
                               else data.player_number)),
    'types': lambda data: views_module.types_view(data.getPlayers()),
    'players': lambda data: views_module.players_view(
        data.getPlayers(), data.getEliminated(), data.getBoard()),
    'pending': lambda data: views_module.pending_view(
        data.getPlayers(), data.getBoard()),
    # where this seat may deploy during setup. Published so a client can show
    # the limit without knowing the rule, and read from the same helper the
    # deployment refusals ask, so the two cannot disagree
    'placement': lambda data: views_module.placement_view(
        data.player_number, data.getPlayers(), data.getBoard()),
    # what this session has met, rather than what it is in contact with now.
    # A session entitled to the whole game has met everything, so it is given
    # the types it can already see rather than a second record of its own
    'designs': lambda data: (
        views_module.types_seen_view(
            views_module.types_view(data.getPlayers()), met=False)
        if identity.sees_everything(data.player_number)
        else views_module.types_seen_view(
            data.repository.read_known_types(data.player_number))),
    # where every flag is. Read from what the resolution published, so a seat
    # is given every flag whatever contact it has made - the one thing
    # `visibility` discloses without it
    'flags': lambda data: views_module.flags_view(data.repository.read_flags()),
    # what the turns did, as this session was told it. A view rather than a
    # route of its own, so that `show events` at a command line and the panel
    # under the board are one thing asked for in one way
    'events': lambda data: (
        data.repository.read_turn_events()
        if identity.sees_everything(data.player_number)
        else data.repository.read_events(data.player_number)),
}

VIEWS_THAT_NEED_A_BOARD = ('board', 'units', 'pending', 'placement')


def _account_store_factory(base_path, backend=None, account_store=None):
    """How this app opens the account store, and the store made once now.

    A factory rather than a store, for the reason `create_app` builds a
    repository per request: a SQLite connection belongs to the thread that
    opened it, and the app is served threaded. `ensure()` is called once
    here so the two system accounts exist before the first request; each
    request then opens its own store against the same files.

    The backend is the game's backend. One choice drives both, so a
    deployment is YAML or SQLite and never a mixture of the two.
    """
    if account_store is not None:
        account_store.ensure()
        return lambda: account_store
    resolved = backend or deployment.default_backend()
    make_account_store(resolved, base_path).ensure()
    return lambda: make_account_store(resolved, base_path)


def create_app(base_path=None, backend=None, account_store=None,
               multiplayer=True, one_player=False):
    """A Flask app configured for a games directory.

    `base_path` is what `YamlGameRepository`/`SqliteGameRepository` take:
    the directory the `games/` tree lives under. Defaults to the process
    working directory, matching the CLI binaries. `backend` overrides the
    default backend chosen by `deployment.default_backend()`.

    `account_store` is where accounts, seats and tokens are kept. It is one
    store for the whole server rather than one per game, and it is ensured
    once at startup - which is what creates `admin` and `observer` the first
    time a server is run.

    `multiplayer` is whether players are offered games against one another,
    which is said to whoever asks who they are. It is what an interface shows
    and not a permission: the routes are the same either way. `one_player` is
    whether it is ever only one player's, signed in for them, who is then not
    shown a name or a way to sign out; it too is only what is shown.
    """
    # `static_folder` is the directory beside this module; Flask serves it
    # at `/static` and refuses a path that climbs out of it. Everything under
    # it is a plain file - no build step, no package manager, nothing
    # generated
    # a compiler asked for and not there is said now, not at the first program
    blood.using()
    app = Flask(__name__, static_folder='static', static_url_path='/static')
    app.config['BASE_PATH'] = base_path or deployment.default_base_path()
    app.config['BACKEND'] = backend
    app.config['MULTIPLAYER'] = bool(multiplayer)
    app.config['ONE_PLAYER'] = bool(one_player)
    app.config['ACCOUNT_STORE_FACTORY'] = _account_store_factory(
        app.config['BASE_PATH'], backend, account_store)

    def _repository(gameno):
        # each request builds its own repository - opening one is cheap and
        # sharing a connection across requests would mean holding a
        # transaction the request cannot see the boundary of
        return deployment.make_repository(
            gameno, backend=app.config['BACKEND'],
            base_path=app.config['BASE_PATH'])

    def _load_game(gameno, player_number):
        game = Game(_repository(gameno), int(player_number))
        game.load()
        return game

    @app.get('/_/health')
    def health():
        return jsonify({'ok': True})

    @app.get('/_/program')
    def program_costs():
        """The cost table: what each operation of the language and each
        function of unit.h costs, the ticks a point of compute buys and the
        machine's limits, for the reference a player reads beside the
        editor. Rules rather than game state, so no credential: the table is
        built by the one compiler there is, each row priced by compiling the
        line it shows."""
        from ..domain.compiler import cost_table
        return jsonify(cost_table())

    @app.post('/_/program/check')
    def program_check():
        """Check a program without setting it: each line with its ticks and
        each function's total, the straight run and the machine code, or the
        line the compiler refuses it at with its message. What the armoury
        prices a program by, from the one compiler there is."""
        from ..domain.compiler import compile as compile_program
        from ..domain.program import ProgramError, cap
        body = request.get_json(silent=True) or {}
        text = body.get('program') or ''
        compute = int(body.get('compute') or 0)
        try:
            compiled = compile_program(text)
        except ProgramError as error:
            return jsonify({
                'ok': False, 'line': error.line, 'message': error.message,
                'lines': [{'line': number, 'text': raw, 'ticks': None,
                           'function': None,
                           'error': (error.message if number == error.line
                                     else None)}
                          for number, raw in enumerate(text.splitlines(), 1)],
            })
        return jsonify({
            'ok': True,
            'lines': [{'line': number, 'text': raw, 'ticks': ticks,
                       'function': (None if function is None else
                                    {'name': function[0],
                                     'ticks': function[1]}),
                       'error': None}
                      for number, raw, ticks, function in compiled.lines],
            'total': compiled.ticks,
            'machine': compiled.machine,
            'cap': cap(compute),
        })

    @app.get('/')
    def page():
        """The one page. Every screen is a route inside it.

        Served without a credential, because it is what a person signs in
        through. It holds no game state: everything it draws it fetches
        through the same contract every other client uses, and every one of
        those requests is guarded.
        """
        return app.send_static_file('index.html')

    @app.get('/games/<gameno>/players')
    @authenticated
    def list_players(gameno):
        return jsonify({'players': _repository(gameno).player_numbers()})

    @app.get('/games/<gameno>/players/<int:number>/state')
    @acts_as_number
    def read_state(gameno, number):
        try:
            data = _load_game(gameno, number)
        except GameDataError as error:
            return _game_error_response(error)
        return jsonify(_state_payload(data))

    @app.get('/games/<gameno>/players/<int:number>/views/<subject>')
    @acts_as_number
    def read_view(gameno, number, subject):
        builder = VIEW_BUILDERS.get(subject)
        if builder is None:
            return jsonify({'error': f'unknown view: {subject}'}), 404
        try:
            data = _load_game(gameno, number)
        except GameDataError as error:
            return _game_error_response(error)
        if subject in VIEWS_THAT_NEED_A_BOARD and data.getBoard() is None:
            return jsonify({'error': 'no board yet'}), 404
        return jsonify({subject: builder(data)})

    @app.get('/games/<gameno>/players/<int:number>/programs/<type_name>')
    @acts_as_number
    def read_program(gameno, number, type_name):
        """A type's program with its tick listing: a seat's own types, or
        any type for a session entitled to the whole game, which names
        whose with `?seat=N` where two seats hold a type of one name."""
        try:
            data = _load_game(gameno, number)
            seat = request.args.get('seat')
            record = views_module.type_record(
                data, type_name, int(number),
                seat=int(seat) if seat and seat.isdigit() else None)
            return jsonify({'program': replay.program_view(record)})
        except GameDataError as error:
            return _game_error_response(error)
        except GameError as error:
            return jsonify({'error': str(error)}), 404

    @app.get('/games/<gameno>/players/<int:number>/turns')
    @acts_as_number
    def list_turns(gameno, number):
        try:
            repository = _repository(gameno)
            return jsonify({'turns': list(repository.turn_numbers())})
        except GameDataError as error:
            return _game_error_response(error)

    @app.get('/games/<gameno>/players/<int:number>/turns/<int:turn>')
    @acts_as_number
    def read_turn(gameno, number, turn):
        """One turn of the record as this seat may read it. `?known=1`
        draws the board from the seat's own army map instead."""
        try:
            data = _load_game(gameno, number)
            record = data.repository.read_turn(int(turn))
        except GameDataError as error:
            return _game_error_response(error)
        if record is None:
            return jsonify({'error': f'the record has no turn {turn}'}), 404
        known = request.args.get('known') in ('1', 'true', 'yes')
        # whose knowledge, for a session that sees everything and has no
        # army of its own; a seat is given its own and nobody else's
        seat = request.args.get('seat')
        seat = int(seat) if seat and seat.isdigit() else None
        return jsonify({'turn': replay.turn_view(
            record, int(number), data.seesEverything(), known=known,
            seat=seat)})

    @app.post('/games/<gameno>/players/<int:number>/commands')
    @acts_as_number
    def perform_command(gameno, number):
        record = request.get_json(silent=True)
        if not isinstance(record, dict):
            return jsonify({'error': 'a command is a JSON object'}), 400
        try:
            command = from_record(record)
        except GameError as error:
            return jsonify({'error': str(error)}), 400
        game = Game(_repository(gameno), int(number))
        try:
            # held for writing across the load + perform, because a client's
            # `perform` is what carries a mutation out and every reader has
            # to see the whole of that mutation or none of it
            with game.repository.held():
                game.load()
                game_ops.perform(game, command)
        except GameIsBusy as error:
            return jsonify({'error': str(error)}), 409
        except GameDataError as error:
            return _game_error_response(error)
        except GameError as error:
            return jsonify({'error': str(error)}), 400
        return '', 204

    @app.post('/games/<gameno>/players/<int:number>/commit')
    @acts_as_number
    def commit_turn(gameno, number):
        try:
            game = Game(_repository(gameno), int(number))
            if identity.is_player(number):
                # publish under one hold; if the barrier is met, resolve
                # under a fresh one - the two are separate for a reason
                # (design.md - Decision 2)
                game.load()
                published = game.clientSave()
                if not published:
                    return jsonify(
                        {'error': 'the board is too small to commit'}), 400
                # a fresh session for the resolve so the load reflects the
                # commit that just landed rather than the state before it -
                # and the administrator's, not the committing player's. A
                # player's session is built from that player's own published
                # view, so resolving from one applies only that player's
                # orders and republishes a board holding only the units that
                # player may see. Every other player is wiped off the record,
                # found to have nothing standing, and eliminated - which
                # handed the game to whoever committed last
                resolver = Game(_repository(gameno), identity.ADMINISTRATOR)
                resolved = resolver.resolveWhenReady()
                # the answer goes back to the player who asked, read as they
                # are entitled to read it
                game.load()
                payload = _commit_payload(game, resolved=bool(resolved))
                return jsonify(payload), (200 if resolved else 202)
            # the administrator: the setup resolution has no barrier
            game.load()
            if not game.serverSave():
                # a resolution that refused. The answer used to be 200 with
                # `resolved: true` whatever happened, so an administrator who
                # committed a setup with no board was told it was committed,
                # went back to the lobby, and found the game still asking to
                # be set up. The command line said so all along
                return jsonify({'error': _why_setup_stands(game)}), 400
            game.load()
            payload = _commit_payload(game, resolved=True)
            return jsonify(payload), 200
        except GameIsBusy as error:
            return jsonify({'error': str(error)}), 409
        except GameDataError as error:
            return _game_error_response(error)
        except GameError as error:
            return jsonify({'error': str(error)}), 400

    @app.get('/games/<gameno>/players/<int:number>/wait/turn')
    @acts_as_number
    def wait_for_turn(gameno, number):
        # the wait ends when the player's published orders are no longer
        # pending. `has_orders(n)` False means the server consumed them,
        # which is what `wait_for_turn` in `service/turn.py` waits on too
        budget = float(request.args.get('budget', WAIT_BUDGET))
        deadline = time.monotonic() + budget
        while True:
            try:
                repository = _repository(gameno)
                pending = repository.has_orders(int(number))
            except GameDataError as error:
                return _game_error_response(error)
            if not pending:
                # a fresh load so the turn number the client reads reflects
                # the resolution it was waiting on
                try:
                    game = Game(_repository(gameno), int(number))
                    game.load()
                    return jsonify({'resolved': True,
                                    'turn_number': game.getTurnNumber()})
                except GameDataError as error:
                    return _game_error_response(error)
            if time.monotonic() >= deadline:
                return jsonify({'resolved': False})
            time.sleep(POLL_INTERVAL)

    @app.get('/games/<gameno>/players/<int:number>/wait/commit')
    @acts_as_number
    def wait_for_commit(gameno, number):
        # the wait ends when every awaited player has committed for the
        # current turn - the same condition `wait_for_all_commits` in
        # `service/turn.py` waits on
        budget = float(request.args.get('budget', WAIT_BUDGET))
        deadline = time.monotonic() + budget
        while True:
            try:
                game = Game(_repository(gameno), int(number))
                game.load()
                awaited = _awaited_players(game)
                committed = set(game.repository.committed_players(
                    game.getTurnNumber()))
            except GameDataError as error:
                return _game_error_response(error)
            missing = sorted(awaited - committed)
            if not missing:
                return jsonify({'met': True,
                                'committed': sorted(committed)})
            if time.monotonic() >= deadline:
                return jsonify({'met': False, 'waiting_on': missing})
            time.sleep(POLL_INTERVAL)

    sessions_module.register_routes(app)
    seats_module.register_routes(app)
    registry_module.register_routes(app)
    campaign_module.register_routes(app)
    _register_error_handlers(app)

    return app


# the prefixes that belong to the contract rather than to the page. A request
# under one of these that matches no route is a mistake by a client, and gets
# an answer a client can read; anything else is somebody's address bar
API_PREFIXES = ('/_/', '/games', '/accounts', '/sessions', '/tokens',
                '/static', '/campaign')


def _wants_the_page(asked):
    """Whether an unmatched request should be answered with the interface.

    Somebody who types the host and port, or follows a link to a game, or
    reloads on a screen, should land in the application - which then asks them
    to sign in. Answering that with a bare 404 makes a working server look
    broken, and it is the first thing a new player sees.

    A request under an API prefix is not that: a client asking for an endpoint
    that does not exist wants to be told so in JSON, not handed a page it
    cannot parse. Nor is anything but a GET, and nor is a caller that asked
    for JSON.
    """
    if asked.method != 'GET':
        return False
    if asked.path.startswith(API_PREFIXES):
        return False
    return not asked.accept_mimetypes.accept_json or \
        asked.accept_mimetypes.accept_html


def _register_error_handlers(app):
    """What each kind of refusal becomes on the wire.

    An `AccountError` is answered by `auth.error_response`, which knows the
    difference between not having said who you are and having said and been
    refused. Everything else is as it was.
    """

    @app.errorhandler(404)
    def _not_found(_error):
        if _wants_the_page(request):
            # 200, not a redirect: this *is* the page for that address, and
            # the application routes on it once it has loaded
            return app.send_static_file('index.html')
        return jsonify({'error': 'no such endpoint'}), 404

    @app.errorhandler(AccountError)
    def _account_error(error):
        return auth_module.error_response(error)

    @app.errorhandler(GameIsBusy)
    def _busy(error):
        return jsonify({'error': str(error)}), 409

    @app.errorhandler(SaveChanged)
    def _save_changed(error):
        # told apart from a refusal of what was asked: a client that is told
        # this has the wrong campaign on its screen, and has to read it again
        return jsonify({'error': str(error), 'save_changed': True}), 409

    @app.errorhandler(CompilerFault)
    def _compiler_fault(error):
        # what went wrong is for whoever runs the server, not for a player,
        # who is told only that it was nothing they wrote
        app.logger.error('%s', error)
        return jsonify({'error': 'the compiler failed. This is a fault of the '
                                 'server, not a mistake in the program'}), 500

    @app.errorhandler(GameError)
    def _game_error(error):
        return _game_error_response(error)


def _why_setup_stands(data):
    """Why a setup the administrator asked to commit was not committed.

    `resolve` answers False rather than raising for the two things that are
    not a caller's mistake so much as a game that is not ready, and it says
    which to the server's own output. This is that reason, said to the caller
    who asked - which is the difference between a screen that can explain
    itself and one that lies.
    """
    if data.getSizeX() <= 1 or data.getSizeY() <= 1:
        return ('the board must be set before this setup can be committed: '
                'a game is not a game without one')
    if data.getOutcome() is not None:
        return 'this game is decided; there is nothing left to commit'
    return 'this setup could not be committed'


def _commit_payload(data, resolved):
    committed = set(
        data.repository.committed_players(data.getTurnNumber()))
    awaited = _awaited_players(data)
    return {
        'resolved': bool(resolved),
        'turn_number': data.getTurnNumber(),
        'outcome': data.getOutcome(),
        # a game that is over waits for nobody: every turn after the last
        # setup commit was the controllers'
        'waiting_on': ([] if data.getOutcome() is not None
                       else sorted(awaited - committed)),
    }


def _state_payload(data):
    committed = set(data.repository.committed_players(data.getTurnNumber()))
    return {
        'turn_number': data.getTurnNumber(),
        'outcome': data.getOutcome(),
        # whose setup commits the game is still waiting for: nobody's once
        # it is over
        'waiting_on': ([] if data.getOutcome() is not None
                       else sorted(_awaited_players(data) - committed)),
        'new_game': data.getNewGame(),
        'unprocessed_moves': data.getUnprocessedMoves(),
        'rejected': data.getRejected(),
        # `getDropped` returns tuples of `(command_or_None, message)`; JSON
        # cannot carry a command object, and the client's REPL already knows
        # them as messages, so the wire is the human-readable strings
        'dropped': [
            {'message': message,
             'command': _command_repr(command)}
            for command, message in data.getDropped()],
    }


def _command_repr(command):
    """A drafted command for the wire.

    `service/commands.py` records typed dataclasses, so the wire form is
    what `as_record` gives - the same shape a draft file holds.
    """
    if command is None:
        return None
    return _AS_RECORD(command)


def _game_error_response(error):
    if isinstance(error, NoSuchGame):
        return jsonify({'error': str(error)}), 404
    if isinstance(error, NoSuchPlayer):
        return jsonify({'error': str(error)}), 404
    if isinstance(error, UnreadableGame):
        return jsonify({'error': str(error)}), 422
    if isinstance(error, GameIsBusy):
        return jsonify({'error': str(error)}), 409
    return jsonify({'error': str(error)}), 400
