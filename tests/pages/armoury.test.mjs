// The armoury: designing a type, deploying it, writing its program and
// committing the setup, held in the source of the modules that draw it.

import assert from 'node:assert/strict';
import test from 'node:test';

import { MODULES, between, count, functionOf, has, lacks, names, source, text }
  from './page.mjs';

const [API, APP, ARMOURY, BOARD, EDITOR, SHEET] = ['api.js', 'app.js',
  'armoury.js', 'board.js', 'program-editor.js', 'style.css'].map(source);
const DESIGNER = functionOf(ARMOURY, 'renderDesigner');
const PROGRAM = functionOf(ARMOURY, 'renderProgramEditor');
const CODE = functionOf(EDITOR, 'renderCodeEditor');

// a negative attack was typed, sent, and refused only by the server
test('the number fields refuse what the game would', () => {
  has(APP, 'min', 'max');
  // the ranges the game enforces: attack 0-10, health 1-10, energy 0-100,
  // compute 0-20
  assert.match(ARMOURY, /'attack',\s*\{ min: 0, max: 10 \}/);
  has(ARMOURY, '{ min: 1, max: 10 }', '{ min: 0, max: 100 }');
  assert.match(ARMOURY, /'compute',\s*\{ min: 0, max: 20 \}/);
});

// --- compute, and what a design costs
//
// The cost of a type is the sum of its four statistics, and it is shown as they
// are chosen rather than when the type is defined.

test('compute is chosen beside the other three statistics', () => {
  has(DESIGNER, 'bind(\'Compute (0–20)\', \'number\', \'compute\'',
      // the cost moves with all four
      'Number(compute.input.value || 0)', 'attack + health + energy + compute');
  // and the four are sent
  assert.match(DESIGNER, new RegExp(
    'api\\.addType\\(\\s*name\\.input\\.value\\.trim\\(\\),[\\s\\S]*?'
    + 'Number\\(compute\\.input\\.value \\|\\| 0\\),'
    + '\\s*state\\.design\\.sprite\\)'));
  assert.match(ARMOURY, new RegExp(
    'function costOf\\(type\\) \\{\\s*\\n\\s*return Number\\(type\\.attack\\) '
    + '\\+ Number\\(type\\.health\\) \\+ Number\\(type\\.energy\\)\\s*\\n\\s*'
    + '\\+ Number\\(type\\.compute \\|\\| 0\\);'));
});

test('a sprite is picked with radio buttons kept in the state', () => {
  has(functionOf(ARMOURY, 'renderSpritePicker'), 'type: \'radio\'',
      '\'aria-label\': name', 'input.checked = state.design.sprite === name',
      'state.design.sprite = name');
  has(APP, 'sprite: \'\'');
  // picked is told by a mark as well as by a colour
  has(SHEET, 'input:checked + .tile::after { content:');
});

test('the types table shows compute and whether there is a program', () => {
  // the icons are named in words, and a type with no compute is said to have no
  // controller, rather than shown as a type that forgot its program
  has(functionOf(ARMOURY, 'renderTypes'), 'compute: brain', '\'Program\'',
      'statisticKey(true)', '\'no controller\'');
});

test('the designer says what compute buys', () => {
  has(DESIGNER, 'ticks a turn', 'cost it', 'one energy', 'has no controller');
});

// --- the program editor
//
// A program is written or pasted in the armoury, listed line by line with the
// ticks each line costs and each function's total, from the server's check
// alone, and sent only once the compiler accepts it.

test('the armoury offers a program editor', () => {
  has(functionOf(ARMOURY, 'renderArmoury'), 'renderProgramEditor(game)');
  has(PROGRAM, 'renderCodeEditor(',
      // read from the server once per type chosen, sent through the command
      // every client sends
      'api.readProgram(', 'api.setProgram(chosen.name, state.program.text)',
      // what the compute buys, and what it costs
      'ticks a turn', 'cost it one energy');
});

// there is one editor, and both screens that write C use it
test('the campaign writes in the same editor', () => {
  const workshop = source('workshop.js');
  has(CODE, 'element(\'textarea\'');
  has(workshop, 'renderCodeEditor(');
  for (const said of [ARMOURY, workshop]) lacks(said, 'element(\'textarea\'');
});

// the server's compiler is the one lister there is: the editor asks it about the
// text a moment after typing pauses and draws what comes back - each line's
// ticks, a function's total on its opening line, and the straight run against
// the cap
test('the editor draws the server\'s listing', () => {
  has(EDITOR, 'api.checkProgram(text, compute)', 'const PAUSE = 400');
  has(CODE, 'later(PAUSE)', 'addEventListener(\'input\'', 'cost.ticks',
      'cost.function.ticks', 'cost.function.name');
  has(functionOf(EDITOR, 'saysOf'), '${answer.total} ticks',
      'at most ${cap} a turn', 'over the cap');
});

test('the last costs are kept while the next are fetched', () => {
  has(CODE, 'const now = checkOf(area.value)',
      'classList.toggle(\'stale\', !now)');
  has(SHEET, '.code-copy.stale .code-ticks');
});

test('a refused line is marked with the compiler\'s message', () => {
  // by a sign as well as by a colour
  has(CODE, '✖${index + 1}', 'classList.toggle(\'bad\', Boolean(wrong))');
  has(functionOf(EDITOR, 'saysOf'), 'line ${answer.line}', 'answer.message');
});

test('a program is not sent until the compiler accepts it', () => {
  has(PROGRAM, 'Boolean(answer && answer.ok)', 'sender.disabled = !accepted',
      'Fix the marked line first');
});

