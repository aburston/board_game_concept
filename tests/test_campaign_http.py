"""The campaign over HTTP.

Each test builds an app on a temporary directory and asks it through Flask's
test client, as the account its token proves. Nothing here goes near
`tests/games`.
"""

import json
import os
import re
import threading

import pytest

from board_game_concept import campaign as content
from board_game_concept.http.app import create_app
from board_game_concept.http import campaign_routes as routes
from board_game_concept.service import campaign as service

from conftest import (make_admin, make_observer, make_player, past_basics,
                      token_for)
from game_harness import DEFAULT_BACKEND

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RUNNER = {'name': 'Runner', 'symbol': 'r', 'attack': 2, 'health': 4,
          'energy': 10, 'compute': 1}
FORWARD = [{'when': {'id': 'always'}, 'do': {'id': 'forward'}}]
RESTING = [
    {'when': {'id': 'energy_below', 'value': 'step_and_strike'},
     'do': {'id': 'sleep', 'value': 1}},
    {'when': {'id': 'always'}, 'do': {'id': 'forward'}},
    {'when': {'id': 'always'}, 'do': {'id': 'sleep', 'value': 1}},
]


class Asking:
    """One account asking one app."""

    def __init__(self, app, account):
        self.app = app
        self.account = account
        self.client = app.test_client()
        self.headers = {'Authorization': f'Bearer {token_for(app, account)}'}

    def in_workshop(self):
        """The same account at the beginning of Workshop."""
        past_basics(service.Campaign(
            routes.make_campaign_store(DEFAULT_BACKEND,
                                       self.app.config['BASE_PATH']),
            self.account.account_id))
        return self

    def get(self, path):
        return self.client.get(path, headers=self.headers)

    def post(self, path, body=None):
        return self.client.post(path, json=body, headers=self.headers)

    def put(self, path, body=None):
        return self.client.put(path, json=body, headers=self.headers)

    def delete(self, path):
        return self.client.delete(path, headers=self.headers)

    def campaign(self):
        answer = self.get('/campaign')
        assert answer.status_code == 200, answer.get_json()
        return answer.get_json()['campaign']

    def field_reference(self, step):
        """Make the army a step's reference army and arrange it, through
        the routes a player's own changes go through."""
        setup = service.reference_setup(service.ladder()[step - 1])
        wanted = {design['name'] for design in setup['types']}
        held = set()
        for design in self.get('/campaign/army').get_json()['army']['types']:
            if design['name'] in wanted:
                held.add(design['name'])
            else:
                assert self.delete(
                    f"/campaign/army/{design['name']}").status_code == 200
        for design in setup['types']:
            if design['name'] in held:
                answer = self.put(f"/campaign/army/{design['name']}", design)
            else:
                answer = self.post('/campaign/army', design)
            assert answer.status_code in (200, 201), answer.get_json()
        answer = self.put(f'/campaign/steps/{step}/formation',
                          {'units': setup['units'], 'flag': setup['flag']})
        assert answer.status_code == 200, answer.get_json()
        return answer.get_json()['formation']

    def win(self, step):
        self.field_reference(step)
        answer = self.post(f'/campaign/steps/{step}/fight')
        assert answer.status_code == 200, answer.get_json()
        fight = answer.get_json()['fight']
        assert fight['result'] == 'won', fight
        return fight


@pytest.fixture(name='app')
def _app(tmp_path):
    return create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND)


@pytest.fixture(name='ada')
def _ada(app):
    return Asking(app, make_player(app, 'ada')).in_workshop()


@pytest.fixture(name='bea')
def _bea(app):
    """A new account, which begins at Basics."""
    return Asking(app, make_player(app, 'bea'))


def refused(answer, status=400):
    assert answer.status_code == status, (answer.status_code,
                                          answer.get_json())
    body = answer.get_json()
    assert set(body) >= {'error'} and body['error']
    return body['error']


# ------------------------------------------------------------ whose it is

def test_workshop_begins_with_step_one_open_and_no_army(ada):
    campaign = ada.campaign()
    assert [step['state'] for step in campaign['steps']][:2] == \
        ['open', 'not yet open']
    assert all(step['state'] == 'not yet open'
               for step in campaign['steps'][1:])
    first = campaign['steps'][0]
    assert first['budget'] == 20 and first['types'] == 1
    assert first['fought'] == 0 and first['wins'] == 0 and first['best'] == {}
    assert campaign['furthest'] == 1 and not campaign['finished']
    assert campaign['unlocked'] == ['always', 'forward', 'energy_below',
                                    'sleep']
    assert campaign['types'] == 0 and campaign['room'] == 1
    assert campaign['doctrines'] == []
    # a step not yet open says its name and nothing to act on
    assert set(campaign['steps'][1]) == {'step', 'key', 'level', 'name',
                                         'lesson', 'state', 'measures',
                                         'opened_by'}


def test_a_request_that_proves_no_account_is_refused(app):
    client = app.test_client()
    for method, path in (('get', '/campaign'), ('get', '/campaign/army'),
                         ('post', '/campaign/army'),
                         ('get', '/campaign/steps/1'),
                         ('post', '/campaign/steps/1/fight'),
                         ('get', '/campaign/steps/hacker-1/types'),
                         ('put', '/campaign/steps/hacker-1/types/Runner'),
                         ('get', '/campaign/steps/1/fights/latest/turns')):
        answer = getattr(client, method)(path)
        assert answer.status_code == 401, path
        assert answer.get_json() == {'error': 'not signed in'}
    forged = client.get('/campaign',
                        headers={'Authorization': 'Bearer not-a-token'})
    assert forged.status_code == 401


def test_the_observer_is_refused(app):
    observer = Asking(app, make_observer(app))
    for method, path in (('get', '/campaign'), ('get', '/campaign/army'),
                         ('post', '/campaign/steps/1/fight'),
                         ('get', '/campaign/vocabulary')):
        error = refused(getattr(observer, method)(path), 403)
        assert error == 'the observer has no campaign'
    assert not os.path.exists(
        os.path.join(app.config['BASE_PATH'], 'campaigns'))


