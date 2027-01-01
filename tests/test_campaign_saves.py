"""An account's three saves: three campaigns, one of them being played.

Everything of the service is asked on both backends. What the interface makes
of it is walked by `campaign_saves` under `tests/browser/`.
"""

import copy
import os
import subprocess
import sys

import pytest

from board_game_concept.http.app import create_app
from board_game_concept.service import campaign as service
from board_game_concept.service.errors import GameError, SaveChanged
from board_game_concept.storage import campaign_store
from board_game_concept.storage.campaign_store import make_campaign_store

from conftest import make_observer, make_player, past_basics, token_for
from game_harness import DEFAULT_BACKEND

ACCOUNT = 7
RUNNER = {'name': 'Runner', 'symbol': 'r', 'attack': 2, 'health': 4,
          'energy': 10, 'compute': 1}
FORWARD = [{'when': {'id': 'always'}, 'do': {'id': 'forward'}}]


@pytest.fixture(params=('yaml', 'sqlite'))
def store(request, tmp_path):
    return make_campaign_store(request.param, str(tmp_path))


def playing(store, save=None):
    return service.Campaign(store, ACCOUNT, save=save)


def win(campaign, key):
    service.with_reference(campaign, key)
    answer = campaign.fight(key)
    assert answer['result'] == service.WON
    return answer


def stars(campaign):
    return {level['key']: level.get('stars', [])
            for chapter in campaign.overview()['chapters']
            for level in chapter['levels']}


def everything(campaign):
    """All a campaign answers of itself, with its kept fights' turns."""
    seen = {'overview': campaign.overview(), 'army': campaign.army_view()}
    for chapter in seen['overview']['chapters']:
        for level in chapter['levels']:
            for which in level.get('kept', []):
                fight = campaign.kept_fight(level['key'], which)
                seen[level['key'], which] = [fight] + [
                    campaign.kept_turn(level['key'], which, turn)
                    for turn in fight['turns']]
    return seen


def files(store):
    root = store.account_root(ACCOUNT)
    return sorted(os.path.relpath(os.path.join(at, name), root)
                  for at, _, names in os.walk(root) for name in names)


# --- how they are kept


def test_with_no_index_there_is_the_campaign_from_before(store):
    old = service._fresh()
    past_basics(playing(store))
    old = store.read(ACCOUNT)
    before = files(store)
    first, second, third = playing(store).saves()
    assert (first['number'], first['id'], first['playing']) == (1, 1, True)
    assert first['reached'] == {'chapter': 'Workshop', 'level': 1, 'key': '1'}
    assert second == {'number': 2, 'playing': False, 'state': 'empty'}
    assert third['state'] == 'empty'
    assert store.read(ACCOUNT) == old
    # reading writes nothing, so it is still an account an older version reads
    assert files(store) == before
    assert not any(name.startswith('saves') for name in before)


def test_asking_for_the_saves_begins_nothing(store):
    assert [save['state'] for save in playing(store).saves()] == ['empty'] * 3
    assert store.read(ACCOUNT) is None


def test_two_saves_are_two_campaigns(store):
    campaign = playing(store)
    campaign.play(1)
    win(campaign, 'basics-1')
    win(campaign, 'basics-2')
    first = everything(campaign)
    campaign.play(2)
    assert campaign.overview()['arrive'] == 'basics-1'
    assert not any(stars(campaign).values())
    past_basics_of(campaign)
    campaign.add_type(RUNNER, FORWARD)
    win(campaign, '1')
    second = everything(campaign)
    assert second['overview']['save'] == {'number': 2, 'id': 2}
    campaign.play(1)
    assert everything(campaign) == first
    # and a server started again plays the one that was being played
    again = playing(store)
    assert again.overview()['save'] == {'number': 1, 'id': 1}
    again.play(2)
    assert everything(again) == second


def past_basics_of(campaign):
    with campaign._changing() as document:
        for level in service.basics():
            document['steps'].setdefault(level.key, {'fought': 1, 'won': 1})


