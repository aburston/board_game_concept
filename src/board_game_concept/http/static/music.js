// The music, as a plain function of a few things.
//
// It is counted in steps, four to a beat and sixteen to a bar. `notesAt` says
// what is begun on a step, from the step itself, the melody of the fight, and
// whether turns are playing and there is fighting in them. That is all there
// is to know here: nothing of a record, of how long it is or of what is coming
// in it, so nothing in the music can give a fight's end away.
//
// All of it is in A minor, as the sounds of `sounds.js` are.

export const STEPS_A_BEAT = 4;
export const BAR = 16;

// the notes of a melody, five to an octave: A, C, D, E and G
const SCALE = [0, 3, 5, 7, 10];
const DEGREES = SCALE.length * 2;
const LOW = 57;

// a melody is sixteen places over two bars
const PLACES = 16;
const PLACE = 2;

const pitchOf = (degree) => LOW + SCALE[degree % SCALE.length]
  + 12 * Math.floor(degree / SCALE.length);

/**
 * The melody of a fight, from where the armies stand as it begins.
 *
 * Every unit gives a note: its square says when, and its square and its
 * statistics which. All their squares together then say on which place the
 * melody begins and how high it lies, so that one unit moved by one square is
 * heard whatever the others do. Two at one place make it louder.
 *
 * Answers a list as long as two bars, each `{note, gain}` or null.
 */
export function melody(units) {
  const standing = units
    .filter((unit) => unit.x !== null && unit.x !== undefined
      && unit.y !== null && unit.y !== undefined)
    .sort((one, other) => one.player - other.player || one.y - other.y
      || one.x - other.x);
  const places = Array(PLACES).fill(null);
  const give = (place, degree, gain) => {
    const at = place % PLACES;
    if (places[at]) places[at].gain = Math.min(places[at].gain + 0.15, 1);
    else places[at] = { degree, gain };
  };
  let whole = 0;
  for (const { x, y, player, attack, health, energy } of standing) {
    whole += x + y * 10;
    const built = (Number(attack) || 0) * 3 + (Number(health) || 0)
      + (Number(energy) || 0) * 7;
    give(x * 2 + y * 5 + player * 3, built + x + y, 0.7);
  }
  // a few notes are laid over themselves, higher, to make a line of them
  if (standing.length < 5) {
    for (const shift of [3, 6, 11]) {
      places.map((each, at) => [each, at]).filter(([each]) => each
        && !each.laid).forEach(([each, at]) => {
        if (places[(at + shift) % PLACES]) return;
        places[(at + shift) % PLACES] = {
          degree: each.degree + shift, gain: 0.5, laid: true };
      });
    }
  }
  const turned = whole % PLACES;
  const raised = Math.floor(whole / PLACES) % 7;
  return Array.from({ length: PLACES * PLACE }, (_, step) => {
    if (step % PLACE) return null;
    const each = places[(step / PLACE + turned) % PLACES];
    return each && { note: pitchOf((each.degree + raised) % DEGREES),
                     gain: each.gain };
  });
}

// what the music goes round, two bars of each: A minor, F, C and G. Each is
// the root of its bass and the notes its line is made of, from low to high
const CHORDS = [
  { root: 33, tones: [57, 60, 64, 69, 72] },
  { root: 29, tones: [53, 57, 60, 65, 69] },
  { root: 36, tones: [55, 60, 64, 67, 72] },
  { root: 31, tones: [55, 59, 62, 67, 71] },
];
const BARS_A_CHORD = 2;

// the line over them, as which of those notes is on which step of a bar. It
// has more rests than notes and never stays on one: a note that is always
// there is heard as a whine, however quiet it is. Three bars of each make
// twelve, which no eight bars go into
const _ = null;
const ROUNDS = [
  [0, _, _, 2, _, _, 3, _, 4, _, _, 3, _, _, 2, _],
  [0, _, 2, _, _, 3, _, _, 1, _, _, 4, _, 3, _, _],
  [1, _, _, 2, _, _, 4, _, 3, _, _, _, 2, _, 0, _],
  [0, _, _, 1, _, _, 3, _, _, _, 4, _, 2, _, _, _],
];
const BARS_EACH = 3;

/** How far open the filter is on a step, from 0 to 1 and back in 16 bars. */
export const openness = (step) => (
  1 - Math.cos((2 * Math.PI * step) / (BAR * 16))) / 2;

// how long a theme is, in steps, and no higher than this is it doubled
export const THEME = BAR * 16;
const HIGHEST = 91;

/** The five notes a chord's line is made of, the lowest from F3 up. */
function tonesOf(chord) {
  const tones = [];
  for (let note = 53; tones.length < 5; note += 1) {
    if (chord.tones.includes(note % 12)) tones.push(note);
  }
  return tones;
}

/**
 * What begins on a step of a theme, counted from where the theme began.
 *
 * The theme is always there: thin while turns are not playing, and in full
 * voice when they are. The kick falls on every beat, whatever the piece.
 */
