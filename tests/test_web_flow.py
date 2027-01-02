"""A whole game through exactly the calls `api.js` makes.

The interface is a client of the served contract and of nothing else, so this
drives that contract the way the page does: registering, signing in, listing
games, taking a seat, designing a type, writing its program, deploying,
committing, waiting for the other setups, and reading the record of the game
the controllers then played.

If something the page needs cannot be done here, that is a gap in the
contract rather than a reason for a private route - which is the whole reason
this test exists rather than a test of the JavaScript.
"""

import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))

from game_harness import DEFAULT_BACKEND                    # noqa: E402
from c_programs import HOLD, WALK_NORTH, WALK_SOUTH, program    # noqa: E402
from board_game_concept.http.app import create_app          # noqa: E402
from board_game_concept.domain import Player, army
from board_game_concept.service import registry             # noqa: E402


STATIC = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'src', 'board_game_concept', 'http', 'static')

GAME = 'one'

# what `api.js` calls each direction, checked against the engine below
NORTH, EAST, SOUTH, WEST = 1, 2, 3, 4


@pytest.fixture(name='base_path')
def _base_path(tmp_path):
    return tmp_path


@pytest.fixture(name='app')
def _app(base_path):
    return create_app(base_path=str(base_path), backend=DEFAULT_BACKEND)


class Page:
    """One browser: a test client that keeps its session cookie.

    The page never sees a token - the cookie the server set is `HttpOnly` -
    so this holds nothing either, and every call below is exactly what
    `api.js` issues.
    """

    def __init__(self, app):
        self.client = app.test_client()

    # --- accounts
    def register(self, username, password):
        return self.client.post('/accounts', json={'username': username,
                                                   'password': password})

    def sign_in(self, username, password):
        return self.client.post('/sessions', json={'username': username,
                                                   'password': password})

    def whoami(self):
        return self.client.get('/accounts/current')

    def change_password(self, current, new):
        return self.client.post('/accounts/current/password',
                                json={'current': current, 'new': new})

    # --- the lobby
    def list_games(self):
        return self.client.get('/games')

    def create_game(self, gameno):
        return self.client.post('/games', json={'gameno': gameno})

    def claim_seat(self, gameno, number):
        return self.client.post(f'/games/{gameno}/seats/{number}')

    def release_seat(self, gameno, number):
        return self.client.delete(f'/games/{gameno}/seats/{number}')

    # --- one seat
    def read_state(self, gameno, number):
        return self.client.get(f'/games/{gameno}/players/{number}/state')

    def read_view(self, gameno, number, subject):
        return self.client.get(
            f'/games/{gameno}/players/{number}/views/{subject}')

    def perform(self, gameno, number, command):
        return self.client.post(f'/games/{gameno}/players/{number}/commands',
                                json=command)

    def commit(self, gameno, number):
        return self.client.post(f'/games/{gameno}/players/{number}/commit')

    def read_events(self, gameno, number):
        return self.read_view(gameno, number, 'events')

    def wait_for_turn(self, gameno, number, budget=0.2):
        return self.client.get(
            f'/games/{gameno}/players/{number}/wait/turn?budget={budget}')

    def wait_for_commit(self, gameno, number, budget=0.2):
        return self.client.get(
            f'/games/{gameno}/players/{number}/wait/commit?budget={budget}')

    # --- the record, and a type's program
    def list_turns(self, gameno, number):
        return self.client.get(f'/games/{gameno}/players/{number}/turns')

    def read_turn(self, gameno, number, turn, known=False, seat=None):
        query = []
        if known:
            query.append('known=1')
        if seat is not None:
            query.append(f'seat={seat}')
        return self.client.get(
            f'/games/{gameno}/players/{number}/turns/{turn}'
            + ('?' + '&'.join(query) if query else ''))

    def read_program(self, gameno, number, type_name):
        return self.client.get(
            f'/games/{gameno}/players/{number}/programs/{type_name}')

    def program_tariff(self):
        return self.client.get('/_/program')

    def check_program(self, program, compute):
        return self.client.post('/_/program/check',
                                json={'program': program, 'compute': compute})


def _administrator(app):
    page = Page(app)
    assert page.sign_in('admin', 'admin').status_code == 200
    assert page.change_password('admin', 'admin-secret').status_code == 200
    return page


def _player(app, username):
    page = Page(app)
    assert page.register(username, 'secret12').status_code == 201
    assert page.sign_in(username, 'secret12').status_code == 200
    return page


def _set_up(admin, gameno=GAME, seats=(1, 2), size=(4, 4)):
    assert admin.create_game(gameno).status_code == 201
    assert admin.perform(gameno, 0, {'kind': 'set_board', 'size_x': size[0],
                                     'size_y': size[1]}).status_code == 204
    for number in seats:
        assert admin.perform(gameno, 0, {'kind': 'add_player',
                                         'number': number,
                                         'budget': 100}).status_code == 204
    assert admin.commit(gameno, 0).status_code == 200


def _deploy(page, gameno, number, symbol, square, health=8, energy=10,
            flag=True, compute=0, program=None, attack=1):
    """One type and a unit of it, as the armoury defines and deploys them.

    `program` gives the type a controller, with `compute` to run it: what a
    player writes in the editor and sends with `set_program`.
    """
    assert page.perform(gameno, number, {
        'kind': 'add_type', 'name': f'T{number}', 'symbol': symbol,
        'attack': attack, 'health': health, 'energy': energy,
        'compute': compute}).status_code == 204
    if program is not None:
        assert page.perform(gameno, number, {
            'kind': 'set_program', 'type_name': f'T{number}',
            'program': program}).status_code == 204
    assert page.perform(gameno, number, {
        'kind': 'add_unit', 'type_name': f'T{number}', 'name': f'u{number}',
        'x': square[0], 'y': square[1]}).status_code == 204
    # a setup is refused without a carrier, so the one unit deployed here
    # carries the flag unless a test is about not having one
    if flag:
        assert page.perform(gameno, number, {
            'kind': 'set_flag', 'unit': f'u{number}'}).status_code == 204


# --- the flow

