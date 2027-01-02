// `RULE_LANGUAGE.md` is held to the rule language it describes.
//
// The guide is what a campaign player reads to learn what a condition or an
// action does, so it must not drift from the cards the server has: every one
// stands in the guide's table with its kind, the step that unlocks it and its
// price, and the examples it gives are the doctrines the game ships. A price is
// what the server was recorded asking.

import assert from 'node:assert/strict';
import test from 'node:test';

import { CARDS, LAST_STEP, LISTING, ORDERS, PRICED, constant, twinOf }
  from './blood.mjs';
import { found, has, text } from './page.mjs';

const GUIDE = text('RULE_LANGUAGE.md');
const FLOWING = GUIDE.split(/\s+/).join(' ');
const VOCABULARY = CARDS.filter((card) => card.step <= LAST_STEP);
const COMMAND = CARDS.filter((card) => card.step > LAST_STEP);
const SIGNALS = constant('bgc/cards/rules.blood', 'SIGNALS');

const ROWS = GUIDE.split('\n').filter((line) => line.startsWith('|'))
  .map((line) => line.trim().replace(/^\|+|\|+$/g, '').split('|')
    .map((cell) => cell.trim()));

// the vocabulary's table, a row for each entry
const TABLE = ROWS.filter((row) => row.length === 6
  && ['condition', 'action'].includes(row[0]))
  .map(([kind, icon, entry, step, price, meaning]) => ({
    kind, icon, entry, step: Number(step), price: Number(price), meaning }));

/** An entry as the guide's table writes it. */
function asWritten({ id, words, takes }) {
  if (id === 'sleep') return 'sleep *N* turns';
  return words.replace('{}', { Number: '*N*', Amount: '*amount*',
                               Signal: '*signal*' }[takes.kind]);
}

test('the table is the vocabulary entry for entry in order', () => {
  assert.deepEqual(TABLE.map(({ kind, entry, step }) => [kind, entry, step]),
                   VOCABULARY.map((card) =>
                     [card.side, asWritten(card), card.step]));
});

// a move even onto a unit's own is the move it is the twin of with the push on,
// in the guide as on a card
test('every entry stands beside its icon', () => {
  assert.deepEqual(TABLE.map((row) => row.icon), VOCABULARY.map((card) =>
    `![](art/rules/${twinOf(card) || card.id}.svg)${
      twinOf(card) ? ' PUSH' : ''}`));
});

test('every price in the table is what the game charges', () => {
  // what one use of an entry costs: its test, or the most its act can
  const charged = new Map(VOCABULARY.map((card) => [card.id, new Set()]));
  for (const { rules, price } of PRICED) {
    rules.forEach((rule, at) => {
      charged.get(rule.when.id)?.add(price.rules[at].test);
      charged.get(rule.do.id)?.add(price.rules[at].act);
    });
  }
  assert.deepEqual(VOCABULARY.map((card) => [...charged.get(card.id)]),
                   TABLE.map((row) => [row.price]));
});

test('every entry is said in words', () => {
  for (const { entry, meaning } of TABLE) {
    assert.ok(meaning.split(/\s+/).length >= 3, entry);
  }
});

test('the price of listening is the game\'s', () => {
  // those that go by an order, or ask how a squad is, hear that as well and are
  // charged for it in the same reading
  const hearing = ['obey', 'report', 'formed_up', 'fewer_left', 'silence',
                   'no_orders'];
  const before = (listens) => [...new Set(PRICED
    .map(({ rules, price }) => ({ price: price.before,
      ids: rules.flatMap((rule) => [rule.when.id, rule.do.id]) }))
    .filter(({ ids }) => ids.includes('heard') === listens
      && !ids.some((id) => hearing.includes(id)))
    .map(({ price }) => price))];
  const [price, ...others] = before(true);
  assert.ok(price > 0);
  assert.deepEqual(others, []);
  has(GUIDE, `${price} ticks at most`);
  assert.deepEqual(before(false), [0]);
});

test('the signals named are the game\'s', () => {
  has(GUIDE, SIGNALS.map((signal) => `*${signal}*`).join(', '), 'four words');
  assert.equal(SIGNALS.length, 4);
});

test('the limits stated are the game\'s', () => {
  has(FLOWING, 'A list holds sixteen rules at most',
      'the first eight messages');
  assert.equal(constant('bgc/cards/rules.blood', 'MAX_RULES'), 16);
  assert.equal(constant('bgc/cards/source.blood', 'HEARS'), 8);
});

test('the three things a rule can do are told', () => {
  has(GUIDE, 'It passes the rule over', 'It tries the rule and passes on',
      'It acts on the rule');
  const server = text('blood/bgc/cards/warnings.blood');
  for (const status of ['passed over', 'tried and passed on', 'acted on',
                        'not reached', 'halted here']) {
    has(server, `"${status}"`);
    has(GUIDE, `*${status}*`);
  }
});

test('the examples are the doctrines shipped', () => {
  const shipped = found(/^ {4}\("(\w+)", "/gm, text(
    'blood/bgc/cards/rules.blood').split('const DOCTRINES')[1]).flat();
  assert.deepEqual(LISTING.doctrines.map((each) => each.name), shipped);
  for (const { name, sentences } of LISTING.doctrines) {
    const heading = `\n**${name[0].toUpperCase()}${name.slice(1)}**`;
    has(GUIDE, heading);
    const under = GUIDE.split(heading)[1].split('\n**')[0];
    assert.deepEqual(found(/^\d+\. (.+)$/gm, under).flat()
      .slice(0, sentences.length), sentences, name);
  }
});

// --- the cards of Command

/** The rows of a table that begin with one of these icons, without it. */
const rowsWith = (icons, columns) => ROWS.filter((row) => row.length === columns
  && icons.some((icon) => row[0] === `![](art/rules/${icon}.svg)`))
  .map((row) => row.slice(1));
const blank = (said) => said.replace(/\*[^*]+\*/g, '{}');

test('every card of Command stands beside its icon with its level', () => {
  const told = rowsWith(COMMAND.map((card) => card.id), 5);
  assert.deepEqual(told.map(([card, kind, level]) =>
    [blank(card), kind, Number(level)]),
  COMMAND.map((card) => [card.words, card.side, card.step - LAST_STEP]));
  for (const [card, , , meaning] of told) {
    assert.ok(meaning.split(/\s+/).length >= 3, card);
  }
});

test('every order is told with its level', () => {
  const told = rowsWith(ORDERS.map((order) => `order_${order.id}`), 4);
  assert.deepEqual(told.map(([said, level]) => [blank(said), Number(level)]),
                   ORDERS.map((order) => [order.words, order.step - LAST_STEP]));
  has(GUIDE, '1 to 16');
  assert.equal(constant('bgc/cards/rules.blood', 'ROWS'), 16);
});

test('the limits of Command are the game\'s', () => {
  has(FLOWING, 'the first sixteen', 'as much as 20 points of compute');
  assert.equal(constant('bgc/cards/source.blood', 'ASKER_HEARS'), 16);
  assert.equal(constant('bgc/cards/price.blood', 'MAX_COMPUTE'), 20);
});
