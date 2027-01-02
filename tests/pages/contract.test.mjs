// The page and the server agree about the words they use: what the page says is
// looked for where the server's sources read it.

import assert from 'node:assert/strict';
import test from 'node:test';

import { DIRECTIONS } from '../../pages/api.js';
import { constant } from './blood.mjs';
import { found, has, source, text } from './page.mjs';

const API = source('api.js');
const KINDS = new Set(found(/kind: '(\w+)'/g, API).flat());
const GRAMMAR = text('blood/commands/grammar.blood');
const VIEWS = constant('game/web/views.blood', 'VIEWS');

// `api.js` names the four directions; the engine numbers them, as `unit.h` says
test('the page\'s directions are the engine\'s', () => {
  const header = constant('bgc/tables.blood', 'UNIT_H');
  assert.deepEqual(DIRECTIONS.map((each) => each.word),
                   ['north', 'east', 'south', 'west']);
  for (const { word, value } of DIRECTIONS) {
    has(header, `#define ${word.toUpperCase()} ${value}\n`);
  }
});

// every `kind` the page builds is a command the server can rebuild
test('the page\'s command records are the ones the server reads', () => {
  const read = found(/"(\w+)"(?= => \.\w+ \{| \| ")/g,
                     text('blood/bgc/play/draft.blood')).flat();
  assert.ok(KINDS.size);
  for (const kind of KINDS) assert.ok(read.includes(kind), kind);
});

// `api.js` names paths, and the server has to have them: one it builds and the
// server does not offer is a screen that half loads
test('every seat endpoint the page calls exists', () => {
  const server = text('blood/game/web/games.blood').split('fn about_seat(')[1];
  const offered = new Set([
    ...found(/"(?:GET|POST) (\w+) \d"/g, server).flat(),
    ...found(/what == "(\w+)"/g, server).map(([what]) => `wait/${what}`)]);
  // what the page fills in, a view's subject or a wait's budget, is no part of it
  const called = found(/\$\{seatPath\(gameno, number\)\}\/([\w/]+)/g, API)
    .map(([path]) => path.replace(/\/$/, ''));
  assert.ok(called.length);
  for (const path of called) {
    assert.ok(offered.has(path), `api.js calls ${path} and nothing serves it`);
  }
});

// one contract, and both clients can say everything it says. A view the browser
// draws and nobody can ask for at a prompt is a thing you can only find out by
// opening a browser - which is how the browser stops being a client and starts
// being the product
test('every view the page reads is readable from a command line', () => {
  const shown = found(/\("(\w+)", "show /g, GRAMMAR).flat();
  assert.deepEqual(VIEWS.filter((view) => !shown.includes(view)), []);
});

// the same for the commands: `api.js` builds them, the grammar takes them
test('every command the page sends can be typed', () => {
  const typed = new Set(found(/kind: "(\w+)", words:/g, GRAMMAR).flat());
  // typed as `set program <type> <file>`, which reads the file and sends the
  // text
  assert.ok(typed.has('set_program_file'));
  assert.deepEqual([...KINDS].filter((kind) =>
    !typed.has(kind) && kind !== 'set_program'), []);
});

test('the page asks only for views that exist', () => {
  const asked = ['app.js', 'play.js', 'armoury.js'].flatMap((name) =>
    found(/readView\([^,]+,[^,]+, '(\w+)'\)/g, source(name)).flat());
  assert.ok(asked.length);
  for (const subject of asked) assert.ok(VIEWS.includes(subject), subject);
});
