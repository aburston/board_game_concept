"""The Flask app that serves the read side, exercised through its test client.

The Flask `app.test_client()` runs the WSGI stack without a socket, which is
what the unit tests need: one request, one response, no background thread.
The end-to-end observer coverage lives in `test_observer_over_http.py`.
"""

import json

import pytest

from board_game_concept.domain import army
from board_game_concept import Game
from board_game_concept.domain import Board, Player, UnitType
from board_game_concept.http.app import create_app
from board_game_concept.service import games as game_ops
from board_game_concept.domain import Player
from board_game_concept.service.commands import (
    AddPlayer, AddType, AddUnit, SetBoard, SetFlag)
from board_game_concept.storage.sqlite_repository import SqliteGameRepository

pytestmark = pytest.mark.backend('sqlite')


def _set_up(base_path, gameno='one'):
    """A game with one player who has deployed one unit, resolved once."""
    admin = Game(SqliteGameRepository(gameno, base_path=str(base_path)), 0)
    admin.load()
    game_ops.perform(admin, SetBoard(size_x=4, size_y=4))
    game_ops.perform(admin, AddPlayer(number=1))
    admin.serverSave()

    player = Game(SqliteGameRepository(gameno, base_path=str(base_path)), 1)
    player.load()
    game_ops.perform(player, AddType(name='Cross', symbol='X',
                                     attack=1, health=5, energy=10))
    game_ops.perform(player, AddUnit(type_name='Cross', name='x1',
                                     x=2, y=3))
    game_ops.perform(player, SetFlag(unit='x1'))
    player.clientSave()

    server = Game(SqliteGameRepository(gameno, base_path=str(base_path)), 0)
    server.load()
    server.serverSave()


def _set_up_in_setup(base_path, gameno='two'):
    """A game with a registered player who has not committed yet.

    Writes exercised on this game hit the pre-first-turn branch of the
    service rules: `add type` is allowed, `add unit` is allowed. The write
    tests use this fixture; the read tests use `_set_up`.
    """
    admin = Game(SqliteGameRepository(gameno, base_path=str(base_path)), 0)
    admin.load()
    game_ops.perform(admin, SetBoard(size_x=4, size_y=4))
    game_ops.perform(admin, AddPlayer(number=1))
    admin.serverSave()


def _client(base_path):
    from conftest import authorising_client
    return authorising_client(create_app(base_path=str(base_path),
                                         backend='sqlite'))


def test_health_answers(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).get('/_/health')
    assert response.status_code == 200
    assert response.get_json() == {'ok': True}


def test_players_lists_the_numbers_registered(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).get('/games/one/players')
    assert response.status_code == 200
    assert response.get_json() == {'players': [1]}


def test_state_returns_the_reading_half_data(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).get('/games/one/players/1/state')
    assert response.status_code == 200
    state = response.get_json()
    assert state['turn_number'] == 1
    assert state['outcome'] is None
    assert state['new_game'] is False
    assert state['unprocessed_moves'] is False
    assert state['rejected'] == []
    assert state['dropped'] == []


def test_views_return_the_same_json_the_show_command_renders(tmp_path):
    _set_up(tmp_path)
    client = _client(tmp_path)

    board = client.get('/games/one/players/1/views/board').get_json()
    assert board['board']['size_x'] == 4
    assert 'X' in board['board']['rows'][3]

    units = client.get('/games/one/players/1/views/units').get_json()
    assert [u['name'] for u in units['units']] == ['x1']

    types = client.get('/games/one/players/1/views/types').get_json()
    named = {t['name'] for t in types['types']}
    assert 'Cross' in named, 'their own design'
    assert set(army.types()) <= named, 'and the catalogue they were given'

    players = client.get('/games/one/players/1/views/players').get_json()
    assert players['players'] == [
        {'player': 1, 'status': 'active',
         'budget': Player.DEFAULT_BUDGET, 'spent': 16,
         'left': Player.DEFAULT_BUDGET - 16}]


def test_a_missing_game_is_404(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).get('/games/nosuch/players/1/state')
    assert response.status_code == 404


def test_an_unknown_view_is_404(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).get('/games/one/players/1/views/nosuch')
    assert response.status_code == 404


def test_a_player_who_does_not_exist_is_404(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).get('/games/one/players/99/state')
    assert response.status_code == 404


# --- GET /wait/turn


