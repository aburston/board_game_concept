// The one place sound is made: whether it may be, how loud, and when.
//
// Nothing else asks any of that. `play` is given a name and a moment, and
// where there can be no sound, or none yet, or it is turned off, it does
// nothing. A browser lets a page make none until it has been pressed, and what
// is asked for before then is dropped and not kept for later.
//
// Moments are the page's, as `performance.now()` tells them, and a sound is
// placed so that it is heard at its moment and not merely begun then.

import { steady } from './beat.js';
import { SOUNDS } from './sounds.js';
import { sound, wayOut } from './voices.js';

const KEPT = 'board-game/sound';

// the volumes a browser that has not been told otherwise begins with
const FIRST = { effects: 0.5, music: 0.4, off: false };

// how loud each is with its slider all the way up. The music's notes are written
// quiet, and this brings them up to sit just under the blows of a fight
const FULL = { effects: 1, music: 1.8 };

// squared, so that the middle of a slider sounds like the middle
const gainOf = (kind) => FULL[kind] * volumes[kind] ** 2;

const Context = window.AudioContext || window.webkitAudioContext;

let context = null;
let out = null;
let broken = !Context;
// how far the page's clock is from the audio's, and who wants to be told
let apart = null;
let told = { up: () => {}, sounded: () => {} };
// until when a press may still be bringing the sound up
let starting = 0;

function read() {
  try {
    const kept = JSON.parse(window.localStorage.getItem(KEPT)) || {};
    return Object.fromEntries(Object.entries(FIRST).map(([key, first]) => [
      key, typeof kept[key] === typeof first ? kept[key] : first]));
  } catch {
    return { ...FIRST };
  }
}

/** The volumes, each from 0 to 1, and whether all sound is `off`. */
export const volumes = read();

/** Whether this browser can make sound at all. */
export const canSound = () => !broken;

function level() {
  if (!context) return;
  const at = context.currentTime;
  out.master.gain.setTargetAtTime(volumes.off ? 0 : 1, at, 0.008);
  for (const [kind, into] of Object.entries(out.into)) {
    into.gain.setTargetAtTime(gainOf(kind), at, 0.015);
  }
}

/** Change a volume or turn sound off or on, and have the browser keep it. */
export function setVolumes(changes) {
  Object.assign(volumes, changes);
  level();
  try {
    window.localStorage.setItem(KEPT, JSON.stringify(volumes));
  } catch {
    // a browser that keeps nothing holds it for as long as the page is open
  }
}

/** Bring the sound up: called as something is pressed, and only then. */
export function start() {
  if (broken || document.hidden) return;
  try {
    if (!context) {
      context = new Context({ latencyHint: 'interactive' });
      out = wayOut(context, Object.keys(FIRST).filter((key) => key !== 'off'));
      out.master.gain.value = volumes.off ? 0 : 1;
      for (const [kind, into] of Object.entries(out.into)) {
        into.gain.value = gainOf(kind);
      }
    }
    if (context.state !== 'running') {
      starting = performance.now() + 300;
      context.resume().catch(() => {});
    }
    // what is resumed is running only once this has said so
    context.onstatechange = () => {
      if (context.state === 'running') told.up();
    };
  } catch {
    broken = true;
    context = null;
  }
}

const running = () => context && (context.state === 'running'
  || performance.now() < starting);

/** What the music needs of here: the context and the places it goes into. */
export const audio = () => context && { context, into: out.into };

/** Be told when the sound comes `up`, and of whatever is `sounded` and when. */
export function whenSounded(listener) { told = listener; }

/** What to add to the audio's time to have the page's, in milliseconds. */
function between() {
  if (!apart) apart = steady();
  const at = context.getOutputTimestamp && context.getOutputTimestamp();
  if (at && at.performanceTime > 0 && at.contextTime > 0) {
    return apart(at.performanceTime - at.contextTime * 1000);
  }
  const late = context.outputLatency || context.baseLatency || 0;
  return apart(performance.now() + (late - context.currentTime) * 1000);
}

/** When, in the audio's own seconds, is what is heard at a moment. */
export const audioTime = (moment) => (moment - between()) / 1000;

/** And at which moment something the audio is to play is heard. */
export const pageTime = (time) => time * 1000 + between();

/** Sound something by its name, now or at a moment to come. */
export function play(name, { at = performance.now(), shift = 0 } = {}) {
  if (!running() || volumes.off) return;
  const time = Math.max(audioTime(at), context.currentTime);
  try {
    for (const each of SOUNDS[name]) {
      sound(context, out.into.effects, time + each.at / 1000, {
        ...each, length: each.for / 1000, note: each.note + shift,
        to: each.to === undefined ? undefined : each.to + shift });
    }
  } catch {
    broken = true;
    return;
  }
  told.sounded(name, time);
  // what was sounded and when, for whoever looks: the browser's own record
  performance.mark(`sound:${name}`, { startTime: at });
}

document.addEventListener('visibilitychange', () => {
  if (!context) return;
  if (document.hidden) context.suspend().catch(() => {});
  else context.resume().catch(() => {});
});
