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

from conftest import PLAYER_PASSWORD, authorise                 # noqa: E402
from game_harness import DEFAULT_BACKEND, GameHarness           # noqa: E402
from board_game_concept.domain import army                      # noqa: E402
from board_game_concept.http.app import create_app              # noqa: E402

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
