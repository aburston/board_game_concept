// The pictures and the blocks units are drawn with, held to the server's names
// and to the arithmetic a player is asked to trust: a block to a point.

import assert from 'node:assert/strict';
import test from 'node:test';

import * as blocks from '../../pages/blocks.js';
import { BUTTONS, DIGITS, ICONS, SPRITES, STATISTICS, paths, pixelWords }
  from '../../pages/sprites.js';
import { CARDS, LAST_STEP, LEVELS, ORDERS, constant, twinOf } from './blood.mjs';
import { MODULES, found, light, names, source, text } from './page.mjs';

const SHEET = source('style.css');
const colourOf = (name) => SHEET.match(
  new RegExp(`^\\s*${name}:\\s*(#\\w+)`, 'm'))[1];

const inOneColour = (rows) => rows.join('\n').replace(/[^.\n]/g, '#');
const apartBy = (one, other) => [...one].filter(
  (cell, at) => cell !== other[at]).length;
const inks = (rows) => new Set(rows.join('').replaceAll('.', ''));
const isSize = (rows, across, down, name) => assert.deepEqual(
  rows.map((row) => row.length), Array(down).fill(across), name);

// --- the sprites

test('the names are the game\'s', () => {
  const drawn = constant('bgc/rules/sprites.blood', 'SPRITES');
  assert.equal(drawn.length, 64);
  assert.deepEqual(Object.keys(SPRITES).sort(), drawn.sort());
});

test('every frame is twelve by eight in its own palette', () => {
  for (const [name, { frames, colours }] of Object.entries(SPRITES)) {
    assert.equal(frames.length, 2, name);
    for (const rows of frames) {
      isSize(rows, 12, 8, name);
      for (const ink of inks(rows)) assert.ok(ink in colours, name);
      assert.ok(inks(rows).size >= 2, name);
    }
    assert.notDeepEqual(frames[0], frames[1], name);
  }
});

// every sprite's two frames in one colour, as somebody who cannot tell the
// colours sees them
const SHAPES = Object.entries(SPRITES).flatMap(([name, { frames }]) =>
  frames.map((rows) => [name, inOneColour(rows)]));

test('no two are the same shape', () => {
  const seen = new Map();
  for (const [name, shape] of SHAPES) {
    assert.equal(seen.get(shape) || name, name);
    seen.set(shape, name);
  }
});

test('any two differ in eight pixels whichever frame of each', () => {
  SHAPES.forEach(([name, one], index) => {
    for (const [its, other] of SHAPES.slice(index + 1)) {
      const apart = apartBy(one, other);
      assert.ok(name === its || apart >= 8, `${name}, ${its}: ${apart}`);
    }
  });
});

// what stands out from the page by 3 to 1 is over half of a sprite
test('the most of each can be seen on the page', () => {
  const page = light(colourOf('--card')) + 0.05;
  for (const [name, { frames, colours }] of Object.entries(SPRITES)) {
    for (const rows of frames) {
      const drawn = [...rows.join('').replaceAll('.', '')];
      const seen = drawn.filter((cell) =>
        (light(colours[cell]) + 0.05) / page >= 3);
      assert.ok(seen.length * 2 > drawn.length, name);
    }
  }
});

