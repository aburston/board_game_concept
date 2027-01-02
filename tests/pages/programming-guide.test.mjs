// `PROGRAMMING_GUIDE.md` is held to the language it describes.
//
// Every fenced block marked `c` is run through the system's C compiler where
// there is one. The copy of `unit.h` is the header the game ships, the cost
// tables are the compiler's own, row for row, and the default hunter the guide
// reads through is the one the catalogue ships.

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';

import { constant, program } from './blood.mjs';
import { between, count, found, has, lacks, recorded, text } from './page.mjs';

const GUIDE = text('PROGRAMMING_GUIDE.md');
const BLOCKS = found(/```c\n([^]*?)```/g, GUIDE).flat();
const isTheHeader = (block) => block.includes('#ifndef UNIT_H');
const PROGRAMS = BLOCKS.filter((block) => !isTheHeader(block));
const UNIT_H = constant('bgc/tables.blood', 'UNIT_H');
// the cost table as the server was recorded serving it
const COSTS = recorded('prices.jsonl').find((each) => each.kind === 'costs')
  .answer;

/** The text of one `## ` section of the guide, by its heading. */
const section = (heading) => GUIDE.split(`\n## ${heading}`)[1]
  .split('\n## ')[0];

test('the guide has C examples', () => {
  assert.ok(PROGRAMS.length >= 15);
});

test('the guide has no examples in the old languages', () => {
  lacks(GUIDE, '```asm');
  // the machine's own words appear once, as the machine code of the program
  // above them, in the section that is about asking for them
  assert.equal(count(GUIDE, '```forth'), 1);
  has(section('12. The machine code'), '```forth');
});

test('the header shown is the one the game ships', () => {
  const headers = BLOCKS.filter(isTheHeader);
  assert.equal(headers.length, 1);
  assert.equal(headers[0].trim(), UNIT_H.trim());
});

const hasCc = !spawnSync('cc', ['--version']).error;

test('a C compiler accepts every example',
     { skip: !hasCc && 'no C compiler installed' }, () => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'guide-'));
  try {
    fs.writeFileSync(path.join(folder, 'unit.h'), UNIT_H);
    for (const block of PROGRAMS) {
      const done = spawnSync('cc', ['-std=c11', '-fsyntax-only', '-Wall',
        '-Wextra', '-Werror', '-I', folder, '-x', 'c', '-'],
      { input: block, encoding: 'utf8' });
      assert.equal(done.status, 0, `${block}\n${done.stderr}`);
    }
  } finally {
    fs.rmSync(folder, { recursive: true, force: true });
  }
});

/** The rows of a cost table: what it is, its ticks, an example and the ticks of
    the example's line. */
const rowsOf = (said) => found(
  /^\| (.+?) \| (\d+) \| `(.+?)` \| (\d+) \| .* \|$/gm, said)
  .map(([what, ticks, example, line]) =>
    [what.replaceAll('\\|', '|'), Number(ticks), example, Number(line)]);

// every operation and every function, at the compiler's own prices and with its
// own examples, in its order, and nothing else
test('the cost tables are the compiler\'s', () => {
  const costs = section('8. What everything costs');
  assert.deepEqual(rowsOf(between(costs, '### Operations', '### Functions')),
                   COSTS.operations.map((row) =>
                     [row.what, row.ticks, row.example, row.line_ticks]));
  assert.deepEqual(rowsOf(between(costs, '### Functions', '### The machine')),
                   COSTS.builtins.map((row) => [`\`${row.prototype}\``,
                     row.ticks, row.example, row.line_ticks]));
});

test('the limits stated are the machine\'s', () => {
  const machine = ['bgc/rules/machine.blood', 'bgc/tables.blood'];
  const limits = {
    ticks_per_compute: constant(machine[0], 'TICKS_PER_COMPUTE'),
    max_sleep: constant(machine[0], 'MAX_SLEEP'),
    cell_bits: 32,
    memory_cells: constant(machine[1], 'MEMORY_CELLS'),
    data_depth: constant(machine[1], 'DATA_DEPTH'),
    call_depth: constant(machine[1], 'CALL_DEPTH') };
  for (const [name, value] of Object.entries(limits)) {
    assert.equal(COSTS[name], value, name);
  }
  has(section('8. What everything costs').split('### The machine')[1],
      `**${limits.ticks_per_compute} ticks**`, `**${limits.cell_bits} bits**`,
      `**${limits.memory_cells} cells**`, `**${limits.data_depth} cells**`,
      `**${limits.call_depth} deep**`, `**${limits.max_sleep} turns**`);
});

// its lines, and that they add up: what each costs is the compiler's to say
test('the listing shown is the sentry\'s', () => {
  const sentry = PROGRAMS.find((block) => block.includes('/* sentry:'));
  const listing = between(GUIDE, 'Sentry: compute 2, ', 'a straight run costs');
  const lines = found(/^ +(\d+) +(-|\d+)(?:  (.*))?$/gm, listing);
  assert.deepEqual(lines.map(([number, , said]) => [Number(number), said || '']),
                   sentry.trimEnd().split('\n').map((said, at) =>
                     [at + 1, said]));
  const total = lines.reduce((sum, [, ticks]) => sum + (Number(ticks) || 0), 0);
  has(GUIDE, `a straight run costs ${total} ticks\n`);
});

test('the guide reads the default hunter as shipped', () => {
  has(GUIDE, program('bgc/play/army.blood', 'HUNTER')
    .replaceAll('@need@', '3').replaceAll('@target@', 'enemy_flag()'));
});