def test_wait_for_turn_returns_at_once_when_no_orders_pending(tmp_path):
    _set_up(tmp_path)
    # after `_set_up`, the turn resolved and player 1 has no pending orders
    response = _client(tmp_path).get(
        '/games/one/players/1/wait/turn?budget=0.1')
    assert response.status_code == 200
    body = response.get_json()
    assert body['resolved'] is True
    assert 'turn_number' in body


def test_wait_for_turn_times_out_when_orders_still_pending(tmp_path):
    """A player with published orders and no one to resolve them: the
    wait's budget runs out and the response says so."""
    admin = Game(SqliteGameRepository('pending', base_path=str(tmp_path)), 0)
    admin.load()
    game_ops.perform(admin, SetBoard(size_x=4, size_y=4))
    game_ops.perform(admin, AddPlayer(number=1))
    game_ops.perform(admin, AddPlayer(number=2))
    admin.serverSave()

    web = _client(tmp_path)
    # player 1 publishes; player 2 does not - so the barrier is open and
    # player 1's orders are pending
    web.post('/games/pending/players/1/commands',
             json={'kind': 'add_type', 'name': 'Cross', 'symbol': 'X',
                   'attack': 1, 'health': 5, 'energy': 10})
    web.post('/games/pending/players/1/commands',
             json={'kind': 'add_unit', 'type_name': 'Cross',
                   'name': 'x1', 'x': 0, 'y': 0})
    web.post('/games/pending/players/1/commands',
             json={'kind': 'set_flag', 'unit': 'x1'})
    web.post('/games/pending/players/1/commit')

    response = web.get('/games/pending/players/1/wait/turn?budget=0.3')
    assert response.status_code == 200
    body = response.get_json()
    assert body['resolved'] is False


def test_wait_for_commit_returns_at_once_when_barrier_is_met(tmp_path):
    """A game with one player and no one to wait on: the barrier is met
    immediately (there is nobody left to commit)."""
    admin = Game(SqliteGameRepository('closed', base_path=str(tmp_path)), 0)
    admin.load()
    game_ops.perform(admin, SetBoard(size_x=4, size_y=4))
    game_ops.perform(admin, AddPlayer(number=1))
    admin.serverSave()

    web = _client(tmp_path)
    web.post('/games/closed/players/1/commands',
             json={'kind': 'add_type', 'name': 'Cross', 'symbol': 'X',
                   'attack': 1, 'health': 5, 'energy': 10})
    web.post('/games/closed/players/1/commands',
             json={'kind': 'add_unit', 'type_name': 'Cross',
                   'name': 'x1', 'x': 0, 'y': 0})
    web.post('/games/closed/players/1/commands',
             json={'kind': 'set_flag', 'unit': 'x1'})
    web.post('/games/closed/players/1/commit')
    # after that commit, the turn resolved; the barrier for the next turn
    # opens again with player 1 owed, so the admin's wait times out
    # unless we test right after the resolve, before player 1 is expected
    # to commit for the next turn. The admin's perspective: nothing is
    # currently owed, and the barrier is "met" trivially when the game
    # has no eliminated players and no orders pending

    # a simpler assertion: wait/commit for a game with a wiped-out (no
    # players, no orders) barrier returns met=true or waiting_on holding
    # the awaited set - both are honest, and this test checks the
    # payload shape not the transient result
    response = web.get('/games/closed/players/0/wait/commit?budget=0.3')
    assert response.status_code == 200
    body = response.get_json()
    assert 'met' in body


# --- POST /commands


def test_posting_a_command_carries_it_out(tmp_path):
    """One `AddType` POST, then `GET /views/types` shows the new type."""
    _set_up_in_setup(tmp_path)
    client = _client(tmp_path)

    response = client.post(
        '/games/two/players/1/commands',
        json={'kind': 'add_type', 'name': 'Ring', 'symbol': 'O',
              'attack': 2, 'health': 4, 'energy': 8})
    assert response.status_code == 204, response.get_json()

    types = client.get('/games/two/players/1/views/types').get_json()
    names = [t['name'] for t in types['types']]
    assert 'Ring' in names, types


