// A number as separate blocks: a block to a point, a gap between each.
//
// `blocksFor` says what is to be drawn and is all the arithmetic there is;
// the rest puts it on the page. The board and the lists both draw from it, so
// a value cannot look like one thing on a unit and another in a table.

import { STATISTICS, spritePicture, statisticIcon } from './sprites.js';

const NS = 'http://www.w3.org/2000/svg';

// five to a row on a board. On the widest board on a phone a square is about
// 36 pixels across: five blocks can be counted there and ten cannot
export const ROW = 5;

/**
 * What to draw for a value: `lit` and `empty` blocks worth one, `tens` worth
 * ten, and `none` where the value is nothing. Null is a value nobody knows,
 * for which nothing at all is drawn.
 *
 * With `full`, the points a thing was built with, the ones it has lost are
 * drawn empty. With `tens`, ten points or more are drawn as tens and ones.
 */
export function blocksFor(value, options) {
  const settings = options || {};
  if (value === null || value === undefined || value === ''
      || !Number.isFinite(Number(value))) return null;
  const held = Math.max(0, Math.floor(Number(value)));
  const tens = settings.tens ? Math.floor(held / 10) : 0;
  const full = Number(settings.full) || 0;
  return {
    tens,
    lit: held - tens * 10,
    empty: settings.tens ? 0 : Math.max(0, full - held),
    none: held === 0 && full === 0,
  };
}

function svg(tag, attributes) {
  const made = document.createElementNS(NS, tag);
  for (const [name, value] of Object.entries(attributes || {})) {
    made.setAttribute(name, String(value));
  }
  return made;
}

// a lost point is an outline, drawn inside the edge a lit one fills, so that
// the two differ in shape and take the same room
const EDGE = 0.7;
const LIST_EDGE = 1.5;

function block(x, y, width, height, kind, edge = EDGE) {
  if (kind !== 'empty') return svg('rect', { class: kind, x, y, width, height });
  return svg('rect', {
    class: 'empty', x: x + edge / 2, y: y + edge / 2,
    width: width - edge, height: height - edge, 'stroke-width': edge,
  });
}

// where the blocks go in a square of the board, in the board's own units
export const ON_BOARD = {
  left: 4, width: 6, height: 3, across: 7.5, down: 4.5,
  health: 23, energy: 33,
  tens: { left: 34.6, bottom: 18, size: 2.8, across: 3.6, up: 3.8 },
};

/** A statistic's blocks at their place in a square of the board. */
export function drawOnBoard(statistic, value, full) {
  const made = blocksFor(value, { full, tens: statistic === 'energy' });
  const group = svg('g', { class: `blocks ${statistic}` });
  if (!made) return group;
  const { left, width, height, across, down } = ON_BOARD;
  const top = ON_BOARD[statistic];
  if (made.none) {
    group.append(svg('rect', { class: 'nothing', x: left, y: top + 1,
                               width, height: 0.9 }));
  }
  for (let index = 0; index < made.lit + made.empty; index += 1) {
    group.append(block(left + (index % ROW) * across,
                       top + Math.floor(index / ROW) * down,
                       width, height, index < made.lit ? 'lit' : 'empty'));
  }
  // the tens climb the sprite's right side, two columns of five, and are
  // square where a one is wide
  const { tens } = ON_BOARD;
  for (let index = 0; index < made.tens; index += 1) {
    group.append(block(tens.left + Math.floor(index / ROW) * tens.across,
                       tens.bottom - (index % ROW) * tens.up,
                       tens.size, tens.size, 'ten'));
  }
  return group;
}

// a ten is square here and a one narrow, so the two differ in shape
const LIST = { width: 7, gap: 2, height: 9, ten: 9, one: 4 };

