// The board: one <svg>, squares drawn once, a <g> per unit positioned by
// transform.
//
// The page is drawn anew for every turn, so no element is there before and
// after a unit moves. What is remembered is the slide: where each unit stood
// on the turn before, and when this one was shown. Each new element is
// animated from the one square to the other, and a board drawn again on the
// way goes on from where the slide had got to. `prefers-reduced-motion` turns
// it off. It is what makes a turn visible rather than only its result.
//
// This file draws what the view gives it and never decides what to conceal.
// A seat's published view already holds only what that seat may see, and a
// turn of the record is drawn whole for everybody because `visibility` grants
// the whole board once a game is finished - so everything here has already
// been filtered where it is decided, and a board that tried to be clever
// about hiding would be a second opinion on a question that already has an
// answer.
//
// Nothing here orders anything. A player gives no orders - every move is a
// controller's, running its type's program - so a click on a unit chooses it
// and nothing more, and the box, the double-click and the arrow that an order
// used to be drawn with are gone with the orders.

import { HALF } from './beat.js';
import { drawOnBoard } from './blocks.js';
import { play } from './sound.js';
import { MARKS, drawNumber, drawPicture, drawSprite } from './sprites.js';

const NS = 'http://www.w3.org/2000/svg';

const SQUARE = 44;
const PAD = 6;

// how a unit's square is laid out, in the board's own units from the square's
// corner. Everything but the frame keeps between 4 and 41, and the frame keeps
// inside its own square, so there is always a gap between two neighbours.
// Where the blocks go is `blocks.js`'s to say
const UNIT = {
  frame: { edge: 1.4, line: 1.3 },
  number: { x: 4, y: 4, pixel: 1.5 },
  flag: { x: 4, y: 14, pixel: 1.25 },
  sprite: { x: 10, y: 4.5, pixel: 2 },
  corner: 4.6,
  // over the sprite's lower edge, clear of the health beneath it
  fight: { y: 13.8, height: 8.2, pixel: 1 },
};

// how far the pointer travels before a click becomes a drag. Without it every
// tap on a unit is a one-pixel drag, and choosing a unit - the thing done
// most often - stops working. In pixels on the glass and not in the board's
// own units, which are smaller on it the more squares there are; a finger is
// less steady than a mouse
const DRAG_THRESHOLD = { touch: 8, other: 4 };

// what a square of an army's map is drawn with when the map is all the army
// knows of it, as `service/replay.py` writes them
const UNKNOWN_SYMBOL = '?';
const ENEMY_SYMBOL = 'E';

/**
 * Which of a sprite's two pictures a turn is drawn with.
 *
 * The turn's parity and nothing else, so a turn looks the same reached from
 * either side and a board nobody is stepping is still. The first throughout
 * for a reader who asks for reduced motion.
 */
export function frameFor(turn, still) {
  return still ? 0 : Math.abs(Number(turn) || 0) % 2;
}

export function wantsStillness() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

// --- a slide into a turn

// the turn last drawn: of which record it is, where its units stand, and the
// slide into it, or null where they were placed at once
let drawn = null;

/**
 * How the units come into the turn being drawn: `{from, began, length}`, or
 * null where they are placed at once.
 *
 * Only a turn next to the one last drawn of the same record is slid into: a
 * unit does not cross a board it was never seen to cross.
 */
function slideInto(units, { record, turn, began, arrival }) {
  if (record === undefined || record === null) {
    drawn = null;
    return null;
  }
  if (!drawn || drawn.record !== record || drawn.turn !== turn) {
    const near = drawn && drawn.record === record
      && Math.abs(drawn.turn - turn) === 1 && !wantsStillness();
    drawn = {
      record, turn,
      places: new Map(units.map((unit) => [
        `${unit.player}/${unit.name}`, [unit.x, unit.y]])),
      slide: near ? { from: drawn.places, began,
                      length: arrival === undefined ? HALF : arrival } : null,
    };
  }
  return drawn.slide;
}

/** Set a board that is on the page going, from where its slide has got to. */
function setSliding(root, slide) {
  const gone = performance.now() - slide.began;
  if (!root.isConnected || gone >= slide.length) {
    root.classList.remove('arriving');
    return;
  }
  for (const group of root.querySelectorAll('.unit')) {
    const from = slide.from.get(group.dataset.key);
    const to = [Number(group.dataset.x), Number(group.dataset.y)];
    if (!from || (from[0] === to[0] && from[1] === to[1])) continue;
    const at_ = ([x, y]) => ({ transform:
      `translate(${PAD + x * SQUARE}px, ${PAD + y * SQUARE}px)` });
    // it gathers speed, so that it is seen to arrive
    const moving = group.animate([at_(from), at_(to)], {
      duration: slide.length, easing: 'cubic-bezier(0.4, 0, 0.8, 0.7)' });
    moving.currentTime = Math.max(gone, 0);
  }
  window.setTimeout(() => root.classList.remove('arriving'),
                    slide.length - gone);
}

function svg(tag, attributes) {
  const node = document.createElementNS(NS, tag);
  for (const [name, value] of Object.entries(attributes || {})) {
    if (value === null || value === undefined) continue;
    node.setAttribute(name, String(value));
  }
  return node;
}

export function emptySymbol(board) {
  // the glyph an empty square is drawn with is the domain's to choose, so it
  // is asked for rather than assumed here. The scan is the fallback for a
  // view drawn before the field existed - and it is only a fallback because
  // it guesses a flag's glyph on a board whose first square holds one
  if (board.empty) return board.empty;
  for (const row of board.rows) {
    for (const cell of row) if (cell) return cell;
  }
  return ' ';
}