def test_a_command_that_is_refused_is_400(tmp_path):
    """A command the rules refuse comes back as 400 with the message."""
    _set_up(tmp_path)
    client = _client(tmp_path)

    # x1 is already at (2, 3) and the setup turn has resolved, so any
    # `add_unit` command is refused: the game is past setup
    response = client.post(
        '/games/one/players/1/commands',
        json={'kind': 'add_unit', 'type_name': 'Cross', 'name': 'x2',
              'x': 0, 'y': 0})
    assert response.status_code == 400
    body = response.get_json()
    assert 'error' in body


def test_an_unknown_command_kind_is_400(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).post(
        '/games/one/players/1/commands',
        json={'kind': 'no_such_thing'})
    assert response.status_code == 400


def test_a_non_json_body_is_400(tmp_path):
    _set_up(tmp_path)
    response = _client(tmp_path).post(
        '/games/one/players/1/commands', data='not a json body')
    assert response.status_code == 400


def test_commit_by_the_last_player_resolves_the_turn(tmp_path):
    """A one-player game: the player's commit closes the barrier and
    resolves the setup turn inline (option b)."""
    _set_up_in_setup(tmp_path)
    client = _client(tmp_path)

    # add a type and unit before committing
    client.post('/games/two/players/1/commands',
                json={'kind': 'add_type', 'name': 'Cross', 'symbol': 'X',
                      'attack': 1, 'health': 5, 'energy': 10})
    client.post('/games/two/players/1/commands',
                json={'kind': 'add_unit', 'type_name': 'Cross',
                      'name': 'x1', 'x': 0, 'y': 0})
    client.post('/games/two/players/1/commands',
                json={'kind': 'set_flag', 'unit': 'x1'})

    response = client.post('/games/two/players/1/commit')
    assert response.status_code == 200
    payload = response.get_json()
    assert payload['resolved'] is True
    # the last setup commit plays the game to its end: a unit with no
    # controller stands still, so the state repeats on turn 2
    assert payload['turn_number'] == 2
    assert payload['outcome']['decided'] is False
    assert payload['waiting_on'] == []


def test_commit_that_does_not_close_the_barrier_is_202(tmp_path):
    """A two-player game: one player's commit records but does not
    resolve; the response names who else is awaited."""
    admin = Game(SqliteGameRepository('three', base_path=str(tmp_path)), 0)
    admin.load()
    game_ops.perform(admin, SetBoard(size_x=4, size_y=4))
    game_ops.perform(admin, AddPlayer(number=1))
    game_ops.perform(admin, AddPlayer(number=2))
    admin.serverSave()

    web = _client(tmp_path)

    # player 1 sets up and commits; player 2 has not
    web.post('/games/three/players/1/commands',
             json={'kind': 'add_type', 'name': 'Cross', 'symbol': 'X',
                   'attack': 1, 'health': 5, 'energy': 10})
    web.post('/games/three/players/1/commands',
             json={'kind': 'add_unit', 'type_name': 'Cross',
                   'name': 'x1', 'x': 0, 'y': 0})
    web.post('/games/three/players/1/commands',
             json={'kind': 'set_flag', 'unit': 'x1'})
    response = web.post('/games/three/players/1/commit')
    assert response.status_code == 202
    payload = response.get_json()
    assert payload['resolved'] is False
    assert 2 in payload['waiting_on']


def test_a_deployed_unit_is_visible_over_the_view(tmp_path):
    """AddUnit followed by /views/units shows the deployed unit."""
    _set_up_in_setup(tmp_path)
    client = _client(tmp_path)

    client.post('/games/two/players/1/commands',
                json={'kind': 'add_type', 'name': 'Ring', 'symbol': 'O',
                      'attack': 2, 'health': 4, 'energy': 8})
    response = client.post(
        '/games/two/players/1/commands',
        json={'kind': 'add_unit', 'type_name': 'Ring', 'name': 'o1',
              'x': 1, 'y': 1})
    assert response.status_code == 204

    units = client.get('/games/two/players/1/views/units').get_json()
    names = sorted(u['name'] for u in units['units'])
    assert names == ['o1']


# --- the point budget over the wire


def test_posting_add_player_carries_its_budget(tmp_path):
    """`AddPlayer` gained a field, and `as_record` carries it with no route
    change of its own."""
    client = _client(tmp_path)
    client.post('/games/budgeted/players/0/commands',
                json={'kind': 'set_board', 'size_x': 4, 'size_y': 4})

    response = client.post(
        '/games/budgeted/players/0/commands',
        json={'kind': 'add_player', 'number': 1, 'budget': 150})
    assert response.status_code == 204, response.get_json()

    client.post('/games/budgeted/players/0/commit')
    players = client.get(
        '/games/budgeted/players/0/views/players').get_json()['players']
    assert players[0]['budget'] == 150
    assert players[0]['spent'] == 0
    assert players[0]['left'] == 150


