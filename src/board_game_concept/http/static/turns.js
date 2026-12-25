// Turns: asking for them, and showing them in the order they were asked for.
//
// A turn is read from the server each time it is shown, and answers do not
// come back in the order they were asked for. So every request is numbered
// and an answer is shown only while it is the last thing asked: a slow turn 5
// can never take the place of a turn 6 that is already on the screen.
//
// There are two ways to go through a record. A replay is driven by whoever
// watches it - forwards, backwards, to any turn - and keeps where it is in
// `state.replay`. A showing goes through once, from the first turn, at one
// pace and with nothing to be driven. Both go forward by `march`, which shows
// each turn on the beat and reads a few ahead, so that the pace does not
// depend on how long an answer takes.

import { state, set, say } from './app.js';
import { wantsStillness } from './board.js';
import { marksFrom } from './play.js';
import { play as playSound } from './sound.js';
import { soundsOf } from './sounds.js';
import { musicFrom, turnPlayed, turnsPlay, turnsStop } from './soundtrack.js';
import { BEAT, HALF, arrival, begin, dueAfter, halfFrom, isLed, timeOf } from './beat.js';

// --- the last thing asked for

let asked = 0;
let coming = null;   // the turn asked for that has not come, or null
let shown = 0;       // when the turn on the screen was, or should have been

/** When the turn on the screen was shown: what a slide into it began at. */
export const shownAt = () => shown;

/** Show nothing that has been asked for and has not come: the screen it was
    for is gone. */
export function forgetTurns() {
  asked += 1;
  coming = null;
}

/** The turn a replay is at: the one last asked for, come or not, or null. */
export const turnWanted = () => (coming === null ? state.replay.turn : coming);

// --- a turn is heard

/**
 * Sound what a turn fought, as its units arrive and it is marked.
 *
 * Only a turn come to from the one before it, by playing or by stepping, is
 * heard: this is called by what goes forward and never by a render, so a turn
 * drawn again is not heard again.
 */
function hear(record, from, length) {
  if (from === null || record.turn !== from + 1) return;
  const at = shown + (wantsStillness() ? 0 : length);
  for (const { name, after, shift } of soundsOf(marksFrom(record.events),
                                                record.events)) {
    playSound(name, { at: at + after, shift });
  }
}

// --- a replay
//
// The replay on the screen: the game it is of, the reader it is read through
// and the screen it was drawn on. The keyboard and the play timer outlive a
// render, and ask here what they are driving

let watched = null;

/** The screen being shown, as far as a replay cares which it is. */
function where() {
  return `${state.route.name}/${state.route.view || ''}`;
}

/** Say what is being replayed, or `null` for nothing. */
export function watchThrough(game, reader) {
  watched = game ? { game, reader, route: where() } : null;
}

/** The game being replayed on the screen that is up, or null. */
export function gameWatched() {
  return watched && where() === watched.route ? watched.game : null;
}

/** The reader the replay is read through, or null. */
export function readerWatched() {
  return watched && watched.reader;
}

/**
 * Read one turn of the record and show it, if nothing has been asked for
 * since.
 *
 * The board the replay draws is the record's, whole; `known` asks for the
 * board as an army knew it, and `seat` says whose army when the viewer has
 * none of its own. Nothing is kept but the one turn being shown: the record
 * is the server's, and a turn is cheap to read again. One `stepped` to is
 * heard, if it is the next.
 */
export async function showTurn(game, turn, stepped = false) {
  const replay = state.replay;
  const turns = replay.turns || [];
  if (!turns.length || !watched) return;
  const wanted = Math.min(Math.max(turn, turns[0]), turns[turns.length - 1]);
  const seat = replay.seat || null;
  const mine = ++asked;
  coming = wanted;
  try {
    const answer = await watched.reader.readTurn(wanted, replay.known, seat);
    if (mine !== asked) return;
    coming = null;
    const record = answer.turn;
    record.known = Boolean(replay.known);
    record.seat = seat;
    shown = performance.now();
    if (stepped) hear(record, state.replay.turn, HALF);
    set({ replay: { ...state.replay, turn: wanted, record },
          cursor: state.cursor });
  } catch (error) {
    if (mine !== asked) return;
    coming = null;
    say(error.message);
    set({ replay: { ...state.replay, playing: false } });
  }
}

