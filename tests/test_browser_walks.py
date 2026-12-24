"""The interface, walked in a real browser.

`test_static_serving.py` reads the page's source and `test_web_flow.py`
drives the contract the page calls; neither opens the page. These do: a
deployment is served on a local port and a script under `tests/browser/`
drives it with Playwright the way a person would, failing with a sentence
the first time the page is not as it should be.

They need Node with Playwright and its browser. Where those are not
installed the walks are skipped, saying so, and nothing else in the suite
depends on them.
"""

import json
import os
import shutil
import subprocess
import sys
import threading

import pytest
from werkzeug.serving import make_server

sys.path.insert(0, os.path.dirname(__file__))

from conftest import (OBSERVER_PASSWORD, PLAYER_PASSWORD,       # noqa: E402
                      authorise, make_observer, make_player)
from game_harness import DEFAULT_BACKEND, GameHarness           # noqa: E402
from board_game_concept.domain import army                      # noqa: E402
from board_game_concept import campaign as content              # noqa: E402
from board_game_concept.http.app import create_app              # noqa: E402
from board_game_concept.service import campaign as campaigns    # noqa: E402
from board_game_concept.service import registry                 # noqa: E402
from board_game_concept.storage.campaign_store import (         # noqa: E402
    make_campaign_store)

WALKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'browser')


def _has_a_browser():
    node = shutil.which('node')
    if node is None:
        return False
    probe = subprocess.run(
        [node, '-e', "require('playwright')"], cwd=WALKS,
        capture_output=True, check=False)
    return probe.returncode == 0


pytestmark = pytest.mark.skipif(
    not _has_a_browser(),
    reason='the browser walks need Node with Playwright installed')