def test_the_administrator_may_hold_a_seat_and_so_has_a_campaign(app):
    administrator = Asking(app, make_admin(app))
    assert administrator.campaign()['arrive'] == 'basics-1'


def test_an_account_that_must_change_its_password_is_refused(app):
    store = app.config['ACCOUNT_STORE_FACTORY']()
    fresh = Asking(app, store.read_account_by_name('admin'))
    answer = fresh.get('/campaign')
    assert answer.status_code == 403
    assert answer.get_json()['must_change_password'] is True


def test_one_accounts_campaign_is_not_anothers(app, ada):
    grace = Asking(app, make_player(app, 'grace')).in_workshop()
    assert ada.post('/campaign/army',
                    dict(RUNNER, rules=FORWARD)).status_code == 201
    assert ada.campaign()['types'] == 1
    assert grace.campaign()['types'] == 0
    assert grace.get('/campaign/army').get_json()['army']['types'] == []


def test_a_wrong_address_under_the_campaign_is_answered_as_an_endpoint(ada):
    answer = ada.client.get('/campaign/nothing/here',
                            headers=dict(ada.headers, Accept='text/html'))
    assert answer.status_code == 404
    assert answer.get_json() == {'error': 'no such endpoint'}


# -------------------------------------------------------------- the army

def test_a_type_is_added_read_changed_and_removed(ada):
    added = ada.post('/campaign/army', dict(RUNNER, rules=FORWARD))
    assert added.status_code == 201
    held = added.get_json()['type']
    assert held['cost'] == 17 and held['rules'] == FORWARD

    army = ada.get('/campaign/army').get_json()['army']
    assert [design['name'] for design in army['types']] == ['Runner']
    runner = army['types'][0]
    assert runner['cost'] == 17 and runner['used_in'] == []
    assert runner['price']['rules'][0]['sentence'] == 'always, step forward, not onto my own'
    assert army['room'] == 1 and army['next_room'] == 2

    changed = ada.put('/campaign/army/Runner', {'attack': 3})
    assert changed.status_code == 200
    assert changed.get_json()['type']['attack'] == 3
    assert changed.get_json()['type']['cost'] == 18
    # what the body did not name is as it was
    assert changed.get_json()['type']['rules'] == FORWARD

    emptied = ada.put('/campaign/army/Runner', {'rules': []})
    assert emptied.get_json()['type']['rules'] == []
    assert emptied.get_json()['type']['attack'] == 3

    removed = ada.delete('/campaign/army/Runner')
    assert removed.status_code == 200
    assert removed.get_json() == {'removed': 'Runner', 'left': []}
    assert ada.get('/campaign/army').get_json()['army']['types'] == []


def test_removing_a_type_says_which_formations_its_units_left(ada):
    ada.post('/campaign/army', dict(RUNNER, rules=FORWARD))
    assert ada.post('/campaign/steps/1/formation/units',
                    {'type': 'Runner', 'x': 4, 'y': 15}).status_code == 201
    army = ada.get('/campaign/army').get_json()['army']
    assert army['types'][0]['used_in'] == ['1']
    assert ada.delete('/campaign/army/Runner').get_json()['left'] == ['1']
    formation = ada.get('/campaign/steps/1/formation').get_json()['formation']
    assert formation['units'] == [] and formation['flag'] is None


def test_the_armys_refusals_are_answered_in_words(ada):
    # what any setup refuses
    error = refused(ada.post('/campaign/army', dict(RUNNER, health=11)))
    assert error.startswith('error adding unit type:')
    # a number that is not one
    refused(ada.post('/campaign/army', dict(RUNNER, attack='lots')))
    # something missing
    assert 'needs' in refused(ada.post('/campaign/army', {'name': 'Runner'}))
    # a body that is no object
    refused(ada.client.post('/campaign/army', data='[]',
                            content_type='application/json',
                            headers=ada.headers))
    # an entry not yet unlocked, and the army as it was
    locked = [{'when': {'id': 'always'}, 'do': {'id': 'explore'}}]
    assert 'explore' in refused(ada.post('/campaign/army',
                                         dict(RUNNER, rules=locked)))
    assert ada.campaign()['types'] == 0

    assert ada.post('/campaign/army',
                    dict(RUNNER, rules=FORWARD)).status_code == 201
    # a name the army already uses
    assert 'already' in refused(ada.post('/campaign/army', RUNNER))
    # no room, saying which step makes it
    error = refused(ada.post('/campaign/army', dict(RUNNER, name='Second')))
    assert 'step 2 makes room for another' in error
    # a locked entry on a type already held changes nothing
    refused(ada.put('/campaign/army/Runner', {'rules': locked}))
    army = ada.get('/campaign/army').get_json()['army']
    assert army['types'][0]['rules'] == FORWARD
    # a program on a type with no controller
    assert 'compute 0' in refused(
        ada.put('/campaign/army/Runner', {'compute': 0, 'rules': FORWARD}))
    # a type the army does not hold
    refused(ada.put('/campaign/army/Nobody', {'attack': 1}))
    refused(ada.delete('/campaign/army/Nobody'))
    refused(ada.get('/campaign/army/Nobody/c'))