export function stepTurn(game, by) {
  const replay = state.replay;
  const at = turnWanted();
  if (at === null) return;
  const turns = replay.turns || [];
  const next = at + by;
  if (next < turns[0] || next > turns[turns.length - 1]) {
    if (replay.playing) set({ replay: { ...replay, playing: false } });
    return;
  }
  showTurn(game, next, true);
}

// --- going forward on the beat

// how many turns are read before they are due: more where they are short
const AHEAD = 2;
const AHEAD_AT_SPEED = 4;
// and how long before its first beat the music is told, in milliseconds
const NOTICE = 100;

// the longest it is before a wait looks again at what it is waiting for, so
// that a change of speed is taken up on the next beat
const LOOK = 200;

const sleep = (time) => new Promise((wake) => {
  window.setTimeout(wake, Math.min(Math.max(time, 0), LOOK));
});

/** Until the page is one somebody can see. */
const seen = () => new Promise((wake) => {
  if (!document.hidden) { wake(); return; }
  document.addEventListener('visibilitychange', () => wake(seen()),
                            { once: true });
});

/**
 * Show turns one after another, each on its beat.
 *
 * `turns` are their numbers and `beats()` how long one is, asked again as each
 * is waited for. `read(turn)` promises one, `asking()` says in what way it is
 * asked for, and what was read ahead in another way is read again. A turn that
 * has not come when it is due is waited for with the one before it left up,
 * and is shown on the next beat: none is left out.
 *
 * The first is shown at once where nothing else keeps time and `at` is not
 * given, and otherwise on the first beat after `at`.
 *
 * The music is told that turns play, of each as it is shown, and that they no
 * longer do.
 *
 * Answers a function that stops it without a word to anybody.
 */
function march({ turns, beats, read, asking, at, show, done, failed }) {
  let over = false;
  let held = new Map();
  let way = asking();
  const stop = () => {
    if (over) return;
    over = true;
    turnsStop();
  };
  const ask = (index) => {
    if (asking() !== way) {
      held = new Map();
      way = asking();
    }
    if (index < turns.length && !held.has(index)) {
      const answer = read(turns[index]);
      // looked at when its turn comes, and not before
      answer.catch(() => {});
      held.set(index, answer);
    }
    return held.get(index);
  };
  /** Wait for the beat this turn is due on, and answer which it was. */
  const due = async (last) => {
    for (;;) {
      await seen();
      if (over) return null;
      const time = performance.now();
      let half;
      if (last !== null) half = dueAfter(last, beats(), time);
      // music needs a moment's notice, for what comes in on the first beat
      else if (isLed()) half = halfFrom(Math.max(at || 0, time + NOTICE), 2);
      else if (at !== undefined) half = halfFrom(Math.max(at, time), 2);
      else {
        begin(time);
        turnsPlay(time);
        return 0;
      }
      if (last === null) turnsPlay(timeOf(half));
      // the first beat is settled once: it is not put off by looking again
      if (last === null) {
        while (!over && performance.now() < timeOf(half) - 1) {
          await sleep(timeOf(half) - performance.now());
        }
        await seen();
        return half;
      }
      if (timeOf(half) <= time + 1) return half;
      await sleep(timeOf(half) - time);
    }
  };
  (async () => {
    let last = null;
    for (let index = 0; index < turns.length; index += 1) {
      let answer;
      for (;;) {
        const ahead = beats() < 1 ? AHEAD_AT_SPEED : AHEAD;
        for (let near = index; near <= index + ahead; near += 1) ask(near);
        const asked_ = way;
        try {
          answer = await ask(index);
        } catch (error) {
          if (over) return;
          stop();
          failed(error);
          return;
        }
        if (over) return;
        const half = await due(last);
        if (over) return;
        // asked for in another way since: it is read again, and is late
        if (asking() === asked_) {
          last = half;
          break;
        }
      }
      held.delete(index);
      shown = timeOf(last);
      turnPlayed(marksFrom(answer.turn.events).size > 0);
      show(answer.turn);
      if (over) return;
    }
    stop();
    done();
  })();
  return stop;
}

