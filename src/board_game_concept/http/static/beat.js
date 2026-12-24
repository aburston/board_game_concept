// The beat: when turns are shown.
//
// Beats are counted from one origin and never timed one from another, so that
// a turn shown a little late takes nothing from the turns after it. They are
// counted in halves, since at the fastest speed a turn is half a beat long.
//
// All times here are the page's, as `performance.now()` tells them. Something
// that keeps better time than the page does - the music - may lead, and then
// the origin is moved to where it says a beat falls.

/** Beats to the minute: the one number the game's pace is set by. */
export const TEMPO = 120;

/** How long a beat is, and half of one, in milliseconds. */
export const BEAT = 60000 / TEMPO;
export const HALF = BEAT / 2;

// how late a turn may be and still be on its beat: a slow draw, not a wait
const LATE = 50;

const now = () => performance.now();

let origin = 0;
let led = false;

/** When a half beat falls. */
export const timeOf = (half) => origin + half * HALF;

/** The first half beat from a time on, counting by `step`. */
export function halfFrom(time, step = 1) {
  // a hair early is on it: the arithmetic of a beat is not exact
  return Math.ceil(((time - origin) / HALF - 1e-6) / step) * step;
}

/** Begin to count here, unless something else is keeping time. */
export function begin(at = now()) {
  if (!led) origin = at;
}

export const isLed = () => led;

/**
 * Take the beat from something else: `at` is when one of its beats falls.
 *
 * The count goes on as near as it can to where it was, so that a turn waiting
 * for a beat waits for the same one.
 */
export function lead(at) {
  led = true;
  const nearest = Math.round((at - origin) / BEAT) * 2;
  origin = at - nearest * HALF;
}

/** Keep time by the page again, from the last beat that was heard. */
export function unled() { led = false; }

/**
 * How far one clock is from another, from readings that each are a little out.
 *
 * Answers a function that takes a reading and gives the distance to go by: it
 * leans towards each reading and no more, unless the clocks have come apart,
 * as when one of them was stopped.
 */
export function steady() {
  let held = null;
  return (reading) => {
    held = held === null || Math.abs(reading - held) > 60 ? reading
      : held + (reading - held) * 0.05;
    return held;
  };
}

/**
 * The half beat a turn is due at: `beats` after the one the last was shown at,
 * or if that has gone by, the next there is. Whole beats only, unless a turn
 * is shorter than one.
 *
 * The next is as good a little late as the first was. Whoever waits for it
 * wakes just after it, and would otherwise be sent on to the one after that,
 * and from there to the next, for ever.
 */
export function dueAfter(last, beats, at = now()) {
  const step = beats < 1 ? 1 : 2;
  const due = Math.ceil((last + beats * 2) / step) * step;
  return at <= timeOf(due) + LATE ? due : halfFrom(at - LATE, step);
}

/** How long units take to arrive, where a turn is `beats` long. */
export const arrival = (beats) => Math.min(HALF, (beats * BEAT) / 2);
