// What the server's own sources say, for the page and the guides to be held
// to. They are read as text: a fact is looked for where it is written down.

import assert from 'node:assert/strict';

import { found, recorded, text } from './page.mjs';

/** A list of texts, or a number, that a file holds under a name. */
export function constant(path, name) {
  const said = text(`blood/${path}`).match(
    new RegExp(`const ${name}: [^=]+ = (\\[[^\\]]*\\]|[^\\n]+)`));
  assert.ok(said, `${path} has no ${name}`);
  return said[1].startsWith('[')
    ? found(/"([^"]*)"/g, said[1]).flat() : JSON.parse(said[1]);
}

/** A C program a file holds under a name. */
export const program = (path, name) => text(`blood/${path}`).match(
  new RegExp(`const ${name}: str = r#"([^]*?)"#`))[1];

// --- the cards

const VOCABULARY = text('blood/bgc/cards/vocabulary.blood');

const takes = (said) => {
  const ranged = said.match(
    /takes: \.(Number|Amount) \{ low: (\d+), high: (\d+) \}/);
  if (ranged) {
    return { kind: ranged[1], low: Number(ranged[2]), high: Number(ranged[3]) };
  }
  const named = said.match(/takes: \.(\w+)/);
  return { kind: named ? named[1] : 'Nothing' };
};

/** Every card, in the order of the vocabulary. */
export const CARDS = found(
  /Card \{ side: \.(\w+), id: "(\w+)", words: "([^"]*)", step: (\d+), (.*) \}/g,
  VOCABULARY)
  .map(([side, id, words, step, rest]) => ({
    side: side.toLowerCase(), id, words, step: Number(step),
    takes: takes(rest), squad: rest.includes('squad: true') }));
assert.equal(CARDS.length, Number(VOCABULARY.match(/CARDS: \[Card; (\d+)\]/)[1]));

/** Every order one unit may give others. */
export const ORDERS = found(
  /Order \{ id: "(\w+)", number: \d+, words: "([^"]*)", step: (\d+), place: (\d)/g,
  VOCABULARY)
  .map(([id, words, step, place]) => ({ id, words, step: Number(step),
                                        place: Number(place) }));
assert.equal(ORDERS.length,
             Number(VOCABULARY.match(/ORDERS: \[Order; (\d+)\]/)[1]));

/** The last step of the ladder, from which the levels of Command go on. */
export const LAST_STEP = constant('bgc/cards/rules.blood', 'LAST_STEP');

/** The move a forced move is the twin of, or null for any other card. */
export const twinOf = (card) => {
  const move = card.id.replace(/^force_/, '');
  return move !== card.id && CARDS.some((each) => each.id === move)
    ? move : null;
};

/** What the server serves the rule editor once everything is unlocked. */
export const LISTING = recorded('listings.jsonl').at(-1);
assert.deepEqual(
  [...LISTING.conditions, ...LISTING.actions].map((each) => each.id).sort(),
  CARDS.map((each) => each.id).sort());

/** Lists of rules the server priced, each with what it said of them. */
export const PRICED = recorded('cards.jsonl').filter((each) => each.price);

// --- the levels

/** Every level's key and chapter, in the order of the book. */
export const LEVELS = ['basics', 'workshop', 'command', 'freeplay', 'hacker']
  .flatMap((chapter) => [
    ...(chapter === 'freeplay'
      ? constant('bgc/campaign/doctrines.blood', 'OFFERED')
        .map((name) => ({ key: `doctrine-${name}`, chapter })) : []),
    ...found(/chapter: \.\w+\s+number: (\d+)/g,
             text(`blood/bgc/campaign/${chapter}.blood`))
      .map(([number]) => ({ chapter,
        key: chapter === 'workshop' ? number : `${chapter}-${number}` })),
  ]);
