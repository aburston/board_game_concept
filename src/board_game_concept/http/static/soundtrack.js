// The music being played: the audio's clock, what is told to it, and the way
// out it has of its own.
//
// While it plays it keeps the time. Its notes are placed on the audio's clock
// a little ahead, and `beat.js` is told when each beat will be heard, so that
// turns are shown to what is heard. It goes on through a fight, before it and
// after it, and is never begun again in between.
//
// It is told of a turn as that turn is shown and never before, though later
// ones may have been read by then.

import { BEAT, halfFrom, lead, timeOf, unled } from './beat.js';
import { BAR, STEPS_A_BEAT, THEME, notesAt, openness } from './music.js';
import { audio, audioTime, pageTime, volumes, whenSounded } from './sound.js';
import { shuffle, themeOf } from './themes.js';
import { sound } from './voices.js';

/** What a screen has that is no one level's: any of the themes, by chance. */
export const SHUFFLE = 'shuffle';

// a step, in the audio's seconds
const STEP = BEAT / STEPS_A_BEAT / 1000;
// how far ahead notes are placed, and how often it is looked to
const AHEAD = 0.12;
const LOOK = 25;
const FADE = 1.5;
// how long the audio's clock is watched before it is said to stand still
const WATCH = 200;
// how many turns there has been fighting for after the last with any
const LINGERS = 4;

let wanted = null;      // what music the screen that is up has, or null
let way = null;         // the nodes it goes out by, made once for a context
let zero = null;        // when step 0 was, in the audio's seconds, or null
let next = 0;           // the first step not yet placed
let timer = null;
let leaves = null;      // when it will have faded, or null

const deal = shuffle();
let chosen = null;      // what the theme that is playing was chosen for
let theme = null;       // the theme that is playing
let began = 0;          // the step it began on
// from which step a theme is to begin and whether it is another, or null
let changes = null;
// from which step turns play and there is fighting, and until which
const never = () => ({ from: Infinity, until: Infinity });
let turns = never();
let blows = never();
let since = Infinity;   // turns shown since the last that was fought in

const within = (span, step) => step >= span.from && step < span.until;
const stepTime = (step) => zero + step * STEP;
/** The next bar to begin, as the theme that is playing counts them. */
function nextBar() {
  const first = began + theme.pickup;
  return first + Math.ceil((next - first) / BAR) * BAR;
}

function wayFor(context, into) {
  if (way && way.context === context) return way;
  const gain = () => context.createGain();
  // everything but the drums goes by the pump, which dips at every kick, and
  // the pulse and the melody by the filter first
  way = { context, fade: gain(), duck: gain(), pump: gain(), drums: gain(),
          filter: context.createBiquadFilter() };
  way.filter.type = 'lowpass';
  // enough to be heard moving, and not enough to whistle
  way.filter.Q.value = 2;
  way.filter.connect(way.pump);
  way.pump.connect(way.duck);
  way.drums.connect(way.duck);
  way.duck.connect(way.fade);
  way.fade.connect(into.music);
  way.fade.gain.value = 0;
  freshVoices(0);
  return way;
}

/**
 * From `time` on, what is played by the theme goes out by nodes of its own,
 * and those of the theme before are closed: a note held over from it would be
 * heard against the new one.
 */
function freshVoices(time) {
  const { context, voices, old } = way;
  if (old) for (const each of Object.values(old)) each.disconnect();
  if (voices) {
    for (const each of Object.values(voices)) {
      each.gain.setTargetAtTime(0, time, 0.004);
    }
  }
  way.old = voices;
  way.voices = { filter: context.createGain(), pump: context.createGain() };
  way.voices.filter.connect(way.filter);
  way.voices.pump.connect(way.pump);
}

const BY = { kick: 'drums', hat: 'drums', clap: 'drums', pulse: 'filter',
             melody: 'filter', octave: 'filter', drone: 'pump',
             bass: 'pump' };

/** Place the notes of a step, or those of it that `wants` says. */
function place(step, how, wants = () => true) {
  const { context } = way;
  const time = Math.max(stepTime(step), context.currentTime);
  way.filter.frequency.setTargetAtTime(
    350 * 2 ** (openness(step) * 2.4), time, STEP);
  if (volumes.off || !volumes.music) return;
  for (const each of notesAt(step - began, how)) {
    if (!wants(each)) continue;
    sound(context, way.voices[BY[each.part]] || way.drums, time,
          { ...each, length: each.length * STEP });
    if (each.part === 'kick' && each.voice === 'triangle') {
      way.pump.gain.cancelScheduledValues(time);
      way.pump.gain.setValueAtTime(0.3, time);
      way.pump.gain.linearRampToValueAtTime(1, time + STEP * 3);
      performance.mark('music:kick', { startTime: pageTime(time) });
    }
  }
}

const knownAt = (step) => ({ theme, playing: within(turns, step),
                             fighting: within(blows, step) });

// where the two clocks were when last looked at, and whether the audio's went
// on between then and the time before
let clocks = null;

/**
 * Whether the audio's clock is going. It can say that it runs and stand still,
 * where a device has gone or a machine is too busy, and turns that waited for
 * a beat of it would then wait for ever.
 */
function goes(context) {
  const page = performance.now();
  const time = context.currentTime * 1000;
  const gone = clocks ? page - clocks.page : Infinity;
  if (gone > 5 * WATCH) clocks = { page, time, going: true };
  else if (gone >= WATCH) {
    clocks = { page, time, going: time - clocks.time > gone / 2 };
  }
  return clocks.going;
}