def test_a_whole_game_through_the_pages_own_calls(app, base_path):
    admin = _administrator(app)
    _set_up(admin)

    # the lobby lists it, with two open seats
    ada = _player(app, 'ada')
    listed = ada.list_games().get_json()['games']
    game = [entry for entry in listed if entry['gameno'] == GAME][0]
    assert game['state'] == registry.SETTING_UP
    assert game['open_seats'] == 2

    # two people take a seat each
    bob = _player(app, 'bob')
    assert ada.claim_seat(GAME, 1).status_code == 201
    assert bob.claim_seat(GAME, 2).status_code == 201

    # the lobby now shows who holds what, and each knows their own seat
    seats = [entry for entry in ada.list_games().get_json()['games']
             if entry['gameno'] == GAME][0]['seats']
    assert [seat['held_by'] for seat in seats] == ['ada', 'bob']
    assert {'gameno': GAME, 'number': 1} in ada.whoami().get_json()['seats']

    # each designs a type and deploys a unit
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))

    # the armoury's numbers come from the players view
    mine = [player for player
            in ada.read_view(GAME, 1, 'players').get_json()['players']
            if player['player'] == 1][0]
    assert mine['budget'] == 100
    assert mine['spent'] == 19          # 1 + 8 + 10
    assert mine['left'] == 81

    # both commit; the game is played to its end on the second
    first = ada.commit(GAME, 1)
    assert first.status_code == 202
    assert first.get_json()['waiting_on'] == [2]

    second = bob.commit(GAME, 2)
    assert second.status_code == 200
    assert second.get_json()['resolved'] is True
    # two units with no controller stand still, so the state repeats on
    # turn 2 and the game stops there, undecided
    assert second.get_json()['turn_number'] == 2
    assert second.get_json()['outcome']['decided'] is False
    assert second.get_json()['waiting_on'] == []

    # the wait endpoint the page polls says the setup was taken
    waited = ada.wait_for_turn(GAME, 1).get_json()
    assert waited['resolved'] is True

    # and the record is there to replay: every turn, read one at a time
    turns = ada.list_turns(GAME, 1).get_json()['turns']
    assert turns == [0, 1, 2]
    final = ada.read_turn(GAME, 1, 2).get_json()['turn']
    assert final['turn'] == 2
    # the board after the turn, whole: both units, as `visibility` grants
    # once the game is finished
    assert final['board']['rows'][0][0] == 'X'
    assert final['board']['rows'][3][3] == 'O'
    assert {unit['name'] for unit in final['units']} == {'u1', 'u2'}
    assert final['outcome']['decided'] is False

    # the game is over, which the lobby says
    played = [entry for entry in ada.list_games().get_json()['games']
              if entry['gameno'] == GAME][0]
    assert played['state'] == registry.UNDECIDED
    assert played['turn_number'] == 2


def test_a_program_is_written_listed_and_read_back(app):
    """What the armoury's editor does: the cost table, the check, the send,
    and the listing it draws beside the text."""
    admin = _administrator(app)
    _set_up(admin)
    ada = _player(app, 'ada')
    ada.claim_seat(GAME, 1)

    # the cost table the editor folds beneath the listing is the server's
    # own, in the language's terms
    costs = ada.program_tariff().get_json()
    by_name = {row['name']: row for row in costs['builtins']}
    assert by_name['move']['ticks'] == 1 and by_name['say']['ticks'] == 5
    assert by_name['move']['prototype'] == 'void move(int direction)'
    by_what = {row['what']: row for row in costs['operations']}
    assert by_what['* / %']['ticks'] == 2
    assert costs['ticks_per_compute'] == 100

    # a line the compiler refuses is named before anything is sent...
    bad = '#include <unit.h>\nint main(void) {\n    fly();\n}\n'
    refused = ada.check_program(bad, 3).get_json()
    assert (refused['ok'], refused['line'], refused['message']) == (
        False, 3, 'fly is not declared')
    assert refused['lines'][2]['error'] == 'fly is not declared'
    # ...and an accepted program is listed with its ticks, its functions,
    # its cap and the machine code it compiled to
    stepping = ('#include <unit.h>\n'
                'void step(void) { move(SOUTH); }\n'
                'int main(void) { step(); }\n')
    listed = ada.check_program(stepping, 3).get_json()
    assert listed['ok'] is True and listed['cap'] == 300
    assert [(line['line'], line['ticks'], line['function'])
            for line in listed['lines']] == [
        (1, None, None),
        (2, 3, {'name': 'step', 'ticks': 3}),
        (3, 1, None)]
    assert listed['total'] == 4
    assert ': step 3 move ;' in listed['machine']

    assert ada.perform(GAME, 1, {
        'kind': 'add_type', 'name': 'Runner', 'symbol': 'r',
        'attack': 1, 'health': 4, 'energy': 10, 'compute': 3}).status_code == 204
    south = ('#include <unit.h>\n'
             'int main(void) {\n'
             '    pos();\n'
             '    move(SOUTH);\n'
             '}\n')
    assert ada.perform(GAME, 1, {
        'kind': 'set_program', 'type_name': 'Runner',
        'program': south}).status_code == 204
    types = ada.read_view(GAME, 1, 'types').get_json()['types']
    runner = [entry for entry in types if entry['name'] == 'Runner'][0]
    assert runner['compute'] == 3 and runner['program'] is True
    assert runner['cost'] == 1 + 4 + 10 + 3

    back = ada.read_program(GAME, 1, 'Runner').get_json()['program']
    assert back['program'] == south
    assert back['total'] == 4 and back['cap'] == 300
    assert '\\ 4:     move(SOUTH);\n3 move\n' in back['machine']

    # a type with no compute has no controller to program
    assert ada.perform(GAME, 1, {
        'kind': 'add_type', 'name': 'Wall', 'symbol': 'W',
        'attack': 0, 'health': 10, 'energy': 0, 'compute': 0}).status_code == 204
    refused = ada.perform(GAME, 1, {'kind': 'set_program', 'type_name': 'Wall',
                                    'program': HOLD})
    assert refused.status_code == 400
    assert 'no controller' in refused.get_json()['error']


def test_a_seat_reads_where_it_may_deploy(app):
    """The area the browser greys the rest of the board from.

    Published per seat so a client can show the limit without knowing the
    rule, and read from the same helper that refuses a deployment, so what a
    seat is shown and what it will be allowed cannot come apart.
    """
    admin = _administrator(app)
    _set_up(admin, size=(4, 5))          # five rows, so there is a neutral one
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)

    mine = ada.read_view(GAME, 1, 'placement').get_json()['placement']
    assert mine == {'size_x': 4, 'size_y': 5, 'rows': [0, 1],
                    'neutral_row': 2, 'restricted': True}
    theirs = bob.read_view(GAME, 2, 'placement').get_json()['placement']
    assert theirs['rows'] == [3, 4], 'the halves do not overlap'
    assert theirs['restricted'] is True

    # and what it says is what the server enforces
    assert ada.perform(GAME, 1, {
        'kind': 'add_type', 'name': 'T1', 'symbol': 'X',
        'attack': 1, 'health': 4, 'energy': 10}).status_code == 204
    allowed = ada.perform(GAME, 1, {'kind': 'add_unit', 'type_name': 'T1',
                                    'name': 'a1', 'x': 0, 'y': 1})
    assert allowed.status_code == 204
    refused = ada.perform(GAME, 1, {'kind': 'add_unit', 'type_name': 'T1',
                                    'name': 'a2', 'x': 0, 'y': 2})
    assert refused.status_code == 400
    assert 'neutral' in refused.get_json()['error']


def test_a_game_that_is_not_two_player_reads_the_whole_board(app):
    """The null case, over the contract: nothing greyed, nothing refused."""
    admin = _administrator(app)
    _set_up(admin, seats=(1, 2, 3), size=(4, 5))
    ada = _player(app, 'ada')
    ada.claim_seat(GAME, 1)

    area = ada.read_view(GAME, 1, 'placement').get_json()['placement']
    assert area['rows'] == [0, 1, 2, 3, 4]
    assert area['restricted'] is False
    assert area['neutral_row'] is None


