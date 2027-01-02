// How a unit is drawn on the board.
//
// `renderBoard` is run over a stand-in for the page's elements, and what it
// made is measured: where every shape falls, and what each says. Whether two
// things overlap is a question reading the source cannot answer.

import assert from 'node:assert/strict';
import test from 'node:test';

import { found, has, lacks, reader, source } from './page.mjs';

const { describeUnit, renderBoard } = await import('../../pages/board.js');
const { budgetBlocks, statisticRows } = await import('../../pages/blocks.js');

const SQUARE = 44;
const PAD = 6;

// what was made, without the functions that were handed to it
const plain = (made) => JSON.parse(JSON.stringify(made));

const unit = (more) => ({ player: 1, name: 'r1', type: 'Runner',
  sprite: 'runner', number: 1, attack: 2, health: 7, energy: 34,
  type_health: 10, type_energy: 40, x: 1, y: 1, flag: false, ...more });

/** The board as nested elements. */
function draw(units, { marks = [], still = false, ...options } = {}) {
  reader.still = still;
  const rows = Array.from({ length: 3 }, () => [' ', ' ', ' ']);
  return plain(renderBoard({ size_x: 3, size_y: 3, rows, empty: ' ' }, units, {
    mine: 1, ...options,
    marks: new Map(marks.map((mark) => [`${mark.x},${mark.y}`, mark])),
    onSquare() {}, onUnit() {}, onDrop() {} }));
}

const all = (node) => [node, ...node.children
  .filter((child) => child && typeof child === 'object').flatMap(all)];

const classed = (root, name) => all(root).filter((node) =>
  String(node.className || node.attributes.class || '').split(/\s+/)
    .includes(name));

/** The one of a class there is. */
function only(root, name) {
  const those = classed(root, name);
  assert.equal(those.length, 1, name);
  return those[0];
}

const classes = (node) => node.children.map((each) => each.attributes.class);

/** The corners of a rect or a path of joined rectangles. */
function box({ tag, attributes: said }) {
  if (tag === 'rect') {
    const edge = ['frame', 'empty'].includes(said.class)
      ? Number(said['stroke-width'] || 0) / 2 : 0;
    const [x, y, width, height] = [said.x, said.y, said.width, said.height]
      .map(Number);
    return [x - edge, y - edge, x + width + edge, y + height + edge];
  }
  const parts = found(
    /M([\d.-]+) ([\d.-]+)h([\d.-]+)v([\d.-]+)h-[\d.]+z/g, said.d)
    .map((part) => part.map(Number));
  assert.ok(parts.length, said.d);
  return [Math.min(...parts.map(([x]) => x)),
          Math.min(...parts.map(([, y]) => y)),
          Math.max(...parts.map(([x, , w]) => x + w)),
          Math.max(...parts.map(([, y, , h]) => y + h))];
}

const boxes = (node) => all(node).filter((each) => each.tag === 'rect'
  || (each.tag === 'path' && each.attributes.class !== 'selected')).map(box);

const apart = (one, other) => one[2] <= other[0] || other[2] <= one[0]
  || one[3] <= other[1] || other[3] <= one[1];

const isWithin = ([left, top, right, bottom], edge) => assert.ok(
  left >= edge && top >= edge && right <= SQUARE - edge
  && bottom <= SQUARE - edge, String([left, top, right, bottom]));

// --- a unit in its square

const FULLEST = { health: 10, energy: 100, type_energy: 100, flag: true };

test('nothing of a unit leaves its square', () => {
  for (const more of [{}, FULLEST, { energy: 99 }, { health: 1, energy: 0 }]) {
    for (const sprite of ['wall', 'keep', 'runner']) {
      const drawn = only(draw([unit({ sprite, ...more })]), 'unit');
      const shapes = all(drawn).filter((node) =>
        ['rect', 'path'].includes(node.tag) && node.attributes.class !== 'hit');
      assert.ok(shapes.length);
      for (const shape of shapes) isWithin(box(shape), 1.39);
    }
  }
});

test('no block touches another or anything else', () => {
  const drawn = only(draw([unit(FULLEST)]), 'unit');
  const blocks = classed(drawn, 'blocks').flatMap(boxes);
  assert.equal(blocks.length, 20);
  const others = ['sprite', 'number', 'standard'].flatMap((name) =>
    classed(drawn, name).flatMap(boxes));
  blocks.forEach((block, index) => {
    for (const other of [...blocks.slice(index + 1), ...others]) {
      assert.ok(apart(block, other), `${block} and ${other}`);
    }
  });
});