function stop() {
  window.clearInterval(timer);
  timer = null;
  zero = null;
  leaves = null;
  clocks = null;
  chosen = null;
  turns = never();
  blows = never();
  unled();
}

function look() {
  const { context } = audio() || {};
  if (!context || context.state !== 'running' || !goes(context)) {
    // it is held where it is, and the page keeps the time meanwhile
    unled();
    return;
  }
  if (leaves !== null && context.currentTime > leaves) {
    stop();
    return;
  }
  lead(pageTime(zero));
  // whatever kept this from being looked to, what is past is left out
  const late = Math.ceil((context.currentTime - zero) / STEP);
  next = Math.max(next, late);
  while (stepTime(next) < context.currentTime + AHEAD) {
    if (isOver(next)) startTheme(next, !changes || changes.another);
    place(next, knownAt(next));
    next += 1;
  }
}

/**
 * Whether another theme is due on a step: one was asked for, or a shuffled one
 * has ended. A level's goes round. It begins on a beat, though the music was
 * not looked to in time and has left some steps out.
 */
const isOver = (step) => step % STEPS_A_BEAT === 0 && (changes === null
  ? chosen === SHUFFLE && step - began >= THEME : step >= changes.from);

/** Play from the first note: another theme, or the same one again. */
function startTheme(step, another) {
  if (another) {
    theme = chosen === SHUFFLE ? deal(theme) : themeOf(chosen);
  }
  began = step;
  changes = null;
  const time = Math.max(stepTime(step), way.context.currentTime);
  freshVoices(time);
  performance.mark(`music:theme:${theme.key}`, { startTime: pageTime(time) });
}

/** Begin on the beat the turns are being shown on, if any are. */
function begin() {
  const { context, into } = audio();
  wayFor(context, into);
  zero = audioTime(timeOf(halfFrom(performance.now() + 200, 2)));
  next = 0;
  startTheme(0, true);
  since = Infinity;
  timer = window.setInterval(look, LOOK);
  look();
}

function fadeTo(value, seconds) {
  const { currentTime } = way.context;
  const { gain } = way.fade;
  gain.cancelScheduledValues(currentTime);
  gain.setTargetAtTime(value, currentTime, seconds / 4);
}

/**
 * Say what music the screen that is up has: the key of a level, `SHUFFLE`, or
 * null for none. A level that has no theme is given the shuffle. Asked at every
 * draw, and where nothing has changed nothing is done.
 */
export function wantMusic(which) {
  wanted = which === null || themeOf(which) ? which : SHUFFLE;
  const { context } = audio() || {};
  if (!context || context.state !== 'running') return;
  if (wanted === null) {
    if (timer !== null && leaves === null) {
      leaves = context.currentTime + FADE;
      fadeTo(0, FADE);
    }
    return;
  }
  if (timer === null) {
    chosen = wanted;
    begin();
    fadeTo(1, 0.8);
    return;
  }
  if (leaves !== null) {
    leaves = null;
    fadeTo(1, 0.8);
  }
  if (chosen !== wanted) {
    chosen = wanted;
    changes = { from: nextBar(), another: true };
  }
}

/** The audio has come up, or come back: play if it is wanted. */
whenSounded({
  up: () => wantMusic(wanted),
  // room is made for what matters more
  sounded: (name, time) => {
    const [to, length] = { explosion: [0.55, 0.35], flag: [0.3, 0.9],
                           won: [0.2, 1.6], lost: [0.2, 1.9],
                           drawn: [0.2, 1.6], stalemate: [0.2, 1.6] }[name]
      || [1, 0];
    if (!length || timer === null) return;
    const { gain } = way.duck;
    gain.cancelScheduledValues(time);
    gain.setTargetAtTime(to, time, 0.01);
    gain.setTargetAtTime(1, time + length, 0.15);
  },
});

// --- what it is told of the turns

/** Turns will play, the first shown at this moment. */
export function turnsPlay(at) {
  if (timer === null) return;
  const from = Math.max(Math.round((audioTime(at) - zero) / STEP), 0);
  // still playing out the bar of the last, its drums only go on
  const already = turns;
  turns = { from, until: Infinity };
  since = Infinity;
  blows = never();
  // from its first note. It is told of a beat or so before, and what is until
  // then goes on as it was
  const another = Boolean(changes && changes.another);
  if (from > next) {
    changes = { from, another };
    return;
  }
  // or of a moment before, and some of it is placed: that went out by the nodes
  // that are closed here
  startTheme(from, another);
  for (let step = from; step < next; step += 1) {
    const drummed = within(already, step);
    place(step, knownAt(step),
          ({ part }) => !drummed || BY[part] !== 'drums');
  }
}

/** A turn is shown, with fighting in it or none. */
export function turnPlayed(fought) {
  if (timer === null) return;
  since = fought ? 0 : since + 1;
  if (fought && !within(blows, next)) blows = { from: next, until: Infinity };
  else if (since >= LINGERS && blows.until === Infinity) {
    blows.until = nextBar();
  }
}

/** Turns play no more: what came in with them leaves as the bar ends. */
export function turnsStop() {
  if (timer === null || turns.until !== Infinity) return;
  turns.until = nextBar();
  blows.until = Math.min(blows.until, turns.until);
}