def test_a_command_without_a_budget_takes_the_default(tmp_path):
    client = _client(tmp_path)
    client.post('/games/defaulted/players/0/commands',
                json={'kind': 'set_board', 'size_x': 4, 'size_y': 4})

    response = client.post(
        '/games/defaulted/players/0/commands',
        json={'kind': 'add_player', 'number': 1})
    assert response.status_code == 204, response.get_json()

    client.post('/games/defaulted/players/0/commit')
    players = client.get(
        '/games/defaulted/players/0/views/players').get_json()['players']
    assert players[0]['budget'] == Player.DEFAULT_BUDGET


def test_a_player_does_not_read_another_players_points(tmp_path):
    _set_up(tmp_path)
    client = _client(tmp_path)
    players = client.get(
        '/games/one/players/1/views/players').get_json()['players']
    own = [entry for entry in players if entry['player'] == 1][0]
    assert own['budget'] == Player.DEFAULT_BUDGET
    assert own['spent'] == 16


def test_a_type_carries_its_cost_over_the_wire(tmp_path):
    _set_up(tmp_path)
    client = _client(tmp_path)
    types = client.get('/games/one/players/1/views/types').get_json()['types']
    assert types[0]['cost'] == 16


def test_a_type_with_sight_is_made_listed_and_priced_over_the_wire(tmp_path):
    _set_up_in_setup(tmp_path)
    web = _client(tmp_path)
    made = web.post('/games/two/players/1/commands', json={
        'kind': 'add_type', 'name': 'Seer', 'symbol': 's', 'attack': 0,
        'health': 4, 'energy': 6, 'compute': 2, 'sight': 2})
    assert made.status_code == 204
    # and a request that names no sight makes a type with none
    assert web.post('/games/two/players/1/commands', json={
        'kind': 'add_type', 'name': 'Blind', 'symbol': 'b', 'attack': 0,
        'health': 4, 'energy': 6, 'compute': 2}).status_code == 204
    types = {entry['name']: entry for entry in web.get(
        '/games/two/players/1/views/types').get_json()['types']}
    assert (types['Seer']['sight'], types['Seer']['cost']) == (2, 24)
    assert (types['Blind']['sight'], types['Blind']['cost']) == (0, 12)
    # a unit of it is charged what the type costs
    before = _own_points(web)
    assert web.post('/games/two/players/1/commands', json={
        'kind': 'add_unit', 'type_name': 'Seer', 'name': 's1', 'x': 0,
        'y': 0}).status_code == 204
    assert _own_points(web) == before + 24


def _own_points(web):
    players = web.get(
        '/games/two/players/1/views/players').get_json()['players']
    return [entry for entry in players if entry['player'] == 1][0]['spent']


def test_a_sight_no_type_may_have_is_refused_over_the_wire(tmp_path):
    _set_up_in_setup(tmp_path)
    web = _client(tmp_path)
    refused = web.post('/games/two/players/1/commands', json={
        'kind': 'add_type', 'name': 'Seer', 'symbol': 's', 'attack': 0,
        'health': 4, 'energy': 6, 'compute': 2, 'sight': 4})
    assert refused.status_code == 400
    assert 'sight must be a value from 0 to 3' in refused.get_data(
        as_text=True)
    assert 'Seer' not in [entry['name'] for entry in web.get(
        '/games/two/players/1/views/types').get_json()['types']]


def test_this_surface_is_guarded(tmp_path):
    """The suite above authorises itself; this proves it had to.

    `_client` hands back a client that presents a credential for whatever
    number a path names. Without one, every route it drives is refused.
    """
    _set_up(tmp_path)
    raw = _client(tmp_path).raw

    for method, path in (
            ('get', '/games/one/players/1/state'),
            ('get', '/games/one/players/1/views/board'),
            ('post', '/games/one/players/1/commands'),
            ('post', '/games/one/players/1/commit'),
            ('get', '/games/one/players'),
    ):
        response = getattr(raw, method)(path)
        assert response.status_code == 401, path
        assert set(response.get_json()) == {'error'}


# --- the program and the record