def test_each_seat_is_shown_only_what_it_may_see(app):
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    for page, number, mine, theirs in ((ada, 1, 'u1', 'u2'),
                                       (bob, 2, 'u2', 'u1')):
        names = [unit['name'] for unit
                 in page.read_view(GAME, number, 'units').get_json()['units']]
        assert mine in names
        assert theirs not in names


def test_a_seat_cannot_read_another_seat(app):
    admin = _administrator(app)
    _set_up(admin)
    ada = _player(app, 'ada')
    ada.claim_seat(GAME, 1)

    assert ada.read_view(GAME, 2, 'units').status_code == 403
    assert ada.read_state(GAME, 2).status_code == 403


def test_uncommitted_orders_survive_the_page_being_closed(app):
    """The draft is the contract's, so the page needs no local storage."""
    admin = _administrator(app)
    _set_up(admin)
    ada = _player(app, 'ada')
    ada.claim_seat(GAME, 1)
    _deploy(ada, GAME, 1, 'X', (0, 0))

    # a second browser, signing in again as the same account
    reopened = Page(app)
    reopened.sign_in('ada', 'secret12')

    units = reopened.read_view(GAME, 1, 'units').get_json()['units']
    assert [unit['name'] for unit in units] == ['u1']


def test_a_game_played_partly_through_a_role_is_readable_by_the_page(
        app, base_path):
    """Neither client leaves the other in a state it cannot read."""
    from game_harness import GameHarness
    from board_game_concept.service import games as game_ops
    from board_game_concept.service.commands import (AddType, AddUnit,
                                                     SetFlag)

    admin = _administrator(app)
    _set_up(admin, gameno='shared')

    ada = _player(app, 'ada')
    ada.claim_seat('shared', 1)
    _deploy(ada, 'shared', 1, 'X', (0, 0))

    # seat 2 is played by the service layer directly, as a role would
    harness = GameHarness(base_path, gameno='shared', backend=DEFAULT_BACKEND)
    session = harness.session(2)
    game_ops.perform(session, AddType(name='R', symbol='O', attack=1,
                                      health=8, energy=10))
    game_ops.perform(session, AddUnit(type_name='R', name='r2', x=3, y=3))
    game_ops.perform(session, SetFlag(unit='r2'))
    session.clientSave()

    assert ada.commit('shared', 1).get_json()['resolved'] is True

    # the page reads the resolved game
    state = ada.read_state('shared', 1).get_json()
    assert state['turn_number'] >= 1
    assert state['outcome'] is not None
    assert [unit['name'] for unit
            in ada.read_view('shared', 1, 'units').get_json()['units']] == ['u1']


def test_what_a_turn_refused_is_read_from_the_record(app):
    """`rejected` on a turn of the record is where the replay's report
    comes from: this seat's own units, and nobody else's."""
    admin = _administrator(app)
    _set_up(admin, size=(2, 2))
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    # ada's controller walks north off the top of the board every turn and
    # is refused for it; bob's stands still
    _deploy(ada, GAME, 1, 'X', (0, 0), compute=1, program=WALK_NORTH)
    _deploy(bob, GAME, 2, 'O', (1, 1))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    second = ada.read_turn(GAME, 1, 2).get_json()['turn']
    assert [entry['unit'] for entry in second['rejected']] == ['u1']
    assert all({'unit', 'x', 'y', 'reason'} <= set(entry)
               for entry in second['rejected'])
    assert 'leave the board' in second['rejected'][0]['reason']
    # nothing of ada's was refused on the setup turn
    assert ada.read_turn(GAME, 1, 1).get_json()['turn']['rejected'] == []
    # and bob is told nothing of ada's refusal
    assert bob.read_turn(GAME, 2, 2).get_json()['turn']['rejected'] == []


def test_what_a_turn_did_is_read_from_the_record(app):
    """The turn's events are where the replay's account of it comes from.

    Two units on a 2x2 board, one's controller walking it into the other:
    the page has to be able to say who struck whom, for how much, and on
    which square - and which turn it was.
    """
    admin = _administrator(app)
    _set_up(admin, size=(2, 2))
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0), compute=1, program=WALK_SOUTH)
    _deploy(bob, GAME, 2, 'O', (0, 1))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    second = ada.read_turn(GAME, 1, 2).get_json()['turn']
    attacks = [entry for entry in second['events']
               if entry['kind'] == 'attacked']
    assert attacks, 'the page was told nothing about the fight'
    for attack in attacks:
        assert {'unit', 'target', 'damage'} <= set(attack['detail'])
        assert (attack['detail']['x'], attack['detail']['y']) == (0, 1)
        assert attack['text']
        assert attack['fighting'] is True
        assert attack['turn'] == 2
    # and the controller's trace for the turn: ada's own, and nothing of
    # bob's thinking
    assert [trace['unit'] for trace in second['traces']] == ['u1']
    assert second['traces'][0]['order'] == SOUTH
    assert bob.read_turn(GAME, 2, 2).get_json()['turn']['traces'] == []
    # the observer reads every seat's
    observer = _observer(app)
    everyone = observer.read_turn(GAME, 1000, 2).get_json()['turn']
    assert {trace['unit'] for trace in everyone['traces']} == {'u1'}


def test_a_seat_is_told_only_what_it_could_see(app):
    """Two players out of contact are told about their own deployment only."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    events = ada.read_events(GAME, 1).get_json()['events']
    named = {entry['detail'].get('unit') for entry in events}
    assert 'u1' in named
    assert 'u2' not in named


def test_a_seat_cannot_read_another_seats_feed(app):
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)

    assert ada.read_events(GAME, 2).status_code == 403


def test_the_observer_reads_the_whole_log(app):
    """It sees every unit of every player, so it is told about every one."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    observer = Page(app)
    observer.sign_in('observer', 'observer')
    observer.change_password('observer', 'observer-secret')

    events = observer.read_events(GAME, 1000).get_json()['events']
    deployed = {entry['detail']['unit'] for entry in events
                if entry['kind'] == 'deployed'}
    assert deployed == {'u1', 'u2'}


def test_designating_a_carrier_through_the_contract(app):
    """`set_flag` is a command like any other, sent the way they all are."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0), flag=False)

    assert ada.perform(GAME, 1, {'kind': 'set_flag',
                                 'unit': 'u1'}).status_code == 204

    mine = [unit for unit
            in ada.read_view(GAME, 1, 'units').get_json()['units']
            if unit['name'] == 'u1'][0]
    assert mine['flag'] is True


def test_a_setup_with_no_carrier_is_refused(app):
    """The rule the whole feature rests on, at the contract."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0), flag=False)

    refused = ada.commit(GAME, 1)

    assert refused.status_code == 400
    assert 'flag' in refused.get_json()['error']
    assert ada.read_view(GAME, 1, 'pending').get_json()['pending'] == [], (
        'a refused commit published an army')