def test_a_rule_list_is_checked_against_a_design(app, ada):
    ada_two = service.Campaign(
        routes.make_campaign_store(DEFAULT_BACKEND, app.config['BASE_PATH']),
        ada.account.account_id)
    document = ada_two.read()
    document['won'] = [1]
    ada_two.store.write(ada.account.account_id, document)

    design = {'attack': 5, 'health': 6, 'energy': 12, 'compute': 2}
    answer = ada.post('/campaign/rules/check',
                      {'design': design, 'rules': RESTING})
    assert answer.status_code == 200
    price = answer.get_json()['price']
    assert [rule['sentence'] for rule in price['rules']] == [
        'when my energy is below a step and a strike, sleep 1 turn',
        'always, step forward, not onto my own', 'always, sleep 1 turn']
    assert all(rule['test'] >= 0 and rule['act'] > 0
               for rule in price['rules'])
    assert price['most'] <= price['cap'] and price['fits'] is True

    tight = ada.post('/campaign/rules/check',
                     {'design': dict(design, compute=1), 'rules': RESTING})
    tight = tight.get_json()['price']
    if tight['most'] > tight['cap']:
        assert tight['fits'] is False
        assert tight['compute_needed'] >= 2

    # nothing was kept by asking
    assert ada.get('/campaign/army').get_json()['army']['types'] == []
    # what is not unlocked is refused here as it is on a type
    locked = [{'when': {'id': 'always'}, 'do': {'id': 'explore'}}]
    refused(ada.post('/campaign/rules/check',
                     {'design': design, 'rules': locked}))
    refused(ada.post('/campaign/rules/check', {'rules': RESTING}))
    refused(ada.post('/campaign/rules/check',
                     {'design': design, 'rules': 'always'}))


def test_the_vocabulary_is_what_is_unlocked_and_no_more(ada):
    vocabulary = ada.get('/campaign/vocabulary').get_json()['vocabulary']
    assert [entry['id'] for entry in vocabulary['conditions']] == \
        ['always', 'energy_below']
    assert [entry['id'] for entry in vocabulary['actions']] == \
        ['forward', 'sleep']
    assert vocabulary['doctrines'] == []
    assert vocabulary['most_rules'] == 16

    ada.win(1)
    vocabulary = ada.get('/campaign/vocabulary').get_json()['vocabulary']
    assert [entry['id'] for entry in vocabulary['conditions']] == \
        ['always', 'energy_below']
    below = vocabulary['conditions'][1]
    assert below['words'] == 'my energy is below {}'
    assert below['asks']['kind'] == 'amount'
    assert [named['value'] for named in below['asks']['named']] == \
        ['step', 'step_and_strike']
    assert [entry['id'] for entry in vocabulary['actions']] == \
        ['forward', 'sleep', 'hold', 'force_forward']
    assert vocabulary['actions'][1]['asks']['counts'] == 'turn'
    assert [doctrine['name'] for doctrine in vocabulary['doctrines']] == \
        ['vanguard'] or 'vanguard' not in [
            doctrine['name'] for doctrine in vocabulary['doctrines']]


def test_the_c_and_the_machine_code_are_answered_only_where_asked_for(ada):
    ada.win(1)
    ada.post('/campaign/army', {'name': 'Lance', 'symbol': '!', 'attack': 5,
                                'health': 6, 'energy': 12, 'compute': 2,
                                'rules': RESTING})

    c = ada.get('/campaign/army/Lance/c')
    assert c.status_code == 200
    program = c.get_json()['program']
    assert 'machine' not in program
    text = program['program']
    assert '#include' in text
    # each rule's words stand as a comment beside the lines it became
    listing = [line['text'] for line in program['lines']]
    for said in ('when my energy is below a step and a strike',
                 'sleep 1 turn', 'always', 'step forward, not onto my own'):
        assert any(said in line.partition('/*')[2] for line in listing), said
    assert len(program['rules']) == 3
    assert sum(line['ticks'] or 0 for line in program['lines']) > 0

    machine = ada.get('/campaign/army/Lance/machine')
    assert machine.status_code == 200
    words = machine.get_json()['machine']
    assert words and set(machine.get_json()) == {'type', 'machine'}

    # telling lines of each, which nothing else may answer
    c_lines = {line.strip() for line in text.splitlines()
               if len(line.strip()) > 8}
    machine_lines = {line.strip() for line in words.splitlines()
                     if len(line.strip()) > 8}
    assert c_lines and machine_lines
    check = ada.post('/campaign/rules/check', {
        'design': {'attack': 5, 'health': 6, 'energy': 12, 'compute': 2},
        'rules': RESTING})
    changed = ada.put('/campaign/army/Lance', {'rules': RESTING})
    for answer in (ada.get('/campaign'), ada.get('/campaign/army'), check,
                   changed, ada.get('/campaign/vocabulary'),
                   ada.get('/campaign/steps/2'),
                   ada.get('/campaign/steps/2/formation')):
        assert answer.status_code == 200
        said = json.dumps(answer.get_json())
        for line in c_lines | machine_lines:
            assert json.dumps(line)[1:-1] not in said, line
        assert '#include' not in said and 'void ' not in said
        assert '"machine"' not in said and '"program"' not in said

    # a type with no controller has neither
    ada.put('/campaign/army/Runner', {'compute': 0, 'rules': []})
    assert 'no controller' in refused(ada.get('/campaign/army/Runner/c'))
    refused(ada.get('/campaign/army/Runner/machine'))


# ----------------------------------------------------------- the briefing

def test_a_briefing_says_what_a_step_asks_and_shows_the_opponent(ada):
    brief = ada.get('/campaign/steps/1').get_json()['briefing']
    step = content.read_step(1)
    assert brief['state'] == 'open'
    assert brief['name'] == step['name']
    assert brief['lesson'] == step['lesson']
    assert brief['budget'] == step['budget'] == 20
    assert brief['types'] == step['types'] == 1
    assert [(entry['id'], entry['kind'], entry['words'])
            for entry in brief['unlocks']] == [
        ('always', 'condition', 'always'),
        ('forward', 'action', 'step forward, not onto my own'),
        ('energy_below', 'condition', 'my energy is below'),
        ('sleep', 'action', 'sleep')]
    opponent = brief['opponent']
    assert opponent['types'] == [{'name': 'Post', 'symbol': 'P', 'attack': 0,
                                  'health': 6, 'energy': 1,
                                  'sprite': 'scout'}]
    assert opponent['units'] == [{'type': 'Post', 'name': 'post1', 'x': 7,
                                  'y': 0, 'flag': True}]
    assert brief['size_x'] == 16 and brief['size_y'] == 16


