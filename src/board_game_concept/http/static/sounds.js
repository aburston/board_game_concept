// What each sound is, and which of them a turn has.
//
// A sound is rows of data, as a sprite is: each a voice, when it begins and
// how long it lasts in thousandths of a second, its note, and what it slides
// to. A note is a number, 69 being A above middle C. All of them are of A
// minor, so that none is out of tune with another or with the music.

export const SOUNDS = {
  // what is pressed
  press: [{ voice: 'pulse12', at: 0, for: 35, note: 88, gain: 0.16 }],
  choose: [{ voice: 'pulse25', at: 0, for: 40, note: 76, gain: 0.16 },
           { voice: 'pulse25', at: 45, for: 60, note: 81, gain: 0.16 }],
  lift: [{ voice: 'triangle', at: 0, for: 90, note: 57, to: 69, gain: 0.5 }],
  drop: [{ voice: 'triangle', at: 0, for: 90, note: 69, to: 52, gain: 0.55 },
         { voice: 'noise', at: 55, for: 30, note: 60, gain: 0.08 }],
  refused: [{ voice: 'pulse50', at: 0, for: 70, note: 45, gain: 0.2, hold: 0.6 },
            { voice: 'pulse50', at: 100, for: 110, note: 45, gain: 0.2,
              hold: 0.6 }],
  // what is fought
  strike: [{ voice: 'noise', at: 0, for: 60, note: 74, to: 62, gain: 0.34 },
           { voice: 'pulse12', at: 0, for: 55, note: 81, to: 57, gain: 0.26 }],
  explosion: [{ voice: 'noise', at: 0, for: 400, note: 60, to: 28, gain: 0.6,
                hold: 0.1 },
              { voice: 'triangle', at: 0, for: 300, note: 52, to: 26,
                gain: 0.8, hold: 0.1 }],
  flag: [{ voice: 'pulse25', at: 0, for: 130, note: 81, gain: 0.3, hold: 0.5 },
         { voice: 'pulse25', at: 120, for: 130, note: 76, gain: 0.3, hold: 0.5 },
         { voice: 'pulse25', at: 240, for: 130, note: 72, gain: 0.3, hold: 0.5 },
         { voice: 'pulse25', at: 360, for: 420, note: 69, to: 57, gain: 0.32,
           hold: 0.2 },
         { voice: 'noise', at: 360, for: 600, note: 50, to: 24, gain: 0.45 }],
  // how a fight ended
  won: [57, 64, 69, 72, 76, 81].map((note, index) => (
    { voice: 'pulse25', at: index * 90, for: index === 5 ? 700 : 110, note,
      gain: 0.26, hold: 0.5 })).concat([
    { voice: 'pulse12', at: 450, for: 700, note: 84, gain: 0.16, hold: 0.5 },
    { voice: 'triangle', at: 0, for: 440, note: 45, gain: 0.6, hold: 0.7 },
    { voice: 'triangle', at: 450, for: 800, note: 45, gain: 0.6, hold: 0.5 }]),
  lost: [69, 67, 64, 60, 57].map((note, index) => (
    { voice: 'pulse50', at: index * 170, for: index === 4 ? 800 : 180, note,
      gain: 0.2, hold: 0.4 })).concat([
    { voice: 'triangle', at: 0, for: 680, note: 45, to: 40, gain: 0.55,
      hold: 0.5 },
    { voice: 'triangle', at: 680, for: 800, note: 33, gain: 0.7, hold: 0.3 }]),
  drawn: [69, 76, 69, 64].map((note, index) => (
    { voice: 'pulse25', at: index * 160, for: index === 3 ? 600 : 160, note,
      gain: 0.22, hold: 0.4 })).concat([
    { voice: 'triangle', at: 0, for: 900, note: 45, gain: 0.55, hold: 0.4 }]),
  stalemate: [64, 62, 64, 62, 64].map((note, index) => (
    { voice: 'pulse12', at: index * 200, for: index === 4 ? 500 : 140, note,
      gain: 0.22, hold: 0.3 })).concat([
    { voice: 'triangle', at: 0, for: 1100, note: 40, gain: 0.5, hold: 0.4 }]),
};

// however many squares were fought on, more than this is only noise
const MOST = 4;
// and those there are begin a hair apart, to be heard as more than one
const APART = 15;

/**
 * The sounds of a turn's fighting: `[{name, after, shift}]`.
 *
 * `marks` is where it was fought, square by square, and `events` what it did.
 * A flag that fell comes first, then the squares where a unit fell, then the
 * others. Which pitch each has is its square's to say and not chance's, so a
 * turn sounds the same whenever it is heard.
 */
export function soundsOf(marks, events) {
  const squares = [...marks.values()].sort(
    (one, other) => one.y - other.y || one.x - other.x);
  const named = (name, which) => which.map(
    ({ x, y }) => ({ name, shift: ((x * 3 + y * 5) % 5) - 2 }));
  const flags = (events || []).filter((each) => each.kind === 'flag_fallen');
  return [
    ...(flags.length ? [{ name: 'flag', shift: 0 }] : []),
    ...named('explosion', squares.filter((mark) => mark.fallen.length)),
    ...named('strike', squares.filter((mark) => !mark.fallen.length)),
  ].slice(0, MOST).map((each, index) => ({ ...each, after: index * APART }));
}