def test_a_flag_is_read_by_a_seat_that_has_met_nobody(app):
    """The one thing shown without contact: the square, and whose it is."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    flags = ada.read_view(GAME, 1, 'flags').get_json()['flags']

    assert [flag['player'] for flag in flags] == [1, 2]
    theirs = [flag for flag in flags if flag['player'] == 2][0]
    assert (theirs['x'], theirs['y']) == (3, 3)
    assert theirs['standing'] is True

    # and the unit standing there is still nobody they have met
    seen = {unit['name'] for unit
            in ada.read_view(GAME, 1, 'units').get_json()['units']}
    assert seen == {'u1'}


def test_a_flag_says_nothing_about_the_unit_carrying_it(app):
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    flags = ada.read_view(GAME, 1, 'flags').get_json()['flags']

    for flag in flags:
        mine = flag['player'] == 1
        # how much health it can still give is told of a player's own alone
        assert set(flag) == {'player', 'x', 'y', 'standing',
                             'found'} | ({'supply'} if mine else {'seen'})


def test_a_fallen_flag_is_on_no_square(app):
    admin = _administrator(app)
    _set_up(admin, size=(2, 2))
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0), health=8, energy=20, compute=1,
            program=WALK_SOUTH)
    _deploy(bob, GAME, 2, 'O', (0, 1), health=1, energy=3)
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    flags = ada.read_view(GAME, 1, 'flags').get_json()['flags']
    theirs = [flag for flag in flags if flag['player'] == 2][0]
    assert theirs['standing'] is False
    assert (theirs['x'], theirs['y']) == (None, None)

    # and losing it ended the game
    assert ada.read_state(GAME, 1).get_json()['outcome']['winner'] == 1


def test_a_committed_setup_is_readable_before_the_first_turn(app):
    """What a player has committed, in the gap before the turn resolves.

    Committing a setup publishes the army as orders. Until the first turn
    resolves it is on no board anywhere, so the units view is empty - and the
    interface drew an empty board, the lobby sent the player back to the
    armoury because the game was still "setting up", and the armoury refused
    every command with "can't add units after first turn" for a turn that had
    not happened. Three screens, one missing fact: this is that fact.
    """
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    assert ada.commit(GAME, 1).status_code == 202

    # the army is not on any board yet
    assert ada.read_view(GAME, 1, 'units').get_json()['units'] == []

    # and it is here, with enough of the unit to draw it
    pending = ada.read_view(GAME, 1, 'pending').get_json()['pending']
    assert [entry['unit'] for entry in pending] == ['u1']
    assert pending[0]['order'] == 'deploy'
    assert (pending[0]['x'], pending[0]['y']) == (0, 0)
    assert pending[0]['symbol'] == 'X'
    assert pending[0]['type'] == 'T1'
    assert pending[0]['health'] == 8


def test_a_first_turn_that_refuses_every_deployment_is_shown_as_decided(
        app, base_path):
    """The state a browser was left in with nothing left to do.

    Deployments onto one square are all refused, so the first turn puts
    nothing on the board. The seat read an empty board, no outcome and a
    setup it could not add to: the interface had nothing true to draw,
    because the game had nothing true to say.

    The clash is written straight into the store rather than committed,
    because a commit that clashes is refused now - which is the point of
    `refuse-a-clashing-setup-commit`, and means this state can no longer be
    reached through the page's own calls at all. It is still reachable by a
    loaded player file or a hand-written client, which is what this is.
    """
    from game_harness import GameHarness

    admin = _administrator(app)
    _set_up(admin, seats=(1, 2, 3), size=(4, 4))

    # the seat is taken before the turn resolves: a seat cannot be claimed
    # once the game has started, which is `identity-and-accounts` working
    ada = _player(app, 'ada')
    assert ada.claim_seat(GAME, 1).status_code == 201

    harness = GameHarness(base_path, gameno=GAME, backend=DEFAULT_BACKEND)
    for number, symbol in ((1, 'X'), (2, 'O'), (3, 'S')):
        harness.publish_setup(number, [(f'T{number}', symbol, 1, 8, 10)],
                              [(f'T{number}', f'u{number}', 0, 0)])
    assert admin.commit(GAME, 0).status_code in (200, 400)

    state = ada.read_state(GAME, 1).get_json()
    assert state['turn_number'] == 1
    assert state['outcome'] == {'decided': True, 'winner': None, 'turn': 1}
    assert ada.read_view(GAME, 1, 'units').get_json()['units'] == []
    # the record holds the one turn there was, and the replay opens on it
    assert ada.list_turns(GAME, 1).get_json()['turns'] == [0, 1]
    # and the page's own reading of "you are out": a flag that is not
    # standing, for a carrier that never reached a square
    flags = ada.read_view(GAME, 1, 'flags').get_json()['flags']
    assert [flag['standing'] for flag in flags] == [False, False, False]


def test_committing_a_setup_without_sizing_a_board_goes_through(app):
    """An administrator who never touches the board is not stranded.

    Committing before sizing a board used to answer 200 while setting nothing
    up: `resolve` refused for want of a board and said so to the server's own
    output, which nobody reading a browser can see, so the administrator went
    back to the lobby and found the game still asking to be set up.

    A created game has a board now, so there is no such state to reach: the
    commit is real and the board it publishes is the one the game was made
    with.
    """
    admin = _administrator(app)
    assert admin.create_game(GAME).status_code == 201
    admin.perform(GAME, 0, {'kind': 'add_player', 'number': 1, 'budget': 100})

    # a game is created with a board now, so this is the case that used to
    # strand an administrator and no longer can: committing without having
    # sized one goes through, on the board the game was created with
    assert admin.commit(GAME, 0).status_code == 200

    listed = [entry for entry in admin.list_games().get_json()['games']
              if entry['gameno'] == GAME][0]
    assert listed['size_x'] == army.DEFAULT_SIZE_X
    assert listed['size_y'] == army.DEFAULT_SIZE_Y


def test_the_lobby_says_whether_a_game_has_been_set_up(app):
    """A game with a setup still to do, told from one whose setup is done.

    They are both "setting up" until a turn resolves, so the lobby offered
    the administrator a setup screen for both - and every command that screen
    could send on a committed game is refused.

    It used to tell them apart by the board: a game with none had not been
    set up, because the board was stored by that commit and by nothing else.
    A created game is given one now, so that question answers "committed" for
    every new game - which took the setup screen away from the administrator
    altogether. What the commit writes and nothing else does is the progress
    record, and that is what this reads.
    """
    admin = _administrator(app)
    assert admin.create_game(GAME).status_code == 201

    def listed():
        return [entry for entry in admin.list_games().get_json()['games']
                if entry['gameno'] == GAME][0]

    assert listed()['setup_committed'] is False, 'there is a setup to do'
    assert listed()['size_x'] == army.DEFAULT_SIZE_X, (
        'on the board the game was created with')

    admin.perform(GAME, 0, {'kind': 'set_board', 'size_x': 4, 'size_y': 4})
    admin.perform(GAME, 0, {'kind': 'add_player', 'number': 1, 'budget': 100})
    assert listed()['setup_committed'] is False, 'and it is not done yet'
    assert listed()['size_x'] == army.DEFAULT_SIZE_X, (
        'a resize that has not been committed is not published')

    admin.commit(GAME, 0)

    assert listed()['setup_committed'] is True
    assert listed()['size_x'] == 4
    assert listed()['state'] == registry.SETTING_UP, (
        'the game is still being set up by its players')


def test_a_created_game_still_has_a_setup_to_do(app):
    """The defect this guards: a created game the administrator cannot set up.

    Giving every created game a board made it look, to a lobby that read the
    board, exactly like a game whose setup had been committed - so the "Set
    this game up" link was withheld from every new game and the screen could
    not be reached.
    """
    admin = _administrator(app)
    admin.create_game(GAME)

    listed = [entry for entry in admin.list_games().get_json()['games']
              if entry['gameno'] == GAME][0]

    assert listed['setup_committed'] is False
    # and the screen it leads to works: the board can be sized and a player
    # registered, which is the whole of what it is for
    assert admin.perform(GAME, 0, {'kind': 'set_board', 'size_x': 6,
                                   'size_y': 6}).status_code == 204
    assert admin.perform(GAME, 0, {'kind': 'add_player',
                                   'number': 1}).status_code == 204
    assert admin.commit(GAME, 0).status_code == 200


def test_an_administrator_cannot_set_up_a_committed_game(app):
    """Which is why the lobby stops offering it - the screen is a dead end."""
    admin = _administrator(app)
    _set_up(admin)

    refused = admin.perform(GAME, 0, {'kind': 'set_board',
                                      'size_x': 6, 'size_y': 6})
    assert refused.status_code == 400
    also = admin.perform(GAME, 0, {'kind': 'add_player', 'number': 3})
    assert also.status_code == 400


def test_a_player_added_with_a_null_budget_gets_the_default(app):
    """`{"budget": null}` is a budget not named, not a budget of nothing.

    The command was accepted with 204 and the player was registered with no
    budget at all, so the administrator's commit - the next thing they did,
    after telling the room to get ready - was a 500 from the first write.
    A client that sends every key, or a form with the field left blank, says
    null; it gets the default, as leaving the key out does.
    """
    admin = _administrator(app)
    assert admin.create_game(GAME).status_code == 201
    assert admin.perform(GAME, 0, {'kind': 'set_board', 'size_x': 4,
                                   'size_y': 4}).status_code == 204

    added = admin.perform(GAME, 0, {'kind': 'add_player', 'number': 1,
                                    'budget': None})

    assert added.status_code == 204
    assert admin.commit(GAME, 0).status_code == 200, (
        'the setup could not be committed with the player just added')
    players = admin.read_view(GAME, 0, 'players').get_json()['players']
    assert [entry['budget'] for entry in players
            if entry['player'] == 1] == [Player.DEFAULT_BUDGET]


def test_the_lobby_says_which_seats_have_committed(app):
    """So it can send a committed seat to the board rather than the armoury."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))

    def seats():
        listed = [entry for entry in ada.list_games().get_json()['games']
                  if entry['gameno'] == GAME][0]
        return {seat['number']: seat['committed'] for seat in listed['seats']}

    assert seats() == {1: False, 2: False}
    ada.commit(GAME, 1)
    assert seats() == {1: True, 2: False}, (
        'the lobby cannot tell a committed seat from one still deploying')