def test_a_briefing_says_nothing_of_the_opponents_compute_or_programs(ada):
    ada.win(1)
    answer = ada.get('/campaign/steps/2')
    assert answer.status_code == 200
    brief = answer.get_json()['briefing']
    keep = brief['opponent']['types'][0]
    assert keep == {'name': 'Keep', 'symbol': 'K', 'attack': 10,
                    'health': 10, 'energy': 10, 'sprite': 'keep'}

    said = answer.get_data(as_text=True)
    step = content.read_step(2)
    design = step['opponent']['types'][0]
    assert design['compute'] == 8 and design['program']
    program = content.read_program(design['program'])
    telling = [line.strip() for line in program.splitlines()
               if len(line.strip()) > 8]
    assert telling
    for line in telling:
        assert line not in said
        assert json.dumps(line)[1:-1] not in said
    assert 'compute' not in said
    assert 'program' not in said and 'warden' not in said
    assert '.c"' not in said


def test_a_step_not_yet_open_is_briefed_as_its_name_alone(ada):
    brief = ada.get('/campaign/steps/3').get_json()['briefing']
    assert brief == {
        'key': '3', 'step': 3, 'chapter': 'Workshop', 'level': 3,
        'name': content.read_step(3)['name'], 'state': 'not yet open',
        'opened_by': {'key': '2', 'chapter': 'Workshop', 'level': 2}}
    refused(ada.get('/campaign/steps/99'), 404)
    refused(ada.get('/campaign/steps/doctrine-nobody'), 404)


# --------------------------------------------------- formations and fights

def test_a_formation_is_read_and_changed(ada):
    ada.post('/campaign/army', dict(RUNNER, rules=FORWARD))
    formation = ada.get('/campaign/steps/1/formation').get_json()['formation']
    assert formation['arranged'] is False
    assert [(unit['type'], unit['name'], unit['flag'])
            for unit in formation['units']] == [('Runner', 'runner1', True)]
    assert formation['cost'] == 17 and formation['budget'] == 20
    assert formation['types_used'] == ['Runner']
    assert formation['types_allowed'] == 1
    assert formation['rows'] == list(range(8, 16))
    assert formation['refusal'] is None

    moved = ada.put('/campaign/steps/1/formation/units/runner1',
                    {'x': 4, 'y': 15})
    moved = moved.get_json()['formation']
    assert moved['arranged'] is True
    assert (moved['units'][0]['x'], moved['units'][0]['y']) == (4, 15)
    assert moved['units'][0]['name'] == 'runner1'

    placed = ada.post('/campaign/steps/1/formation/units',
                      {'type': 'Runner', 'x': 5, 'y': 15})
    assert placed.status_code == 201
    placed = placed.get_json()['formation']
    assert [unit['name'] for unit in placed['units']] == ['runner1',
                                                           'runner2']
    # over the budget is said, with by how much, and is not a fight
    assert placed['cost'] == 34
    assert placed['refusal'] == ('the formation costs 34 points, 14 more '
                                 'than the 20 this fight allows')
    assert refused(ada.post('/campaign/steps/1/fight')) == placed['refusal']
    assert ada.campaign()['steps'][0]['fought'] == 0

    flagged = ada.put('/campaign/steps/1/formation/flag', {'unit': 'runner2'})
    assert flagged.get_json()['formation']['flag'] == 'runner2'
    taken = ada.delete('/campaign/steps/1/formation/units/runner2')
    taken = taken.get_json()['formation']
    assert [unit['name'] for unit in taken['units']] == ['runner1']
    assert taken['flag'] is None
    assert taken['refusal'] == 'a unit must carry the flag'

    # the refusals a square can be given
    assert 'not on the board' in refused(ada.put(
        '/campaign/steps/1/formation/units/runner1', {'x': 16, 'y': 15}))
    refused(ada.put('/campaign/steps/1/formation/units/runner1',
                    {'x': 0, 'y': 0}))
    refused(ada.put('/campaign/steps/1/formation/units/runner1', {'x': 'a'}))
    refused(ada.put('/campaign/steps/1/formation/units/nobody',
                    {'x': 4, 'y': 15}))
    refused(ada.post('/campaign/steps/1/formation/units',
                     {'type': 'Runner', 'x': 4, 'y': 15}))
    refused(ada.post('/campaign/steps/1/formation/units',
                     {'type': 'Nobody', 'x': 5, 'y': 15}))
    refused(ada.put('/campaign/steps/1/formation/flag', {'unit': 'nobody'}))
    refused(ada.put('/campaign/steps/1/formation', {'units': 'all'}))

    whole = ada.put('/campaign/steps/1/formation', {
        'units': [{'type': 'Runner', 'x': 9, 'y': 14}], 'flag': 'runner1'})
    whole = whole.get_json()['formation']
    assert [(unit['x'], unit['y'], unit['flag'])
            for unit in whole['units']] == [(9, 14, True)]

    # cleared, and still so when it is read again
    ada.put('/campaign/steps/1/formation', {'units': [], 'flag': None})
    cleared = ada.get('/campaign/steps/1/formation').get_json()['formation']
    assert cleared['arranged'] and cleared['units'] == []
    assert cleared['flag'] is None and cleared['cost'] == 0

    again = ada.delete('/campaign/steps/1/formation').get_json()['formation']
    assert again['arranged'] is False
    assert (again['units'][0]['x'], again['units'][0]['y']) == \
        (formation['units'][0]['x'], formation['units'][0]['y'])


