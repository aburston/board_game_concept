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
// pace and with nothing to be driven; it reads a few turns ahead, so that its
// pace does not depend on how long an answer takes.

import { state, set, say } from './app.js';

// --- the last thing asked for

let asked = 0;
let coming = null;   // the turn asked for that has not come, or null

/** Show nothing that has been asked for and has not come: the screen it was
    for is gone. */
export function forgetTurns() {
  asked += 1;
  coming = null;
}

/** The turn a replay is at: the one last asked for, come or not, or null. */
export const turnWanted = () => (coming === null ? state.replay.turn : coming);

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
 * is the server's, and a turn is cheap to read again.
 */
export async function showTurn(game, turn) {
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
  showTurn(game, next);
}

/**
 * Play the record on from the turn being shown, at the chosen speed, until
 * it is paused or runs out. One timer, re-armed after each turn is drawn, so
 * a slow read never piles turns up.
 */
export function play(game) {
  const replay = state.replay;
  const turns = replay.turns || [];
  const last = turns.length ? turns[turns.length - 1] : null;
  // playing from the end starts again from the beginning: a player who
  // presses play on the final turn wants to see the game, not nothing
  const at = turnWanted();
  const from = at === last ? turns[0] : at;
  set({ replay: { ...replay, playing: true } });
  const again = () => {
    window.clearTimeout(play._timer);
    play._timer = window.setTimeout(tick, 1000 / (state.replay.speed || 1));
  };
  const tick = async () => {
    const now = state.replay;
    if (!now.playing || !gameWatched()) return;
    const turnsNow = now.turns || [];
    const end = turnsNow[turnsNow.length - 1];
    if (now.turn >= end) {
      set({ replay: { ...now, playing: false } });
      return;
    }
    await showTurn(game, now.turn + 1);
    again();
  };
  window.clearTimeout(play._timer);
  if (from !== replay.turn) showTurn(game, from).then(again);
  else again();
}

export function pause() {
  window.clearTimeout(play._timer);
  set({ replay: { ...state.replay, playing: false } });
}

// --- a showing

// how many turns a showing reads before they are due
const AHEAD = 4;

/**
 * Show a record once, a turn to a beat, from its first turn to `until`.
 *
 * `show(record)` draws a turn, `done()` is told when the last has been shown
 * and `failed(error)` when one cannot be read. A turn that has not come when
 * it is due is waited for, with the one before it left on the screen, and the
 * beat is counted from when it is shown: none is left out.
 *
 * Answers `{skip, stop}`: `skip` goes to the last turn at once, `stop` ends
 * the showing without a word to anybody.
 */
export function showThrough({ read, turns, until, beat, show, done, failed }) {
  const all = turns.filter((turn) => turn <= until);
  const held = new Map();
  let over = false;
  let timer = null;
  const ask = (at) => {
    if (at < all.length && !held.has(at)) {
      const answer = read(all[at]);
      // looked at when its turn comes, and not before
      answer.catch(() => {});
      held.set(at, answer);
    }
    return held.get(at);
  };
  const end = (tell, what) => {
    if (over) return;
    over = true;
    window.clearTimeout(timer);
    tell(what);
  };
  const go = async (at) => {
    for (let near = at; near <= at + AHEAD; near += 1) ask(near);
    let record;
    try {
      record = (await ask(at)).turn;
    } catch (error) {
      end(failed, error);
      return;
    }
    if (over || at < reached) return;
    held.delete(at - 1);
    show(record);
    if (at === all.length - 1) end(done);
    else timer = window.setTimeout(() => go(at + 1), beat);
  };
  // the turn the showing has got to: one before it is not shown after a skip
  let reached = 0;
  go(0);
  return {
    skip: () => {
      window.clearTimeout(timer);
      reached = all.length - 1;
      if (!over) go(reached);
    },
    stop: () => {
      over = true;
      window.clearTimeout(timer);
    },
  };
}
