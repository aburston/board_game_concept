"""What a turn sounds like, run under Node: `sounds.js` is data and one
function, and knows nothing of a browser."""

import json
import os
import shutil
import subprocess

import pytest

STATIC = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'src', 'board_game_concept', 'http', 'static')
NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='node is not installed')


def ask(tmp_path, body):
    """Run `body` with the module as `sounds`, and answer what it returns."""
    (tmp_path / 'package.json').write_text('{"type": "module"}')
    shutil.copy(os.path.join(STATIC, 'sounds.js'), tmp_path)
    (tmp_path / 'run.js').write_text(
        "const sounds = await import('./sounds.js');\n"
        "const marks = (list) => new Map(list.map(([x, y, fallen]) => ["
        "`${x},${y}`, { x, y, fallen: Array(fallen).fill('unit') }]));\n"
        "const names = (list, events) => sounds.soundsOf(marks(list), events)"
        ".map((each) => each.name);\n"
        f"const out = await (async () => {{ {body} }})();\n"
        "console.log(JSON.stringify(out));\n")
    done = subprocess.run([NODE, 'run.js'], cwd=tmp_path, text=True,
                          capture_output=True, check=False, timeout=30)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_each_square_is_heard_once(tmp_path):
    assert ask(tmp_path, "return [names([]), names([[1, 1, 0]]),"
               " names([[1, 1, 2]]), names([[1, 1, 0], [2, 1, 1]])];") == [
        [], ['strike'], ['explosion'], ['explosion', 'strike']]


def test_a_flag_falling_comes_before_everything(tmp_path):
    assert ask(tmp_path, "return names([[0, 0, 0], [1, 1, 1]],"
               " [{ kind: 'flag_fallen' }]);") == [
        'flag', 'explosion', 'strike']


def test_a_crowded_turn_keeps_what_matters_most(tmp_path):
    assert ask(tmp_path, """
      const six = [0, 1, 2, 3, 4, 5].map((x) => [x, 0, 0]);
      return [names([...six, [0, 1, 1], [1, 1, 1]]),
              names([0, 1, 2, 3, 4, 5].map((x) => [x, 2, 1]),
                    [{ kind: 'flag_fallen' }])];""") == [
        ['explosion', 'explosion', 'strike', 'strike'],
        ['flag', 'explosion', 'explosion', 'explosion']]


def test_a_turn_always_sounds_the_same(tmp_path):
    """Whatever order its events came in, and nothing left to chance."""
    one, other = ask(tmp_path, """
      const list = [[3, 2, 0], [1, 5, 1], [0, 0, 0]];
      return [sounds.soundsOf(marks(list), []),
              sounds.soundsOf(marks(list.slice().reverse()), [])];""")
    assert one == other
    assert len({each['after'] for each in one}) == 3


def test_every_sound_is_in_one_key(tmp_path):
    """Those of buttons and results: a blow and a fall are only noises."""
    stray = ask(tmp_path, """
      const key = [9, 11, 0, 2, 4, 5, 7];
      return Object.entries(sounds.SOUNDS).flatMap(([name, rows]) => rows
        .filter((row) => row.voice !== 'noise' && name !== 'explosion'
          && !key.includes(row.note % 12)).map((row) => [name, row.note]));""")
    assert stray == []