def test_step_one_is_won_with_its_reference_army_and_step_two_opens(ada):
    fight = ada.win(1)
    assert fight['step'] == 1 and fight['key'] == '1'
    assert fight['outcome']['decided'] is True
    assert fight['outcome']['winner'] == service.PLAYER_SEAT
    assert fight['score']['points'] == 17
    assert fight['score']['turns'] == fight['outcome']['turn'] > 0
    assert fight['score']['ticks'] > 0
    assert fight['opened'] == 2 and fight['finished'] is False
    assert fight['fought'] == 1 and fight['wins'] == 1
    assert fight['best'] == fight['score']
    assert fight['kept'] == ['first_win', 'latest']

    campaign = ada.campaign()
    assert [step['state'] for step in campaign['steps']][:3] == \
        ['won', 'open', 'not yet open']
    assert campaign['steps'][0]['best'] == fight['score']
    assert campaign['furthest'] == 2 and campaign['room'] == 2
    assert 'hold' in campaign['unlocked']
    assert ada.get('/campaign/steps/2/formation').status_code == 200


def test_step_three_is_refused_before_step_two_is_won(ada):
    ada.win(1)
    for answer in (ada.post('/campaign/steps/3/fight'),
                   ada.get('/campaign/steps/3/formation'),
                   ada.post('/campaign/steps/3/formation/units',
                            {'type': 'Runner', 'x': 4, 'y': 15})):
        assert refused(answer) == \
            'step 3 is not open: step 2 must be won first'
    campaign = ada.campaign()
    assert campaign['steps'][2]['state'] == 'not yet open'
    refused(ada.post('/campaign/steps/99/fight'), 404)


def test_a_lost_fight_is_answered_as_lost_and_opens_nothing(ada):
    ada.win(1)
    # step one's Runner alone, carrying the flag, walks at the Keep and is
    # destroyed by its first blow
    ada.put('/campaign/steps/2/formation', {
        'units': [{'type': 'Runner', 'x': 7, 'y': 15}], 'flag': 'runner1'})
    answer = ada.post('/campaign/steps/2/fight')
    assert answer.status_code == 200
    fight = answer.get_json()['fight']
    assert fight['result'] == 'lost'
    assert fight['score'] is None and fight['opened'] is None
    assert fight['outcome']['winner'] == service.OPPONENT_SEAT
    assert fight['fought'] == 1 and fight['wins'] == 0
    assert fight['kept'] == ['latest']
    assert ada.campaign()['steps'][1]['state'] == 'open'


# -------------------------------------------------------- a fight, watched

def test_a_kept_fight_is_read_in_the_shape_of_a_games_record(app, ada):
    ada.win(1)
    won = ada.win(2)

    for which in ('first_win', 'latest'):
        fight = ada.get(f'/campaign/steps/2/fights/{which}')
        assert fight.status_code == 200
        fight = fight.get_json()['fight']
        assert fight['result'] == 'won' and fight['score'] == won['score']
        assert fight['player'] == service.PLAYER_SEAT

        listed = ada.get(f'/campaign/steps/2/fights/{which}/turns')
        assert listed.status_code == 200
        turns = listed.get_json()['turns']
        assert turns == fight['turns']
        assert turns == list(range(turns[0], turns[-1] + 1))
        assert turns[-1] == won['outcome']['turn']

    statuses = set()
    for turn in turns:
        answer = ada.get(f'/campaign/steps/2/fights/latest/turns/{turn}')
        assert answer.status_code == 200
        view = answer.get_json()['turn']
        assert view['turn'] == turn
        # the whole board, both sides
        assert {unit['player'] for unit in view['units']} <= {1, 2}
        for trace in view['traces']:
            # the player's own, and nothing of the opponent's controller
            assert trace['player'] == service.PLAYER_SEAT
            assert trace['unit'] in ('bearer1', 'pike1', 'pike2')
            assert trace['type'] in ('Bearer', 'Pike')
            assert len(trace['rules']) == (1 if trace['type'] == 'Bearer'
                                           else 2)
            for rule in trace['rules']:
                assert set(rule) == {'sentence', 'status'}
                statuses.add(rule['status'])
        assert 'keep1' not in {trace['unit'] for trace in view['traces']}
    assert 'acted on' in statuses and 'passed over' in statuses
    assert 'tried and passed on' in statuses
    assert statuses <= {'not reached', 'passed over', 'tried and passed on',
                        'acted on', 'halted here'}

    # the first turn anything thought on: the turns before it are the
    # empty board and the two setups published
    first = ada.get('/campaign/steps/2/fights/latest/turns/2')
    pike = [trace for trace in first.get_json()['turn']['traces']
            if trace['unit'] == 'pike1'][0]
    assert [rule['sentence'] for rule in pike['rules']] == [
        'when my energy is below a step and a strike, sleep 1 turn',
        'always, step forward, not onto my own']
    assert [rule['status'] for rule in pike['rules']] == [
        'passed over', 'acted on']

    known = ada.get(f'/campaign/steps/2/fights/latest/turns/{turns[0]}'
                    f'?known=1')
    assert known.status_code == 200

    listing = ada.get('/campaign/steps/2/fights/latest/programs/Pike')
    assert listing.status_code == 200
    program = listing.get_json()['program']
    assert program['type'] == 'Pike' and program['lines']
    assert [rule['sentence'] for rule in program['rules']] == \
        [rule['sentence'] for rule in pike['rules']]
    assert all({'test', 'act'} <= set(rule) for rule in program['rules'])
    # the opponent's units are shown, with their numbers and their squares,
    # on every turn they stand: the Keep until the turn it falls
    for turn in turns[1:-1]:
        keep = [unit for unit in ada.get(
            f'/campaign/steps/2/fights/latest/turns/{turn}').get_json()
            ['turn']['units'] if unit['name'] == 'keep1']
        assert keep, turn
        assert {'type', 'attack', 'health', 'energy', 'x', 'y'} <= \
            set(keep[0]) and keep[0]['type'] == 'Keep'
        assert (keep[0]['x'], keep[0]['y']) == (7, 0)
    # and what every unit of both sides did is told, turn by turn - where
    # the Keep was placed and where it fell - but not what the opponent's
    # controllers thought
    kinds = {}
    for turn in turns:
        for event in ada.get(f'/campaign/steps/2/fights/latest/turns/{turn}'
                             ).get_json()['turn']['events']:
            players = {int(number) for number in str(
                event['detail'].get('players') or '').split(',') if number}
            kinds.setdefault(event['kind'], set()).update(players)
            if event['detail'].get('unit') == 'keep1':
                kinds.setdefault(('keep1', event['kind']), set())
    assert ('keep1', 'deployed') in kinds
    assert 1 in kinds['deployed'] and 2 in kinds['deployed']
    assert 1 in kinds['destroyed']
    assert kinds['thought'] == {service.PLAYER_SEAT}
    # but the opponent's type is not the account's to read
    refused(ada.get('/campaign/steps/2/fights/latest/programs/Keep'), 404)
    said = ada.get(f'/campaign/steps/2/fights/latest/turns/{turns[-1]}') \
        .get_data(as_text=True)
    warden = content.read_program('programs/warden.c')
    for line in warden.splitlines():
        if len(line.strip()) > 8:
            assert line.strip() not in said

    refused(ada.get('/campaign/steps/2/fights/latest/turns/999'), 404)
    refused(ada.get('/campaign/steps/2/fights/earliest/turns'), 404)
    refused(ada.get('/campaign/steps/3/fights/latest'), 404)


