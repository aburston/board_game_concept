// The rule editor's pure functions, held to the server's own words.
//
// `rules.js` turns a rule into its sentence in the browser, from the vocabulary
// the server serves; the server has a sentence of its own for it. A rule must
// read the same in both, so the sentences here are the ones the server was
// recorded saying. The functions that move, remove and replace rules are run on
// a list and looked at.

import assert from 'node:assert/strict';
import test from 'node:test';

import * as rules from '../../pages/rules.js';
import { CARDS, LISTING, ORDERS, PRICED, constant } from './blood.mjs';
import { text } from './page.mjs';

// a campaign that has the whole of it unlocked
const VOCABULARY = { ...LISTING, squads: [
  { name: 'Post', sprite: 'crab', here: true, own: true },
  { name: 'Moth', sprite: 'moth', here: false, own: false },
  { name: 'Lance', sprite: 'tank', here: true, own: false }] };

const part = (id, value) => ({ id, ...(value === undefined ? {} : { value }) });
const rule = (when, act, whenValue, actValue) => ({
  when: part(when, whenValue), do: part(act, actValue) });
const order = (squad, value, place) => ({ id: 'order', squad, value,
  ...(place === undefined ? {} : { place }) });
const sentence = (each) => rules.sentence(VOCABULARY, each);
const entry = (side, id) => rules.entryOf(VOCABULARY, side, id);

/** Words with each `{}` of them filled in turn. */
const filled = (said, ...given) => given.reduce(
  (sofar, each) => sofar.replace('{}', each), said);
const called = (squad) => (squad === 'everyone' ? squad : `the ${squad} squad`);

test('a rule reads the same in the browser as on the server', () => {
  const said = [...PRICED.flatMap((each) => each.rules.map((one, at) =>
    [one, each.price.rules[at].sentence])),
  ...LISTING.doctrines.flatMap((each) => each.rules.map((one, at) =>
    [one, each.sentences[at]]))];
  const used = new Set(said.flatMap(([one]) => [one.when.id, one.do.id]));
  assert.deepEqual([...used].sort(), CARDS.map((card) => card.id).sort());
  for (const [one, words] of said) assert.equal(sentence(one), words);
  // and every way an argument can be given
  for (const [one, words] of [
    [rule('energy_below', 'hold', 3), 'when my energy is below 3, hold'],
    [rule('always', 'forward'), 'always, step forward, not onto my own'],
    [rule('energy_below', 'sleep', 'step', 1),
     'when my energy is below a step, sleep 1 turn'],
    [rule('energy_below', 'sleep', 'step_and_strike', 4),
     'when my energy is below a step and a strike, sleep 4 turns'],
    [rule('heard', 'tell', 'alarm', 'rally'),
     'when I heard alarm, tell everyone rally'],
  ]) assert.equal(sentence(one), words);
});

test('every entry reads as the server reads it when first chosen', () => {
  const signals = constant('bgc/cards/rules.blood', 'SIGNALS');
  for (const card of CARDS) {
    const side = card.side === 'condition' ? 'when' : 'do';
    const given = rules.partFor(entry(side, card.id), {}, VOCABULARY.squads);
    const { kind, low, high } = card.takes;
    assert.equal(given.id, card.id);
    assert.equal('value' in given, kind !== 'Nothing', card.id);
    // what a chooser starts an entry at is something the server accepts
    const { value } = given;
    let shown = String(value);
    if (kind === 'Number') {
      assert.ok(Number.isInteger(value) && value >= low && value <= high);
      if (card.id === 'sleep') shown = `${value} turn${value === 1 ? '' : 's'}`;
    } else if (kind === 'Amount') {
      assert.equal(value, 'step');
      shown = 'a step';
    } else if (kind === 'Signal') {
      assert.ok(signals.includes(value));
    } else if (kind === 'Order') {
      const first = ORDERS.find((each) => each.id === value);
      assert.equal(first.place, 0);
      shown = first.words;
    }
    assert.equal(rules.words(VOCABULARY, side, given),
                 filled(card.words, ...(card.squad ? [called(given.squad)] : []),
                        shown), card.id);
  }
});

