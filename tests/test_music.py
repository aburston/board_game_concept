"""The music, run under Node: `music.js` is a function from a step to notes.

That it keeps time with the turns is held in a browser, by `music.cjs`. Here
is what it plays: that nothing is left to chance, that it is in one key, that
every army has a melody of its own, and that it does not go round too soon.
"""

import json
import os
import shutil
import subprocess

import pytest

from board_game_concept.service import campaign as campaigns

STATIC = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'src', 'board_game_concept', 'http', 'static')
NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='node is not installed')


def ask(tmp_path, body, given=None):
    """Run `body` with the module as `music` and `given`, for its answer."""
    (tmp_path / 'package.json').write_text('{"type": "module"}')
    for name in ('music.js', 'beat.js', 'themes.js'):
        shutil.copy(os.path.join(STATIC, name), tmp_path)
    (tmp_path / 'given.json').write_text(json.dumps(given))
    (tmp_path / 'run.js').write_text(
        "import fs from 'node:fs';\n"
        "const music = await import('./music.js');\n"
        "const beat = await import('./beat.js');\n"
        "const { THEMES, chordOf, numberOf } = await import('./themes.js');\n"
        "const given = JSON.parse(fs.readFileSync('given.json', 'utf8'));\n"
        f"const out = await (async () => {{ {body} }})();\n"
        "console.log(JSON.stringify(out));\n")
    done = subprocess.run([NODE, 'run.js'], cwd=tmp_path, text=True,
                          capture_output=True, check=False, timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def standing(step):
    """A level as its fight begins: its opponent and its reference army."""
    units = []
    ours = campaigns.reference_setup(step)
    theirs = campaigns.doctrine_setup(step.opponent, step.base,
                                      campaigns.OPPONENT_SEAT)
    for player, setup in ((1, theirs), (2, ours)):
        designs = {design['name']: design for design in setup['types']}
        for unit in setup['units']:
            design = designs[unit['type']]
            units.append({'player': player, 'x': unit['x'], 'y': unit['y'],
                          **{key: design[key]
                             for key in ('attack', 'health', 'energy')}})
    return units


STEPS = [step for step in campaigns.ladder() if step.number]


def test_every_move_of_every_army_is_another_melody(tmp_path):
    """Each unit of each level's army, taken to each square nobody is on."""
    same = ask(tmp_path, """
      const same = [];
      for (const units of given) {
        const was = JSON.stringify(music.melody(units));
        units.forEach((unit, index) => {
          for (let x = 0; x < 8; x += 1) for (let y = 0; y < 8; y += 1) {
            if (units.some((each) => each.x === x && each.y === y)) continue;
            const moved = units.map((each, at) => (
              at === index ? { ...each, x, y } : each));
            if (JSON.stringify(music.melody(moved)) === was) {
              same.push([given.indexOf(units), index, x, y]);
            }
          }
        });
      }
      return same;""", [standing(step) for step in STEPS])
    assert same == []


def test_a_melody_is_the_same_for_the_same_start(tmp_path):
    """In whatever order its units are listed, and as either seat is told."""
    one, other = ask(tmp_path, """return [music.melody(given),
        music.melody(given.slice().reverse())];""", standing(STEPS[-1]))
    assert one == other
    assert any(one)


def test_every_melody_has_notes_enough_and_they_are_in_the_key(tmp_path):
    tunes = ask(tmp_path, "return given.map(music.melody);",
                [standing(step) for step in STEPS])
    for tune in tunes:
        notes = [each['note'] for each in tune if each]
        assert len(notes) >= 5
        assert len(set(notes)) >= 3
        assert {note % 12 for note in notes} <= {9, 0, 2, 4, 7}


def test_all_there_is_to_hear_is_in_the_key(tmp_path):
    stray = ask(tmp_path, """
      const tune = music.melody(given);
      const stray = [];
      for (let step = 0; step < 16 * 48; step += 1) {
        for (const each of music.notesAt(step, { tune, playing: true,
                                                 fighting: true })) {
          if (each.voice !== 'noise' && each.part !== 'kick'
              && ![9, 11, 0, 2, 4, 5, 7].includes(each.note % 12)) {
            stray.push([step, each.part, each.note]);
          }
        }
      }
      return stray;""", standing(STEPS[0]))
    assert stray == []


# how much of the time each pitch is sounding above the bass, over two minutes
HELD = """
  const held = (tune, how) => {
    const on = {};
    const steps = 16 * 64;
    for (let step = 0; step < steps; step += 1) {
      for (const each of music.notesAt(step, { tune, ...how })) {
        if (['kick', 'hat', 'clap', 'drone', 'bass'].includes(each.part)) {
          continue;
        }
        const of = on[each.note] = on[each.note] || new Set();
        for (let at = 0; at < each.length; at += 1) of.add(step + at);
      }
    }
    return Object.entries(on).map(([note, of]) => [Number(note),
                                                   of.size / steps]);
  };
"""


@pytest.mark.parametrize('how, most', [
    ('{}', 0.25), ('{ playing: true }', 0.45),
    ('{ playing: true, fighting: true }', 0.5)])
def test_no_note_is_there_all_the_time_and_none_is_shrill(tmp_path, how, most):
    """A pitch that hardly stops is heard as a whine over everything else."""
    for held in ask(tmp_path, HELD + f"""
          return given.map((units) => held(music.melody(units), {how}));""",
                    [standing(step) for step in STEPS]):
        assert max(share for _, share in held) <= most, held
        assert max(note for note, _ in held) <= 91


@pytest.mark.parametrize('playing', ['false', 'true'])
def test_no_eight_bars_are_followed_by_the_same_eight(tmp_path, playing):
    again = ask(tmp_path, f"""
      const how = {{ tune: music.melody(given), playing: {playing} }};
      const bar = (number) => JSON.stringify(Array.from({{ length: 16 }},
        (_, at) => music.notesAt(number * 16 + at, how)));
      const bars = Array.from({{ length: 112 }}, (_, number) => bar(number));
      return Array.from({{ length: 96 }}, (_, from) => from).filter((from) =>
        bars.slice(from, from + 8).join() === bars.slice(from + 8, from + 16)
          .join());""", standing(STEPS[0]))
    assert again == []


def test_what_comes_in_as_turns_play_and_with_fighting(tmp_path):
    sparse, playing, fighting = ask(tmp_path, """
      const tune = music.melody(given);
      const parts = (how) => [...new Set(Array.from({ length: 64 }, (_, step) =>
        music.notesAt(step, { tune, ...how })).flat()
        .map((each) => each.part))].sort();
      return [parts({}), parts({ playing: true }),
              parts({ playing: true, fighting: true })];""",
                                    standing(STEPS[0]))
    assert sparse == ['drone', 'pulse']
    assert playing == ['bass', 'drone', 'kick', 'melody', 'pulse']
    assert set(fighting) - set(playing) == {'hat', 'clap', 'arpeggio'}


def test_there_is_a_kick_on_every_beat(tmp_path):
    kicks = ask(tmp_path, """
      return Array.from({ length: 32 }, (_, step) => step).filter((step) =>
        music.notesAt(step, { playing: true }).some(
          (each) => each.part === 'kick'));""")
    assert kicks == list(range(0, 32, 4))


def test_the_music_is_told_nothing_of_what_is_to_come():
    """It has no import by which it could ask, and what is told of a turn is
    told as the turn is shown."""
    def source(name):
        with open(os.path.join(STATIC, name), encoding='utf-8') as file:
            return file.read()
    assert 'import' not in source('music.js').replace('important', '')
    imported = {line.split("'")[1] for line in source('soundtrack.js')
                .splitlines() if "from './" in line}
    assert imported == {'./beat.js', './music.js', './sound.js', './voices.js'}
    turns = source('turns.js')
    assert turns.count('turnPlayed(') == 1
    said = turns.index('turnPlayed(')
    assert said < turns.index('show(answer.turn)') < said + 200


def test_two_fights_alike_so_far_sound_alike_so_far(tmp_path):
    """The same ten turns, and then one that ends and one that goes on to
    more fighting: what is played in the ten is the same in both."""
    shutil.copy(os.path.join(STATIC, 'soundtrack.js'), tmp_path)
    (tmp_path / 'sound.js').write_text("""
      const param = () => ({ value: 0, setTargetAtTime() {},
        cancelScheduledValues() {}, setValueAtTime() {},
        linearRampToValueAtTime() {} });
      const node = () => ({ gain: param(), Q: param(), frequency: param(),
                            connect() {} });
      export const context = { state: 'running', currentTime: 0,
        createGain: node, createBiquadFilter: node };
      export const volumes = { off: false, music: 1, effects: 1 };
      export const audio = () => ({ context, into: { music: {} } });
      export const audioTime = (at) => at / 1000;
      export const pageTime = (at) => at * 1000;
      export const whenSounded = () => {};""")
    (tmp_path / 'voices.js').write_text("""
      export const played = [];
      export const sound = (context, way, time, { part, note, gain }) =>
        played.push([Math.round(time * 1000), part, note, gain]);""")
    one, other, whole = ask(tmp_path, """
      let time = 0;
      let look = null;
      Object.defineProperty(globalThis, 'performance', { value: {
        now: () => time, mark() {} } });
      globalThis.window = { setInterval: (call) => { look = call; return 1; },
                            clearInterval: () => { look = null; } };
      const { context } = await import('./sound.js');
      const { played } = await import('./voices.js');
      const track = await import('./soundtrack.js');
      const run = (fought) => {
        time = 0;
        context.currentTime = 0;
        played.length = 0;
        beat.unled();
        beat.begin(0);
        track.musicFrom(given);
        track.wantMusic(true);
        for (; time < 20000; time += 25) {
          context.currentTime = time / 1000;
          if (look) look();
          const turn = (time - 1000) / 500;
          if (turn === 0) track.turnsPlay(time);
          if (turn >= 0 && turn < fought.length && turn % 1 === 0) {
            track.turnPlayed(fought[turn]);
          }
          if (turn === fought.length) track.turnsStop();
        }
        // fade it out, for the next to begin from nothing
        track.wantMusic(false);
        context.currentTime = 60;
        look();
        return played.slice();
      };
      const ten = [0, 0, 1, 0, 0, 0, 0, 0, 1, 0].map(Boolean);
      const short = run(ten);
      const long = run([...ten, ...Array(20).fill(true)]);
      // to the end of the tenth, less what is placed ahead of it
      const early = (list) => list.filter(([at]) => at < 5950);
      return [early(short), early(long),
              JSON.stringify(short) === JSON.stringify(long)];""",
                            standing(STEPS[1]))
    assert len(one) > 50
    assert one == other
    assert not whole


def test_two_clocks_that_run_apart_are_kept_together(tmp_path):
    """Ten minutes, one clock a ten-thousandth fast, and each reading of it
    out by up to six milliseconds."""
    worst = ask(tmp_path, """
      const apart = beat.steady();
      let worst = 0;
      for (let tick = 0; tick < 10 * 60 * 40; tick += 1) {
        const time = tick * 25;
        const truth = 5000 + time * 0.0001;
        const held = apart(truth + ((tick * 7) % 13) - 6);
        if (tick > 80) worst = Math.max(worst, Math.abs(held - truth));
      }
      return worst;""")
    assert worst < 10


# --- the themes


def test_there_is_a_composer_for_every_level(tmp_path):
    themes = ask(tmp_path, "return THEMES;")
    assert [theme['level'] for theme in themes] == [
        step.number for step in STEPS]
    assert [theme['composer'] for theme in themes] == [
        'Vivaldi', 'Bach', 'Tchaikovsky', 'Brahms', 'Mozart', 'Grieg',
        'Rossini', 'Beethoven']


def test_every_theme_is_sixteen_whole_bars(tmp_path):
    for theme in ask(tmp_path, "return THEMES;"):
        assert [len(bar.split()) for bar in theme['lead']] == [16] * 16, theme
        assert len(theme['chords']) == 16
        assert len(theme['harmony']) == 32
        for part in ('bass', 'hat', 'clap'):
            assert len(theme[part]) == 16
        assert theme['pickup'] in (0, 4)
        # and what is heard first is heard within a beat
        order = range(256 - theme['pickup'], 256 - theme['pickup'] + 4)
        assert any(theme['begins'][at % 256] for at in order), theme['work']


def test_a_theme_leaves_the_key_only_by_its_own_strays(tmp_path):
    """The tune by those it lists, and what is under it by its chords, which
    are made of no others."""
    stray = ask(tmp_path, """
      const stray = [];
      for (const theme of THEMES) {
        const own = theme.strays.map((name) => numberOf(`${name}4`) % 12);
        const used = new Set();
        for (let at = 0; at < music.THEME * 3; at += 1) {
          for (const each of music.notesAt(at, { theme, playing: true,
                                                 fighting: true })) {
            if (each.voice === 'noise' || each.part === 'kick') continue;
            const pitch = each.note % 12;
            if ([9, 11, 0, 2, 4, 5, 7].includes(pitch)) continue;
            used.add(pitch);
            if (!own.includes(pitch)) stray.push([theme.work, at, each]);
          }
        }
        for (const pitch of own) {
          if (!used.has(pitch)) stray.push([theme.work, 'unused', pitch]);
        }
      }
      return stray;""")
    assert stray == []


@pytest.mark.parametrize('how', ['{}', '{ playing: true }',
                                 '{ playing: true, fighting: true }'])
def test_no_note_of_a_theme_is_held_too_long_or_shrill(tmp_path, how):
    for held in ask(tmp_path, HELD.replace('(tune, how)', '(theme, how)')
                    .replace('{ tune, ...how }', '{ theme, ...how }') + f"""
          return THEMES.map((theme) => held(theme, {how}));"""):
        assert max(share for _, share in held) <= 0.5, held
        assert max(note for note, _ in held) <= 91


@pytest.mark.parametrize('playing', ['false', 'true'])
def test_no_eight_bars_of_a_theme_follow_themselves(tmp_path, playing):
    """Nor do the tune's own, whatever is under them."""
    again = ask(tmp_path, f"""
      const again = [];
      for (const theme of THEMES) {{
        for (const only of [false, true]) {{
          const bar = (number) => JSON.stringify(Array.from({{ length: 16 }},
            (_, at) => music.notesAt(number * 16 + at,
                                     {{ theme, playing: {playing} }})
              .filter((each) => !only || each.part === 'melody')));
          const bars = Array.from({{ length: 112 }}, (_, at) => bar(at));
          for (let from = 0; from < 96; from += 1) {{
            if (bars.slice(from, from + 8).join()
                === bars.slice(from + 8, from + 16).join()) {{
              again.push([theme.work, only, from]);
            }}
          }}
        }}
      }}
      return again;""")
    assert again == []


def test_a_theme_is_thin_until_turns_play_and_fuller_with_fighting(tmp_path):
    for sparse, playing, fighting, quiet, loud, kicks in ask(tmp_path, """
          return THEMES.map((theme) => {
            const all = (how) => Array.from({ length: music.THEME },
              (_, at) => music.notesAt(at, { theme, ...how }));
            const parts = (how) => [...new Set(all(how).flat()
              .map((each) => each.part))].sort();
            const gain = (how) => all(how).flat()
              .filter((each) => each.part === 'melody')
              .reduce((sum, each) => sum + each.gain, 0);
            const how = { playing: true };
            return [parts({}), parts(how), parts({ ...how, fighting: true }),
                    gain({}), gain(how), all(how).map((notes, at) => [notes, at])
                      .filter(([notes]) => notes.some(
                        (each) => each.part === 'kick'))
                      .map(([, at]) => at)];
          });"""):
        assert sparse == ['drone', 'melody', 'pulse']
        assert playing == ['bass', 'drone', 'kick', 'melody', 'pulse']
        assert set(fighting) - set(playing) == {'hat', 'clap', 'octave'}
        assert loud > 2 * quiet > 0
        assert kicks == list(range(0, 256, 4))


def test_the_themes_ask_for_nothing():
    with open(os.path.join(STATIC, 'themes.js'), encoding='utf-8') as file:
        assert 'import' not in file.read()


def test_a_fight_begun_on_any_beat_begins_its_theme(tmp_path):
    """The first note is within a beat of the first turn, nothing of what was
    played before goes on under it, and the kicks do not shift."""
    shutil.copy(os.path.join(STATIC, 'soundtrack.js'), tmp_path)
    (tmp_path / 'sound.js').write_text("""
      const node = () => {
        const made = { closed: Infinity, connect() {}, disconnect() {} };
        const param = () => ({ value: 0, cancelScheduledValues() {},
          setValueAtTime() {}, linearRampToValueAtTime() {},
          setTargetAtTime(to, at) { if (to === 0) made.closed = at; } });
        return Object.assign(made, { gain: param(), Q: param(),
                                     frequency: param() });
      };
      export const context = { state: 'running', currentTime: 0,
        createGain: node, createBiquadFilter: node };
      export const volumes = { off: false, music: 1, effects: 1 };
      export const audio = () => ({ context, into: { music: {} } });
      export const audioTime = (at) => at / 1000;
      export const pageTime = (at) => at * 1000;
      export const whenSounded = () => {};""")
    (tmp_path / 'voices.js').write_text("""
      export const played = [];
      export const sound = (context, out, time, { part, note, length }) =>
        played.push({ at: Math.round(time * 1000), out, part, note, length });
      """)
    wrong = ask(tmp_path, """
      let time = 0;
      let look = null;
      Object.defineProperty(globalThis, 'performance', { value: {
        now: () => time, mark() {} } });
      globalThis.window = { setInterval: (call) => { look = call; return 1; },
                            clearInterval: () => { look = null; } };
      const { context } = await import('./sound.js');
      const { played } = await import('./voices.js');
      const track = await import('./soundtrack.js');
      const wrong = [];
      for (const theme of THEMES) for (let late = 0; late < 9; late += 1) {
        time = 0;
        context.currentTime = 0;
        played.length = 0;
        beat.unled();
        beat.begin(0);
        track.playTheme(theme);
        track.wantMusic(true);
        const first = 4000 + late * 500;
        for (; time < 14000; time += 25) {
          context.currentTime = time / 1000;
          look();
          // it is told a moment before, as `turns.js` does
          if (time === first - 100) track.turnsPlay(first);
          if (time === first + 3000) track.turnsStop();
        }
        track.wantMusic(false);
        context.currentTime = 60;
        look();
        const heard = played.filter((each) => each.at < each.out.closed * 1000);
        const lead = heard.filter((each) => each.part === 'melody'
          && each.at >= first).map((each) => [each.at - first, each.note]);
        const from = music.THEME - theme.pickup;
        const start = Array.from({ length: 24 }, (_, at) => [at,
          theme.begins[(from + at) % music.THEME]]).filter(([, each]) => each)
          .flatMap(([at, { note }]) => [[at * 125, note], [at * 125, note]]);
        const same = JSON.stringify(lead.slice(0, start.length))
          === JSON.stringify(start);
        const over = heard.some((each) => each.at < first && each.part !== 'kick'
          && each.at + each.length * 1000 > first + 1
          && each.out.closed * 1000 > first + 1);
        const kicks = [...new Set(played.filter((each) => each.part === 'kick')
          .map((each) => each.at))];
        const even = kicks[0] === first
          && kicks.every((at, index) => at === first + index * 500)
          && kicks[kicks.length - 1] < first + 3000 + 2000;
        if (!same || over || !even || start[0][0] >= 500) {
          wrong.push([theme.work, late, same, over, kicks,
                      lead.slice(0, 6), start.slice(0, 6)]);
        }
      }
      return wrong;""")
    assert wrong == []
