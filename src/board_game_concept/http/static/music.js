// The music, as a plain function of a few things.
//
// It is counted in steps, four to a beat and sixteen to a bar. `notesAt` says
// what is begun on a step, from the step itself, the theme that is playing,
// which is one of `themes.js`, and whether turns are playing and there is
// fighting in them. That is all there is to know here: nothing of a record, of how long it
// is or of what is coming in it, so nothing in the music can give a fight's end
// away.

export const STEPS_A_BEAT = 4;
export const BAR = 16;

// the line over a chord, as which of its notes is on which step of a bar. It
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
 * What begins on a step of a theme, counted from where the theme began: notes
 * as `voices.js` sounds them, with the `part` each is of and its `length` in
 * steps. `playing` says whether turns are, and `fighting` whether there has
 * been any lately.
 *
 * The theme is always there: thin while turns are not playing, and in full
 * voice when they are. The kick falls on every beat, whatever the piece.
 */
export function notesAt(at, { theme, playing = false, fighting = false }) {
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
    // smooth, for the steps of the other voices whine under a note this long
    add('drone', 'smooth', root + 12, length, 0.17, { hold: 0.9 });
    add('drone', 'smooth', root + 19, length, 0.08, { hold: 0.9 });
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
