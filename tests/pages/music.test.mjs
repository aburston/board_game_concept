// The music: `music.js` is a function from a step to notes.
//
// That it keeps time with the turns is held in a browser, by the walk
// `music.cjs`. Here is what it plays: that every level has its composer and the
// rest a shuffle, that a fight begins its theme, that nothing strays from the
// key but where the composer does, and that it does not go round too soon.

import assert from 'node:assert/strict';
import test from 'node:test';

import * as beat from '../../pages/beat.js';
import { THEME, notesAt } from '../../pages/music.js';
import { LEVELS as CHOSEN, THEMES, numberOf, shuffle, themeOf }
  from '../../pages/themes.js';
import { context, played } from './audio.mjs';
import { LEVELS } from './blood.mjs';
import { clock, count, found, source, text } from './page.mjs';

const HOW = [{}, { playing: true }, { playing: true, fighting: true }];
const said = JSON.stringify;

/** A soundtrack that has played nothing, with both clocks at nothing. */
let made = 0;
async function aSoundtrack() {
  made += 1;
  clock.look = null;
  rewind();
  return import(`../../pages/soundtrack.js?${made}`);
}

function rewind() {
  clock.at = 0;
  clock.marks.length = 0;
  context.currentTime = 0;
  played.length = 0;
  beat.unled();
  beat.begin(0);
}

/** Fade it out, for the next to begin from nothing. */
function fadeOut(track) {
  track.wantMusic(null);
  context.currentTime = 60;
  clock.look();
}

// it has no import by which it could ask, and what is told of a turn is told as
// the turn is shown
test('the music is told nothing of what is to come', () => {
  assert.ok(!source('music.js').replaceAll('important', '').includes('import'));
  assert.deepEqual(
    found(/from '(\.\/[^']*)'/g, source('soundtrack.js')).flat().sort(),
    ['./beat.js', './music.js', './sound.js', './themes.js', './voices.js']);
  const turns = source('turns.js');
  assert.equal(count(turns, 'turnPlayed('), 1);
  const told = turns.indexOf('turnPlayed(');
  const shown = turns.indexOf('show(answer.turn)');
  assert.ok(told < shown && shown < told + 200);
});

// the same ten turns, and then one that ends and one that goes on to more
// fighting: what is played in the ten is the same in both
test('two fights alike so far sound alike so far', async () => {
  const track = await aSoundtrack();
  const run = (fought) => {
    rewind();
    track.wantMusic(2);
    for (; clock.at < 20000; clock.at += 25) {
      context.currentTime = clock.at / 1000;
      if (clock.look) clock.look();
      const turn = (clock.at - 1000) / 500;
      if (turn === 0) track.turnsPlay(clock.at);
      if (turn >= 0 && turn < fought.length && turn % 1 === 0) {
        track.turnPlayed(fought[turn]);
      }
      if (turn === fought.length) track.turnsStop();
    }
    fadeOut(track);
    return played.map(({ at, part, note, gain }) => [at, part, note, gain]);
  };
  const ten = [0, 0, 1, 0, 0, 0, 0, 0, 1, 0].map(Boolean);
  const short = run(ten);
  const long = run([...ten, ...Array(20).fill(true)]);
  // to the end of the tenth, less what is placed ahead of it
  const early = (list) => list.filter(([at]) => at < 5950);
  assert.ok(early(short).length > 50);
  assert.deepEqual(early(short), early(long));
  assert.notDeepEqual(short, long);
});

// ten minutes, one clock a ten-thousandth fast, and each reading of it out by
// up to six milliseconds
test('two clocks that run apart are kept together', () => {
  const apart = beat.steady();
  let worst = 0;
  for (let tick = 0; tick < 10 * 60 * 40; tick += 1) {
    const truth = 5000 + tick * 25 * 0.0001;
    const held = apart(truth + ((tick * 7) % 13) - 6);
    if (tick > 80) worst = Math.max(worst, Math.abs(held - truth));
  }
  assert.ok(worst < 10, String(worst));
});

test('there are sixty four works and none twice', () => {
  assert.ok(THEMES.length >= 64);
  assert.equal(new Set(THEMES.map((theme) => theme.key)).size, THEMES.length);
  assert.equal(new Set(THEMES.map((theme) =>
    said([theme.composer, theme.work]))).size, THEMES.length);
});

