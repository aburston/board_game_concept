"""The music, run under Node: `music.js` is a function from a step to notes.

That it keeps time with the turns is held in a browser, by `music.cjs`. Here
is what it plays: that every level has its composer and the rest a shuffle, that
a fight begins its theme, that nothing strays from the key but where the
composer does, and that it does not go round too soon.
"""

import json
import os
import re
import shutil
import subprocess

import pytest

from board_game_concept.service import campaign as campaigns

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, 'src', 'board_game_concept', 'http', 'static')
NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='node is not installed')


def ask(tmp_path, body, given=None):
    """Run `body` with the module as `music` and `given`, for its answer."""
    (tmp_path / 'package.json').write_text('{"type": "module"}')
    for name in ('music.js', 'beat.js', 'themes.js', 'works.js'):
        shutil.copy(os.path.join(STATIC, name), tmp_path)
    (tmp_path / 'given.json').write_text(json.dumps(given))
    (tmp_path / 'run.js').write_text(
        "import fs from 'node:fs';\n"
        "const music = await import('./music.js');\n"
        "const beat = await import('./beat.js');\n"
        "const { THEMES, LEVELS, shuffle, numberOf, themeOf } = "
        "await import('./themes.js');\n"
        "const given = JSON.parse(fs.readFileSync('given.json', 'utf8'));\n"
        f"const out = await (async () => {{ {body} }})();\n"
        "console.log(JSON.stringify(out));\n")
    done = subprocess.run([NODE, 'run.js'], cwd=tmp_path, text=True,
                          capture_output=True, check=False, timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


STEPS = [step for step in campaigns.ladder() if step.number]


# how much of the time each pitch is sounding above the bass, over two minutes
HELD = """
  const held = (theme, how) => {
    const on = {};
    const steps = 16 * 64;
    for (let step = 0; step < steps; step += 1) {
      for (const each of music.notesAt(step, { theme, ...how })) {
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


def test_the_music_is_told_nothing_of_what_is_to_come():
    """It has no import by which it could ask, and what is told of a turn is
    told as the turn is shown."""
    def source(name):
        with open(os.path.join(STATIC, name), encoding='utf-8') as file:
            return file.read()
    assert 'import' not in source('music.js').replace('important', '')
    imported = {line.split("'")[1] for line in source('soundtrack.js')
                .splitlines() if "from './" in line}
    assert imported == {'./beat.js', './music.js', './sound.js',
                        './themes.js', './voices.js'}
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
                            connect() {}, disconnect() {} });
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
        track.wantMusic(given);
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
        track.wantMusic(null);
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
                            2)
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


def test_there_are_sixty_four_works_and_none_twice(tmp_path):
    themes = ask(tmp_path, "return THEMES;")
    assert len(themes) >= 64
    assert len({theme['key'] for theme in themes}) == len(themes)
    assert len({(theme['composer'], theme['work'])
                for theme in themes}) == len(themes)


def test_no_four_bars_of_two_themes_are_the_same(tmp_path):
    """Nor in two octaves, nor with the notes named another way."""
    seen = {}
    for theme in ask(tmp_path, """return THEMES.map((theme) => [theme.key,
          theme.begins.map((each) => each && [each.note, each.length])]);"""):
        key, begins = theme
        bars = [begins[at:at + 16] for at in range(0, 256, 16)]
        for first in range(16):
            four = [each for at in range(4) for each in bars[(first + at) % 16]]
            lowest = min((note for note, _ in filter(None, four)), default=0)
            told = json.dumps([each and [each[0] - lowest, each[1]]
                               for each in four])
            assert seen.setdefault(told, key) == key, (key, first)


def test_every_level_there_is_has_a_theme_no_other_has(tmp_path):
    """And no composer is twice in a chapter."""
    levels = list(campaigns.levels())
    told, table = ask(tmp_path, """return [given.map((key) => {
      const { key: theme, composer } = themeOf(key);
      return [theme, composer];
    }), Object.keys(LEVELS)];""", [level.key for level in levels])
    assert sorted(table) == sorted(level.key for level in levels)
    assert len({theme for theme, _ in told}) == len(levels) == 48
    chapters = {}
    for level, (_, composer) in zip(levels, told):
        chapters.setdefault(level.chapter, []).append(composer)
    for chapter, composers in chapters.items():
        assert len(set(composers)) == len(composers), chapter


def test_the_workshop_keeps_its_eight_composers(tmp_path):
    assert ask(tmp_path, "return given.map((key) => themeOf(key).composer);",
               [step.key for step in STEPS]) == [
        'Vivaldi', 'Bach', 'Tchaikovsky', 'Brahms', 'Mozart', 'Grieg',
        'Rossini', 'Beethoven']


def test_the_readme_names_every_work_and_whose_it_is(tmp_path):
    with open(os.path.join(ROOT, 'README.md'), encoding='utf-8') as file:
        rows = [[cell.strip() for cell in line.strip('|\n').split('|')]
                for line in file if line.startswith('|')]
    names = {theme['key']: f"{theme['composer']}, *{theme['work']}*"
             for theme in ask(tmp_path, "return THEMES;")}
    levels = {key: names[theme]
              for key, theme in ask(tmp_path, "return LEVELS;").items()}
    chapters = ['basics-{}', '{}', 'command-{}', 'hacker-{}']
    for number in range(1, 9):
        assert [str(number)] + [levels[key.format(number)]
                                for key in chapters] in rows
    free = [levels[level.key] for level in campaigns.levels()
            if level.key.startswith(('doctrine-', 'freeplay-'))]
    for at in range(8):
        assert [str(at + 1), free[at], str(at + 9), free[at + 8]] in rows
    told = {cell for row in rows for cell in row}
    assert set(names.values()) <= told


def test_what_is_no_level_has_no_theme(tmp_path):
    assert ask(tmp_path, """return ['shuffle', 'basics-9', 'constructor', '']
      .map((key) => themeOf(key));""") == [None] * 4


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
    for held in ask(tmp_path, HELD + f"""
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
    for sparse, playing, fighting, quiet, loud, kicks, full in ask(tmp_path, """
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
                      .map(([, at]) => at), theme.begins.every(Boolean)];
          });"""):
        # the line over the chords rests where a tune is on every step
        line = [] if full else ['pulse']
        assert sparse == ['drone', 'melody', *line]
        assert playing == ['bass', 'drone', 'kick', 'melody', *line]
        assert set(fighting) - set(playing) == {'hat', 'clap', 'octave'}
        assert loud > 2 * quiet > 0
        assert kicks == list(range(0, 256, 4))


@pytest.mark.parametrize('how', ['{}', '{ playing: true }',
                                 '{ playing: true, fighting: true }'])
def test_the_held_chords_are_smooth_and_nothing_else_is(tmp_path, how):
    """Any other voice whines when it is held for a bar."""
    for drone, others in ask(tmp_path, f"""
          return THEMES.map((theme) => {{
            const notes = Array.from({{ length: music.THEME }},
              (_, at) => music.notesAt(at, {{ theme, ...{how} }})).flat();
            const voices = (wants) => [...new Set(notes.filter(wants)
              .map((each) => each.voice))];
            return [voices((each) => each.part === 'drone'),
                    voices((each) => each.part !== 'drone')];
          }});"""):
        assert drone == ['smooth']
        assert others and 'smooth' not in others


def test_the_themes_ask_for_nothing_but_the_works():
    def imports(name):
        with open(os.path.join(STATIC, name), encoding='utf-8') as file:
            return re.findall(r'^import .*$', file.read(), re.M)
    assert imports('themes.js') == ["import { WORKS } from './works.js';"]
    assert imports('works.js') == []


def a_player(tmp_path):
    """`soundtrack.js` itself, with stand-ins for the audio it plays to: what
    is sounded is put down in `played`, with the node it went out by."""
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


def test_a_fight_begun_on_any_beat_begins_its_theme(tmp_path):
    """The first note is within a beat of the first turn, nothing of what was
    played before goes on under it, and the kicks do not shift."""
    a_player(tmp_path)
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
      // on each of nine beats for one theme with an upbeat and one without,
      // and on one of the nine for each of the others
      const some = [true, false].map((upbeat) => THEMES.find(
        (theme) => (theme.pickup > 0) === upbeat));
      const cases = THEMES.flatMap((theme, index) => (some.includes(theme)
        ? [0, 1, 2, 3, 4, 5, 6, 7, 8] : [index % 9]).map((late) => [theme, late]));
      for (const [theme, late] of cases) {
        // told of a moment before, or of most of a beat
        const notice = [100, 150, 350, 575][late % 4];
        time = 0;
        context.currentTime = 0;
        played.length = 0;
        beat.unled();
        beat.begin(0);
        track.wantMusic(theme.key);
        const first = 4000 + late * 500;
        for (; time < 14000; time += 25) {
          context.currentTime = time / 1000;
          look();
          if (time === first - notice) track.turnsPlay(first);
          if (time === first + 3000) track.turnsStop();
        }
        track.wantMusic(null);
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


def test_the_shuffle_deals_every_theme_before_any_again(tmp_path):
    """Over two hundred rounds, and with levels opened in between."""
    rounds, follows, orders, count = ask(tmp_path, """
      let seed = 7;
      const random = () => {
        seed = (seed * 48271) % 2147483647;
        return seed / 2147483647;
      };
      const deal = shuffle(random);
      const dealt = [];
      const all = THEMES.length;
      for (let at = 0; at < 200 * all; at += 1) {
        dealt.push(deal(dealt[at - 1] || null));
      }
      const rounds = Array.from({ length: 200 }, (_, round) => new Set(
        dealt.slice(round * all, round * all + all)).size);
      const between = shuffle(random);
      let last = null;
      let follows = 0;
      for (let at = 0; at < 8000; at += 1) {
        if (at % 3 === 0) last = THEMES[Math.floor(random() * all)];
        const next = between(last);
        if (next === last) follows += 1;
        last = next;
      }
      dealt.forEach((each, at) => { if (each === dealt[at - 1]) follows += 1; });
      return [rounds, follows, new Set(Array.from({ length: 200 },
        (_, round) => dealt.slice(round * all, round * all + all)
          .map((each) => each.key).join())).size, all];""")
    assert set(rounds) == {count}
    assert follows == 0
    assert orders == 200


def test_which_theme_is_played_over_five_minutes(tmp_path):
    """The shuffle's change as each ends, on the beat; a level's comes within a
    bar of the level being opened, and goes round for as long as it is up."""
    a_player(tmp_path)
    shuffled, level = ask(tmp_path, """
      let time = 0;
      let look = null;
      const begun = [];
      Object.defineProperty(globalThis, 'performance', { value: {
        now: () => time, mark: (name, { startTime }) => {
          if (name.startsWith('music:theme:')) {
            begun.push([name.slice(12), Math.round(startTime)]);
          }
        } } });
      globalThis.window = { setInterval: (call) => { look = call; return 1; },
                            clearInterval: () => { look = null; } };
      const { context } = await import('./sound.js');
      const track = await import('./soundtrack.js');
      beat.begin(0);
      const until = (end, wanted) => {
        for (; time < end; time += 25) {
          context.currentTime = time / 1000;
          track.wantMusic(wanted);
          look();
        }
      };
      until(300000, track.SHUFFLE);
      const shuffled = begun.splice(0);
      until(400000, '6');
      return [shuffled, begun];""")
    assert len(shuffled) == 10
    assert len({key for key, _ in shuffled}) == 10
    gaps = {after[1] - before[1]
            for before, after in zip(shuffled, shuffled[1:])}
    assert gaps == {32000}
    assert [key for key, _ in level] == ['hall-of-the-mountain-king']
    assert 300000 <= level[0][1] <= 302200
    assert level[0][1] % 500 == shuffled[0][1] % 500