def test_the_list_has_the_stars_the_map_has(store, easy_targets):
    campaign = playing(store)
    win(campaign, 'basics-1')
    past_basics_of(campaign)
    win(campaign, '1')
    listed = campaign.saves()[0]
    shown = campaign.overview()
    assert listed['stars'] == sum(map(len, stars(campaign).values())) > 3
    assert listed['of'] == sum(len(level['measures'])
                               for chapter in shown['chapters']
                               for level in chapter['levels'])
    for told, chapter in zip(listed['chapters'], shown['chapters']):
        assert told['name'] == chapter['name']
        assert told['levels'] == len(chapter['levels'])
        assert told['won'] == sum(level['state'] == 'won'
                                  for level in chapter['levels'])


def test_a_save_past_workshop_has_reached_command(store):
    campaign = playing(store)
    past_basics_of(campaign)
    with campaign._changing() as document:
        document['won'] = list(range(1, service.last_step() + 1))
    assert campaign.saves()[0]['reached'] == {
        'chapter': 'Command', 'level': 1, 'key': 'command-1'}


def test_a_finished_save_has_reached_freeplay(store):
    campaign = playing(store)
    past_basics_of(campaign)
    with campaign._changing() as document:
        document['won'] = list(range(1, service.last_step() + 1))
        for level in service.command_levels():
            document['steps'][level.key] = {'fought': 1, 'won': 1}
    assert campaign.saves()[0]['reached'] == {
        'chapter': 'Freeplay', 'level': None, 'key': None}


# --- clearing


def test_clearing_the_one_being_played_begins_it_again(store):
    campaign = playing(store)
    past_basics_of(campaign)
    win(campaign, '1')
    campaign.play(2)
    win(campaign, 'basics-1')
    second = everything(campaign)
    campaign.play(1)
    listed = campaign.clear(1)
    assert listed[0] == {'number': 1, 'playing': True, 'state': 'empty'}
    fresh = campaign.overview()
    assert fresh['save'] == {'number': 1, 'id': 3}
    assert fresh['arrive'] == 'basics-1' and fresh['types'] == 0
    assert not any(stars(campaign).values())
    with pytest.raises(service.NoSuchFight):
        campaign.kept_fight('basics-1', 'latest')
    campaign.play(2)
    assert everything(campaign) == second


def test_clearing_another_leaves_the_one_being_played(store):
    campaign = playing(store)
    win(campaign, 'basics-1')
    first = everything(campaign)
    campaign.play(3)
    win(campaign, 'basics-1')
    campaign.play(1)
    listed = campaign.clear(3)
    assert listed[2] == {'number': 3, 'playing': False, 'state': 'empty'}
    assert everything(campaign) == first
    # nothing of what was cleared is left, and its id is not given again
    assert not [name for name in files(store)
                if name.startswith(campaign_store.SAVES + os.sep)]
    assert campaign.play(3)[2]['id'] == 3


def test_clearing_an_empty_save_does_nothing(store):
    campaign = playing(store)
    campaign.overview()
    before = files(store)
    campaign.clear(2)
    assert files(store) == before


@pytest.mark.parametrize('number', [1, 2])
def test_interrupted_it_is_cleared_and_what_is_left_goes_later(
        store, number, monkeypatch):
    campaign = playing(store)
    win(campaign, 'basics-1')
    campaign.play(2)
    win(campaign, 'basics-1')
    kept = everything(campaign) if number == 1 else None

    class Stopped(Exception):
        pass

    def stop(*_):
        raise Stopped
    with monkeypatch.context() as patch:
        patch.setattr(type(store), 'sweep', stop)
        with pytest.raises(Stopped):
            campaign.clear(number)
    assert playing(store).saves()[number - 1]['state'] == 'empty'
    if kept:
        assert everything(playing(store)) == kept
    left = files(store)
    playing(store).play(3)
    assert len(files(store)) < len(left)
    playing(store).play(number)
    assert not any(stars(playing(store)).values())


