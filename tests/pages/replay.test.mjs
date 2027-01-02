// The replay a game is watched as: a scrubber over every turn, play, pause, step
// and speed, the board at each turn drawn from the record. Held in the source of
// the modules that draw it.

import assert from 'node:assert/strict';
import test from 'node:test';

import { functionOf, has, lacks, source } from './page.mjs';

const [API, APP, BOARD, PLAY, SHEET, TURNS] = ['api.js', 'app.js', 'board.js',
  'play.js', 'style.css', 'turns.js'].map(source);
const play = (name) => functionOf(PLAY, name);
const turns = (name) => functionOf(TURNS, name);

test('the play screen is a replay', () => {
  has(TURNS, 'async function showTurn', 'function stepTurn', 'function play(',
      'function pause');
  // the scrubber, the speed and the buttons
  has(play('renderControls'), 'type: \'range\'', 'class: \'speed\'',
      '\'aria-label\': \'play\'', '\'aria-label\': \'pause\'',
      '\'aria-label\': \'previous turn\'', '\'aria-label\': \'next turn\'');
});

test('the board is drawn from the record', () => {
  // read through the reader the replay was handed, which for a game's seat is
  // the seat's own turn route
  has(turns('showTurn'), 'watched.reader.readTurn(wanted, replay.known, seat)');
  has(play('seatReader'),
      'api.readTurn(game.gameno, game.number, turn, known, seat)');
  // and every unit on it: the record shows every seat the whole board
  has(play('renderReplayBoard'), 'renderBoard(record.board, units',
      'unitsOf(record)');
});