test('health is above energy and counts what was lost', () => {
  const [health, energy] = classed(only(draw([unit()]), 'unit'), 'blocks');
  has(health.attributes.class, 'health');
  assert.deepEqual(classes(health),
                   [...Array(7).fill('lit'), ...Array(3).fill('empty')]);
  assert.deepEqual(classes(energy).sort(),
                   [...Array(4).fill('lit'), ...Array(3).fill('ten')]);
  const ones = energy.children.find((node) => node.attributes.class === 'lit');
  assert.ok(Math.max(...health.children.map((node) => box(node)[3]))
            < box(ones)[1]);
});

test('no energy is not unknown energy', () => {
  const [spent, unknown, ...rest] = classed(draw([
    unit({ energy: 0 }), unit({ name: 'r2', x: 2, energy: null })]), 'energy');
  assert.deepEqual(rest, []);
  assert.deepEqual(classes(spent), ['nothing']);
  assert.deepEqual(unknown.children, []);
});

test('the whole square is what is aimed at', () => {
  const drawn = only(draw([unit()]), 'unit');
  assert.deepEqual(box(only(drawn, 'hit')), [0, 0, SQUARE, SQUARE]);
  for (const each of ['click', 'pointerdown', 'pointerup']) {
    assert.ok(drawn.heard.includes(each), each);
  }
});

// --- whose it is

test('the sprite is the same whoever holds it', () => {
  const root = draw([unit(), unit({ player: 2, name: 'o1', x: 2 })]);
  const [one, other, ...rest] = classed(root, 'sprite');
  assert.deepEqual(rest, []);
  assert.deepEqual(one, other);
  assert.deepEqual(classed(root, 'unit').map((node) =>
    node.attributes.class.split(/\s+/)[1]), ['mine', 'theirs']);
});