def test_deploying_after_committing_a_setup_says_what_is_true(app):
    """The refusal described a turn that had not happened.

    A player who has just committed is looking at a board with nothing of
    theirs on it, so "can't add units after first turn" reads as the game
    having lost their work rather than as setup being closed.
    """
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    ada.commit(GAME, 1)

    refused = ada.perform(GAME, 1, {
        'kind': 'add_unit', 'type_name': 'T1', 'name': 'u9', 'x': 2, 'y': 2})
    assert refused.status_code == 400
    said = refused.get_json()['error']
    assert 'committed' in said
    assert 'first turn' not in said, said

    # and once a turn really has been played, it says that instead
    _deploy(bob, GAME, 2, 'O', (3, 3))
    bob.commit(GAME, 2)
    later = ada.perform(GAME, 1, {
        'kind': 'add_unit', 'type_name': 'T1', 'name': 'u9', 'x': 2, 'y': 2})
    assert "can't add units after first turn" in later.get_json()['error']


def test_a_type_met_is_remembered_after_contact_is_lost(app):
    """What you have met outlives the sighting; where it is does not.

    `types` is what is in contact now, and drops an enemy the moment contact
    is lost - that is `visibility` working. A player who has fought a design
    and cannot say what it was built with is being asked to keep notes on
    paper, so what has been met is kept separately.
    """
    admin = _administrator(app)
    _set_up(admin, size=(4, 4))
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    # they are deployed side by side, in sight of each other, and ada's
    # controller walks north out of it on the first turn of play: contact,
    # then none, without a blow struck
    _deploy(ada, GAME, 1, 'X', (0, 1), energy=3, compute=1,
            program=program('if (energy() < 3) hold(); else move(NORTH);'))
    _deploy(bob, GAME, 2, 'O', (0, 2), energy=3)
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    first = ada.read_turn(GAME, 1, 1).get_json()['turn']
    assert first['board']['rows'][2][0] == 'O', 'the record shows all'
    second = ada.read_turn(GAME, 1, 2).get_json()['turn']
    assert second['board']['rows'][0][0] == 'X', 'it walked away'

    met = ada.read_view(GAME, 1, 'designs').get_json()['designs']
    assert [entry['name'] for entry in met] == ['T2']
    assert met[0]['player'] == 2
    assert met[0]['attack'] == 1 and met[0]['health'] == 8
    assert met[0]['first_seen'] == met[0]['last_seen'] == 1

    types = {entry['name']
             for entry in ada.read_view(GAME, 1, 'types').get_json()['types']}
    assert 'T2' not in types, 'contact was lost'
    assert 'T1' in types, 'their own design is theirs whatever is in contact'
    assert set(army.types()) <= types, 'and the catalogue they were given'
    still = ada.read_view(GAME, 1, 'designs').get_json()['designs']
    assert [entry['name'] for entry in still] == ['T2']


def test_a_type_never_met_is_not_remembered(app):
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    assert ada.read_view(GAME, 1, 'designs').get_json()['designs'] == []


def test_the_observer_is_given_every_type_as_met(app):
    """It has met everything by definition, and reads one shape for both."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    observer = Page(app)
    observer.sign_in('observer', 'observer')
    observer.change_password('observer', 'observer-secret')

    met = observer.read_view(GAME, 1000, 'designs').get_json()['designs']
    names = {entry['name'] for entry in met}
    assert {'T1', 'T2'} <= names, 'both players\' own designs'
    assert set(army.types()) <= names, 'and the catalogue they were given'
    assert all({'attack', 'health', 'energy', 'cost'} <= set(entry)
               for entry in met)


def test_the_observer_can_read_every_units_statistics(app):
    """The watching screen has no orders tray, so this is where they are."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    observer = Page(app)
    observer.sign_in('observer', 'observer')
    observer.change_password('observer', 'observer-secret')

    units = observer.read_view(GAME, 1000, 'units').get_json()['units']
    assert {unit['name'] for unit in units} == {'u1', 'u2'}
    for unit in units:
        assert {'attack', 'health', 'energy'} <= set(unit)