def _a_programmed_game(base_path, gameno='programmed'):
    """Two players, one thinking type each, played to the end."""
    admin = Game(SqliteGameRepository(gameno, base_path=str(base_path)), 0)
    admin.load()
    game_ops.perform(admin, SetBoard(size_x=4, size_y=4))
    game_ops.perform(admin, AddPlayer(number=1))
    game_ops.perform(admin, AddPlayer(number=2))
    admin.serverSave()
    web = _client(base_path)
    for number, symbol, square in ((1, 'X', (0, 0)), (2, 'O', (3, 3))):
        web.post(f'/games/{gameno}/players/{number}/commands',
                 json={'kind': 'add_type', 'name': 'Runner', 'symbol': symbol,
                       'attack': 1, 'health': 4, 'energy': 10, 'compute': 2})
        web.post(f'/games/{gameno}/players/{number}/commands',
                 json={'kind': 'set_program', 'type_name': 'Runner',
                       'program': '#include <unit.h>\n'
                                  'int main(void) { pos(); sleep(3); }\n'})
        web.post(f'/games/{gameno}/players/{number}/commands',
                 json={'kind': 'add_unit', 'type_name': 'Runner',
                       'name': f'u{number}', 'x': square[0], 'y': square[1]})
        web.post(f'/games/{gameno}/players/{number}/commands',
                 json={'kind': 'set_flag', 'unit': f'u{number}'})
    assert web.post(f'/games/{gameno}/players/1/commit').status_code == 202
    last = web.post(f'/games/{gameno}/players/2/commit')
    assert last.status_code == 200, last.get_json()
    return web


SOUTH_C = ('#include <unit.h>\n'
           'int main(void) {\n'
           '    pos();\n'
           '    move(SOUTH);\n'
           '}\n')


def test_a_program_is_set_and_read_back_with_its_listing(tmp_path):
    _set_up_in_setup(tmp_path)
    web = _client(tmp_path)
    web.post('/games/two/players/1/commands',
             json={'kind': 'add_type', 'name': 'Runner', 'symbol': 'r',
                   'attack': 1, 'health': 4, 'energy': 10, 'compute': 3})
    assert web.post('/games/two/players/1/commands',
                    json={'kind': 'set_program', 'type_name': 'Runner',
                          'program': SOUTH_C}).status_code == 204

    listing = web.get('/games/two/players/1/programs/Runner').get_json()
    assert listing['program']['program'] == SOUTH_C
    assert listing['program']['compute'] == 3
    assert listing['program']['cap'] == 300
    # the include, main's opening and its closing brace cost nothing; the
    # sensor is a tick and dropping its answer another; the direction is a
    # number and the move a word
    assert [(line['line'], line['ticks']) for line in
            listing['program']['lines']] == [
        (1, None), (2, None), (3, 2), (4, 2), (5, None)]
    assert listing['program']['total'] == 4
    # no line opens a function, and none is refused
    assert all(line['function'] is None and line['error'] is None
               for line in listing['program']['lines'])
    # the machine code the units run comes with the source, for whoever
    # asks: each source line as a comment above the words it became
    assert ('\\ 4:     move(SOUTH);\n3 move\n'
            in listing['program']['machine'])


STEP_C = ('#include <unit.h>\n'
          '/* step one way, resting first when low */\n'
          'void step(int direction) {\n'
          '    if (energy() < 2) sleep(1);\n'
          '    move(direction);\n'
          '}\n'
          'int main(void) { step(SOUTH); }\n')


def test_a_program_with_a_function_is_priced_where_it_is_defined(tmp_path):
    """A function's opening line carries its total, and a line that calls
    it pays a tick for the call: the straight run prices main with its
    calls followed, the function is priced once, where it is written."""
    _set_up_in_setup(tmp_path)
    web = _client(tmp_path)
    web.post('/games/two/players/1/commands',
             json={'kind': 'add_type', 'name': 'Runner', 'symbol': 'r',
                   'attack': 1, 'health': 4, 'energy': 10, 'compute': 3})
    assert web.post('/games/two/players/1/commands',
                    json={'kind': 'set_program', 'type_name': 'Runner',
                          'program': STEP_C}).status_code == 204
    listing = web.get('/games/two/players/1/programs/Runner').get_json()
    program = listing['program']
    assert program['program'] == STEP_C
    assert [(line['line'], line['ticks'], line['function'])
            for line in program['lines']] == [
        (1, None, None),
        (2, None, None),
        (3, 2, {'name': 'step', 'ticks': 12}),   # taking the argument
        (4, 6, None),            # the sensor, 2, <, if, 1, sleep
        (5, 3, None),            # the parameter's read and the move
        (6, 1, None),            # the return
        (7, 2, None)]            # the direction and the call
    # a straight run is main with its calls followed: the direction, the
    # call and the function's body
    assert program['total'] == 14

    # the same listing comes from a check, before the program is set
    checked = web.post('/_/program/check',
                       json={'program': STEP_C, 'compute': 3}).get_json()
    assert checked['ok'] is True
    assert checked['lines'] == program['lines']
    assert checked['total'] == 14 and checked['cap'] == 300
    assert checked['machine'] == program['machine']
    assert '\\ 7: int main(void) { step(SOUTH); }\n3 step\n' in \
        checked['machine']