test('a frame is broken for an enemy and whole for a watcher', () => {
  const sheet = source('style.css');
  assert.match(sheet, /\.unit\.theirs \.frame \{ stroke-dasharray: \d/);
  const own = found(/\.board \.unit \.frame \{([^}]*)\}/g, sheet);
  assert.equal(own.length, 1);
  lacks(own[0][0], 'dasharray');
  assert.match(sheet, /watching \.unit \.frame \{ stroke-dasharray: none/);
  lacks(sheet, '--level', '.ring', 'health-left');
});

test('a player is numbered only where a colour is not enough', () => {
  const third = unit({ player: 3, sprite: 'wall' });
  assert.deepEqual(classed(draw([third]), 'player-number'), []);
  const root = draw([third], { showPlayers: true });
  for (const one of boxes(only(root, 'player-number'))) {
    for (const other of boxes(only(root, 'number'))) {
      assert.ok(apart(one, other), `${one} and ${other}`);
    }
  }
});

test('a number that was not given is not drawn', () => {
  assert.deepEqual(classed(draw([unit({ number: null })]), 'number'), []);
});

// --- everything on the board that is not a unit

test('a flag whose carrier is unseen is a flag and no more', () => {
  const root = draw([unit()], { flags: [
    { player: 2, x: 0, y: 0, standing: true },
    { player: 1, x: 1, y: 1, standing: true }] });
  const unmet = only(root, 'flag');
  has(unmet.attributes.class, 'theirs');
  assert.deepEqual(classed(unmet, 'sprite'), []);
  assert.deepEqual(classed(unmet, 'frame'), []);
  // and one whose carrier is here is drawn on the carrier
  only(classed(root, 'unit')[0], 'standard');
});

test('a remembered enemy is not a sprite', () => {
  const root = draw([], { known: { visited: [], enemies: [[2, 0, 3, 1, 4]] } });
  const memory = only(root, 'remembered-enemy');
  assert.deepEqual(classed(root, 'sprite'), []);
  assert.deepEqual(classed(root, 'frame'), []);
  assert.ok(all(memory).some((node) => node.textContent === 't3'));
});

test('a fight covers none of a survivor\'s blocks', () => {
  for (const fallen of [[], ['o1']]) {
    for (const taken of [0, 3, 12]) {
      const root = draw([unit(FULLEST)],
                        { marks: [{ x: 1, y: 1, taken, dealt: 0, fallen }] });
      const clash = only(root, 'clash');
      const drawn = only(root, 'unit');
      const blocks = classed(drawn, 'blocks').flatMap(boxes);
      // drawn on a plate, so what is under it does not show through
      assert.ok(classed(clash, 'plate').length);
      for (const one of boxes(clash)) {
        assert.ok(blocks.every((block) => apart(one, block)), String(one));
      }
      assert.equal(classed(clash, 'skull').length, fallen.length);
      if (taken) {
        has(drawn.children.filter((child) => child.tag === 'title').at(-1)
          .textContent, `${taken} damage taken here`);
      }
    }
  }
});

test('a fight on an empty square shows the loss', () => {
  const clash = only(draw([], { marks: [
    { x: 0, y: 2, taken: 0, dealt: 12, fallen: ['o1'] }] }), 'clash');
  assert.ok(classed(clash, 'skull').length && classed(clash, 'damage').length);
  for (const one of boxes(clash)) isWithin(one, 1.4);
});

test('the cursor is outside the frame and the choice in its corners', () => {
  const root = draw([unit()], { cursor: { x: 1, y: 1 }, selected: ['1/r1'] });
  const cursor = only(root, 'cursor');
  assert.deepEqual(box(cursor), [PAD + SQUARE, PAD + SQUARE, PAD + 2 * SQUARE,
                                 PAD + 2 * SQUARE]);
  // stroked at 3 from the square's edge, it ends where the frame begins
  assert.ok(Math.abs(box(only(root, 'frame'))[0] - 1.4) < 1e-6);
  assert.deepEqual(root.children.at(-1), cursor, 'nothing is drawn over it');
  only(root, 'selected');
  assert.deepEqual(classed(draw([unit()]), 'selected'), []);
});

// --- the two frames

test('the frame is the turn\'s parity', () => {
  const drawn = (turn, still) => classed(draw([unit()], { turn, still }),
                                         'sprite')[0];
  assert.deepEqual(drawn(4), drawn(6));
  assert.deepEqual(drawn(4), drawn(0));
  assert.deepEqual(drawn(5), drawn(7));
  assert.notDeepEqual(drawn(5), drawn(4));
  assert.deepEqual(drawn(5, true), drawn(4));
  assert.deepEqual(drawn(4, true), drawn(4));
});

// --- in words

test('a unit says what is left of what it was built with', () => {
  has(describeUnit(unit({ energy: 7, type_energy: 10 }), true, false),
      'r1 (Runner) — yours', 'health 7 of 10', 'energy 7 of 10');
});

test('a unit whose design is not known says only what is left', () => {
  const { type_energy: _energy, type_health: _health, ...known } = unit(
    { player: 2, energy: 7 });
  const said = describeUnit(known, false, false);
  has(said, 'player 2\'s');
  assert.ok(said.endsWith('health 7, energy 7'), said);
});

// --- the same blocks in a list

const rowsOf = (thing, built = null) => plain(statisticRows(thing, built));
const words = (node) => all(node).map((each) => each.textContent || '').join('');

test('a design has a row for each statistic', () => {
  const rows = rowsOf({ attack: 2, health: 4, energy: 34, compute: 0 }).children;
  assert.deepEqual(rows.map(words),
                   ['Attack 2', 'Health 4', 'Energy 34', 'Compute 0']);
  assert.deepEqual(rows.map((row) =>
    classed(row, 'lit').length + classed(row, 'ten').length), [2, 4, 7, 0]);
  only(rows[3], 'nothing');
  for (const row of rows) only(row, 'icon');
});

test('nothing is said of a compute that is not known', () => {
  const rows = rowsOf({ attack: 2, health: 4, energy: 3 });
  lacks(words(rows), 'Compute');
  assert.deepEqual(classed(rows, 'compute'), []);
});

test('a unit in a list is measured against its design', () => {
  const rows = rowsOf({ attack: 2, health: 1, energy: 7 },
                      { health: 4, energy: 10 }).children;
  assert.deepEqual(rows.map(words),
                   ['Attack 2', 'Health 1 of 4', 'Energy 7 of 10']);
  assert.equal(classed(rows[1], 'empty').length, 3);
});

test('a block of the budget is lit only if all of it is left', () => {
  for (const [points, left, blocks, lit] of [
    [320, 12, 32, 1], [320, 9, 32, 0], [320, 320, 32, 32], [1, 1, 1, 1],
    [1000, 999, 20, 19], [30, 0, 30, 0]]) {
    const row = plain(budgetBlocks(points, left));
    assert.deepEqual([row.children.length, classed(row, 'lit').length],
                     [blocks, lit], `${left} of ${points}`);
  }
});