def test_the_observer_watches_through_the_same_calls(app):
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    observer = Page(app)
    observer.sign_in('observer', 'observer')
    observer.change_password('observer', 'observer-secret')

    units = observer.read_view(GAME, 1000, 'units').get_json()['units']
    assert {unit['name'] for unit in units} == {'u1', 'u2'}


# --- the page and the contract agree about the words they use

def _static(name):
    with open(os.path.join(STATIC, name), encoding='utf-8') as file:
        return file.read()


def test_the_pages_directions_are_the_engines():
    """`api.js` names the four directions; the engine numbers them."""
    from board_game_concept.domain import UnitType

    source = _static('api.js')
    for word, value in (('north', UnitType.NORTH), ('east', UnitType.EAST),
                        ('south', UnitType.SOUTH), ('west', UnitType.WEST)):
        pattern = rf"word: '{word}', value: {value}\b"
        assert re.search(pattern, source), f'{word} should be {value}'


def test_the_pages_command_records_are_the_ones_the_service_reads():
    """Every `kind` the page builds is a command the service can rebuild."""
    from board_game_concept.service.commands import command_type

    for kind in re.findall(r"kind: '(\w+)'", _static('api.js')):
        assert command_type(kind) is not None, kind


def test_every_seat_endpoint_the_page_calls_exists(app):
    """`api.js` names paths; the app has to have them.

    The page can only reach the game through the served contract, so a path
    it builds and the server does not offer is a screen that half-loads -
    which is what a feed added to one side and not the other would be.
    """
    source = _static('api.js')
    called = set(re.findall(r'\$\{seatPath\(gameno, number\)\}/([\w/]+)',
                            source))
    offered = {str(rule) for rule in app.url_map.iter_rules()}
    seat = '/games/<gameno>/players/<int:number>/'
    for path in called:
        # what the page fills in - a view's subject, a wait's budget - stops
        # the comparison being a string match, so it is the literal part of
        # the path that has to name a route
        literal = path.rstrip('/')
        assert any(route == seat + literal
                   or route.startswith(seat + literal + '/')
                   for route in offered), (
            f'api.js calls {path} and no route serves it')


def test_every_view_the_page_reads_is_readable_from_a_command_line():
    """One contract, and both clients can say everything it says.

    The interface is a client of the served contract, and so are the roles.
    A view the browser draws and no role can ask for is a thing you can only
    find out by opening a browser - which is how the browser stops being a
    client and starts being the product.
    """
    from board_game_concept.cli import roles
    from board_game_concept.http.app import VIEW_BUILDERS

    offered = set()
    for role in (roles.SERVER, roles.CLIENT, roles.OBSERVER):
        offered |= set(role.show_subjects)

    missing = sorted(set(VIEW_BUILDERS) - offered)
    assert not missing, (
        f'no command-line role can show {", ".join(missing)}')


def test_every_command_the_page_sends_can_be_typed():
    """Same rule for the commands: `api.js` builds them, the grammar takes them."""
    from board_game_concept.cli.grammar import USAGES

    source = _static('api.js')
    built = set(re.findall(r"kind: '(\w+)'", source))
    typed = {usage.kind for usage in USAGES}
    # `set_new_game` is the HTTP tier's own setter and has no line to type:
    # the local flow calls it directly rather than sending it. `set_program`
    # is typed as `set program <type> <file>`, which reads the file and sends
    # the text
    missing = sorted(built - typed - {'set_new_game', 'set_program'})
    assert not missing, (
        f'the page sends {", ".join(missing)} and the grammar has no line '
        'for it')


def test_the_page_asks_only_for_views_that_exist():
    """A subject the page names has to be one `VIEW_BUILDERS` offers."""
    from board_game_concept.http.app import VIEW_BUILDERS

    for subject in re.findall(r"readView\([^,]+,[^,]+, '(\w+)'\)",
                              _static('app.js') + _static('play.js')
                              + _static('armoury.js')):
        assert subject in VIEW_BUILDERS, subject


# --- the lobby offers a seat by entitlement, not by kind

def _observer(app):
    page = Page(app)
    assert page.sign_in('observer', 'observer').status_code == 200
    assert page.change_password('observer',
                                'observer-secret').status_code == 200
    return page


def test_the_administrator_takes_a_seat_from_the_lobby(app):
    """Exactly the calls `lobby.js` makes to take a seat, as the admin."""
    admin = _administrator(app)
    _set_up(admin)

    listed = [entry for entry in admin.list_games().get_json()['games']
              if entry['gameno'] == GAME][0]
    assert listed['open_seats'] == 2

    assert admin.claim_seat(GAME, 1).status_code == 201

    seats = [entry for entry in admin.list_games().get_json()['games']
             if entry['gameno'] == GAME][0]['seats']
    assert [seat['held_by'] for seat in seats] == ['admin', None]
    assert {'gameno': GAME, 'number': 1} in admin.whoami().get_json()['seats']


def test_the_observer_is_offered_no_seat(app):
    admin = _administrator(app)
    _set_up(admin)
    observer = _observer(app)

    refused = observer.claim_seat(GAME, 1)

    # 403: it said who it is, and the answer is no
    assert refused.status_code == 403
    assert 'holds a seat in none' in refused.get_json()['error']
    seats = [entry for entry in admin.list_games().get_json()['games']
             if entry['gameno'] == GAME][0]['seats']
    assert [seat['held_by'] for seat in seats] == [None, None]


def test_the_lobby_offers_a_seat_to_exactly_who_the_server_would_let_take_one(
        app):
    """The button and the refusal cannot fall out of step.

    `lobby.js` asks one question - may this account hold a seat - and this
    asks the server the same question of each kind. A kind the page would
    offer the button to and the server would refuse is a dead button; a kind
    the server would accept and the page withholds from is a seat nobody can
    take.
    """
    source = _static('lobby.js')
    assert re.search(r'function mayHoldASeat\(account\) \{\s*'
                     r"return account\.kind !== 'observer';", source), (
        'lobby.js should decide by whether the account may hold a seat')
    assert 'mayHoldASeat(state.account)' in source

    admin = _administrator(app)
    _set_up(admin, gameno='w', seats=(1, 2, 3))
    would_offer = {'admin': True, 'player': True, 'observer': False}
    pages = {'admin': admin, 'player': _player(app, 'ada'),
             'observer': _observer(app)}

    # a free seat each, so a refusal is the account being refused and not the
    # seat already being held by the account tried before it
    for seat, (kind, page) in enumerate(pages.items(), start=1):
        accepted = page.claim_seat('w', seat)
        assert (accepted.status_code == 201) is would_offer[kind], (
            f'{kind}: the page offers the button to {would_offer[kind]} and '
            f'the server answered {accepted.status_code}')