/** How many beats a turn is, at a speed in turns a second. */
export const beatsAt = (speed) => 1000 / (speed || 1) / BEAT;

let halt = () => {};

/**
 * Play the record on from the turn being shown, at the chosen speed, until
 * it is paused or runs out. A turn is as many beats as the speed makes it.
 */
export function play(game) {
  halt();
  const turns = state.replay.turns || [];
  const last = turns.length ? turns[turns.length - 1] : null;
  // playing from the end starts again from the beginning: a player who
  // presses play on the final turn wants to see the game, not nothing
  const at = turnWanted();
  const rest = turns.filter((turn) => at === last || turn > at);
  if (!watched || !rest.length) return;
  begin();
  // the melody is of the first turn the armies are on, wherever it is played
  // from. Without it there is only no melody
  const { reader } = watched;
  const opening = reader.readTurn(turns.find((turn) => turn > 0) || turns[0],
                                  false, null)
    .then((answer) => musicFrom(answer.turn.units), () => musicFrom([]));
  halt = march({
    turns: rest,
    // the first comes on the next beat, and not on this one
    at: performance.now() + 1,
    beats: () => beatsAt(state.replay.speed),
    read: async (turn) => {
      const answer = watched.reader.readTurn(turn, state.replay.known,
                                             state.replay.seat || null);
      await opening;
      return answer;
    },
    asking: () => `${Boolean(state.replay.known)}/${state.replay.seat || ''}`,
    show: (record) => {
      // it was stopped, or its screen is gone
      if (!state.replay.playing || !gameWatched()) {
        halt();
        return;
      }
      forgetTurns();
      record.known = Boolean(state.replay.known);
      record.seat = state.replay.seat || null;
      hear(record, state.replay.turn, arrival(beatsAt(state.replay.speed)));
      set({ replay: { ...state.replay, turn: record.turn, record },
            cursor: state.cursor });
    },
    done: () => set({ replay: { ...state.replay, playing: false } }),
    failed: (error) => {
      say(error.message);
      set({ replay: { ...state.replay, playing: false } });
    },
  });
  set({ replay: { ...state.replay, playing: true } });
}

export function pause() {
  halt();
  set({ replay: { ...state.replay, playing: false } });
}

// --- a showing

/**
 * Show a record once, each turn `beats` long, from its first turn to `until`.
 *
 * `show(record)` draws a turn, `done(skipped)` is told when the last has been
 * shown and `failed(error)` when one cannot be read.
 *
 * Answers `{skip, stop}`: `skip` goes to the last turn at once, `stop` ends
 * the showing without a word to anybody.
 */
export function showThrough({ read, turns, until, beats, show, done, failed }) {
  const all = turns.filter((turn) => turn <= until);
  let last = null;
  let stop = march({
    turns: all, asking: () => '', beats: () => beats, failed,
    read: async (turn) => {
      const answer = await read(turn);
      if (turn === all[0]) musicFrom(answer.turn.units);
      return answer;
    },
    show: (record) => {
      hear(record, last, arrival(beats));
      last = record.turn;
      show(record);
    },
    done: () => done(false),
  });
  let skipped = false;
  return {
    skip: () => {
      if (skipped) return;
      skipped = true;
      stop();
      let over = false;
      stop = () => { over = true; };
      read(all[all.length - 1]).then((answer) => {
        if (over) return;
        shown = performance.now();
        show(answer.turn);
        done(true);
      }, (error) => { if (!over) failed(error); });
    },
    stop: () => stop(),
  };
}
