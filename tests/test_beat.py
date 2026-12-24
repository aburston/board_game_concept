"""The beat turns are shown on, run under Node.

`beat.js` is a few lines of arithmetic with the page's clock in it. It is given
a clock of the test's own, and asked what it would do over many turns.
"""

import json
import os
import shutil
import subprocess

import pytest

STATIC = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'src', 'board_game_concept', 'http', 'static')
NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='node is not installed')


def beat(tmp_path, body):
    """Run `body` with the module as `beat` and its clock as `clock.at`."""
    (tmp_path / 'package.json').write_text('{"type": "module"}')
    shutil.copy(os.path.join(STATIC, 'beat.js'), tmp_path)
    (tmp_path / 'run.js').write_text(
        "const clock = { at: 0 };\n"
        "Object.defineProperty(globalThis, 'performance',"
        " { value: { now: () => clock.at } });\n"
        "const beat = await import('./beat.js');\n"
        f"const out = await (async () => {{ {body} }})();\n"
        "console.log(JSON.stringify(out));\n")
    done = subprocess.run([NODE, 'run.js'], cwd=tmp_path, text=True,
                          capture_output=True, check=False, timeout=30)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


# shows `count` turns, each found to be late by `late(turn)`, and answers when
SHOW = """
  const show = (count, beats, late) => {
    clock.at = 137.5;
    beat.begin();
    const times = [];
    let last = 0;
    for (let turn = 1; turn <= count; turn += 1) {
      const due = beat.dueAfter(last, beats, clock.at);
      clock.at = Math.max(clock.at, beat.timeOf(due) + late(turn));
      last = beat.dueAfter(last, beats, clock.at);
      clock.at = Math.max(clock.at, beat.timeOf(last));
      times.push(clock.at - 137.5);
    }
    return times;
  };
"""


@pytest.mark.parametrize('beats, length', [(4, 2000), (2, 1000), (1, 500),
                                           (0.5, 250)])
def test_deadlines_never_drift(tmp_path, beats, length):
    times = beat(tmp_path, SHOW + f"return show(30, {beats}, () => 20);")
    assert times == [turn * length + 20 for turn in range(1, 31)]


def test_a_turn_that_is_late_waits_for_the_next_beat(tmp_path):
    times = beat(tmp_path, SHOW
                 + "return show(4, 1, (turn) => (turn === 2 ? 1200 : 0));")
    assert times == [500, 2500, 3000, 3500]


def test_who_waits_for_the_next_beat_and_wakes_after_it_has_it(tmp_path):
    """A timer never wakes early. Sent on to the beat after for that, a turn
    that was once late would wait for ever."""
    assert beat(tmp_path, """
      clock.at = 0;
      beat.begin();
      const first = beat.dueAfter(0, 1, 700);
      return [first, ...[0.4, 3, 49].map((after) =>
        beat.dueAfter(0, 1, beat.timeOf(first) + after))];""") == [4] * 4


def test_at_the_fastest_speed_a_late_turn_waits_for_half_a_beat(tmp_path):
    times = beat(tmp_path, SHOW
                 + "return show(4, 0.5, (turn) => (turn === 2 ? 100 : 0));")
    assert times == [250, 750, 1000, 1250]


def test_a_longer_turn_begins_on_a_whole_beat(tmp_path):
    """After an odd number of half beats, a turn of a beat or more."""
    assert beat(tmp_path, """
      beat.begin(0);
      return [beat.dueAfter(3, 1, 760), beat.dueAfter(3, 2, 760),
              beat.dueAfter(3, 0.5, 760)];""") == [6, 8, 4]


def test_units_arrive_by_halfway(tmp_path):
    assert beat(tmp_path, "return [4, 2, 1, 0.5].map(beat.arrival);") == [
        250, 250, 250, 125]


def test_something_else_may_lead_and_the_count_goes_on(tmp_path):
    """A turn waiting for a beat waits for the same one, a little moved."""
    assert beat(tmp_path, """
      beat.begin(0);
      const before = beat.timeOf(20);
      beat.lead(2012);
      const moved = beat.timeOf(20);
      clock.at = 9999;
      beat.begin();
      const kept = beat.timeOf(20);
      beat.unled();
      return [before, moved, kept, beat.timeOf(20)];""") == [
          5000, 5012, 5012, 5012]