test('a new rule starts as the first of each chooser', () => {
  assert.deepEqual(rules.firstRule(VOCABULARY), {
    when: { id: VOCABULARY.conditions[0].id },
    do: { id: VOCABULARY.actions[0].id } });
  assert.deepEqual(rules.firstRule(VOCABULARY), rule('always', 'forward'));
});

test('rules are moved removed and replaced without touching the list', () => {
  const list = [rule('energy_below', 'hold', 3), rule('always', 'forward'),
                rule('heard', 'tell', 'alarm', 'rally'),
                rule('number_of_type', 'back', 16)];
  const before = structuredClone(list);
  const [one, two, ...rest] = before;
  assert.deepEqual(rules.moved(list, 1, -1), [two, one, ...rest]);
  assert.deepEqual(rules.moved(list, 0, 1), [two, one, ...rest]);
  // the first cannot go up and the last cannot go down
  assert.deepEqual(rules.moved(list, 0, -1), before);
  assert.deepEqual(rules.moved(list, list.length - 1, 1), before);
  assert.deepEqual(rules.without(list, 0), [two, ...rest]);
  assert.deepEqual(rules.withPart(list, 0, 'do', { id: 'hold' }),
                   [{ ...one, do: { id: 'hold' } }, two, ...rest]);
  assert.deepEqual(rules.withPart(list, 1, 'do', { id: 'hold' }),
                   [one, { ...two, do: { id: 'hold' } }, ...rest]);
  // each answered a new list and left the one it was given alone
  assert.deepEqual(list, before);
});

test('an argument is held to what its entry may hold', () => {
  for (const [side, id, value, suits] of [
    ['when', 'energy_below', 1, true], ['when', 'energy_below', 0, false],
    ['when', 'energy_below', 'step', true],
    ['when', 'energy_below', 'a lot', false],
    ['when', 'energy_below', 2.5, false], ['do', 'sleep', 1, true],
    ['do', 'sleep', 10 ** 6, false], ['do', 'hold', 1, false],
    ['when', 'always', null, false],
  ]) assert.equal(rules.suits(entry(side, id), value), suits, `${id} ${value}`);
  // a value is kept across a change of entry where it still suits, and replaced
  // by the entry's first where it does not
  for (const [side, id, value, kept] of [
    ['do', 'sleep', 3, { id: 'sleep', value: 3 }],
    ['do', 'sleep', 'step', { id: 'sleep', value: 1 }],
    ['when', 'energy_below', 'step_and_strike',
     { id: 'energy_below', value: 'step_and_strike' }],
    ['do', 'hold', 3, { id: 'hold' }],
  ]) assert.deepEqual(rules.partFor(entry(side, id), { value }), kept);
});

test('each status has a sign of its own', () => {
  const statuses = [['not reached', 'not-reached'],
                    ['passed over', 'passed-over'],
                    ['tried and passed on', 'passed-on'],
                    ['acted on', 'acted-on'], ['halted here', 'halted-here']];
  const server = text('blood/bgc/cards/warnings.blood');
  for (const [status, css] of statuses) {
    assert.ok(server.includes(`"${status}"`), status);
    assert.equal(rules.statusMark(status).css, css);
  }
  assert.equal(new Set(statuses.map(([status]) =>
    rules.statusMark(status).sign)).size, 5);
  assert.equal(rules.statusMark('something else').sign, '?');
});

test('an entry the vocabulary does not offer is named not lost', () => {
  assert.equal(sentence(rule('always', 'not-in-the-vocabulary')),
               'always, not-in-the-vocabulary');
});

// --- the cards of Command

// every order, and each condition about a squad, each with how it reads
const COMMANDS = [
  ...ORDERS.flatMap(({ id, words, place }) => ['Lance', 'everyone'].map(
    (squad) => {
      const at = [3, 5].slice(2 - place);
      const where = [undefined, 5, at][place];
      return [{ when: { id: 'always' }, do: order(squad, id, where) },
              `always, order ${called(squad)} to ${filled(words, ...at)}`];
    })),
  [{ when: { id: 'formed_up', squad: 'Lance' }, do: { id: 'obey' } },
   'when the Lance squad has formed up, do as I was told'],
  [{ when: { id: 'fewer_left', squad: 'Moth', value: 3 },
     do: { id: 'report' } },
   'when the Moth squad has fewer than 3 left, report to headquarters'],
];