test('no two palettes are alike or use a player\'s colour', () => {
  const players = new Set(found(/--(?:mine|theirs|third|fourth):\s*(#\w+)/g,
                                SHEET).flat().map((each) => each.toLowerCase()));
  assert.equal(players.size, 4);
  const palettes = new Set();
  for (const [name, { colours }] of Object.entries(SPRITES)) {
    const used = [...new Set(Object.values(colours)
      .map((each) => each.toLowerCase()))].sort();
    assert.ok(!used.some((each) => players.has(each)), name);
    assert.ok(!palettes.has(used.join()), name);
    palettes.add(used.join());
  }
});

test('a picture is one path a colour with its runs joined', () => {
  assert.deepEqual(paths(['ab.', 'aaa'], 1, 2, 2), {
    a: 'M1 2h2v2h-2zM1 4h6v2h-6z', b: 'M3 2h2v2h-2z' });
});

test('every digit and icon is whole', () => {
  for (const rows of Object.values(DIGITS)) isSize(rows, 3, 5);
  assert.deepEqual(Object.keys(STATISTICS),
                   ['attack', 'health', 'energy', 'compute']);
  for (const { rows } of Object.values(STATISTICS)) isSize(rows, 8, 8);
});

// --- the letters

test('a heading is drawn a word at a time', () => {
  const words = pixelWords('Game 2 — seat 1');
  assert.equal(words.length, 5);
  assert.ok(words.every((word) => word.d && word.width > 0));
});

test('a heading with no letters for it is left as text', () => {
  for (const heading of ['Game żółw', '対局', '']) {
    assert.equal(pixelWords(heading), null, heading);
  }
});

// --- a block to a point

test('what a value is drawn as', () => {
  for (const [value, options, tens, lit, empty, none] of [
    [4, {}, 0, 4, 0, false],
    [7, { full: 10 }, 0, 7, 3, false],
    [10, { full: 10 }, 0, 10, 0, false],
    [0, { full: 4 }, 0, 0, 4, false],
    [0, {}, 0, 0, 0, true],
    [0, { tens: true }, 0, 0, 0, true],
    [-1, { tens: true }, 0, 0, 0, true],
    [9, { tens: true }, 0, 9, 0, false],
    [10, { tens: true }, 1, 0, 0, false],
    [34, { tens: true }, 3, 4, 0, false],
    [100, { tens: true }, 10, 0, 0, false],
  ]) {
    assert.deepEqual(blocks.blocksFor(value, options),
                     { tens, lit, empty, none }, String(value));
  }
});

test('a value nobody knows is not drawn as nothing', () => {
  for (const value of [null, undefined, NaN]) {
    assert.equal(blocks.blocksFor(value), null);
  }
});

test('what a block of a budget is worth', () => {
  for (const [points, worth] of [[1, 1], [32, 1], [33, 2], [320, 10], [321, 20],
                                 [1000, 50]]) {
    assert.equal(blocks.budgetBlock(points), worth, String(points));
  }
});

// ten health, nine energy and ten tens: the most there can ever be
test('everything on the board stays inside its frame', () => {
  const place = blocks.ON_BOARD;
  const right = place.left + 4 * place.across + place.width;
  const foot = place.energy + place.down + place.height;
  const { tens } = place;
  assert.ok(place.left >= 4 && right <= 41 && foot <= 41);
  assert.ok(tens.left + tens.across + tens.size <= 41.3);
  assert.ok(tens.bottom - 4 * tens.up >= 2.5);
  // nothing touches anything else: a gap between blocks, between health and
  // energy, and between the tens and the health beneath them
  assert.ok(place.across > place.width && place.down > place.height);
  assert.ok(place.health + place.down + place.height < place.energy);
  assert.ok(tens.bottom + tens.size < place.health);
  assert.ok(tens.across > tens.size && tens.up > tens.size);
});

// --- the rules' icons

// what each ink is drawn in, by its name in the stylesheet
const INKS = { '#': '--ink', m: '--mine', e: '--theirs', h: '--health',
               y: '--energy', o: '--accent' };

/** An icon as `RULE_LANGUAGE.md` shows it: on the interface's own dark, since a
    guide is read on white and most of an icon is all but white. */
function asSvg(rows) {
  const drawn = Object.keys(INKS).filter((ink) => inks(rows).has(ink))
    .map((ink) => `<path fill="${colourOf(INKS[ink])}" d="${
      rows.flatMap((row, y) => [...row].map((cell, x) => (cell === ink
        ? `M${x} ${y}h1v1h-1z` : ''))).join('')}"/>`).join('');
  return '<svg xmlns="http://www.w3.org/2000/svg" width="42" height="42" '
    + 'viewBox="-1 -1 14 14" shape-rendering="crispEdges">'
    + `<path fill="${colourOf('--page')}" d="M-1 -1h14v14h-14z"/>${drawn}</svg>\n`;
}

test('every rule has an icon and every pushed move its twin\'s', () => {
  const faces = CARDS.filter((card) => !twinOf(card));
  const ladder = faces.filter((card) => card.step <= LAST_STEP);
  assert.deepEqual([ladder.length, faces.length - ladder.length, ORDERS.length],
                   [25, 9, 7]);
  assert.deepEqual(Object.keys(ICONS).sort(),
                   [...faces.map((card) => card.id),
                    ...ORDERS.map((order) => `order_${order.id}`),
                    'everyone'].sort());
  for (const card of CARDS) {
    if (twinOf(card)) assert.ok(twinOf(card) in ICONS, card.id);
  }
});

test('an icon is twelve squares each way in inks there are', () => {
  for (const [name, rows] of Object.entries(ICONS)) {
    isSize(rows, 12, 12, name);
    for (const ink of inks(rows)) assert.ok(ink in INKS, name);
  }
});

// nor so nearly alike that they would be taken for each other
test('no two icons are alike in one colour', () => {
  const shapes = Object.entries(ICONS)
    .map(([name, rows]) => [name, inOneColour(rows)]);
  shapes.forEach(([name, one], index) => {
    for (const [its, other] of shapes.slice(index + 1)) {
      const apart = apartBy(one, other);
      assert.ok(apart >= 8, `${name} and ${its} are ${apart} squares apart`);
    }
  });
});

// `RULE_LANGUAGE.md` shows each icon from a file under `art/rules`, which is the
// icon the interface draws
test('the guide\'s icons are the interface\'s', () => {
  assert.deepEqual(names('art/rules').sort(),
                   Object.keys(ICONS).map((name) => `${name}.svg`).sort());
  for (const [name, rows] of Object.entries(ICONS)) {
    assert.equal(text(`art/rules/${name}.svg`), asSvg(rows), name);
  }
});

test('a button\'s icon is twelve squares each way in one ink', () => {
  for (const [name, rows] of Object.entries(BUTTONS)) {
    isSize(rows, 12, 12, name);
    assert.deepEqual([...new Set(rows.join(''))].sort(), ['#', '.'], name);
  }
});

test('any two buttons\' icons differ in eight squares', () => {
  const flat = Object.entries(BUTTONS);
  flat.forEach(([one, mine], index) => {
    for (const [other, theirs] of flat.slice(index + 1)) {
      assert.ok(apartBy(mine.join(''), theirs.join('')) >= 8,
                `${one}, ${other}`);
    }
  });
});

// by name, wherever a button is made: one that is spelt wrong would only be
// found by coming to its screen
test('every button\'s icon is on a button and there is one for each', () => {
  const sources = MODULES.filter((name) => name !== 'sprites.js').map(source);
  const every = (pattern) => new Set(sources.flatMap((said) =>
    found(pattern, said).flat()));
  const said = every(/'([a-z-]+)'/g);
  const asked = every(
    /(?:\b(?:button|submit|linkButton)\(|relabel\(\w+, )'([a-z-]+)'/g);
  const chapters = new Set(LEVELS.map((level) => level.chapter));
  assert.ok(asked.size);
  for (const name of [...asked, ...chapters]) assert.ok(name in BUTTONS, name);
  for (const name of Object.keys(BUTTONS)) {
    assert.ok(said.has(name) || chapters.has(name), name);
  }
});