// --- part of the board
//
// A large board can be looked at 8 by 8 squares at a time. What is in view is
// a smaller `viewBox`, so a pointer still says which square it is on, and the
// rest is clipped, so nothing out of view can be pressed.

/** How many squares of a board are in view, either way, when it is zoomed. */
export const ZOOMED = 8;

/** Whether a board is large enough to be zoomed in on. */
export const isLarge = (board) => board.size_x > ZOOMED || board.size_y > ZOOMED;

/** The part of a board around a square: its top left square, on the board, and
    how many squares it is the longer way of it. */
export function partAround(board, x, y, size = ZOOMED) {
  const { wide, high } = squaresOf(board, size);
  return withinBoard(board, x - wide / 2, y - high / 2, size);
}

function withinBoard(board, x, y, size) {
  const { wide, high } = squaresOf(board, size);
  const held = (at_, most) => Math.min(Math.max(at_, 0), Math.max(most, 0));
  return { x: held(x, board.size_x - wide), y: held(y, board.size_y - high),
           size };
}

/** The size of a part that is the whole board. */
export const wholeOf = (board) => Math.max(board.size_x, board.size_y);

/** How many squares a part is either way: as many as its size the longer way
    of the board and in proportion the other, so that it has the board's shape
    and takes the same room on the page. */
export function squaresOf(board, size) {
  const some = size / wholeOf(board);
  return { wide: board.size_x * some, high: board.size_y * some };
}

/** A part that settles on whole squares, or null if it is the whole board. */
export function wholeSquares(board, part) {
  const size = Math.round(part.size);
  return size >= wholeOf(board) ? null
    : withinBoard(board, Math.round(part.x), Math.round(part.y), size);
}

/** Bring part of a board that is drawn into view, and clip it to that. */
export function showPart(root, board, { x, y, size }) {
  const [left, top] = [x * SQUARE, y * SQUARE];
  const { wide, high } = squaresOf(board, size);
  const [width, height] = [wide * SQUARE, high * SQUARE];
  if (!root.querySelector('.part')) clipToPart(root);
  root.setAttribute('viewBox',
                    `${left} ${top} ${width + PAD * 2} ${height + PAD * 2}`);
  const clip = root.querySelector('.part rect');
  clip.setAttribute('x', left + PAD);
  clip.setAttribute('y', top + PAD);
  clip.setAttribute('width', width);
  clip.setAttribute('height', height);
}

function clipToPart(root) {
  const clip = svg('clipPath', { id: 'part-in-view', class: 'part' });
  clip.append(svg('rect', {}));
  const all = svg('g', { 'clip-path': 'url(#part-in-view)' });
  all.append(...root.childNodes);
  root.append(clip, all);
}

// --- zooming with two fingers

// where each finger that came down on a board is, by its pointer
const fingers = new Map();

/** Know where a finger is until it is lifted. Heard on the window and before
    anything else, whatever becomes of the board it came down on. */
function followFinger(event) {
  const id = event.pointerId;
  fingers.set(id, { x: event.clientX, y: event.clientY, target: event.target });
  const follow = (to) => {
    // a cancel said by `letGoOf` is no finger lifted
    if (to.pointerId !== id || !to.isTrusted) return;
    if (to.type === 'pointermove') {
      Object.assign(fingers.get(id), { x: to.clientX, y: to.clientY });
      return;
    }
    fingers.delete(id);
    for (const type of ['pointermove', 'pointerup', 'pointercancel']) {
      window.removeEventListener(type, follow, { capture: true });
    }
  };
  for (const type of ['pointermove', 'pointerup', 'pointercancel']) {
    window.addEventListener(type, follow, { capture: true });
  }
}

/** End what one finger had begun, a unit picked up or a board dragged, as if
    it had been called away: a second finger says it meant neither. */
function letGoOf(id, { target }) {
  (target.isConnected ? target : window).dispatchEvent(
    new PointerEvent('pointercancel', { pointerId: id, pointerType: 'touch',
                                        bubbles: true }));
}

/** How far apart two fingers are, and the middle between them. */
function spread([one, other]) {
  return { apart: Math.max(Math.hypot(one.x - other.x, one.y - other.y), 1),
           x: (one.x + other.x) / 2, y: (one.y + other.y) / 2 };
}

/**
 * Let two fingers zoom in and out and move the board at once, from the whole
 * of it to ZOOMED squares. What is between them stays between them.
 */
function zoomByPinch(root, board, settings) {
  root.addEventListener('touchmove', (event) => {
    if (event.touches.length > 1 && event.cancelable) event.preventDefault();
  }, { passive: false });
  root.addEventListener('pointerdown', (event) => {
    if (event.pointerType !== 'touch') return;
    followFinger(event);
    if (fingers.size < 2) return;
    event.stopImmediatePropagation();
    if (fingers.size > 2) return;

    // where the board is on the glass, which a change of part leaves alone
    const view = root.viewBox.baseVal;
    const { a: scale, e: right, f: down } = root.getScreenCTM();
    const [left, top] = [right + scale * view.x, down + scale * view.y];
    const glass = scale * view.width;
    const size = (Math.max(view.width, view.height) - PAD * 2) / SQUARE;
    const ids = [...fingers.keys()];
    const began = spread([...fingers.values()]);
    const held = { x: ((began.x - right) / scale - PAD) / SQUARE,
                   y: ((began.y - down) / scale - PAD) / SQUARE };
    letGoOf(ids[0], fingers.get(ids[0]));

    const move = (to) => {
      if (!ids.includes(to.pointerId)) return;
      const now = spread(ids.map((id) => fingers.get(id)));
      const shown = Math.min(Math.max((size * began.apart) / now.apart, ZOOMED),
                             wholeOf(board));
      const by = glass / (squaresOf(board, shown).wide * SQUARE + PAD * 2);
      settings.onPinch(withinBoard(
        board, held.x - ((now.x - left) / by - PAD) / SQUARE,
        held.y - ((now.y - top) / by - PAD) / SQUARE, shown), false);
    };
    const end = (to) => {
      if (!ids.includes(to.pointerId) || !to.isTrusted) return;
      window.removeEventListener('pointermove', move, { capture: true });
      window.removeEventListener('pointerup', end, { capture: true });
      window.removeEventListener('pointercancel', end, { capture: true });
      swallowClick();
      settings.onPinch(null, true);
    };
    window.addEventListener('pointermove', move, { capture: true });
    window.addEventListener('pointerup', end, { capture: true });
    window.addEventListener('pointercancel', end, { capture: true });
  }, { capture: true });
}