// what each operation and function costs, on a line of C each, then the ticks a
// point of compute buys and the machine's limits: the table the server builds by
// compiling each row, folded until it is wanted
test('the cost table is folded beneath the listing', () => {
  has(PROGRAM, 'renderCostTable(state.costs)');
  const table = functionOf(EDITOR, 'renderCostTable');
  has(table, 'element(\'details\', { class: \'cost-table\' }',
      'What each operation and function costs', 'costs.operations',
      'costs.builtins', 'row.what', 'row.ticks', 'row.example',
      'row.line_ticks', 'row.note', 'row.prototype');
  lacks(table.split('details')[1].split(')')[0], 'open');
  has(EDITOR, 'costs.ticks_per_compute', 'costs.cell_bits',
      'costs.memory_cells', 'costs.data_depth', 'costs.call_depth',
      'costs.max_sleep');
  has(SHEET, '.program-editor details.cost-table', '.program-editor .costs');
});

// what the units run, for whoever asks: the compiled program, folded, and shown
// nowhere else on the page
test('the machine code is folded beneath the listing', () => {
  has(PROGRAM, 'renderMachineCode(', 'answer.machine');
  has(functionOf(EDITOR, 'renderMachineCode'),
      'element(\'details\', { class: \'machine-code\' }',
      'element(\'summary\', {}, \'The machine code\')',
      'element(\'pre\', { class: \'machine\' }, machine)',
      'once the program compiles');
  has(SHEET, '.program-editor details.machine-code',
      '.program-editor pre.machine');
});

// the page prices nothing itself: the retired browser lister is gone, and
// nothing in the modules speaks of the machine's words or the word set
test('no lister of the machine\'s words is shipped', () => {
  assert.ok(!names('pages').includes('program.js'));
  for (const name of MODULES) {
    lacks(source(name), 'program.js', 'analyse(', 'tariff', 'word set',
          'stack effect', '2drop', 'Forth');
  }
});

test('a type with no compute is offered no program', () => {
  has(PROGRAM, 'Number(type.compute || 0) > 0',
      'none has a controller to program');
});

// the editor's cost table is the one the server builds from its compiler, read
// once
test('the cost table is the server\'s', () => {
  has(text('blood/game/web/answer.blood'), '"GET _/program"',
      '"POST _/program/check"');
  has(API, 'get(\'/_/program\')', 'post(\'/_/program/check\'');
  has(APP, 'await readCosts()');
  has(EDITOR, 'state.costs = await api.programCosts()');
});

// --- deploying

test('dragging a deployed unit re-places it', () => {
  const replace = between(ARMOURY, 'const replace = async',
                          'card.append(renderBoard(');
  has(replace, 'placeable && !placeable.includes(y)', 'is already on',
      'api.addUnit(unit.type, unit.name, unit.x, unit.y)',
      'is no longer deployed', 'api.removeUnit(unit.name)',
      'api.addUnit(unit.type, unit.name, x, y)');
  assert.ok(replace.indexOf('api.removeUnit(unit.name)')
            < replace.indexOf('api.addUnit(unit.type, unit.name, x, y)'));
  assert.equal(count(replace, 'api.setFlag(unit.name)'), 2);
});

test('the deploy board greys where a seat may not place', () => {
  has(APP, '\'placement\'');
  has(ARMOURY, 'placement', 'placeable');
  has(BOARD, 'out-of-play', 'settings.onSquare && !isOutOfPlay');
  has(SHEET, '.square.out-of-play');
});

test('the armoury offers to take a deployed unit back', () => {
  has(ARMOURY, 'renderDeployed', 'api.removeUnit(', 'take back',
      // a click places, and a click takes back
      'onSquare: async (x, y)', 'onUnit: takeBack');
});

test('the armoury clears a whole deployment', () => {
  const clear = between(ARMOURY, 'async function clearBoard',
                        'function renderFlag');
  has(clear, 'window.confirm', 'api.removeUnit(unit.name)', 'refusal =',
      'break;');
  assert.equal(count(clear, 'await loadSeat('), 1);
});

test('the armoury offers nothing to a seat whose setup is over', () => {
  has(ARMOURY, 'game.new_game === false || game.unprocessed_moves');
});

// a textarea, a select and buttons are focusable as they stand; what has to hold
// is that nothing here is reachable by pointing alone
test('the editor and the setup are reachable by keyboard', () => {
  has(EDITOR, 'element(\'textarea\'');
  has(PROGRAM, 'id: \'program-text\'',
      'element(\'label\', { for: \'program-type\' }');
  // the deploy board is still placed from the keyboard: choosing a square
  has(ARMOURY, 'onSquare: async (x, y)');
  has(functionOf(ARMOURY, 'renderDeploy'), 'element(\'select\'');
});

// --- committing is final, and is said to be

test('a commit is confirmed and says the game plays out from it', () => {
  const commit = functionOf(ARMOURY, 'renderCommit');
  has(commit, 'window.confirm', 'cannot be withdrawn or amended');
  assert.match(commit, /play(s|ed) out/);
});

// --- the seat number the administrator is offered

test('a new seat is offered the next free number', () => {
  has(ARMOURY, 'function nextSeat(registered)');
  assert.match(ARMOURY,
               /let number = 1;\s*\n\s*while \(taken\.has\(number\)/);
  has(between(ARMOURY, 'function renderAdminSetup', 'function nextSeat'),
      'String(nextSeat(registered))', 'state.seatNumber = number.input.value');
  has(APP, 'seatNumber: \'\'');
});