def test_interrupted_before_it_is_as_it_was(store, monkeypatch):
    campaign = playing(store)
    win(campaign, 'basics-1')
    before = everything(campaign)

    def stop(*_):
        raise OSError('stopped')
    with monkeypatch.context() as patch:
        patch.setattr(type(store), 'write_index', stop)
        with pytest.raises(OSError):
            campaign.clear(1)
    assert everything(playing(store)) == before


@pytest.mark.parametrize('damage', [b'\xff\x00{{{: not it', None])
@pytest.mark.parametrize('number', [1, 2])
def test_a_damaged_save_keeps_nobody_from_the_others(store, easy_targets,
                                                     number, damage):
    campaign = playing(store)
    win(campaign, 'basics-1')
    campaign.play(2)
    win(campaign, 'basics-1')
    broken = store.at(number)
    if damage is None:
        broken.write(ACCOUNT, {'version': 1, 'steps': 'gone'})
    else:
        with open(broken._path(ACCOUNT), 'wb') as file:
            file.write(damage)
    listed = campaign.saves()
    assert listed[number - 1]['state'] == 'unreadable'
    other = 3 - number
    assert listed[other - 1]['stars'] == 2
    campaign.play(other)
    assert campaign.overview()['arrive'] == 'basics-2'
    campaign.clear(number)
    campaign.play(number)
    assert campaign.overview()['arrive'] == 'basics-1'


# --- meaning one save and not another


def test_what_is_meant_for_one_save_is_not_done_to_another(store):
    tab = playing(store, save=1)
    past_basics_of(tab)
    tab.add_type(RUNNER, FORWARD)
    win(tab, '1')
    playing(store).play(2)
    past_basics_of(playing(store))
    before = copy.deepcopy([store.at(save).read(ACCOUNT) for save in (1, 2)])
    for ask in (lambda: tab.add_type(dict(RUNNER, name='Other'), FORWARD),
                lambda: tab.place('1', 'Runner', 7, 15),
                lambda: tab.fight('1'), tab.overview,
                lambda: tab.kept_fight('1', 'latest'),
                lambda: tab.kept_turn('1', 'latest', 1)):
        with pytest.raises(SaveChanged):
            ask()
    assert [store.at(save).read(ACCOUNT) for save in (1, 2)] == before
    playing(store).clear(1)
    playing(store).play(1)
    with pytest.raises(SaveChanged):
        tab.fight('basics-1')
    assert playing(store).overview()['chapters'][0]['levels'][0]['fought'] == 0


def test_a_save_is_cleared_only_if_it_is_the_one_that_was_seen(store):
    campaign = playing(store)
    campaign.play(1)
    campaign.clear(1, save=1)
    campaign.play(1)
    win(campaign, 'basics-1')
    with pytest.raises(SaveChanged):
        campaign.clear(1, save=1)
    assert campaign.overview()['arrive'] == 'basics-2'


@pytest.mark.parametrize('number', [0, 4])
def test_there_are_three(store, number):
    for ask in (playing(store).play, playing(store).clear):
        with pytest.raises(GameError, match='1 to 3'):
            ask(number)
    assert files(store) == ['.lock'] or files(store) == []


# --- over HTTP


@pytest.fixture(name='app')
def _app(tmp_path):
    return create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND)


def asking(app, account):
    client = app.test_client()
    headers = {'Authorization': f'Bearer {token_for(app, account)}'}

    def ask(method, path, body=None):
        answer = client.open(path, method=method, json=body, headers=headers)
        return answer.status_code, answer.get_json()
    return ask