/**
 * Let the part in view follow a drag. Heard on the window, and told to the
 * screen rather than written here: a fight being shown draws the board anew
 * every turn, with a finger still down on the one before.
 */
function makePannable(root, board, settings) {
  // the browser is not to make a flick of it, which would be stopped by the
  // next tap and take that tap for itself
  root.addEventListener('touchmove', (event) => {
    if (event.cancelable) event.preventDefault();
  }, { passive: false });
  root.addEventListener('pointerdown', (event) => {
    if (event.button || !event.isPrimary) return;
    const from = settings.zoom;
    const glass = [event.clientX, event.clientY];
    const { a: scale } = root.getScreenCTM();
    let moved = false;
    const move = (to) => {
      if (to.pointerId !== event.pointerId) return;
      const [dx, dy] = [to.clientX - glass[0], to.clientY - glass[1]];
      if (!moved && Math.hypot(dx, dy)
        < (DRAG_THRESHOLD[to.pointerType] || DRAG_THRESHOLD.other)) return;
      moved = true;
      settings.onPan(withinBoard(board, from.x - dx / scale / SQUARE,
                                 from.y - dy / scale / SQUARE, from.size),
                     false);
    };
    const end = (to) => {
      if (to.pointerId !== event.pointerId) return;
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', end);
      window.removeEventListener('pointercancel', end);
      if (!moved) return;
      if (to.type === 'pointerup') swallowClick();
      settings.onPan(null, true);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', end);
    window.addEventListener('pointercancel', end);
  });
}

/** Show the part of the board a press would zoom in on, and choose it. No
    press means anything else while this is being chosen. */
function aimAt(root, board, settings) {
  const side = ZOOMED * SQUARE;
  const frame = svg('rect', { class: 'aim', width: side, height: side });
  const show = ({ x, y }) => {
    frame.setAttribute('x', PAD + x * SQUARE);
    frame.setAttribute('y', PAD + y * SQUARE);
  };
  const partAt = (event) => {
    const here = at(root, event);
    return partAround(board, Math.floor((here.x - PAD) / SQUARE),
                      Math.floor((here.y - PAD) / SQUARE));
  };
  show(settings.aim);
  root.append(frame);
  const follow = (event) => {
    event.stopPropagation();
    const part = partAt(event);
    show(part);
    settings.onAim(part, false);
  };
  root.addEventListener('pointerdown', follow, { capture: true });
  root.addEventListener('pointermove', follow, { capture: true });
  root.addEventListener('pointerup', (event) => {
    event.stopPropagation();
    swallowClick();
    settings.onAim(partAt(event), true);
  }, { capture: true });
}

/**
 * The whole board in small, with a mark for each unit and a frame around the
 * part in view. `onPress` is told the square that was pressed.
 */
export function renderSmallMap(board, units, zoom, mine, onPress) {
  const { wide, high } = squaresOf(board, zoom.size);
  const root = svg('svg', { class: 'small-map', 'aria-hidden': 'true',
                            viewBox: `0 0 ${board.size_x} ${board.size_y}` });
  root.append(svg('rect', { class: 'ground', width: board.size_x,
                            height: board.size_y }));
  for (const unit of units) {
    if (unit.x === null || unit.y === null) continue;
    root.append(svg('rect', { class: unit.player === mine ? 'mine' : 'theirs',
                              x: unit.x - 0.25, y: unit.y - 0.25,
                              width: 1.5, height: 1.5 }));
  }
  root.append(svg('rect', { class: 'part-shown', x: zoom.x, y: zoom.y,
                            width: wide, height: high }));
  root.addEventListener('click', (event) => {
    const here = at(root, event);
    onPress(Math.floor(here.x), Math.floor(here.y));
  });
  return root;
}

/**
 * Draw a board.
 *
 * `options` carries what the screen knows and the board does not: whose seat
 * this is, which unit is chosen, where the keyboard cursor is, and what to do
 * when a square or a unit is chosen. `known` is the board as an army knew it,
 * drawn over the squares: unknown squares and remembered enemies, from the
 * record's map. For a turn of a record, `record` is anything that stands for
 * which record it is, `began` when the turn was shown, and `arrival` how long
 * its units take to come. `zoom` is the part in view, its top left square and
 * its size, where it is not the whole, and `aim` the part a press would show.
 * `sees` is a unit whose sight is to be marked, `{x, y, sight}`, and `healed`
 * the keys of the units a flag healed on the turn. A flag with a `supply` is
 * drawn with what it heals, and with `stopped` where it could not.
 * `onPinch` is told the part two fingers bring into view, and when they let go.
 */
export function renderBoard(board, units, options) {
  const settings = options || {};
  const mine = settings.mine;
  const selected = new Set(settings.selected || []);
  const slide = slideInto(units, settings);
  const width = board.size_x * SQUARE + PAD * 2;
  const height = board.size_y * SQUARE + PAD * 2;

  const root = svg('svg', {
    // a watching session owns none of the units, so "yours and theirs" says
    // nothing to it and every unit was drawn as an enemy. It is told to
    // colour by player instead
    class: 'board' + (settings.watching ? ' watching' : '')
      + (settings.known ? ' known' : '')
      // what was fought is marked once the units are there
      + (slide ? ' arriving' : '')
      + (settings.zoom ? ' zoomed' : '') + (settings.aim ? ' aiming' : '')
      + (settings.onFinger ? ' choosing' : '')
      + (settings.onPinch ? ' pinching' : ''),
    viewBox: `0 0 ${width} ${height}`,
    width,
    height,
    role: 'grid',
    'aria-label': `board, ${board.size_x} by ${board.size_y}`,
  });

  const empty = emptySymbol(board);
  const marks = settings.marks || new Map();
  const flags = (settings.flags || []).filter(
    (flag) => flag.standing && flag.x !== null && flag.y !== null);
  const known = settings.known || null;
  const squares = svg('g', { class: 'squares' });
  for (let y = 0; y < board.size_y; y += 1) {
    for (let x = 0; x < board.size_x; x += 1) {
      const knowledge = known ? knownAt(known, x, y) : null;
      const rect = svg('rect', {
        class: 'square'
          + (isOutOfPlay(settings, y) ? ' out-of-play' : '')
          + (knowledge === 'unknown' ? ' unknown' : '')
          + (knowledge === 'enemy' ? ' remembered' : ''),
        x: PAD + x * SQUARE,
        y: PAD + y * SQUARE,
        width: SQUARE,
        height: SQUARE,
        rx: 3,
      });
      rect.dataset.x = x;
      rect.dataset.y = y;
      if ((settings.onSquare && !isOutOfPlay(settings, y))
          || settings.everySquare) {
        rect.addEventListener('click', (event) => {
          event.stopPropagation();
          settings.onSquare(x, y, event);
        });
        rect.style.cursor = 'pointer';
      }
      if (marks.has(`${x},${y}`)) rect.classList.add('fought');
      squares.append(rect);
      const title = svg('title', {});
      const taken = unitAt(units, x, y);
      title.textContent = (knowledge === 'unknown' && !taken
        ? `(${x}, ${y}) unknown to this army`
        : describeSquare(board, units, x, y, empty)
          + describeKnowledge(knowledge, known, x, y))
        + describeFight(marks.get(`${x},${y}`))
        + (settings.hint ? '. Arrow keys move about the board' : '');
      rect.append(title);
      if (knowledge === 'unknown' && !taken && !flags.some(
        (flag) => flag.x === x && flag.y === y)) {
        // said by a mark as well as by a colour
        const mark = svg('text', {
          class: 'unknown-mark', x: PAD + (x + 0.5) * SQUARE,
          y: PAD + y * SQUARE + SQUARE / 2 + 5, 'font-size': 14,
          'text-anchor': 'middle', 'aria-hidden': 'true' });
        mark.textContent = UNKNOWN_SYMBOL;
        squares.append(mark);
      }
    }
  }
  root.append(squares);

  // what an army remembered of a square it is not standing on: an enemy met
  // there, with the turn it was met. Drawn as a glyph on the square rather
  // than as a unit, because it is a memory and not a sighting
  if (known) {
    for (const [x, y, turn, attack, health] of known.enemies || []) {
      // on the turn it is fought over, what the fight did is drawn there
      if (marks.has(`${x},${y}`)) continue;
      // and an enemy in sight is drawn itself, and is no memory yet
      if (units.some((unit) => unit.x === x && unit.y === y)) continue;
      const group = svg('g', {
        class: 'remembered-enemy',
        transform: `translate(${PAD + x * SQUARE}, ${PAD + y * SQUARE})`,
      });
      const glyph = svg('text', {
        x: SQUARE / 2, y: SQUARE / 2 + 5, 'font-size': 14,
        'text-anchor': 'middle',
      });
      glyph.textContent = ENEMY_SYMBOL;
      group.append(glyph);
      const when = svg('text', {
        class: 'met', x: SQUARE - 4, y: SQUARE - 4, 'font-size': 9,
        'text-anchor': 'end',
      });
      when.textContent = `t${turn}`;
      group.append(when);
      const title = svg('title', {});
      title.textContent = `an enemy met here on turn ${turn}: attack `
        + `${attack}, health ${health} as it was then`;
      group.append(title);
      root.append(group);
    }
  }

  // every flag this seat cannot see the carrier of, on the square it stands
  // on: a flag's square is the one thing shown without contact, and what
  // stands there is not part of it - so this draws a flag, large and with no
  // frame, and never a unit. One whose carrier is drawn goes with the carrier
  for (const flag of flags) {
    if (unitAt(units, flag.x, flag.y)) continue;
    const group = svg('g', {
      class: `flag ${flag.player === mine ? 'mine' : 'theirs'}`
        + ` player-${flag.player}`,
      transform: placeOf(flag.x, flag.y),
    });
    group.append(drawPicture(MARKS.flag, 16, 13, 3, 'standard'));
    if (settings.showPlayers) group.append(playerNumber(flag.player).group);
    const title = svg('title', {});
    title.textContent = flag.player === mine
      ? `your flag, at (${flag.x}, ${flag.y})`
      : `player ${flag.player}'s flag, at (${flag.x}, ${flag.y}). `
        + 'Destroy what carries it and they are out of the game';
    group.append(title);
    // it lies over its square, which is what a press on it means
    if (settings.onSquare && settings.everySquare) {
      group.style.cursor = 'pointer';
      group.addEventListener('click', (event) => {
        event.stopPropagation();
        settings.onSquare(flag.x, flag.y, event);
      });
    }
    root.append(group);
  }

  for (const flag of flags) {
    if (flag.supply !== null && flag.supply !== undefined) {
      root.append(drawHealing(board, flag));
    }
  }

  const frame = frameFor(settings.turn, wantsStillness());
  for (const unit of units) {
    if (unit.x === null || unit.y === null) continue;
    const own = unit.player === mine;
    const group = svg('g', {
      class: `unit ${own ? 'mine' : 'theirs'} player-${unit.player}`
        + (unit.pending ? ' pending' : ''),
      transform: placeOf(unit.x, unit.y),
    });
    // a unit is known from one turn to the next by its key, which is how it
    // is slid from where it was to where it is
    group.dataset.key = `${unit.player}/${unit.name}`;
    // where it stands, said rather than left to be read back out of the
    // transform. The squares under it carry theirs for the same reason
    group.dataset.x = unit.x;
    group.dataset.y = unit.y;
    // an invisible target covering the square. A finger is about as wide as
    // one: what somebody aims at is the square and not the picture on it
    group.append(svg('rect', {
      class: 'hit',
      x: 0, y: 0, width: SQUARE, height: SQUARE,
      fill: 'transparent',
    }));
    const carried = unit.flag || flags.some(
      (flag) => flag.player === unit.player
        && flag.x === unit.x && flag.y === unit.y);
    const isChosen = selected.has(`${unit.player}/${unit.name}`)
      || (own && selected.has(unit.name));
    drawUnit(group, unit, {
      frame, carried, isChosen, showPlayers: settings.showPlayers,
    });
    // a click on a unit chooses it: on the deploy board it is this seat's
    // own and is taken back, and on the replay board it is any unit and its
    // trace is shown. The screen decides which; the board only says which
    // unit was clicked
    if (settings.onUnit && (own || settings.anyUnit)) {
      group.style.cursor = 'pointer';
      group.addEventListener('click', (event) => {
        event.stopPropagation();
        settings.onUnit(unit, event);
      });
    } else if (settings.onSquare) {
      // a unit that is not this seat's own is standing on a square, and the
      // square is what a click on it means. Its own drawing covers the
      // square completely, so without this such a unit swallowed every click
      group.style.cursor = 'pointer';
      group.addEventListener('click', (event) => {
        event.stopPropagation();
        settings.onSquare(unit.x, unit.y, event);
      });
    }
    // and picked up and put down, which is what a person does to a board.
    // Where the drop leads - a square to deploy on, or a refusal - is the
    // screen's to decide, exactly as `onUnit` is. Offered only where the
    // screen offers it, which is the deploy board and nowhere else
    if (settings.onDrop && own) {
      makeDraggable(root, board, group, unit, settings);
    }
    // what a person gets for hovering: everything the unit is, and how to
    // read more of it
    const title = svg('title', {});
    title.textContent = describeUnit(unit, own, settings.hint)
      + describeFight(marks.get(`${unit.x},${unit.y}`));
    group.append(title);

    root.append(group);
  }

  // where the turn was fought, over the units, because the square says it and
  // one of them may be standing on it. Nothing here takes a click: what is
  // under it is what was aimed at, and says the fight in words
  for (const mark of marks.values()) {
    root.append(drawFight(mark, Boolean(unitAt(units, mark.x, mark.y))));
  }

  for (const unit of units) {
    if (unit.x === null || !(settings.healed || new Set()).has(
      `${unit.player}/${unit.name}`)) continue;
    const group = svg('g', { class: 'healed',
                             transform: placeOf(unit.x, unit.y) });
    group.append(svg('rect', { class: 'plate', x: SQUARE - 14, y: 2,
                               width: 11, height: 10 }),
                 drawPicture(MARKS.healed, SQUARE - 13, 3, 1.3, 'heart'));
    root.append(group);
  }

  if (settings.sees) {
    const { x, y, sight } = settings.sees;
    root.append(svg('rect', { class: 'sees', ...areaOf(board, x, y, sight) }));
  }

  // the cursor: an outline outside a unit's frame and thicker than one, so it
  // is not mistaken for it and does not depend on colour to be seen
  if (settings.cursor) {
    root.append(svg('rect', {
      class: 'cursor',
      x: PAD + settings.cursor.x * SQUARE,
      y: PAD + settings.cursor.y * SQUARE,
      width: SQUARE,
      height: SQUARE,
    }));
  }
  // heard first: a second finger is the start of a pinch and of nothing else
  if (settings.onPinch) zoomByPinch(root, board, settings);
  if (settings.onFinger) chooseByFinger(root, board, units, settings);
  if (settings.zoom) {
    showPart(root, board, settings.zoom);
    if (settings.onPan) makePannable(root, board, settings);
  }
  if (settings.aim) aimAt(root, board, settings);
  // once it is on the page, and before it is painted
  if (slide) queueMicrotask(() => setSliding(root, slide));
  return root;
}

/** Every square of the board within so many of one, as a rectangle. */
function areaOf(board, x, y, reach) {
  const [left, top] = [Math.max(0, x - reach), Math.max(0, y - reach)];
  const [right, bottom] = [Math.min(board.size_x, x + reach + 1),
                           Math.min(board.size_y, y + reach + 1)];
  return { x: PAD + left * SQUARE, y: PAD + top * SQUARE,
           width: (right - left) * SQUARE, height: (bottom - top) * SQUARE };
}

// how far a flag heals, as `HEAL_REACH` of the server's board has it
const HEALS = 2;

/** The squares a flag heals, with what it has left to heal with in a corner
    and a cross beside that where it could not. */
function drawHealing(board, flag) {
  const area = areaOf(board, flag.x, flag.y, HEALS);
  const said = `${flag.supply}${flag.stopped ? '×' : ''}`;
  const group = svg('g', { class: `heals${flag.stopped ? ' stopped' : ''}` });
  const wide = 14 + said.length * 7;
  const text = svg('text', { x: area.x + 13, y: area.y + 11 });
  text.textContent = said;
  group.append(svg('rect', { class: 'area', ...area }),
    svg('rect', { class: 'plate', x: area.x + 1, y: area.y + 1,
                  width: wide, height: 13 }),
    drawPicture(MARKS.healed, area.x + 3, area.y + 4, 1.2, 'heart'), text);
  return group;
}

function placeOf(x, y) {
  return `translate(${PAD + x * SQUARE}, ${PAD + y * SQUARE})`;
}

function unitAt(units, x, y) {
  return units.find((unit) => unit.x === x && unit.y === y);
}

/**
 * Everything a unit is drawn as, in its own square.
 *
 * The frame says whose it is and nothing else here does: a sprite is in its
 * own colours whoever holds it, and the blocks are in their statistic's.
 */
function drawUnit(group, unit, how) {
  const { edge, line } = UNIT.frame;
  group.append(svg('rect', {
    class: 'frame',
    x: edge + line / 2,
    y: edge + line / 2,
    width: SQUARE - 2 * edge - line,
    height: SQUARE - 2 * edge - line,
    'stroke-width': line,
  }));
  if (how.isChosen) {
    const near = edge;
    const far = SQUARE - edge;
    const leg = UNIT.corner;
    group.append(svg('path', {
      class: 'selected',
      d: `M${near} ${near}h${leg}l${-leg} ${leg}z`
        + `M${far} ${near}v${leg}l${-leg} ${-leg}z`
        + `M${far} ${far}h${-leg}l${leg} ${-leg}z`
        + `M${near} ${far}v${-leg}l${leg} ${leg}z`,
    }));
  }
  const { sprite, flag } = UNIT;
  group.append(drawSprite(unit.sprite, how.frame,
                          sprite.x, sprite.y, sprite.pixel));
  drawLabel(group, unit, how.showPlayers);
  if (how.carried) {
    group.append(drawPicture(MARKS.flag, flag.x, flag.y, flag.pixel,
                             'standard'));
  }
  group.append(drawOnBoard('health', unit.health, unit.type_health));
  group.append(drawOnBoard('energy', unit.energy));
}

/**
 * The player's number on a plate of their colour, for a board where a frame's
 * colour is not enough to say whose a thing is.
 */
function playerNumber(player) {
  const { x, y, pixel } = UNIT.number;
  const number = drawNumber(player, x, y, pixel, 'digits');
  const group = svg('g', { class: 'player-number' });
  group.append(svg('rect', {
    class: 'plate', x: x - 1, y: y - 1,
    width: number.width + 2, height: 5 * pixel + 2,
  }), number.group);
  return { group, width: number.width + 2 };
}

/** The unit's number among its type's, and its player's before it if asked. */
function drawLabel(group, unit, showPlayers) {
  const { x, y, pixel } = UNIT.number;
  let from = x;
  if (showPlayers) {
    const player = playerNumber(unit.player);
    group.append(player.group);
    from += player.width;
  }
  // an enemy's is not given before the game is resolved
  if (unit.number === null || unit.number === undefined) return;
  const number = drawNumber(unit.number, from, y, pixel, 'number');
  // where it runs on past its column it lies over the sprite, so it is given
  // a plate to be read against
  if (from + number.width > UNIT.sprite.x) {
    group.append(svg('rect', {
      class: 'number-plate', x: from - 1, y: y - 1,
      width: number.width + 2, height: 5 * pixel + 2,
    }));
  }
  group.append(number.group);
}

/**
 * What was fought on a square: blades, or a skull where a unit fell, and the
 * damage. Large in the middle of a square nobody holds, and on a plate over
 * the sprite's foot on one somebody does, clear of every block.
 */
function drawFight(mark, held) {
  const { y, height, pixel } = held ? UNIT.fight
    : { y: 0, height: SQUARE, pixel: 2 };
  const group = svg('g', { class: `clash${held ? ' held' : ''}`,
                           transform: placeOf(mark.x, mark.y) });
  // what it cost this seat, not what was exchanged: a player reads a board
  // for what happened to them
  const cost = mark.taken || mark.dealt;
  const picture = mark.fallen.length ? MARKS.skull : MARKS.blades;
  const size = held ? pixel : pixel * (cost ? 1 : 1.5);
  const wide = picture[0].length * size;
  const digits = held ? 1.2 : 2;
  const damage = cost ? String(cost).length * 4 * digits + 3 * digits : 0;
  const total = wide + (cost ? 2 * pixel + damage : 0);
  // centred on the sprite where there is one, and on the square otherwise
  const start = SQUARE / 2 - total / 2;
  const middle = held ? y + height / 2 : SQUARE / 2;
  if (held) {
    group.append(svg('rect', { class: 'plate', x: start - 1.2, y,
                               width: total + 1.4, height }));
  }
  group.append(drawPicture(picture, start,
                           middle - (picture.length * size) / 2, size,
                           mark.fallen.length ? 'skull' : 'blades'));
  if (cost) {
    const at_ = start + wide + 2 * pixel;
    const lost = svg('g', { class: 'damage' + (mark.taken ? ' mine' : '') });
    lost.append(svg('rect', { x: at_, y: middle - digits / 2,
                              width: 2 * digits, height: digits }));
    lost.append(drawNumber(cost, at_ + 3 * digits, middle - 2.5 * digits,
                           digits, '').group);
    group.append(lost);
  }
  return group;
}

// --- picking a unit up
//
// One code path for a mouse, a pen and a finger: pointer events, a capture so
// the gesture survives leaving the square it began in, and a threshold below
// which what happened was a click. HTML5 drag-and-drop would have been less
// code and does not fire for touch on any phone, which is the device this is
// most for.

/**
 * Let one unit be dragged to a square, and tell the screen where it landed.
 *
 * The transform written here during the gesture is the one place in the page
 * that changes the DOM outside `render`, and it is deliberate: re-rendering
 * per pointer move would rebuild the SVG under the pointer, throwing away the
 * element holding the capture and ending the drag on its first movement.
 * Nothing else is written - no state, no command - and the drop goes back
 * through the screen, the contract and a redraw like every other action, so
 * what is finally drawn still comes from the server.
 */
function makeDraggable(root, board, group, unit, settings) {
  group.classList.add('draggable');
  const home = `translate(${PAD + unit.x * SQUARE}, ${PAD + unit.y * SQUARE})`;
  let gesture = null;

  group.addEventListener('pointerdown', (event) => {
    // the primary button only: a right-click is a menu, not a move
    if (event.button) return;
    event.stopPropagation();
    gesture = { id: event.pointerId, from: at(root, event), moved: false,
                glass: [event.clientX, event.clientY] };
    group.setPointerCapture(event.pointerId);
  });

  group.addEventListener('pointermove', (event) => {
    if (!gesture || event.pointerId !== gesture.id) return;
    const here = at(root, event);
    const dx = here.x - gesture.from.x;
    const dy = here.y - gesture.from.y;
    const [x, y] = gesture.glass;
    if (!gesture.moved && Math.hypot(event.clientX - x, event.clientY - y)
      < (DRAG_THRESHOLD[event.pointerType] || DRAG_THRESHOLD.other)) return;
    if (!gesture.moved) play('lift');
    gesture.moved = true;
    group.classList.add('dragging');
    group.setAttribute('transform',
      `translate(${PAD + unit.x * SQUARE + dx}, `
      + `${PAD + unit.y * SQUARE + dy})`);
  });

  const drop = (event) => {
    if (!gesture || event.pointerId !== gesture.id) return;
    const moved = gesture.moved;
    const here = at(root, event);
    gesture = null;
    group.classList.remove('dragging');
    // put it back where the view says it is. If the drop is accepted the
    // redraw that follows moves it; if it is refused this is where it belongs
    group.setAttribute('transform', home);
    if (!moved) return;
    // the click the browser fires after a drag would choose the unit as
    // well, so it is swallowed once
    group.addEventListener('click', (click) => {
      click.stopPropagation();
      click.preventDefault();
    }, { capture: true, once: true });
    const x = Math.floor((here.x - PAD) / SQUARE);
    const y = Math.floor((here.y - PAD) / SQUARE);
    // what is out of view is not where anybody means to put it
    const { zoom } = settings;
    const part = zoom && squaresOf(board, zoom.size);
    if (zoom && (x + 1 <= zoom.x || y + 1 <= zoom.y
      || x >= zoom.x + part.wide || y >= zoom.y + part.high)) return;
    settings.onDrop(unit, x, y);
  };
  group.addEventListener('pointerup', drop);
  group.addEventListener('pointercancel', (event) => {
    if (!gesture || event.pointerId !== gesture.id) return;
    gesture = null;
    group.classList.remove('dragging');
    group.setAttribute('transform', home);
  });
}

// --- choosing a square with a finger
//
// A square can be half as wide as the finger on it, so the square under the
// finger is marked and named while it is down, and the choice is made where
// it is lifted. A unit that is dragged is dropped by `makeDraggable`, and is
// only followed here.

/** Mark the square under a finger, and choose the one it is lifted from. */
function chooseByFinger(root, board, units, settings) {
  let finger = null;
  const squareAt = (event) => {
    const here = at(root, event);
    const x = Math.floor((here.x - PAD) / SQUARE);
    const y = Math.floor((here.y - PAD) / SQUARE);
    return x >= 0 && y >= 0 && x < board.size_x && y < board.size_y
      ? { x, y } : null;
  };
  const show = (square) => {
    finger.mark.remove();
    if (square) {
      finger.mark.setAttribute('x', PAD + square.x * SQUARE);
      finger.mark.setAttribute('y', PAD + square.y * SQUARE);
      root.append(finger.mark);
    }
    settings.onFinger(square);
  };
  const end = () => {
    show(null);
    finger = null;
  };
  // on the way down, since a unit lets no press on it come back up
  root.addEventListener('pointerdown', (event) => {
    if (event.pointerType !== 'touch' || finger) return;
    const from = squareAt(event);
    finger = { id: event.pointerId, from,
               mark: svg('rect', { class: 'under-finger',
                                   width: SQUARE, height: SQUARE }) };
    show(from);
  }, { capture: true });
  root.addEventListener('pointermove', (event) => {
    if (finger && event.pointerId === finger.id) show(squareAt(event));
  }, { capture: true });
  root.addEventListener('pointercancel', (event) => {
    if (finger && event.pointerId === finger.id) end();
  }, { capture: true });
  root.addEventListener('pointerup', (event) => {
    if (!finger || event.pointerId !== finger.id) return;
    const { from } = finger;
    const to = squareAt(event);
    end();
    swallowClick();
    if (root.querySelector('.unit.dragging')) return;
    // a press on a unit that did not become a drag is a press on the unit,
    // however little the finger wandered off it
    const own = from && unitAt(units, from.x, from.y);
    const chosen = to && own && own.player === settings.mine ? from : to;
    if (!chosen || (isOutOfPlay(settings, chosen.y) && !settings.everySquare
      && !unitAt(units, chosen.x, chosen.y))) return;
    settings.onSquare(chosen.x, chosen.y, event);
  }, { capture: true });
}

/** Let the click a browser makes of the tap just ended choose nothing more.
    The board may be drawn anew before it comes, so it is heard for above. */
function swallowClick() {
  const swallow = (event) => {
    done();
    event.stopPropagation();
    event.preventDefault();
  };
  const done = () => {
    window.removeEventListener('click', swallow, { capture: true });
    window.removeEventListener('pointerdown', done, { capture: true });
  };
  window.addEventListener('click', swallow, { capture: true });
  window.addEventListener('pointerdown', done, { capture: true });
  window.setTimeout(done, 400);
}

/**
 * Where a pointer is, in the board's own coordinates.
 *
 * Through the SVG's screen matrix rather than by dividing a bounding
 * rectangle by 44: the board is drawn in a `viewBox` and scaled to fit, so
 * pixels on the glass and squares on the board are not the same size.
 */
function at(root, event) {
  const matrix = root.getScreenCTM();
  if (!matrix) return { x: event.clientX, y: event.clientY };
  const point = root.createSVGPoint();
  point.x = event.clientX;
  point.y = event.clientY;
  const inside = point.matrixTransform(matrix.inverse());
  return { x: inside.x, y: inside.y };
}

/**
 * Whether this row is one the seat being drawn for may not deploy in.
 *
 * `placeable` is the rows the contract says this seat may use, and it is
 * given only while units are being placed. Absent - on the replay board, or
 * in a game whose placement is unrestricted - nothing is greyed.
 */
function isOutOfPlay(settings, y) {
  return Boolean(settings.placeable) && !settings.placeable.includes(y);
}

/**
 * What an army knew of a square, from the record's map: `unknown`, `empty`
 * or `enemy`. A square one of its own units stands on is drawn as the unit
 * and asked about nowhere.
 */
export function knownAt(known, x, y) {
  if ((known.enemies || []).some(([ex, ey]) => ex === x && ey === y)) {
    return 'enemy';
  }
  if ((known.visited || []).some(([vx, vy]) => vx === x && vy === y)) {
    return 'empty';
  }
  return 'unknown';
}

function describeKnowledge(knowledge, known, x, y) {
  if (!knowledge) return '';
  if (knowledge === 'empty') {
    const [, , turn] = (known.visited || []).find(
      ([vx, vy]) => vx === x && vy === y);
    // where the army is to be placed is known, and nobody has stood there
    if (turn === undefined) return '';
    return `. Known empty, last stood on or seen by this army on turn ${turn}`;
  }
  return '';
}

/**
 * One unit, said in full: whose it is, what it was built with, what it has
 * left, and how to read more of it.
 *
 * The same sentence for an enemy as for your own, because what you may know
 * about an enemy is decided before the view reaches here.
 */
export function describeUnit(unit, own, hint) {
  // what it was built with, where this session knows the design
  const outOf = (built) => (built === null || built === undefined
    ? '' : ` of ${built}`);
  const said = [
    `${unit.name} (${unit.type}) — ${own ? 'yours' : `player ${unit.player}'s`}`,
    `attack ${unit.attack}`,
    `health ${Math.max(0, unit.health)}${outOf(unit.type_health)}`,
    `energy ${Math.max(0, unit.energy)}${outOf(unit.type_energy)}`,
    ...(sightOf(unit) ? [`sight ${sightOf(unit)}`] : []),
  ];
  // the one thing about a unit a player cannot read off the drawing, and
  // which used to be a paragraph under the board
  if (unit.pending) {
    said.push('deployed here and not on the field yet: it takes the field '
      + 'when the game is resolved');
  }
  const sentence = said.join(', ');
  if (!hint) return sentence;
  // the hint over a unit in the replay says how to read its trace: a click,
  // or Enter with the cursor over it. Nothing is ordered from the keyboard
  // or anywhere else - orders are the controllers' alone
  return `${sentence}. Click it, or press Enter over it, to read what its `
    + 'controller did this turn.';
}

/** How far a unit sees, as a record or a list of units tells it, or null. */
export const sightOf = (unit) => unit.type_sight || unit.sight || null;

function describeFight(mark) {
  if (!mark) return '';
  const said = [];
  if (mark.taken) said.push(`${mark.taken} damage taken here this turn`);
  if (mark.dealt) said.push(`${mark.dealt} dealt`);
  if (mark.fallen.length) {
    said.push(`${mark.fallen.join(', ')} destroyed here`);
  }
  if (!said.length) said.push('fought over this turn');
  return `. ${said.join('; ')}`;
}

function describeSquare(board, units, x, y, empty) {
  const here = units.filter((unit) => unit.x === x && unit.y === y);
  if (here.length === 0) return `(${x}, ${y}) empty`;
  return `(${x}, ${y}) ` +
    here.map((unit) => `${unit.name} (${unit.type})`).join(', ');
}

export { SQUARE, PAD, UNIT, UNKNOWN_SYMBOL, ENEMY_SYMBOL };
