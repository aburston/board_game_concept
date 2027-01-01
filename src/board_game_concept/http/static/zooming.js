// Which part of a board is in view, and how two fingers and a drag change it.
//
// The board says what part a gesture asks for. What is kept of it is kept
// here, for every screen alike: a level keeps its own, which lasts through its
// fight, and the screens of a multiplayer game have one between them.

import { set, button, element } from './app.js';
import { isLarge, showPart, squaresOf, wholeOf, wholeSquares } from './board.js';

/**
 * The gestures `renderBoard` is given for one board. `part` answers the part
 * in view, or null for the whole, and `keep` is told the one that is to be.
 * `tell` is told in words what a pinch came to, and `moved` whenever the part
 * has moved without the screen being drawn.
 */
export function zoomGestures(board, { part, keep, tell, moved }) {
  const onPan = (to, done) => {
    if (!part()) return;
    keep(done ? wholeSquares(board, part()) : to);
    const drawn = document.querySelector('.board.pinching');
    if (drawn && part()) showPart(drawn, board, part());
    if (done) set({});
    else if (moved) moved();
  };
  const onPinch = (to, done) => {
    if (to && !part()) {
      keep({ x: 0, y: 0, size: wholeOf(board) });
      // owed until the fingers are lifted
      set({});
    }
    const zoomed = Boolean(part());
    onPan(to, done);
    if (done && zoomed && tell) tell(part() ? 'Zoomed in' : 'The whole board');
  };
  return { onPan, onPinch };
}

/** A part moved no more than brings a square into it. */
export function partWith(board, part, { x, y }) {
  const { wide, high } = squaresOf(board, part.size);
  const held = (from, at, size) => Math.min(Math.max(from, at - size + 1), at);
  return { ...part, x: held(part.x, x, wide), y: held(part.y, y, high) };
}

// --- the boards of a multiplayer game

// the game and seat looked at, and the part of its board in view
let looking = { key: null, part: null };
const keyOf = (game) => `${game.gameno}/${game.number}`;

const partOf = (game) => (looking.key === keyOf(game) ? looking.part : null);

/** What `renderBoard` is told so that a game's board can be zoomed in on. */
export function zoomable(game, board, moved) {
  if (!isLarge(board)) return {};
  return { zoom: partOf(game), ...zoomGestures(board, {
    part: () => partOf(game),
    keep: (part) => { looking = { key: keyOf(game), part }; },
    moved }) };
}

/** Bring a square into view, where only a part is. */
export function lookAt(game, board, square) {
  const part = partOf(game);
  if (part) looking = { ...looking, part: partWith(board, part, square) };
}

/** The way back to the whole board without two fingers, where a part of it is
    in view. */
export function zoomOut(game) {
  if (!partOf(game)) return [];
  return [element('p', { class: 'zoomed-out' },
    button('zoom-out', 'Whole board', () => {
      looking = { key: null, part: null };
      set({});
    }, { class: 'small', 'data-focus': 'whole-board' }))];
}