test('a command reads the same in the browser as on the server', () => {
  for (const [each, said] of COMMANDS) assert.equal(sentence(each), said);
  assert.ok(COMMANDS.some(([, said]) =>
    said === 'always, order everyone to go to column 3, row 5'));
});

test('a command card starts with a squad that is there', () => {
  // an entry chosen in the place of a part, and what it keeps of it
  for (const [side, id, was, now] of [
    ['do', 'order', { id: 'hold' }, order('Lance', 'flag')],
    ['do', 'order', order('Moth', 'line', 7), order('Moth', 'line', 7)],
    ['do', 'order', order('everyone', 'goto'),
     order('everyone', 'goto', [8, 8])],
    ['when', 'formed_up', { id: 'fewer_left', squad: 'Moth', value: 2 },
     { id: 'formed_up', squad: 'Moth' }],
    ['when', 'formed_up', { id: 'always' },
     { id: 'formed_up', squad: 'Lance' }],
  ]) {
    assert.deepEqual(rules.partFor(entry(side, id), was, VOCABULARY.squads),
                     now);
  }
});

test('a squad with nobody to hear it is said to be gone', () => {
  assert.deepEqual([{ squad: 'Lance' }, { squad: 'Moth' }, { squad: 'Crab' },
                    { squad: 'everyone' }, { id: 'hold' }]
    .map((each) => rules.goneSaid(VOCABULARY, each)),
  [null, 'no Moth is on the board', 'there is no Crab in the army', null,
   null]);
});

test('a renamed squad is named so by every card', () => {
  const list = COMMANDS.map(([each]) => each);
  const renamed = JSON.parse(JSON.stringify(list)
    .replaceAll('"squad":"Lance"', '"squad":"Spear"'));
  assert.notDeepEqual(renamed, list);
  assert.deepEqual(rules.renamed(list, 'Lance', 'Spear'), renamed);
});

test('a card that cannot work says why and what would mend it', () => {
  const gives = (squad, when = { id: 'always' }) => (
    { when, do: order(squad, 'flag') });
  const formed = { id: 'formed_up', squad: 'Lance' };
  const wrong = (at, kind, above = null) => ({ rule: at, kind, above });
  // lists of cards, what the server says is wrong with them, and what is said
  for (const [list, warnings, said] of [
    [[gives('Lance'), gives('Lance', formed)], [wrong(1, 'never', 0)],
     [null, 'never: card 1 always orders the Lance squad first, so this order '
       + 'is never given. Move this above card 1.']],
    [[gives('everyone', formed), gives('Lance', formed)],
     [wrong(1, 'never', 0)],
     [null, 'never: card 1 orders everyone first, so this order is never '
       + 'given. Move this above card 1.']],
    [[rule('always', 'hold'), rule('always', 'forward')],
     [wrong(1, 'never', 0)],
     [null, 'never: card 1 always ends the turn first, so this is never '
       + 'reached. Move this above card 1.']],
    [[rule('always', 'obey'), rule('always', 'report')], [wrong(1, 'late', 0)],
     [null, 'too late: a unit in its place stops at card 1, so headquarters '
       + 'never hears that it is there. Move this above card 1.']],
    [[gives('Lance', formed)], [wrong(0, 'unheard')],
     ['unheard: no Lance reports, so this is never so. Give the Lance "always, '
       + 'report to headquarters" as its first card.']],
    [[gives('Lance'), gives('everyone')],
     [wrong(0, 'ignored'), wrong(1, 'ignored')],
     ['ignored: no Lance does as it was told, so nobody carries this out. Give '
       + 'the Lance "always, do as I was told".',
      'ignored: no squad does as it was told, so nobody carries this out. Give '
       + 'a squad "always, do as I was told".']],
    // one this page does not know is not drawn
    [[rule('always', 'hold')], [wrong(0, 'new')], [null]],
  ]) {
    assert.deepEqual(list.map((_rule, at) => {
      const each = rules.warningOf(list, { warnings }, at);
      return each && `${each.word}: ${each.why}. ${each.mend}.`;
    }), said);
  }
  // and those are the kinds the server has
  const server = text('blood/bgc/cards/warnings.blood');
  for (const kind of ['never', 'late', 'unheard', 'ignored']) {
    assert.ok(server.includes(`("${kind}", `), kind);
  }
});