function themed(at, { theme, playing = false, fighting = false }) {
  // a theme with an upbeat begins in its own last bar
  const step = at + THEME - theme.pickup;
  const place = step % THEME;
  const inBar = step % BAR;
  const half = BAR / 2;
  const beat = step % STEPS_A_BEAT;
  const [chord, before] = [place, place - inBar % half - 1].map((each) => (
    theme.harmony[Math.floor(((each + THEME) % THEME) / half)]));
  // from 29 up, so that no bass is too low for a small speaker
  const root = 29 + ((chord.root + 12 - 5) % 12);
  const notes = [];
  const add = (part, voice, note, length, gain, more) => notes.push(
    { part, voice, note, length, gain, ...more });

  // a chord is struck with each bar, where it changes and where one begins
  if (at === 0 || inBar === 0 || (inBar === half && chord !== before
      && chord.root !== before.root)) {
    const next = theme.harmony[Math.floor(place / half) + 1];
    const length = inBar < half && next && next.root !== chord.root
      ? half - inBar : BAR - inBar;
    add('drone', 'triangle', root + 12, length, 0.17, { hold: 0.9 });
    add('drone', 'triangle', root + 19, length, 0.08, { hold: 0.9 });
  }
  const sung = theme.begins[place];
  const tone = ROUNDS[Math.floor(step / BAR / BARS_EACH) % ROUNDS.length][inBar];
  if (tone !== null && !sung) {
    add('pulse', 'pulse50', tonesOf(chord)[tone], 2, playing ? 0.04 : 0.03);
  }
  if (sung) {
    // a long note is held and a short one struck
    const hold = sung.length > 3 ? 0.5 : 0.25;
    const said = beat === 0 ? 1 : 0.85;
    // a moment longer than it is written, for a note dies away before its end
    const length = sung.length + 0.5;
    if (!playing) {
      add('melody', 'pulse25', sung.note, length, 0.075 * said, { hold });
    } else {
      for (const detune of [-5, 5]) {
        add('melody', 'pulse25', sung.note, length, 0.1 * said,
            { detune, hold });
      }
    }
  }
  if (!playing) return notes;

  if (beat === 0) {
    add('kick', 'triangle', 64, 1.3, 1, { to: 28, hold: 0.25 });
    add('kick', 'noise', 66, 0.2, 0.22);
  }
  const stroke = theme.bass[inBar];
  if (stroke !== '.') {
    add('bass', 'pulse50', root + (stroke === 'o' ? 12 : 0), 0.9, 0.32,
        { hold: 0.4 });
  }
  if (fighting) {
    if (theme.hat[inBar] === 'x') add('hat', 'noise', 93, 0.5, 0.16);
    if (theme.clap[inBar] === 'x') {
      add('clap', 'noise', 76, 1.1, 0.24, { hold: 0.15 });
    }
    // the theme again an octave up
    if (sung && sung.note + 12 <= HIGHEST) {
      add('octave', 'pulse50', sung.note + 12, Math.min(sung.length, 2), 0.035);
    }
  }
  return notes;
}

/**
 * What begins on a step: notes as `voices.js` sounds them, with the `part`
 * each is of and its `length` in steps.
 *
 * `tune` is a melody, or null; `playing` whether turns are, and `fighting`
 * whether there has been any lately. With a `theme` of `themes.js` in place of
 * a melody, the step is counted from where the theme began.
 */
export function notesAt(step, { theme = null, tune = null, playing = false,
                                fighting = false }) {
  if (theme) return themed(step, { theme, playing, fighting });
  const at = step % BAR;
  const bar = Math.floor(step / BAR);
  const beat = at % STEPS_A_BEAT;
  const notes = [];
  const add = (part, voice, note, length, gain, more) => notes.push(
    { part, voice, note, length, gain, ...more });

  const chord = CHORDS[Math.floor(bar / BARS_A_CHORD) % CHORDS.length];
  if (at === 0) {
    add('drone', 'triangle', chord.root + 12, BAR, 0.17, { hold: 0.9 });
    add('drone', 'triangle', chord.root + 19, BAR, 0.08, { hold: 0.9 });
  }
  const tone = ROUNDS[Math.floor(bar / BARS_EACH) % ROUNDS.length][at];
  if (tone !== null) {
    add('pulse', 'pulse50', chord.tones[tone], 2.4,
        (at === 0 ? 0.075 : 0.055) * (playing ? 1 : 0.85));
  }
  if (!playing) return notes;

  if (beat === 0) {
    add('kick', 'triangle', 64, 1.3, 1, { to: 28, hold: 0.25 });
    add('kick', 'noise', 66, 0.2, 0.22);
  } else {
    add('bass', 'pulse50', chord.root + (beat === 3 ? 12 : 0), 0.9, 0.34,
        { hold: 0.4 });
  }
  const sung = tune && tune[step % tune.length];
  if (sung) {
    // what is on a beat is said, and what is between them only touched on
    const said = beat === 0 ? 1 : 0.65;
    for (const detune of [-5, 5]) {
      add('melody', 'pulse25', sung.note, 3, 0.11 * sung.gain * said,
          { detune, hold: 0.1 });
    }
  }
  if (fighting) {
    if (beat === 2) add('hat', 'noise', 93, 0.5, 0.16);
    if (at % 8 === 4) add('clap', 'noise', 76, 1.1, 0.24, { hold: 0.15 });
    // the melody again, higher and three steps behind it
    const after = tune && tune[(step + tune.length - 3) % tune.length];
    if (after) add('arpeggio', 'pulse50', after.note + 12, 1.2, 0.035);
  }
  return notes;
}
