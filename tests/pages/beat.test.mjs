// The beat turns are shown on: a few lines of arithmetic with the page's clock
// in it, given a clock of the test's own and asked what it would do over many
// turns.

import assert from 'node:assert/strict';
import test from 'node:test';

import { clock } from './page.mjs';

// one of its own, which no soundtrack leads
const beat = await import('../../pages/beat.js?alone');

/** Shows `count` turns, each found to be late by `late(turn)`, and answers
    when. */
function show(count, beats, late) {
  clock.at = 137.5;
  beat.begin();
  const times = [];
  let last = 0;
  for (let turn = 1; turn <= count; turn += 1) {
    const due = beat.dueAfter(last, beats, clock.at);
    clock.at = Math.max(clock.at, beat.timeOf(due) + late(turn));
    last = beat.dueAfter(last, beats, clock.at);
    clock.at = Math.max(clock.at, beat.timeOf(last));
    times.push(clock.at - 137.5);
  }
  return times;
}

for (const [beats, length] of [[4, 2000], [2, 1000], [1, 500], [0.5, 250]]) {
  test(`deadlines never drift: ${beats} beats a turn`, () => {
    assert.deepEqual(show(30, beats, () => 20),
                     Array.from({ length: 30 }, (_, at) => (at + 1) * length + 20));
  });
}

test('a turn that is late waits for the next beat', () => {
  assert.deepEqual(show(4, 1, (turn) => (turn === 2 ? 1200 : 0)),
                   [500, 2500, 3000, 3500]);
});

// a timer never wakes early. Sent on to the beat after for that, a turn that
// was once late would wait for ever
test('who waits for the next beat and wakes after it has it', () => {
  clock.at = 0;
  beat.begin();
  const first = beat.dueAfter(0, 1, 700);
  assert.deepEqual([first, ...[0.4, 3, 49].map((after) =>
    beat.dueAfter(0, 1, beat.timeOf(first) + after))], [4, 4, 4, 4]);
});

test('at the fastest speed a late turn waits for half a beat', () => {
  assert.deepEqual(show(4, 0.5, (turn) => (turn === 2 ? 100 : 0)),
                   [250, 750, 1000, 1250]);
});

// after an odd number of half beats, a turn of a beat or more
test('a longer turn begins on a whole beat', () => {
  beat.begin(0);
  assert.deepEqual([1, 2, 0.5].map((beats) => beat.dueAfter(3, beats, 760)),
                   [6, 8, 4]);
});

test('units arrive by halfway', () => {
  assert.deepEqual([4, 2, 1, 0.5].map(beat.arrival), [250, 250, 250, 125]);
});

// a turn waiting for a beat waits for the same one, a little moved
test('something else may lead and the count goes on', () => {
  beat.begin(0);
  const before = beat.timeOf(20);
  beat.lead(2012);
  const moved = beat.timeOf(20);
  clock.at = 9999;
  beat.begin();
  const kept = beat.timeOf(20);
  beat.unled();
  assert.deepEqual([before, moved, kept, beat.timeOf(20)],
                   [5000, 5012, 5012, 5012]);
});