def test_the_saves_are_served(app):
    ask = asking(app, make_player(app, 'one'))
    status, body = ask('GET', '/campaign/saves')
    assert status == 200
    assert [save['state'] for save in body['saves']] == ['empty'] * 3
    assert ask('GET', '/campaign')[1]['campaign']['save'] == {
        'number': 1, 'id': 1}
    status, body = ask('POST', '/campaign/saves/2/play')
    assert status == 200 and body['saves'][1]['playing']
    status, body = ask('GET', '/campaign?save=1')
    assert status == 409 and body['save_changed'] is True
    assert ask('GET', '/campaign?save=2')[0] == 200
    assert ask('GET', '/campaign?save=two')[0] == 400
    assert ask('POST', '/campaign/steps/basics-1/fight?save=1')[0] == 409
    assert ask('POST', '/campaign/steps/basics-1/fight')[0] == 200
    assert ask('DELETE', '/campaign/saves/2?save=2')[0] == 200
    status, body = ask('DELETE', '/campaign/saves/2?save=2')
    assert status == 409 and body['save_changed'] is True
    for method, path in (('POST', '/campaign/saves/4/play'),
                         ('DELETE', '/campaign/saves/4')):
        assert ask(method, path)[0] == 404


def test_the_saves_are_their_accounts_alone(app):
    one, two = (asking(app, make_player(app, name)) for name in ('one', 'two'))
    one('POST', '/campaign/saves/3/play')
    assert not two('GET', '/campaign/saves')[1]['saves'][2]['playing']
    observer = asking(app, make_observer(app))
    for method, path in (('GET', '/campaign/saves'),
                         ('POST', '/campaign/saves/1/play'),
                         ('DELETE', '/campaign/saves/1')):
        assert observer(method, path)[0] == 403
        assert app.test_client().open(path, method=method).status_code == 401


@pytest.mark.parametrize('multiplayer', [True, False])
def test_whether_there_is_multiplayer_is_said(tmp_path, multiplayer):
    app = create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND,
                     multiplayer=multiplayer)
    make_player(app, 'one', 'password1')
    client = app.test_client()
    said = client.post('/sessions', json={'username': 'one',
                                          'password': 'password1'})
    assert said.get_json()['multiplayer'] is multiplayer
    who = client.get('/accounts/current').get_json()
    assert who['multiplayer'] is multiplayer
    assert set(who) == {'username', 'kind', 'must_change_password', 'seats',
                        'multiplayer', 'one_player'}
    # that is the app's to say, and no other server's
    assert who['one_player'] is said.get_json()['one_player'] is False


# --- an account kept by the version before


BEFORE = '82c70b3'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PLAY_BEFORE = '''
import sys
from board_game_concept.service import campaign as service
from board_game_concept.storage.campaign_store import make_campaign_store
store = make_campaign_store(sys.argv[1], sys.argv[2])
campaign = service.Campaign(store, 7)
for key in ('basics-1', 'basics-2'):
    service.with_reference(campaign, key)
    campaign.fight(key)
'''


def test_an_account_from_before_there_were_saves(store, tmp_path):
    """Played by that version itself, where the repository's history has it."""
    old = tmp_path / 'old'
    old.mkdir()
    got = subprocess.run(['git', 'archive', BEFORE, 'src'], cwd=ROOT,
                         capture_output=True, check=False)
    if got.returncode:
        pytest.skip('the version before is not in this checkout')
    subprocess.run(['tar', 'x', '-C', str(old)], input=got.stdout, check=True)
    subprocess.run([sys.executable, '-c', PLAY_BEFORE, store.backend,
                    store.base_path], check=True,
                   env={**os.environ, 'PYTHONPATH': str(old / 'src')})
    campaign = playing(store)
    assert campaign.saves()[0]['won'] == 2
    first = everything(campaign)
    assert first['overview']['arrive'] == 'basics-3'
    campaign.play(2)
    win(campaign, 'basics-1')
    restarted = playing(make_campaign_store(store.backend, store.base_path))
    assert restarted.overview()['save']['number'] == 2
    restarted.play(1)
    assert everything(restarted) == first
    restarted.clear(1)
    assert [save['state'] for save in restarted.saves()] == [
        'empty', 'kept', 'empty']