def test_a_type_named_as_the_opponents_reads_only_its_own_program(ada):
    ada.win(1)
    # a type of the account's own called Keep, as the opponent's is
    assert ada.post('/campaign/army', dict(
        RUNNER, name='Keep', symbol='k', rules=FORWARD)).status_code == 201
    ada.put('/campaign/steps/2/formation', {
        'units': [{'type': 'Keep', 'x': 7, 'y': 15}], 'flag': 'keep1'})
    assert ada.post('/campaign/steps/2/fight').status_code == 200
    listing = ada.get('/campaign/steps/2/fights/latest/programs/Keep')
    assert listing.status_code == 200
    program = listing.get_json()['program']
    assert [rule['sentence'] for rule in program['rules']] == \
        ['always, step forward, not onto my own']
    # nothing of the warden's that every program does not also have
    said = listing.get_data(as_text=True)
    own = {line.strip() for line in program['lines']} if isinstance(
        program['lines'][0], str) else {
            str(line.get('text', '')).strip() for line in program['lines']}
    warden = content.read_program('programs/warden.c')
    for line in warden.splitlines():
        if len(line.strip()) > 8 and line.strip() not in own:
            assert line.strip() not in said


def test_a_fight_is_its_own_accounts_and_nobody_elses(app, ada):
    ada.win(1)
    assert ada.get('/campaign/steps/1/fights/latest/turns').status_code == 200
    for other in (Asking(app, make_player(app, 'grace')).in_workshop(),
                  Asking(app, make_admin(app)).in_workshop()):
        for path in ('/campaign/steps/1/fights/latest',
                     '/campaign/steps/1/fights/latest/turns',
                     '/campaign/steps/1/fights/latest/turns/1',
                     '/campaign/steps/1/fights/first_win/turns/1',
                     '/campaign/steps/1/fights/latest/programs/Runner'):
            said = other.get(path)
            refused(said, 404)
            assert 'runner1' not in said.get_data(as_text=True)
        assert other.campaign()['steps'][0]['fought'] == 0
    observer = Asking(app, make_observer(app))
    refused(observer.get('/campaign/steps/1/fights/latest/turns'), 403)


def test_a_fight_is_kept_as_it_was_fought_when_the_type_changes(ada):
    ada.win(1)
    before = ada.get('/campaign/steps/1/fights/first_win/turns/2').get_json()
    ada.put('/campaign/army/Runner', {'rules': []})
    after = ada.get('/campaign/steps/1/fights/first_win/turns/2').get_json()
    assert before == after
    assert before['turn']['traces'][0]['rules'] == [
        {'sentence': 'always, step forward, not onto my own', 'status': 'acted on'}]
    assert ada.campaign()['steps'][0]['state'] == 'won'


# ------------------------------------------------------ two fights at once

