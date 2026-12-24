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

// what the pulse goes round, a different one every three bars. Three and the
// four there are make twelve, which no eight bars go into
const ROUNDS = [
  [0, 12, 7, 12, 0, 12, 10, 12, 0, 12, 7, 12, 3, 12, 7, 12],
  [0, 7, 12, 15, 12, 7, 0, 7, 12, 15, 12, 7, 0, 7, 12, 10],
  [0, 12, 15, 12, 7, 12, 15, 12, 0, 12, 17, 12, 7, 12, 15, 12],
  [0, 0, 12, 7, 0, 0, 12, 10, 0, 0, 12, 7, 0, 12, 15, 19],
];
const BARS_EACH = 3;

/** How far open the filter is on a step, from 0 to 1 and back in 16 bars. */
export const openness = (step) => (
  1 - Math.cos((2 * Math.PI * step) / (BAR * 16))) / 2;

/**
 * What begins on a step: notes as `voices.js` sounds them, with the `part`
 * each is of and its `length` in steps.
 *
 * `tune` is a melody, or null; `playing` whether turns are, and `fighting`
 * whether there has been any lately.
 */
export function notesAt(step, { tune = null, playing = false,
                                fighting = false }) {
  const at = step % BAR;
  const bar = Math.floor(step / BAR);
  const beat = at % STEPS_A_BEAT;
  const notes = [];
  const add = (part, voice, note, length, gain, more) => notes.push(
    { part, voice, note, length, gain, ...more });

  if (at === 0) {
    add('drone', 'triangle', 45, BAR, 0.17, { hold: 0.9 });
    add('drone', 'triangle', 52, BAR, 0.08, { hold: 0.9 });
  }
  const round = ROUNDS[Math.floor(bar / BARS_EACH) % ROUNDS.length];
  add('pulse', at % 3 ? 'pulse25' : 'pulse12', 57 + round[at], 1.4,
      (beat === 0 ? 0.1 : 0.075) * (playing ? 1 : 0.75));
  if (!playing) return notes;

  if (beat === 0) {
    add('kick', 'triangle', 64, 1.3, 1, { to: 28, hold: 0.25 });
    add('kick', 'noise', 66, 0.2, 0.22);
  } else {
    // the bass is on whatever the melody begins this bar with
    const first = tune && tune.slice((bar % 2) * BAR, (bar % 2) * BAR + BAR)
      .find(Boolean);
    const root = first ? 33 + ((first.note - LOW) % 12) : 33;
    add('bass', 'pulse50', root + (beat === 3 ? 12 : 0), 0.9, 0.34,
        { hold: 0.4 });
  }
  const sung = tune && tune[step % tune.length];
  if (sung) {
    for (const detune of [-7, 7]) {
      add('melody', 'pulse25', sung.note + 12, 2.6, 0.16 * sung.gain,
          { detune, hold: 0.3 });
    }
  }
  if (fighting) {
    if (beat === 2) add('hat', 'noise', 93, 0.5, 0.16);
    if (at % 8 === 4) add('clap', 'noise', 76, 1.1, 0.24, { hold: 0.15 });
    if (tune) {
      const high = tune[(step * 2) % tune.length] || tune.find(Boolean);
      if (high && beat !== 0) add('arpeggio', 'pulse12', high.note + 24, 0.8,
                                  0.07);
    }
  }
  return notes;
}