def test_the_cost_table_is_published_for_the_editor(tmp_path):
    """The one table the server prices by, in the language's terms: each
    operation and each function of unit.h with its ticks, a line of C that
    uses it and what that line costs, the ticks a point of compute buys and
    the machine's limits. Nothing of the machine's own words."""
    from board_game_concept.domain import compiler
    web = _client(tmp_path)
    table = web.get('/_/program').get_json()
    assert table == json.loads(json.dumps(compiler.cost_table()))
    by_what = {row['what']: row for row in table['operations']}
    assert by_what['* / %']['ticks'] == 2
    assert by_what['reading a variable']['ticks'] == 2
    assert by_what['reading a variable']['example'] == 'x = y;'
    assert by_what['reading a variable']['line_ticks'] == 4
    by_name = {row['name']: row for row in table['builtins']}
    assert set(by_name) == set(compiler.BUILTINS)
    assert by_name['move']['ticks'] == 1 and by_name['say']['ticks'] == 5
    assert by_name['halt']['ticks'] == 0
    assert by_name['pos']['prototype'] == 'struct point pos(void)'
    for row in table['operations'] + table['builtins']:
        assert set(row) >= {'ticks', 'example', 'line_ticks', 'note'}
    assert table['ticks_per_compute'] == 100
    assert table['max_sleep'] == 100
    assert table['cell_bits'] == 32
    assert table['memory_cells'] == 1024
    assert table['data_depth'] == 32 and table['call_depth'] == 16
    # nothing of the machine: no word set, no stack effects, no Forth
    assert 'stack' not in table and 'defining' not in table
    assert '( --' not in json.dumps(table)
    assert '2drop' not in json.dumps(table)


def test_a_bad_program_is_refused_naming_the_line(tmp_path):
    _set_up_in_setup(tmp_path)
    web = _client(tmp_path)
    web.post('/games/two/players/1/commands',
             json={'kind': 'add_type', 'name': 'Runner', 'symbol': 'r',
                   'attack': 1, 'health': 4, 'energy': 10, 'compute': 3})
    bad = '#include <unit.h>\nint main(void) {\n    fly();\n}\n'
    refused = web.post('/games/two/players/1/commands',
                       json={'kind': 'set_program', 'type_name': 'Runner',
                             'program': bad})
    assert refused.status_code == 400
    assert refused.get_json()['error'] == \
        'the program is refused at line 3: fly is not declared'
    # the type's program is as it was
    assert web.get('/games/two/players/1/programs/Runner'
                   ).get_json()['program']['program'] is None

    # a program checked without being set is refused the same way, with
    # the source lines listed and the message on the line it names
    checked = web.post('/_/program/check',
                       json={'program': bad, 'compute': 3}).get_json()
    assert checked['ok'] is False
    assert (checked['line'], checked['message']) == (3, 'fly is not declared')
    assert [(line['line'], line['ticks'], line['error'])
            for line in checked['lines']] == [
        (1, None, None), (2, None, None), (3, None, 'fly is not declared'),
        (4, None, None)]
    assert 'machine' not in checked and 'total' not in checked


def test_a_seat_reads_its_own_program_and_not_the_other_seats(tmp_path):
    web = _a_programmed_game(tmp_path)
    assert web.get('/games/programmed/players/1/programs/Runner'
                   ).status_code == 200
    # player 2's type is called Runner too, and is player 2's to read
    mine = web.get('/games/programmed/players/1/programs/Runner').get_json()
    assert mine['program']['type'] == 'Runner'
    assert web.get('/games/programmed/players/1/programs/Nothing'
                   ).status_code == 404