def test_two_fights_asked_for_at_once_are_fought_one_after_the_other(
        app, ada):
    ada.field_reference(1)
    answers = []
    ready = threading.Barrier(2)

    def fight():
        asking = Asking(app, ada.account)
        ready.wait()
        answers.append(asking.post('/campaign/steps/1/fight'))

    threads = [threading.Thread(target=fight) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(120)
    assert not any(thread.is_alive() for thread in threads)

    assert [answer.status_code for answer in answers] == [200, 200]
    fights = [answer.get_json()['fight'] for answer in answers]
    assert all(fight['result'] == 'won' for fight in fights)
    # one was counted before the other was fought
    assert sorted(fight['fought'] for fight in fights) == [1, 2]
    assert sorted(fight['wins'] for fight in fights) == [1, 2]
    # only one of them opened step two
    assert sorted(str(fight['opened']) for fight in fights) == ['2', 'None']

    step = ada.campaign()['steps'][0]
    assert step['fought'] == 2 and step['wins'] == 2
    store = routes.make_campaign_store(DEFAULT_BACKEND,
                                       app.config['BASE_PATH'])
    document = store.read(ada.account.account_id)
    assert document['fights'] == 2
    kept = document['steps']['1']
    assert {kept['first_win']['fight'], kept['latest']['fight']} == \
        {'f1', 'f2'}
    assert store.fights(ada.account.account_id) == ['f1', 'f2']
    for which in ('first_win', 'latest'):
        assert ada.get(
            f'/campaign/steps/1/fights/{which}/turns').status_code == 200


# ---------------------------------------------- the routes and the documents

def served(app):
    """Every route the campaign's module registers, as a document names
    one: the method, and the path with each part in angle brackets."""
    routes_served = set()
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith(routes.PREFIX):
            continue
        path = re.sub(r'<(?:\w+:)?(\w+)>', r'<\1>', rule.rule)
        for method in rule.methods - {'HEAD', 'OPTIONS'}:
            routes_served.add(f'{method} {path}')
    return routes_served


@pytest.mark.parametrize('document', ['README.md', 'MODULE_DESCRIPTION.md'])
def test_every_route_the_campaign_serves_is_named_in_the_documents(
        app, document):
    with open(os.path.join(ROOT, document), encoding='utf-8') as handle:
        text = handle.read()
    named = set(re.findall(
        r'`((?:GET|POST|PUT|DELETE) /campaign[^`\s]*)`', text))
    routes_served = served(app)
    assert len(routes_served) >= 20
    assert routes_served - named == set(), 'served and not documented'
    assert named - routes_served == set(), 'documented and not served'


def test_a_type_is_added_by_its_sprite_alone_and_renamed(ada):
    """A name and a symbol left out are given; one named is changed by it,
    and a request that says nothing of sprites is answered as it was."""
    made = ada.post('/campaign/army', {
        'sprite': 'crab', 'attack': 1, 'health': 2, 'energy': 4,
        'compute': 1})
    assert made.status_code == 201
    held = made.get_json()['type']
    assert (held['name'], held['symbol'], held['sprite']) == \
        ('Crab', 'C', 'crab')
    renamed = ada.put('/campaign/army/Crab', {'name': 'Nipper',
                                              'sprite': 'ghost'})
    assert renamed.status_code == 200
    assert renamed.get_json()['type']['name'] == 'Nipper'
    units = ada.get('/campaign/steps/1/formation').get_json()[
        'formation']['units']
    assert [(unit['type'], unit['sprite']) for unit in units] == \
        [('Nipper', 'ghost')]
    refused = ada.put('/campaign/army/Nipper', {'sprite': 'unicorn'})
    assert refused.status_code == 400
    assert refused.get_json() == {'error': 'there is no sprite called unicorn'}


def test_targets_stars_and_the_showing_are_served(ada):
    brief = ada.get('/campaign/steps/1').get_json()['briefing']
    assert set(brief['targets']) == {'points', 'turns', 'ticks'}
    assert brief['asks'] and brief['stars'] == []
    fight = ada.win(1)
    assert fight['met'] == fight['new_stars'] == fight['stars'] == \
        ['points', 'turns', 'ticks']
    assert fight['shown_until'] == fight['outcome']['turn']
    first = ada.campaign()['steps'][0]
    assert first['stars'] == ['points', 'turns', 'ticks']
    assert first['sprite'] == 'scout'
    kept = ada.get('/campaign/steps/1/fights/first_win').get_json()['fight']
    assert kept['shown_until'] == fight['shown_until']
    assert kept['types'][0]['rules'] == FORWARD


# ------------------------------------------------------- versions of a type

def test_a_type_is_changed_and_removed_on_one_step(ada):
    ada.win(1)
    [held] = ada.get('/campaign/army').get_json()['army']['types']
    assert (held['family'], held['version'], held['removed'],
            held['made_from']) == (held['name'], 1, False, None)
    name = held['name']
    path = f'/campaign/army/{name}'
    # a number is as good a step as its key
    made = ada.put(path, {'health': 5, 'step': 2}).get_json()['type']
    assert (made['name'], made['made_from'], made['kept_by']) == (
        f'{name}-II', name, ['1'])
    # the same edit under the old name finds the version that was made
    again = ada.put(path, {'health': 6, 'step': '2'}).get_json()['type']
    assert again['name'] == f'{name}-II' and 'kept_by' not in again
    third = ada.put(path, {'health': 7, 'step': '2', 'exact': True})
    assert third.get_json()['type']['name'] == f'{name}-III'
    assert 'step 3 is not open' in refused(
        ada.put(path, {'health': 7, 'step': '3'}))
    refused(ada.delete(f'{path}?step=3'))
    refused(ada.delete(f'{path}?step=nothing'), 404)

    held = ada.post(f'{path}-II/everywhere').get_json()['type']
    assert (held['name'], held['health']) == (name, 6)
    refused(ada.post(f'{path}/everywhere'))
    refused(ada.post('/campaign/army/Nobody/everywhere'))

    left = ada.delete(f'{path}?step=2').get_json()
    assert left == {'removed': name, 'left': []}
    [kept] = ada.get('/campaign/army').get_json()['army']['types']
    assert kept['removed'] and kept['used_in'] == ['1']
    assert ada.delete(path).get_json()['left'] == ['1']
    assert ada.get('/campaign/army').get_json()['army']['types'] == []


# ------------------------------------------------------- the three chapters

def test_a_new_account_begins_at_basics(bea):
    campaign = bea.campaign()
    assert campaign['arrive'] == 'basics-1'
    assert [(chapter['name'], chapter['open'], len(chapter['levels']))
            for chapter in campaign['chapters']] == [
                ('Basics', True, 8), ('Workshop', False, 8),
                ('Command', False, 8), ('Freeplay', False, 16),
                ('Hacker', True, 8)]
    assert campaign['chapters'][1]['opened_by'] == {
        'key': 'basics-8', 'chapter': 'Basics', 'level': 8}
    assert campaign['chapters'][2]['opened_by'] == {
        'key': '8', 'chapter': 'Workshop', 'level': 8}
    assert campaign['basics'] == campaign['chapters'][0]['levels']
    assert [level['state'] for level in campaign['basics']] == (
        ['open'] + ['not yet open'] * 7)
    assert [level['measures'] for level in campaign['basics']] == (
        [['turns', 'ticks']] * 4 + [['points', 'turns', 'ticks']] * 4)
    # nothing of Workshop yet
    assert (campaign['furthest'], campaign['room'], campaign['unlocked'],
            campaign['doctrines']) == (0, 0, [], [])
    assert all(step['state'] == 'not yet open' for step in campaign['steps'])
    assert 'winning level 8 of Basics opens' in refused(
        bea.post('/campaign/army', dict(RUNNER, rules=FORWARD)))


def test_a_basics_level_is_briefed_arranged_and_fought(bea):
    brief = bea.get('/campaign/steps/basics-1').get_json()['briefing']
    assert (brief['chapter'], brief['level'], brief['step'],
            brief['exact']) == ('Basics', 1, None, True)
    [pawn] = brief['given']
    assert (pawn['name'], pawn['sprite'], pawn['cost']) == ('Pawn', 'pawn', 10)
    assert len(pawn['sentences']) == len(pawn['rules']) == 4
    # what the opponent thinks with is nobody's to read
    said = json.dumps(brief['opponent'])
    assert 'compute' not in said and 'program' not in said
    path = '/campaign/steps/basics-1/formation'
    formation = bea.get(path).get_json()['formation']
    assert formation['exact'] and formation['refusal'] is None
    assert 'every unit is fought with' in refused(
        bea.post(f'{path}/units', {'type': 'Pawn', 'x': 4, 'y': 15}))
    assert 'every unit is fought with' in refused(
        bea.delete(f'{path}/units/pawn1'))
    fight = bea.post('/campaign/steps/basics-1/fight').get_json()['fight']
    assert (fight['result'], fight['next'], fight['opened'],
            fight['stars']) == ('won', 'basics-2', None, ['turns', 'ticks'])
    assert bea.campaign()['arrive'] == 'basics-2'
    kept = bea.get(
        '/campaign/steps/basics-1/fights/latest').get_json()['fight']
    assert kept['types'][0]['name'] == 'Pawn'
    attack, after = (bea.get(
        f'/campaign/steps/basics-1/fights/latest/turns/{turn}').get_json()[
            'turn'] for turn in (9, 10))
    assert attack['account']['energy']['left'] == 0
    assert 'account' not in after
    for refusal, words in (
            ('basics-3', 'level 3 of Basics is not open: level 2 of Basics'),
            ('1', 'step 1 is not open: level 8 of Basics'),
            ('doctrine-advance', 'is offered once step 8 is won')):
        assert words in refused(bea.post(f'/campaign/steps/{refusal}/fight'))
    refused(bea.get('/campaign/steps/basics-9'), 404)
    refused(bea.get('/campaign/steps/doctrine-screen'), 404)


# -------------------------------------------------------------- Hacker

HACKER = '/campaign/steps/hacker-1'
WALK = '#include <unit.h>\n\nint main(void) {\n    move(NORTH);\n}\n'


def test_a_level_of_hacker_is_written_and_fought(app, bea):
    army = bea.get(f'{HACKER}/types').get_json()['army']
    assert (army['room'], army['most'], army['workshop']) == (1, 65536, [])
    assert [held['name'] for held in army['types']] == ['Runner']
    # a program is kept though it is broken, and the fight says where
    broken = WALK.replace(';\n}', '\n}')
    kept = bea.put(f'{HACKER}/types/Runner', {'program': broken})
    assert kept.get_json()['type']['program'] == broken
    refusal = "Runner: line 4: expected ';'"
    formation = bea.get(f'{HACKER}/formation').get_json()['formation']
    assert formation['refusal'] == refusal
    assert refused(bea.post(f'{HACKER}/fight')) == refusal
    bea.put(f'{HACKER}/types/Runner', {'program': WALK, 'health': 5})
    fight = bea.post(f'{HACKER}/fight').get_json()['fight']
    assert (fight['result'], fight['next']) == ('won', 'hacker-2')
    turn = bea.get(f'{HACKER}/fights/latest/turns/2').get_json()['turn']
    assert turn['traces'][0]['ran'] == [4]
    program = bea.get(
        f'{HACKER}/fights/latest/programs/Runner').get_json()['program']
    assert program['program'] == WALK and 'rules' not in program
    # and nobody else's
    cal = Asking(app, make_player(app, 'cal'))
    theirs = cal.get(f'{HACKER}/types').get_json()['army']['types'][0]
    assert theirs['program'] != WALK and theirs['health'] == 4


def test_a_level_of_hackers_types_come_and_go(ada):
    ada.post('/campaign/army', dict(RUNNER, rules=RESTING))
    assert 'allows 1 type' in refused(ada.post(f'{HACKER}/types', RUNNER))
    assert ada.delete(f'{HACKER}/types/Runner').get_json() == {
        'removed': 'Runner'}
    offered = ada.get(f'{HACKER}/types').get_json()['army']
    assert offered['types'] == []
    assert [held['name'] for held in offered['workshop']] == ['Runner']
    brought = ada.post(f'{HACKER}/types/from/Runner')
    assert brought.status_code == 201
    assert 'sleep 1 turn' in brought.get_json()['type']['program']
    ada.delete(f'{HACKER}/types/Runner')
    added = ada.post(f'{HACKER}/types', dict(RUNNER, program=WALK))
    assert added.status_code == 201
    assert added.get_json()['type']['program'] == WALK


@pytest.mark.parametrize('method, path, body, status, match', [
    ('get', 'steps/hacker-2/types', None, 400, 'level 1 of Hacker must be'),
    ('get', 'steps/hacker-9/types', None, 404, 'no step'),
    ('get', 'steps/basics-1/types', None, 400, 'no types of its own'),
    ('put', 'steps/hacker-1/types/Nobody', {'health': 1}, 400, 'no type'),
    ('put', 'steps/hacker-1/types/Runner', {'program': 4}, 400, 'is text'),
    ('put', 'steps/hacker-1/types/Runner', {'program': 'x' * 70000}, 400,
     '65,536'),
    ('put', 'steps/hacker-1/types/Runner', None, 400, 'JSON object'),
    ('post', 'steps/hacker-1/types/from/Lance', None, 400, 'no type'),
    ('put', 'army/Runner', {'step': 'hacker-1'}, 400, 'types of its own'),
])
def test_what_a_level_of_hacker_refuses(bea, method, path, body, status,
                                        match):
    ask = getattr(bea, method)
    answer = (ask(f'/campaign/{path}') if method == 'get'
              else ask(f'/campaign/{path}', body))
    assert match in refused(answer, status)
