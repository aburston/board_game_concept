"""The server the Android app runs inside itself, without the Android."""

import io
import os
import re
import socket
import subprocess
import sys

import pytest
import requests
import segno

from board_game_concept.http import embedded
from board_game_concept.http.auth import SESSION_COOKIE
from board_game_concept.service import campaign
from board_game_concept.service.errors import GameError
from board_game_concept.storage.account_store import make_account_store

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, 'src')
PACKAGE = os.path.join(SOURCE, 'board_game_concept')


@pytest.fixture(name='home')
def _home(tmp_path):
    home = str(tmp_path)
    yield home
    if home in embedded._running:
        embedded.stop(home)


def get(url, path, token):
    return requests.get(url + path, cookies={SESSION_COOKIE: token},
                        timeout=30)


def test_the_page_is_served_on_loopback_alone(home):
    url, _token = embedded.start(home, port=0)
    assert url.startswith('http://127.0.0.1:')
    page = requests.get(url, timeout=30)
    assert page.status_code == 200
    assert 'Board Game Concept' in page.text
    assert embedded._running[home].socket.getsockname()[0] == '127.0.0.1'


def test_the_token_opens_the_campaign_of_an_ordinary_player(home):
    url, token = embedded.start(home, port=0)
    who = get(url, 'accounts/current', token).json()
    assert who['kind'] == 'player'
    assert who['must_change_password'] is False
    assert get(url, 'campaign', token).status_code == 200


def test_started_again_it_is_the_same_player_with_what_they_won(home):
    url, token = embedded.start(home, port=0)
    before = get(url, 'accounts/current', token).json()
    level = campaign.basics()[0]
    setup = campaign.reference_setup(level)
    for method, path, body in (
            ('PUT', f'campaign/steps/{level.key}/formation',
             {'units': setup['units'], 'flag': setup['flag']}),
            ('POST', f'campaign/steps/{level.key}/fight', None)):
        answer = requests.request(method, url + path, timeout=30, json=body,
                                  cookies={SESSION_COOKIE: token})
        assert answer.status_code == 200, answer.text
    assert answer.json()['fight']['result'] == 'won'
    won = get(url, 'campaign', token).json()
    embedded.stop(home)

    url, again = embedded.start(home, port=0)
    assert again != token
    assert get(url, 'accounts/current', again).json() == before
    assert get(url, 'campaign', again).json() == won


def test_asked_twice_in_one_process_it_is_one_server(home):
    url, first = embedded.start(home, port=0)
    same, second = embedded.start(home, port=0)
    assert same == url
    assert get(url, 'campaign', second).status_code == 200
    # the token before it is ended, so launches do not leave a pile of them
    assert get(url, 'campaign', first).status_code == 401


def test_signing_out_is_undone_by_the_next_start(home):
    url, token = embedded.start(home, port=0)
    requests.delete(url + 'sessions/current', timeout=30,
                    cookies={SESSION_COOKIE: token})
    assert get(url, 'campaign', token).status_code == 401
    url, token = embedded.start(home, port=0)
    assert get(url, 'campaign', token).status_code == 200


def test_the_passwords_everybody_knows_open_nothing(home):
    url, _token = embedded.start(home, port=0)
    for name in ('admin', 'observer'):
        answer = requests.post(url + 'sessions', timeout=30,
                               json={'username': name, 'password': name})
        assert answer.status_code == 401
    store = make_account_store('sqlite', home)
    assert not any(account.must_change for account in store.accounts())


def test_a_port_in_use_is_said_in_words(home):
    with socket.socket() as held:
        held.bind(('127.0.0.1', 0))
        held.listen()
        port = held.getsockname()[1]
        with pytest.raises(GameError, match=f'port {port} .*already in use'):
            embedded.start(home, port=port)


# what the app is built without: the command line's HTTP client and what it
# brings, and what draws the terminal's QR code
LEFT_OUT = ('requests', 'certifi', 'urllib3', 'idna', 'charset_normalizer',
            'segno')

WITHOUT = '''
import importlib.abc, json, sys, urllib.request

class LeftOut(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name.split('.')[0] in %r:
            raise ModuleNotFoundError(f'{name} is not in the app')

sys.meta_path.insert(0, LeftOut())
from board_game_concept.http import embedded
from board_game_concept.service import campaign

url, token = embedded.start(sys.argv[1], port=0)

def ask(method, path, body=None):
    request = urllib.request.Request(
        url + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={'Content-Type': 'application/json',
                 'Cookie': f'bgc_session={token}'})
    with urllib.request.urlopen(request) as answer:
        return json.load(answer)

level = campaign.basics()[0]
setup = campaign.reference_setup(level)
ask('PUT', f'campaign/steps/{level.key}/formation',
    {'units': setup['units'], 'flag': setup['flag']})
print(ask('POST', f'campaign/steps/{level.key}/fight')['fight']['result'])
assert not [name for name in sys.modules
            if name.startswith('board_game_concept.cli')]
''' % (LEFT_OUT,)


def test_a_level_is_fought_without_what_the_app_leaves_out(tmp_path):
    done = subprocess.run(
        [sys.executable, '-c', WITHOUT, str(tmp_path)], timeout=100,
        env={**os.environ, 'PYTHONPATH': SOURCE},
        capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == 'won'


@pytest.mark.parametrize('layer', ['domain', 'storage', 'service', 'http'])
def test_nothing_below_the_command_line_imports_it(layer):
    """`bgcapiserver.py` is a command, and says so by being the exception."""
    importing = re.compile(
        r'^\s*(from\s+(\.\.|board_game_concept\.)cli\b'
        r'|from\s+(\.\.|board_game_concept)\s+import\s+.*\bcli\b)', re.M)
    for name in sorted(os.listdir(os.path.join(PACKAGE, layer))):
        if not name.endswith('.py') or name == 'bgcapiserver.py':
            continue
        with open(os.path.join(PACKAGE, layer, name), encoding='utf-8') as f:
            assert not importing.search(f.read()), f'{layer}/{name}'


def test_the_app_is_not_built_with_what_it_leaves_out():
    with open(os.path.join(ROOT, 'android', 'app', 'requirements.txt'),
              encoding='utf-8') as asked:
        named = {re.split('==', line)[0].strip().lower().replace('-', '_')
                 for line in asked if line.strip() and line[0] != '#'}
    assert 'flask' in named
    assert not named & set(LEFT_OUT)


def test_the_readmes_code_is_the_readmes_link():
    """The picture is committed, so it could come to say something else."""
    with open(os.path.join(ROOT, 'README.md'), encoding='utf-8') as readme:
        link = re.search(r'\[Download the Android app\]\((.*?)\)',
                         readme.read()).group(1)
    drawn = io.BytesIO()
    segno.make(link, error='m').save(drawn, kind='svg', scale=6, border=4,
                                     dark='#000', light='#fff')
    with open(os.path.join(ROOT, 'art', 'android-app.svg'), 'rb') as picture:
        assert picture.read() == drawn.getvalue()