def test_the_administrators_own_ways_in_are_offered_beside_its_seat(app):
    """Playing a seat and administering the game are both reachable."""
    admin = _administrator(app)
    _set_up(admin)
    assert admin.claim_seat(GAME, 1).status_code == 201

    entry = [game for game in admin.list_games().get_json()['games']
             if game['gameno'] == GAME][0]
    held = [seat['number'] for seat in entry['seats']
            if seat['held_by'] == 'admin']
    assert held == [1]

    # the seat's own screens answer, and so do the administrator's
    assert admin.read_state(GAME, 1).status_code == 200
    assert admin.read_view(GAME, 0, 'board').status_code == 200
    assert admin.read_view(GAME, 1000, 'board').status_code == 200

    # and the lobby draws the administrator's ways in for an admin account
    source = _static('lobby.js')
    assert "link('Watch'" in source
    assert "link('Set this game up'" in source


# --- 12. a game played from the defaults, through the browser's own calls


def test_a_seat_registered_without_a_budget_gets_the_default(app):
    """The page must not restate the default, because it goes stale.

    It sent 100 of its own when the field was left blank - the default of the
    day it was written - so every seat added in a browser was registered on a
    budget too small for the default army, and no army was seeded at all.
    """
    admin = _administrator(app)
    admin.create_game(GAME)
    for number in (1, 2):
        assert admin.perform(GAME, 0, {'kind': 'add_player',
                                       'number': number}).status_code == 204
    admin.commit(GAME, 0)

    ada = _player(app, 'ada')
    ada.claim_seat(GAME, 1)

    mine = [entry for entry
            in ada.read_view(GAME, 1, 'players').get_json()['players']
            if entry['player'] == 1][0]
    assert mine['budget'] == Player.DEFAULT_BUDGET == 480
    assert mine['spent'] == army.cost(), 'and it paid for the default army'
    assert len(ada.read_view(GAME, 1, 'units').get_json()['units']) == 22


def test_a_default_game_is_played_from_the_browser_without_setting_it_up(app):
    """Create, claim two seats, commit twice, and the game is under way.

    Every call here is one `api.js` issues. Nothing is designed and nothing is
    deployed: the point of the default army is that a game can be started by
    pressing the buttons that were already on the page.
    """
    admin = _administrator(app)
    assert admin.create_game(GAME).status_code == 201
    for number in (1, 2):
        assert admin.perform(GAME, 0, {'kind': 'add_player',
                                       'number': number}).status_code == 204
    assert admin.commit(GAME, 0).status_code == 200

    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    assert ada.claim_seat(GAME, 1).status_code == 201
    assert bob.claim_seat(GAME, 2).status_code == 201

    # the armoury reads this: eight types, none of them designed by anybody
    types = ada.read_view(GAME, 1, 'types').get_json()['types']
    assert {entry['name'] for entry in types} == set(army.types())

    # and the board reads this: twenty-two units, in this player's own half
    units = ada.read_view(GAME, 1, 'units').get_json()['units']
    assert len(units) == 22
    assert {unit['y'] for unit in units} == {0, 1, 2}
    assert [unit['flag'] for unit in units].count(True) == 1

    # the page greys out what the placement view says is not theirs
    placement = ada.read_view(GAME, 1, 'placement').get_json()['placement']
    assert placement['rows'] == list(range(8))
    assert placement['restricted'] is True
    assert all(unit['y'] in placement['rows'] for unit in units)

    # what the tray shows: the budget, and what the army left of it
    players = ada.read_view(GAME, 1, 'players').get_json()['players']
    mine = [entry for entry in players if entry['player'] == 1][0]
    assert (mine['spent'], mine['left']) == (army.cost(), 480 - army.cost())

    # every default type with compute carries a program the editor can read
    for entry in types:
        if entry['compute'] > 0:
            assert entry['program'] is True, entry['name']
            back = ada.read_program(GAME, 1, entry['name']).get_json()
            assert back['program']['lines'], entry['name']
            assert back['program']['cap'] == 100 * entry['compute']

    # press commit, both seats. The first is accepted and waits; the second
    # is the one the game is played out on
    assert ada.commit(GAME, 1).status_code == 202
    last = bob.commit(GAME, 2)
    assert last.status_code == 200
    ada.wait_for_turn(GAME, 1, budget=2)

    state = ada.read_state(GAME, 1).get_json()
    assert state['outcome'] is not None, 'the game has been played'
    assert state['new_game'] is False, 'and setup is behind them'

    # the first turn of play is in the record, and both armies moved on it
    second = ada.read_turn(GAME, 1, 2).get_json()['turn']
    moved = [entry for entry in second['events'] if entry['kind'] == 'moved']
    assert moved, 'the stock army walks on the first turn of play'
    # this seat's traces are its own controllers' and nobody else's
    assert {trace['player'] for trace in second['traces']} == {1}
    assert len(second['traces']) == 20, 'two walls think nothing'

    # the feed of the setup turn is this seat's own. Both armies are the
    # same array, named alike, so this is only true because an event says
    # whose units it names
    first = ada.read_turn(GAME, 1, 1).get_json()['turn']
    assert len(first['events']) == 22, (
        'their own placements, and not the other twenty-two')
    assert all(entry['detail'].get('players') == '1'
               for entry in first['events'])


# --- clearing a setup, exactly as the armoury clears it
#
# There is no bulk command and there does not need to be: the page sends the
# `remove_unit` it already sends, once per unit. What has to hold is that the
# end of that loop is a seat with nothing deployed and its whole budget back,
# and that it reaches nobody else's units.

def _deploy_several(page, gameno, number, squares):
    """One type and a unit on each square, as the deploy card places them."""
    assert page.perform(gameno, number, {
        'kind': 'add_type', 'name': f'T{number}', 'symbol': 'X',
        'attack': 1, 'health': 8, 'energy': 10}).status_code == 204
    for index, (x, y) in enumerate(squares):
        assert page.perform(gameno, number, {
            'kind': 'add_unit', 'type_name': f'T{number}',
            'name': f'u{number}-{index}', 'x': x, 'y': y}).status_code == 204


def test_clearing_the_board_takes_back_every_unit_and_its_points(app):
    admin = _administrator(app)
    _set_up(admin)
    ada = _player(app, 'ada')
    bob = _player(app, 'bob')
    assert ada.claim_seat(GAME, 1).status_code == 201
    assert bob.claim_seat(GAME, 2).status_code == 201

    _deploy_several(ada, GAME, 1, [(0, 0), (1, 0), (2, 0)])
    _deploy(bob, GAME, 2, 'O', (3, 3))

    spent = [entry for entry
             in ada.read_view(GAME, 1, 'players').get_json()['players']
             if entry['player'] == 1][0]
    assert spent['left'] == 100 - 3 * 19, 'three units at 1 + 8 + 10 each'

    # what the button does: one `remove_unit` per deployed unit of this seat
    mine = [unit for unit
            in ada.read_view(GAME, 1, 'units').get_json()['units']
            if unit['player'] == 1]
    for unit in mine:
        assert ada.perform(GAME, 1, {'kind': 'remove_unit',
                                     'name': unit['name']}).status_code == 204

    left = ada.read_view(GAME, 1, 'units').get_json()['units']
    assert [unit for unit in left if unit['player'] == 1] == []
    cleared = [entry for entry
               in ada.read_view(GAME, 1, 'players').get_json()['players']
               if entry['player'] == 1][0]
    assert cleared['left'] == 100, 'the whole budget is back'

    # and the other seat is untouched: its unit is still deployed
    theirs = [unit for unit
              in bob.read_view(GAME, 2, 'units').get_json()['units']
              if unit['player'] == 2]
    assert [unit['name'] for unit in theirs] == ['u2']


