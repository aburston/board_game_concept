// What the screens are drawn with, held in their source: the modules cannot be
// drawn without a browser. The layout itself is not testable here; what is, is
// that the rules a phone depends on are still in the stylesheet. Each of those
// was added against a measurement on a real emulated device, and losing one
// silently would put a 10x10 board back to 29px squares or push the page
// sideways.

import assert from 'node:assert/strict';
import test from 'node:test';

import { between, functionOf, has, lacks, source } from './page.mjs';

const [APP, ARMOURY, BOARD, LOBBY, PLAY, SHEET] = ['app.js', 'armoury.js',
  'board.js', 'lobby.js', 'play.js', 'style.css'].map(source);

// --- the phone

// the trace table is eight columns and does not fit a narrow phone
test('wide content scrolls inside its card', () => {
  assert.match(SHEET, /\.card\s*\{[^}]*overflow-x:\s*auto/);
});

test('a narrow screen gives the board its width', () => {
  has(SHEET, '@media (max-width: 30rem)');
});

test('touch gets targets a finger can hit', () => {
  has(SHEET, '@media (pointer: coarse)');
  assert.match(SHEET, /min-height:\s*44px/);
});

// and on `pointer: coarse` alone - the pair with `hover: none` did not match
// under test and left the card on screen
test('the keyboard help is hidden where there is no keyboard', () => {
  assert.match(SHEET,
               /@media \(pointer: coarse\)\s*\{\s*\.keys\s*\{\s*display:\s*none/);
});

// what a finger aims at is the square, not the picture on it
test('a unit carries a tap target the size of its square', () => {
  assert.match(BOARD, /class:\s*'hit'/);
  assert.match(BOARD, /width:\s*SQUARE,\s*height:\s*SQUARE/);
});

// --- what a redraw must not throw away
//
// The interface replaces the whole screen from one state object whenever
// anything changes, so a choice held only in the page is lost to the next thing
// the person does. Each of these is a value that has to live in `state` for the
// redraw to find it.

// the type being deployed, a board size typed and not yet sent, the program
// being written and the fourth statistic of a design
test('the state holds what the armoury is half way through', () => {
  has(APP, 'deployType', 'boardSize', 'program: null', 'compute: \'0\'');
});

test('the state holds where the replay is', () => {
  has(APP, 'replay: { turn: null, playing: false, speed: 1, known: false, '
    + 'seat: null,');
});

// it went back to the first type after every placement
test('the deploy chooser is read and written through the state', () => {
  has(ARMOURY, 'chooser.value = state.deployType',
      'chooser.addEventListener(\'change\'');
});

// registering a seat emptied a size somebody was still typing
test('the board size fields are read and written through the state', () => {
  has(ARMOURY, 'state.boardSize[key]', 'made.input.addEventListener(\'input\'');
});

// --- dragging, kept for deploying and nowhere else

// `dragstart` does not fire for touch, which is the device this is for
test('a unit is dragged with pointer events', () => {
  has(BOARD, 'function makeDraggable', 'setPointerCapture', 'getScreenCTM',
      'matrixTransform', 'Math.floor((here.x - PAD) / SQUARE)',
      ...['pointerdown', 'pointermove', 'pointerup', 'pointercancel']
        .map((type) => `addEventListener('${type}'`));
  lacks(BOARD, 'dragstart');
});

test('a short movement is still a click', () => {
  assert.match(BOARD,
               /const DRAG_THRESHOLD = \{ touch: \d+, other: \d+ \}/);
  // measured on the glass, as a square of a phone's board is a third the size
  // of one on a desktop
  assert.match(BOARD, new RegExp(
    'Math\\.hypot\\(event\\.clientX - x, event\\.clientY - y\\)\\s*'
    + '< \\(DRAG_THRESHOLD\\[event\\.pointerType\\]'));
  assert.match(BOARD, new RegExp('addEventListener\\(\'click\',[\\s\\S]*?'
    + '\\{ capture: true, once: true \\}'));
});

test('a finger dragging a unit does not scroll the page', () => {
  assert.match(SHEET, /\.board \.unit\.draggable\s*\{[^}]*touch-action:\s*none/);
  assert.match(SHEET, /\.board \.unit\.draggable\s*\{[^}]*user-select:\s*none/);
});

// the replay board hands the drop to nobody
test('dragging is offered only where deploying is', () => {
  has(ARMOURY, 'onDrop: replace');
  lacks(PLAY, 'onDrop');
  has(BOARD, 'settings.onDrop && own');
});

// --- the board and the trays take turns

test('which pane is shown is held in the state', () => {
  has(APP, 'pane: \'board\'');
  has(functionOf(PLAY, 'renderPaneSwitch'), 'set({ pane })', 'Board shown',
      'Traces and forces shown', '\'aria-pressed\'', 'say(');
});

test('the panes take turns only where they do not fit', () => {
  const narrow = between(SHEET, '@media (max-width: 44rem)',
                         '@media (max-width: 30rem)');
  has(narrow, '.panes.pane-board > .tray-pane { display: none; }',
      '.panes.pane-trays > .board-pane { display: none; }',
      '.pane-switch-wrap { display: block');
  assert.match(SHEET, /\.pane-switch-wrap\s*\{\s*display:\s*none;\s*\}/);
});

// --- the board's pane holds the board

test('the board is drawn at the size of its pane', () => {
  const [board] = SHEET.match(/\.board \{[^}]*\}/);
  has(board, 'width: 100%', 'height: auto');
  assert.match(SHEET, /max-height:\s*calc\(100vh/);
  has(BOARD, 'viewBox: `0 0 ${width} ${height}`');
});

test('the selection is visible by more than colour', () => {
  // the square's corners are filled in, which no frame does
  assert.match(BOARD, /class: 'selected',\s*d: /);
  assert.match(SHEET, /\.board \.cursor \{[^}]*stroke-width: 3/);
  has(SHEET, '.traces tbody tr.chosen td:first-child { box-shadow');
});

// --- the lobby

test('a new game is offered the next free number', () => {
  has(LOBBY, 'function nextGameno(games)');
  has(between(LOBBY, 'function renderCreate', 'function mySeats'),
      'String(nextGameno(state.games))');
  has(APP, 'newGameno: \'\'');
});

// one question, may this account hold a seat, which the server asks too: a kind
// it would refuse is a dead button, and one it would accept and the page
// withholds from is a seat nobody can take
test('the lobby offers a seat by entitlement, not by kind', () => {
  assert.match(LOBBY, new RegExp('function mayHoldASeat\\(account\\) \\{\\s*'
    + 'return account\\.kind !== \'observer\';'));
  has(LOBBY, 'mayHoldASeat(state.account)');
});

test('the administrator\'s own ways in are offered beside its seat', () => {
  has(LOBBY, 'link(\'Watch\'', 'link(\'Set this game up\'');
});