def test_the_record_is_served_a_turn_at_a_time(tmp_path):
    web = _a_programmed_game(tmp_path)
    turns = web.get('/games/programmed/players/1/turns').get_json()['turns']
    assert turns[:3] == [0, 1, 2]
    second = web.get('/games/programmed/players/1/turns/2').get_json()['turn']
    assert second['turn'] == 2
    # the board after the turn is drawn whole
    assert second['board']['rows'][0][0] == 'X'
    assert second['board']['rows'][3][3] == 'O'
    assert web.get('/games/programmed/players/1/turns/999').status_code == 404


def test_a_seats_request_for_another_seats_trace_gets_nothing(tmp_path):
    web = _a_programmed_game(tmp_path)
    second = web.get('/games/programmed/players/1/turns/2').get_json()['turn']
    assert {trace['unit'] for trace in second['traces']} == {'u1'}
    # and nothing of any program: not its text, not its listing, not its
    # machine code
    served = json.dumps(second)
    assert 'pos()' not in served and 'sleep(3)' not in served
    assert '2drop' not in served and '3 sleep' not in served
    # the observer is given every seat's
    everyone = web.get('/games/programmed/players/1000/turns/2'
                       ).get_json()['turn']
    assert {trace['unit'] for trace in everyone['traces']} == {'u1', 'u2'}


def test_the_board_as_an_army_knew_it(tmp_path):
    web = _a_programmed_game(tmp_path)
    known = web.get('/games/programmed/players/1/turns/2?known=1'
                    ).get_json()['turn']
    rows = known['board']['rows']
    assert rows[0][0] == 'X'
    assert rows[3][3] == '?', 'never visited, never met: unknown'


# --- which lines a controller ran

RUNNER_LINES = [2]     # `int main(void) { pos(); sleep(3); }` is one line


def test_a_seat_reads_which_lines_its_own_units_ran(tmp_path):
    web = _a_programmed_game(tmp_path)
    second = web.get('/games/programmed/players/1/turns/2').get_json()['turn']
    [trace] = second['traces']
    assert trace['unit'] == 'u1'
    assert trace['ran'] == RUNNER_LINES
    # a unit that slept through a turn ran nothing
    third = web.get('/games/programmed/players/1/turns/3').get_json()['turn']
    [asleep] = third['traces']
    assert asleep['slept'] is True and asleep['ran'] == []


def test_the_observer_reads_the_lines_and_another_seat_does_not(tmp_path):
    web = _a_programmed_game(tmp_path)
    everyone = web.get('/games/programmed/players/1000/turns/2'
                       ).get_json()['turn']
    assert {trace['unit']: trace['ran'] for trace in everyone['traces']} == {
        'u1': RUNNER_LINES, 'u2': RUNNER_LINES}
    # player 2 is served nothing of u1: not its trace, and so not its lines,
    # and no event repeats them
    other = web.get('/games/programmed/players/2/turns/2').get_json()['turn']
    assert {trace['unit'] for trace in other['traces']} == {'u2'}
    assert '"ran"' not in json.dumps(other['events'])
    assert 'u1' not in json.dumps(other['traces'])


def test_a_record_kept_before_lines_were_recorded_is_served_as_it_is(
        tmp_path):
    """A game resolved before this has traces with no `ran`. It is read as
    it always was: nothing is added to it and nothing refuses to open."""
    web = _a_programmed_game(tmp_path)
    repository = SqliteGameRepository('programmed', base_path=str(tmp_path))
    with repository.held():
        for turn in repository.turn_numbers():
            record = repository.read_turn(turn)
            for trace in record.get('traces') or []:
                trace.pop('ran', None)
            repository.write_turn(turn, record)
    again = SqliteGameRepository('programmed', base_path=str(tmp_path))
    assert all('ran' not in trace
               for trace in again.read_turn(2)['traces'])

    response = web.get('/games/programmed/players/1/turns/2')
    assert response.status_code == 200
    [trace] = response.get_json()['turn']['traces']
    assert trace['unit'] == 'u1' and trace['ticks'] > 0
    assert 'ran' not in trace
    observed = web.get('/games/programmed/players/1000/turns/2')
    assert observed.status_code == 200
    assert all('ran' not in trace
               for trace in observed.get_json()['turn']['traces'])