// nor in two octaves, nor with the notes named another way
test('no four bars of two themes are the same', () => {
  const seen = new Map();
  for (const { key, begins } of THEMES) {
    for (let first = 0; first < 16; first += 1) {
      const four = Array.from({ length: 64 },
                              (_, at) => begins[(first * 16 + at) % 256]);
      const lowest = Math.min(...four.filter(Boolean).map((each) => each.note));
      const told = said(four.map((each) => each
        && [each.note - lowest, each.length]));
      assert.equal(seen.get(told) || key, key, `${key}, bar ${first}`);
      seen.set(told, key);
    }
  }
});

// and no composer is twice in a chapter
test('every level there is has a theme no other has', () => {
  assert.equal(LEVELS.length, 48);
  assert.deepEqual(Object.keys(CHOSEN).sort(),
                   LEVELS.map((level) => level.key).sort());
  assert.equal(new Set(LEVELS.map(({ key }) => themeOf(key).key)).size, 48);
  for (const chapter of new Set(LEVELS.map((level) => level.chapter))) {
    const composers = LEVELS.filter((level) => level.chapter === chapter)
      .map(({ key }) => themeOf(key).composer);
    assert.equal(new Set(composers).size, composers.length, chapter);
  }
});

test('the workshop keeps its eight composers', () => {
  assert.deepEqual(LEVELS.filter((level) => level.chapter === 'workshop')
    .map(({ key }) => themeOf(key).composer),
  ['Vivaldi', 'Bach', 'Tchaikovsky', 'Brahms', 'Mozart', 'Grieg', 'Rossini',
   'Beethoven']);
});

test('the readme names every work and whose it is', () => {
  const rows = text('README.md').split('\n')
    .filter((line) => line.startsWith('|'))
    .map((line) => line.replace(/^\|+|\|+$/g, '').split('|')
      .map((cell) => cell.trim()));
  const told = new Set(rows.map((row) => said(row)));
  const named = (theme) => `${theme.composer}, *${theme.work}*`;
  const of = (key) => named(themeOf(key));
  for (let number = 1; number <= 8; number += 1) {
    const row = [`basics-${number}`, `${number}`, `command-${number}`,
                 `hacker-${number}`].map(of);
    assert.ok(told.has(said([`${number}`, ...row])), said(row));
  }
  const free = LEVELS.filter((level) => level.chapter === 'freeplay')
    .map(({ key }) => of(key));
  for (let at = 0; at < 8; at += 1) {
    const row = [`${at + 1}`, free[at], `${at + 9}`, free[at + 8]];
    assert.ok(told.has(said(row)), said(row));
  }
  const cells = new Set(rows.flat());
  for (const theme of THEMES) assert.ok(cells.has(named(theme)), named(theme));
});

test('what is no level has no theme', () => {
  for (const key of ['shuffle', 'basics-9', 'constructor', '']) {
    assert.equal(themeOf(key), null, key);
  }
});

test('every theme is sixteen whole bars', () => {
  for (const theme of THEMES) {
    assert.deepEqual(theme.lead.map((bar) => bar.trim().split(/\s+/).length),
                     Array(16).fill(16), theme.work);
    assert.equal(theme.chords.length, 16);
    assert.equal(theme.harmony.length, 32);
    for (const part of ['bass', 'hat', 'clap']) {
      assert.equal(theme[part].length, 16);
    }
    assert.ok([0, 4].includes(theme.pickup));
    // and what is heard first is heard within a beat
    assert.ok([0, 1, 2, 3].some((at) =>
      theme.begins[(256 - theme.pickup + at) % 256]), theme.work);
  }
});