// the key is what a slide knows a unit by from one turn to the next.
//
// That units are seen to move is held by the walk `movement.cjs`: this once
// looked for a transition in the stylesheet, which was there and never ran
test('a unit is known by its key so a turn is seen as movement', () => {
  has(BOARD, 'group.dataset.key = `${unit.player}/${unit.name}`');
  has(functionOf(BOARD, 'slideInto'), 'wantsStillness()');
  assert.doesNotMatch(SHEET, /\.board \.unit[^{]*\{[^}]*transition/);
});

test('the replay opens at the final turn with the result', () => {
  has(play('renderPlay'), 'renderReplay(game, seatReader(game),');
  has(play('renderReplay'),
      'const wanted = replay.turn === null ? last : replay.turn;',
      'renderOutcome(game, record)');
  has(play('outcomeText'), 'stopped undecided', 'its state repeated',
      'the turn cap was reached', 'nothing happened for fifty turns');
});

test('the army knew toggle and whose', () => {
  // the observer and the administrator choose whose knowledge
  has(play('renderControls'), 'id: \'known-toggle\'',
      'show what my army knew', '\'aria-label\': \'whose knowledge\'');
  has(turns('showTurn'), 'replay.known, seat)');
  // a remembered enemy is drawn with the turn it was met
  has(BOARD, 'export function knownAt', 'class: \'remembered-enemy\'',
      '`t${turn}`');
  has(SHEET, '.board.known .square.unknown');
});

test('the trace panel shows what each controller did', () => {
  has(play('renderTraces'), '\'Ticks\'', '\'Energy\'', '\'Order\'', '\'Said\'',
      '\'Sleep\'', '\'Halted\'', 'haltText(trace)', '\'woken\'',
      // nothing of another seat's thinking
      'Nothing of another seat');
  // a halt names the line of the program it stopped at, and nothing of the
  // machine's own words
  has(play('haltText'), 'at line ${trace.halted}');
  lacks(play('haltText'), 'halted_word');
  has(play('renderTraceDetail'), 'halted ${haltText(trace)}', 'gave no order');
});

// the reliable target on a phone, and where somebody is already reading
test('a trace row chooses its unit', () => {
  has(PLAY, 'role: \'button\'', 'row.addEventListener(\'click\', choose)');
});

test('the turn report is that turn\'s alone', () => {
  has(play('renderTurnReport'), 'record.rejected', 'record.events',
      'Orders the turn would not carry out');
  // nothing of an earlier turn is shown with it
  lacks(play('renderTurnReport'), 'state.events');
  lacks(PLAY, 'showHistory');
});

test('waiting says whose setups are to come and moves on by itself', () => {
  has(play('renderWaiting'), 'to commit a setup', 'Your setup is committed',
      'replay opens here of its own accord');
  // read until the outcome is there
  has(play('watch'), 'api.waitForTurn(', 'state.game.outcome',
      'api.waitForCommit(');
});

test('the eliminated player is told when the replay reaches that turn', () => {
  has(play('renderReplay'), 'isOutAt(record, game.number)');
  has(play('renderOut'), 'Your flag has fallen by this turn',
      'still yours to watch');
});

// --- nothing is ordered
//
// A player gives no orders; their units' controllers do. The box, the
// double-click, the compass, the order arrows and the ordering keyboard went
// with the orders, and nothing in the page builds a move.

test('nothing in the page orders a unit', () => {
  lacks(API + PLAY + BOARD, 'kind: \'move\'', 'kind: \'hold\'', 'api.move(',
        'api.hold(');
  lacks(PLAY, 'orderGroup', 'holdGroup', 'directionForGroup',
        'renderDirections', 'renderOrders', 'committedHeadings');
  lacks(BOARD, 'makeBoxable', 'onBox', 'orderArrow', 'onSquareDouble',
        'onUnitDouble', 'makeClickable', 'CLICK_DELAY', 'selection-box',
        '\'dblclick\'');
  lacks(SHEET, '.compass', '.selection-box', '.order .outline', '--order',
        '.boxable');
});

test('a click on a unit in the replay shows its trace', () => {
  has(play('renderReplayBoard'), 'anyUnit: true');
  assert.match(play('renderReplayBoard'),
               /onUnit: \(unit\) => \{[\s\S]*?set\(\{ selected:/);
  has(functionOf(BOARD, 'describeUnit'), 'to read what its',
      'controller did this turn');
});

// --- the keyboard
//
// Every action the interface offers by pointing is reachable without pointing:
// the setup and the replay both.

test('every replay control has a key', () => {
  has(play('handleKey'), '\'ArrowLeft\'', '\'ArrowRight\'', '\' \'', '\'+\'',
      '\'-\'', '\'Home\'', '\'End\'', '\'k\'', '\'Enter\'', '\'Escape\'');
  // the controls say which key does what, for a hand that is on a mouse
  has(play('renderControls'), '(←)', '(→)', '(space)', '(Home)', '(End)',
      '(+ and -)', '(K)');
  has(play('renderKeys'), 'play and pause', 'faster and slower');
});

// the arrows step through the record; the cursor moves on WASD
test('an arrow key on the replay board orders nothing', () => {
  const keys = play('handleKey');
  has(keys, 'stepTurn(game, -1)', 'stepTurn(game, 1)',
      '{ w: [0, -1], a: [-1, 0], s: [0, 1], d: [1, 0] }');
  lacks(keys.replaceAll('orders', ''), 'order');
});

// --- the replay is handed its reader, and marks what a program ran

// the viewer is handed a reader that lists turns, reads one and reads a listing.
// Below `seatReader` nothing in it names a seat's routes for the record, so a
// record kept elsewhere is watched by handing it another
test('the replay asks its reader and not a route of its own', () => {
  const reader = play('seatReader');
  has(reader, 'listTurns:', 'readTurn:', 'readListing:');
  lacks(PLAY.replace(reader, '') + TURNS, 'api.readTurn(', 'api.readProgram(');
  has(PLAY, 'export function renderReplay(game, reader, ways)');
  // the keyboard and the play timer drive whichever replay is on the screen, on
  // whichever route drew it
  has(play('handleKey'), 'const game = gameWatched();',
      // but for a campaign's level, whose screen has keys of its own
      'if (state.route.name !== \'play\' || isCovered()) return;');
  has(turns('play'), '!gameWatched()');
  lacks(turns('play'), '\'play\'');
  has(turns('gameWatched'), 'where() === watched.route');
  // a screen is its route and, where a route has several, which of them: a
  // replay drawn on one campaign screen is not driven from another
  has(turns('where'), '`${state.route.name}/${state.route.view || \'\'}`');
});

test('a chosen unit\'s program is shown with what ran marked', () => {
  has(play('renderChosen'), 'renderProgramRun(record, trace)');
  // beside the board in the traces, or under it where only one is shown
  has(play('renderTraces'), 'renderChosen(game, record)');
  has(play('renderReplayBoard'), 'renderChosen(game, record)',
      // and what the unit did, with its rules, in a bubble on the board
      'renderBubble(game, record)');
  has(play('renderBubble'), 'renderTraceDetail(trace)');
  has(play('renderProgramRun'), 'reader.readListing(which.type, which.player)');
  // a sign and a word, and the colour only on top of them
  has(play('renderMarkedListing'), '\'aria-hidden\': \'true\' }, shown.sign',
      'shown.words',
      // a record from before the lines were kept is shown, and says so
      'recorded before the lines a controller ran were kept',
      'shown unmarked');
  has(PLAY, 'words: \'ran\'', 'words: \'not run\'', 'words: \'halted here\'');
  has(SHEET, '.speech-bubble .bubble-tail', '.ran-listing tr.ran td');
});

// a turn or a listing read for one game is never shown as another's
test('a replay starts again for another game', () => {
  has(APP, 'freshReplay((turns && turns.turns) || [], state.replay.speed)');
  has(functionOf(APP, 'freshReplay'), 'record: null', 'listings: {}');
});