@pytest.fixture(name='served')
def _served(tmp_path):
    """A deployment served on a local port: `(app, base url, base path)`."""
    app = create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND)
    server = make_server('127.0.0.1', 0, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield app, f'http://127.0.0.1:{server.server_port}', tmp_path
    finally:
        server.shutdown()
        thread.join(timeout=5)


def run_walk(name, **arguments):
    """Run one walk and fail with what it said if it did not pass."""
    done = subprocess.run(
        ['node', os.path.join(WALKS, f'{name}.cjs'), json.dumps(arguments)],
        cwd=WALKS, capture_output=True, text=True, timeout=180, check=False)
    assert done.returncode == 0, (done.stderr or done.stdout).strip()


def a_stock_game(base_path, gameno):
    harness = GameHarness(base_path, gameno=gameno)
    harness.create(army.DEFAULT_SIZE_X, army.DEFAULT_SIZE_Y, [1, 2])
    assert harness.session(1).clientSave()
    assert harness.session(2).clientSave()
    harness.play()
    return harness


def forget_the_lines(harness):
    """Leave a game's record as one kept before lines were recorded."""
    repository = harness.repository()
    with repository.held():
        for turn in repository.turn_numbers():
            record = repository.read_turn(turn)
            for trace in record.get('traces') or []:
                trace.pop('ran', None)
            repository.write_turn(turn, record)


def test_the_replay_marks_what_a_program_ran(served):
    app, base, base_path = served
    a_stock_game(base_path, 'stock')
    forget_the_lines(a_stock_game(base_path, 'old'))
    for gameno in ('stock', 'old'):
        authorise(app, gameno, 2, username='walker')
    run_walk('replay_marks', base=base, username='walker',
             password=PLAYER_PASSWORD, seat=2, unit='runner1',
             enemy='1/runner1')


def test_turns_are_shown_in_the_order_they_are_asked_for(served):
    app, base, base_path = served
    a_stock_game(base_path, 'stock')
    authorise(app, 'stock', 2, username='walker')
    run_walk('turns_in_order', base=base, username='walker',
             password=PLAYER_PASSWORD, seat=2)


# --- the campaign


RUNNER = {'name': 'Runner', 'symbol': 'r', 'attack': 2, 'health': 4,
          'energy': 10, 'compute': 1}
FORWARD = {'when': {'id': 'always'}, 'do': {'id': 'forward'}}


def a_campaign(app, base_path, username):
    """The campaign of a registered account, reached round the outside so
    that a walk can begin from wherever it is about."""
    account = make_player(app, username)
    return campaigns.Campaign(
        make_campaign_store(DEFAULT_BACKEND, str(base_path)),
        account.account_id)


def having_won(campaign, *steps):
    """Win these steps with their reference armies."""
    for step in steps:
        campaigns.with_reference(campaign, str(step))
        assert campaign.fight(str(step))['result'] == campaigns.WON
    return campaign


def test_the_campaign_is_offered_shown_and_briefed(served):
    app, base, base_path = served
    registry.create('lobby1', backend=DEFAULT_BACKEND,
                    base_path=str(base_path))
    make_player(app, 'newcomer')
    make_observer(app)
    having_won(a_campaign(app, base_path, 'veteran'), 1, 2)
    step = content.read_step(1)
    first = campaigns.ladder()[0]
    setup = campaigns.doctrine_setup(first.opponent, first.base,
                                     campaigns.OPPONENT_SEAT)
    words = {entry.id: campaigns.rule_program.label(entry)
             for entry in campaigns.rule_program.VOCABULARY}
    run_walk('campaign_ladder', base=base, username='newcomer',
             veteran='veteran', password=PLAYER_PASSWORD,
             observerPassword=OBSERVER_PASSWORD, gameno='lobby1',
             steps=len(campaigns.ladder()),
             veteranOpen=len(campaigns.ladder()) > 2,
             step={'name': step['name'], 'lesson': step['lesson'],
                   'budget': step['budget'],
                   'unlocks': [words[entry] for entry in step['unlocks']],
                   'types': setup['types'], 'units': setup['units']})


def test_the_army_is_designed_and_its_rules_built_by_choosing(served):
    app, base, base_path = served
    having_won(a_campaign(app, base_path, 'designer'), 1, 2)
    run_walk('campaign_army', base=base, username='designer',
             password=PLAYER_PASSWORD)


def test_a_formation_is_changed_by_dragging_and_by_choosing(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'arranger').add_type(RUNNER, [FORWARD])
    run_walk('campaign_formation', base=base, username='arranger',
             password=PLAYER_PASSWORD)


def test_a_step_is_fought_and_its_fight_watched(served):
    app, base, base_path = served
    a_campaign(app, base_path, 'fighter').add_type(RUNNER, [FORWARD])
    # two rules that cost more than the compute carries: the unit behind
    # cannot step, tries its second rule and is stopped in it
    halter = a_campaign(app, base_path, 'halter')
    halter.add_type({'name': 'Mite', 'symbol': 'm', 'attack': 1, 'health': 1,
                     'energy': 6, 'compute': 1}, [FORWARD, FORWARD])
    halter.arrange('1', [{'type': 'Mite', 'x': 3, 'y': 7},
                         {'type': 'Mite', 'x': 3, 'y': 6}], 'mite1')
    run_walk('campaign_fight', base=base, username='fighter',
             halter='halter', password=PLAYER_PASSWORD)


def test_a_whole_step_is_played_from_the_keyboard_alone(served):
    app, base, base_path = served
    having_won(a_campaign(app, base_path, 'typist'), 1)
    run_walk('campaign_keyboard', base=base, username='typist',
             password=PLAYER_PASSWORD)


def test_the_campaign_is_played_from_registering_to_step_three(served):
    """A new player, through the interface alone, wins the first three
    steps with their reference armies, changes a type, fights step one
    again and watches the fight that first won it; the games listed are
    the games there were."""
    app, base, base_path = served
    registry.create('lobby1', backend=DEFAULT_BACKEND,
                    base_path=str(base_path))
    listed = registry.games(backend=DEFAULT_BACKEND, base_path=str(base_path))
    run_walk('campaign_end_to_end', base=base, username='voyager',
             password=PLAYER_PASSWORD)
    assert registry.games(backend=DEFAULT_BACKEND,
                          base_path=str(base_path)) == listed


def test_the_longest_fight_is_said_to_be_fought_until_it_is_answered(served):
    """Step eight with its reference army, on the backend the suite runs:
    the notice that the fight is being fought is on the screen for all of
    it."""
    app, base, base_path = served
    campaign = a_campaign(app, base_path, 'finisher')
    document = campaign.read()
    document['won'] = list(range(1, campaigns.last_step()))
    campaign.store.write(campaign.account_id, document)
    campaigns.with_reference(campaign, str(campaigns.last_step()))
    run_walk('campaign_long_fight', base=base, username='finisher',
             password=PLAYER_PASSWORD)