def test_nothing_can_be_taken_back_once_the_setup_is_committed(app):
    """Which is why the armoury withholds the control from a committed seat."""
    admin = _administrator(app)
    _set_up(admin)
    ada = _player(app, 'ada')
    assert ada.claim_seat(GAME, 1).status_code == 201
    _deploy(ada, GAME, 1, 'X', (0, 0))
    assert ada.commit(GAME, 1).status_code == 202

    refused = ada.perform(GAME, 1, {'kind': 'remove_unit', 'name': 'u1'})

    assert refused.status_code == 400
    assert 'setup is committed' in refused.get_json()['error']


# --- moving a deployed unit, exactly as a drag moves it
#
# There is no command for it either: it is the two decisions the player would
# otherwise make by hand. What has to hold is that the pair leaves the unit on
# the new square, and that the flag - which comes off with the unit that
# carried it - is put back by the `set_flag` the page sends after.

def test_a_deployed_unit_is_moved_by_taking_it_back_and_putting_it_down(app):
    admin = _administrator(app)
    _set_up(admin)
    ada = _player(app, 'ada')
    assert ada.claim_seat(GAME, 1).status_code == 201
    _deploy(ada, GAME, 1, 'X', (0, 0))

    carrier = ada.read_view(GAME, 1, 'units').get_json()['units'][0]
    assert (carrier['x'], carrier['y'], carrier['flag']) == (0, 0, True)

    assert ada.perform(GAME, 1, {'kind': 'remove_unit',
                                 'name': 'u1'}).status_code == 204
    # the rows this seat may use, which is what the page checks a drop
    # against before it sends anything
    rows = ada.read_view(GAME, 1, 'placement').get_json()['placement']['rows']
    assert rows == [0, 1]
    outside = ada.perform(GAME, 1, {
        'kind': 'add_unit', 'type_name': 'T1', 'name': 'u1', 'x': 1, 'y': 2})
    assert outside.status_code == 400, 'a drop in the other half is refused'
    assert ada.perform(GAME, 1, {
        'kind': 'add_unit', 'type_name': 'T1', 'name': 'u1',
        'x': 1, 'y': 1}).status_code == 204

    moved = ada.read_view(GAME, 1, 'units').get_json()['units'][0]
    assert (moved['x'], moved['y']) == (1, 1)
    assert moved['flag'] is False, 'the flag came off with the unit'

    # which is why the page designates it again after a move it accepted
    assert ada.perform(GAME, 1, {'kind': 'set_flag',
                                 'unit': 'u1'}).status_code == 204
    again = ada.read_view(GAME, 1, 'units').get_json()['units'][0]
    assert again['flag'] is True
    # and the setup that could not be committed without one now can be
    assert ada.commit(GAME, 1).status_code == 202


def test_a_placement_the_server_refuses_leaves_the_page_to_put_it_back(app):
    """The two calls are not one, so the refusal is the page's to undo."""
    admin = _administrator(app)
    _set_up(admin)
    ada = _player(app, 'ada')
    assert ada.claim_seat(GAME, 1).status_code == 201
    _deploy(ada, GAME, 1, 'X', (0, 0))

    assert ada.perform(GAME, 1, {'kind': 'remove_unit',
                                 'name': 'u1'}).status_code == 204
    refused = ada.perform(GAME, 1, {
        'kind': 'add_unit', 'type_name': 'T1', 'name': 'u1',
        'x': 99, 'y': 99})
    assert refused.status_code == 400

    # nothing of theirs is deployed until the page puts it back, which it does
    assert ada.read_view(GAME, 1, 'units').get_json()['units'] == []
    assert ada.perform(GAME, 1, {
        'kind': 'add_unit', 'type_name': 'T1', 'name': 'u1',
        'x': 0, 'y': 0}).status_code == 204
    back = ada.read_view(GAME, 1, 'units').get_json()['units'][0]
    assert (back['x'], back['y']) == (0, 0)


def test_nothing_is_ordered_once_the_game_is_resolved(app):
    """A drag on the replay board changes nothing: there is no order to
    give, and the service has no command for one."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    assert ada.claim_seat(GAME, 1).status_code == 201
    assert bob.claim_seat(GAME, 2).status_code == 201
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    assert ada.commit(GAME, 1).status_code == 202
    assert bob.commit(GAME, 2).status_code == 200

    refused = ada.perform(GAME, 1, {'kind': 'move', 'unit': 'u1',
                                    'direction': SOUTH})
    assert refused.status_code == 400
    assert 'no such command' in refused.get_json()['error']


# --- the record, as the replay reads it


def test_the_board_as_an_army_knew_it(app):
    """`known` draws the board from the seat's own map, and the observer
    chooses whose."""
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    _deploy(ada, GAME, 1, 'X', (0, 0), compute=1, program=WALK_SOUTH)
    _deploy(bob, GAME, 2, 'O', (3, 3))
    ada.commit(GAME, 1)
    bob.commit(GAME, 2)

    known = ada.read_turn(GAME, 1, 2, known=True).get_json()['turn']
    rows = known['board']['rows']
    assert rows[1][0] == 'X', 'where its own unit stands after the turn'
    assert rows[0][0] == known['board']['empty'], 'walked, so known empty'
    assert rows[3][3] == '?', 'never in sight, never met: unknown'
    assert known['known'] == 1
    assert known['map']['visited'] == [
        [x, y, 2] for x in (0, 1) for y in (0, 1, 2)], 'all it sees now'

    # the whole board again on request
    whole = ada.read_turn(GAME, 1, 2).get_json()['turn']
    assert whole['board']['rows'][3][3] == 'O'
    assert whole['known'] is None

    # the observer names whose knowledge it wants
    observer = _observer(app)
    theirs = observer.read_turn(GAME, 1000, 2, known=True,
                                seat=2).get_json()['turn']
    assert theirs['known'] == 2
    assert theirs['board']['rows'][3][3] == 'O'
    assert theirs['board']['rows'][0][0] == '?'
    # a seat may not ask for another seat's knowledge
    mine = ada.read_turn(GAME, 1, 2, known=True, seat=2).get_json()['turn']
    assert mine['known'] == 1


def test_a_turn_the_record_does_not_hold_is_404(app):
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    # before the game is resolved the record holds the setup turn alone
    assert ada.list_turns(GAME, 1).get_json()['turns'] == [0]
    assert ada.read_turn(GAME, 1, 1).status_code == 404