// the tune by those it lists, and what is under it by its chords, which are
// made of no others
test('a theme leaves the key only by its own strays', () => {
  const stray = [];
  for (const theme of THEMES) {
    const own = theme.strays.map((name) => numberOf(`${name}4`) % 12);
    const used = new Set();
    for (let at = 0; at < THEME * 3; at += 1) {
      for (const each of notesAt(at, { theme, playing: true,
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
  assert.deepEqual(stray, []);
});

/** How much of the time each pitch is sounding above the bass, over two
    minutes. */
function held(theme, how) {
  const on = new Map();
  const steps = 16 * 64;
  for (let step = 0; step < steps; step += 1) {
    for (const each of notesAt(step, { theme, ...how })) {
      if (['kick', 'hat', 'clap', 'drone', 'bass'].includes(each.part)) {
        continue;
      }
      if (!on.has(each.note)) on.set(each.note, new Set());
      for (let at = 0; at < each.length; at += 1) {
        on.get(each.note).add(step + at);
      }
    }
  }
  return [...on].map(([note, of]) => [note, of.size / steps]);
}

for (const how of HOW) {
  test(`no note of a theme is held too long or shrill: ${said(how)}`, () => {
    for (const theme of THEMES) {
      const notes = held(theme, how);
      assert.ok(notes.length, theme.work);
      for (const [note, share] of notes) {
        assert.ok(share <= 0.5 && note <= 91, said([theme.work, note, share]));
      }
    }
  });
}

// nor do the tune's own, whatever is under them
for (const playing of [false, true]) {
  test(`no eight bars of a theme follow themselves: ${
    playing ? 'turns playing' : 'none playing'}`, () => {
    const again = [];
    for (const theme of THEMES) {
      for (const only of [false, true]) {
        const bars = Array.from({ length: 112 }, (_, number) => said(
          Array.from({ length: 16 }, (_each, at) =>
            notesAt(number * 16 + at, { theme, playing })
              .filter((each) => !only || each.part === 'melody'))));
        for (let from = 0; from < 96; from += 1) {
          if (bars.slice(from, from + 8).join()
              === bars.slice(from + 8, from + 16).join()) {
            again.push([theme.work, only, from]);
          }
        }
      }
    }
    assert.deepEqual(again, []);
  });
}

test('a theme is thin until turns play and fuller with fighting', () => {
  for (const theme of THEMES) {
    const [sparse, playing, fighting] = HOW.map((how) => Array.from(
      { length: THEME }, (_, at) => notesAt(at, { theme, ...how })));
    const parts = (steps) => [...new Set(steps.flat()
      .map((each) => each.part))].sort();
    const gain = (steps) => steps.flat()
      .filter((each) => each.part === 'melody')
      .reduce((sum, each) => sum + each.gain, 0);
    // the line over the chords rests where a tune is on every step
    const line = theme.begins.every(Boolean) ? [] : ['pulse'];
    assert.deepEqual(parts(sparse), ['drone', 'melody', ...line]);
    assert.deepEqual(parts(playing),
                     ['bass', 'drone', 'kick', 'melody', ...line]);
    assert.deepEqual(parts(fighting).filter((part) =>
      !parts(playing).includes(part)), ['clap', 'hat', 'octave']);
    assert.ok(gain(sparse) > 0 && gain(playing) > 2 * gain(sparse), theme.work);
    assert.deepEqual(playing.flatMap((notes, at) =>
      (notes.some((each) => each.part === 'kick') ? [at] : [])),
    Array.from({ length: 64 }, (_, at) => at * 4));
  }
});

// any other voice whines when it is held for a bar
for (const how of HOW) {
  test(`the held chords are smooth and nothing else is: ${said(how)}`, () => {
    for (const theme of THEMES) {
      const notes = Array.from({ length: THEME },
                               (_, at) => notesAt(at, { theme, ...how })).flat();
      const voices = (drone) => [...new Set(notes
        .filter((each) => (each.part === 'drone') === drone)
        .map((each) => each.voice))];
      assert.deepEqual(voices(true), ['smooth']);
      assert.ok(voices(false).length && !voices(false).includes('smooth'));
    }
  });
}

test('the themes ask for nothing but the works', () => {
  const imports = (name) => source(name).match(/^import .*$/gm) || [];
  assert.deepEqual(imports('themes.js'), ["import { WORKS } from './works.js';"]);
  assert.deepEqual(imports('works.js'), []);
});

// the first note is within a beat of the first turn, nothing of what was played
// before goes on under it, and the kicks do not shift
test('a fight begun on any beat begins its theme', async () => {
  const track = await aSoundtrack();
  const wrong = [];
  // on each of nine beats for one theme with an upbeat and one without, and on
  // one of the nine for each of the others
  const some = [true, false].map((upbeat) => THEMES.find(
    (theme) => (theme.pickup > 0) === upbeat));
  const cases = THEMES.flatMap((theme, index) => (some.includes(theme)
    ? [0, 1, 2, 3, 4, 5, 6, 7, 8] : [index % 9]).map((late) => [theme, late]));
  for (const [theme, late] of cases) {
    // told of a moment before, or of most of a beat
    const notice = [100, 150, 350, 575][late % 4];
    rewind();
    track.wantMusic(theme.key);
    const first = 4000 + late * 500;
    for (; clock.at < 14000; clock.at += 25) {
      context.currentTime = clock.at / 1000;
      clock.look();
      if (clock.at === first - notice) track.turnsPlay(first);
      if (clock.at === first + 3000) track.turnsStop();
    }
    fadeOut(track);
    const heard = played.filter((each) => each.at < each.out.closed * 1000);
    const lead = heard.filter((each) => each.part === 'melody'
      && each.at >= first).map((each) => [each.at - first, each.note]);
    const from = THEME - theme.pickup;
    const start = Array.from({ length: 24 }, (_, at) => [at,
      theme.begins[(from + at) % THEME]]).filter(([, each]) => each)
      .flatMap(([at, { note }]) => [[at * 125, note], [at * 125, note]]);
    const same = said(lead.slice(0, start.length)) === said(start);
    const over = heard.some((each) => each.at < first && each.part !== 'kick'
      && each.at + each.length * 1000 > first + 1
      && each.out.closed * 1000 > first + 1);
    const kicks = [...new Set(played.filter((each) => each.part === 'kick')
      .map((each) => each.at))];
    const even = kicks[0] === first
      && kicks.every((at, index) => at === first + index * 500)
      && kicks[kicks.length - 1] < first + 3000 + 2000;
    if (!same || over || !even || start[0][0] >= 500) {
      wrong.push([theme.work, late, same, over, kicks, lead.slice(0, 6),
                  start.slice(0, 6)]);
    }
  }
  assert.deepEqual(wrong, []);
});

// over two hundred rounds, and with levels opened in between
test('the shuffle deals every theme before any again', () => {
  let seed = 7;
  const random = () => {
    seed = (seed * 48271) % 2147483647;
    return seed / 2147483647;
  };
  const all = THEMES.length;
  const deal = shuffle(random);
  const dealt = [];
  for (let at = 0; at < 200 * all; at += 1) {
    dealt.push(deal(dealt[at - 1] || null));
  }
  const rounds = Array.from({ length: 200 }, (_, round) =>
    dealt.slice(round * all, round * all + all));
  for (const round of rounds) assert.equal(new Set(round).size, all);
  assert.equal(new Set(rounds.map((round) =>
    round.map((each) => each.key).join())).size, 200);
  dealt.forEach((each, at) => assert.notEqual(each, dealt[at - 1]));
  const between = shuffle(random);
  let last = null;
  for (let at = 0; at < 8000; at += 1) {
    if (at % 3 === 0) last = THEMES[Math.floor(random() * all)];
    const next = between(last);
    assert.notEqual(next, last);
    last = next;
  }
});

// the shuffle's change as each ends, on the beat; a level's comes within a bar
// of the level being opened, and goes round for as long as it is up
test('which theme is played over five minutes', async () => {
  const track = await aSoundtrack();
  const until = (end, wanted) => {
    clock.marks.length = 0;
    for (; clock.at < end; clock.at += 25) {
      context.currentTime = clock.at / 1000;
      track.wantMusic(wanted);
      clock.look();
    }
    return clock.marks.filter(([name]) => name.startsWith('music:theme:'))
      .map(([name, at]) => [name.slice(12), Math.round(at)]);
  };
  const shuffled = until(300000, track.SHUFFLE);
  const level = until(400000, '6');
  fadeOut(track);
  assert.equal(shuffled.length, 10);
  assert.equal(new Set(shuffled.map(([key]) => key)).size, 10);
  shuffled.slice(1).forEach(([, at], before) =>
    assert.equal(at - shuffled[before][1], 32000));
  assert.deepEqual(level.map(([key]) => key), ['hall-of-the-mountain-king']);
  assert.ok(level[0][1] >= 300000 && level[0][1] <= 302200);
  assert.equal(level[0][1] % 500, shuffled[0][1] % 500);
});