/** A row of blocks for a list, tens first, with a wider gap at each five. */
export function drawInList(statistic, value, full) {
  const made = blocksFor(value, { full, tens: statistic === 'energy' });
  if (!made) return null;
  const root = svg('svg', { class: `blocks ${statistic}`,
                            'aria-hidden': 'true' });
  let x = 0;
  const put = (count, width, kind) => {
    for (let index = 0; index < count; index += 1) {
      root.append(block(x, 0, width, LIST.height, kind(index), LIST_EDGE));
      x += width + LIST.gap;
      if (index % ROW === ROW - 1) x += LIST.gap;
    }
  };
  put(made.tens, LIST.ten, () => 'ten');
  if (made.tens) x += LIST.gap;
  put(made.lit + made.empty,
      statistic === 'energy' ? LIST.one : LIST.width,
      (index) => (index < made.lit ? 'lit' : 'empty'));
  if (made.none) {
    root.append(svg('rect', { class: 'nothing', x: 0, y: LIST.height / 2 - 1,
                              width: LIST.width, height: 2 }));
    x = LIST.width;
  }
  root.setAttribute('viewBox', `0 0 ${Math.max(x, 1)} ${LIST.height}`);
  root.setAttribute('width', Math.max(x, 1));
  root.setAttribute('height', LIST.height);
  return root;
}

/**
 * A statistic in a list: its icon, its blocks and its figure, with its name
 * in words for a reader and for anybody pointing at it.
 *
 * With `full` the figure says what it was built with as well.
 */
export function statisticRow(statistic, value, full) {
  const { word } = STATISTICS[statistic];
  const figure = full === undefined || full === null
    ? `${value}` : `${value} of ${full}`;
  const row = document.createElement('span');
  row.className = `statistic ${statistic}`;
  row.title = `${word} ${figure}`;
  row.append(statisticIcon(statistic));
  const name = document.createElement('span');
  name.className = 'said';
  name.textContent = `${word} `;
  row.append(name);
  // the board's rule for energy holds in a list: what is lost is not drawn,
  // because "of 12" does not divide into tens and ones
  const drawn = drawInList(statistic, value,
                           statistic === 'energy' ? undefined : full);
  if (drawn) row.append(drawn);
  const said = document.createElement('span');
  said.className = 'figure';
  said.textContent = figure;
  row.append(said);
  return row;
}

/**
 * A thing's statistics, a row to each, attack above health above energy above
 * compute above sight. `built` is the design it is measured against, where it has one.
 *
 * One that is not known is left out rather than drawn as nothing: an enemy's
 * compute is not told to anybody, so nothing is said of it.
 */
export function statisticRows(thing, built) {
  const rows = document.createElement('div');
  rows.className = 'statistics';
  for (const statistic of Object.keys(STATISTICS)) {
    const value = thing[statistic];
    if (value === null || value === undefined) continue;
    // attack and sight are what a thing was built with, and never less
    const full = built && !['attack', 'sight'].includes(statistic)
      ? built[statistic] : null;
    rows.append(statisticRow(statistic, Math.max(0, value), full));
  }
  return rows;
}

/** What each icon stands for, in words, for a list to be read against. */
export function statisticKey(withCompute) {
  const key = document.createElement('p');
  key.className = 'statistic-key small muted';
  for (const [statistic, { word }] of Object.entries(STATISTICS)) {
    if (statistic === 'compute' && !withCompute) continue;
    const entry = document.createElement('span');
    entry.append(statisticIcon(statistic), ` ${word}`);
    key.append(entry, ' ');
  }
  return key;
}

/** A sprite beside whatever names the thing it is of. */
export function namedSprite(sprite, ...said) {
  const row = document.createElement('div');
  row.className = 'named-sprite';
  const words = document.createElement('div');
  words.append(...said.filter(Boolean));
  row.append(spritePicture(sprite), words);
  return row;
}

/** What one block of a budget is worth: the least that needs no more than 32. */
export function budgetBlock(points) {
  return [1, 2, 5, 10, 20, 50].find((worth) => points / worth <= 32) || 50;
}

/** A budget as blocks, lit for the points that are left. */
export function budgetBlocks(points, left) {
  const worth = budgetBlock(points);
  const all = Math.ceil(points / worth);
  const lit = Math.min(all, Math.floor(Math.max(0, left) / worth));
  const row = document.createElement('div');
  row.className = 'budget-blocks';
  row.setAttribute('aria-hidden', 'true');
  for (let index = 0; index < all; index += 1) {
    const one = document.createElement('span');
    if (index < lit) one.className = 'lit';
    row.append(one);
  }
  return row;
}
