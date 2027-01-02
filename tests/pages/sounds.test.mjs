// What a turn sounds like: `sounds.js` is data and one function, and knows
// nothing of a browser.

import assert from 'node:assert/strict';
import test from 'node:test';

import { SOUNDS, soundsOf } from '../../pages/sounds.js';
import { sound } from '../../pages/voices.js';

const marks = (list) => new Map(list.map(([x, y, fallen]) => [
  `${x},${y}`, { x, y, fallen: Array(fallen).fill('unit') }]));
const heard = (list, events) => soundsOf(marks(list), events)
  .map((each) => each.name);

test('each square is heard once', () => {
  assert.deepEqual(heard([]), []);
  assert.deepEqual(heard([[1, 1, 0]]), ['strike']);
  assert.deepEqual(heard([[1, 1, 2]]), ['explosion']);
  assert.deepEqual(heard([[1, 1, 0], [2, 1, 1]]), ['explosion', 'strike']);
});

test('a flag falling comes before everything', () => {
  assert.deepEqual(heard([[0, 0, 0], [1, 1, 1]], [{ kind: 'flag_fallen' }]),
                   ['flag', 'explosion', 'strike']);
});

test('a crowded turn keeps what matters most', () => {
  const six = [0, 1, 2, 3, 4, 5];
  assert.deepEqual(
    heard([...six.map((x) => [x, 0, 0]), [0, 1, 1], [1, 1, 1]]),
    ['explosion', 'explosion', 'strike', 'strike']);
  assert.deepEqual(
    heard(six.map((x) => [x, 2, 1]), [{ kind: 'flag_fallen' }]),
    ['flag', 'explosion', 'explosion', 'explosion']);
});

// whatever order its events came in, and nothing left to chance
test('a turn always sounds the same', () => {
  const list = [[3, 2, 0], [1, 5, 1], [0, 0, 0]];
  const one = soundsOf(marks(list), []);
  assert.deepEqual(one, soundsOf(marks(list.slice().reverse()), []));
  assert.equal(new Set(one.map((each) => each.after)).size, 3);
});

// those of buttons and results: a blow and a fall are only noises
test('every sound is in one key', () => {
  const key = [9, 11, 0, 2, 4, 5, 7];
  assert.deepEqual(Object.entries(SOUNDS).flatMap(([name, rows]) => rows
    .filter((row) => row.voice !== 'noise' && name !== 'explosion'
      && !key.includes(row.note % 12)).map((row) => [name, row.note])), []);
});

// a wave of 32 steps has a trace of its 31st and 33rd harmonics, and no more.
// Drawn wrongly they are as loud as the note, and under a low note held for
// long are a whine that never stops
test('no voice whistles above its note', () => {
  const made = [];
  const param = () => new Proxy({}, { get: () => () => {} });
  const node = () => ({ gain: param(), frequency: param(), detune: {},
    connect() {}, start() {}, stop() {}, setPeriodicWave() {} });
  const context = { sampleRate: 100, createGain: node, createOscillator: node,
    createBuffer: (_count, length) => ({
      getChannelData: () => new Float32Array(length) }),
    createPeriodicWave: (real, imag) => {
      made.push(Array.from(real, (each, at) => Math.hypot(each, imag[at])));
    } };
  sound(context, node(), 0, { voice: 'triangle', note: 45, length: 1,
                              gain: 1 });
  const waves = made.map((wave) => ({ note: wave[1],
    above: Math.max(0, ...wave.slice(17)),
    top: Math.max(0, ...wave.slice(24)) }));
  const smooth = waves.pop();
  const high = waves.map((wave) => wave.top / wave.note);
  assert.equal(high.length, 4);
  // a narrow pulse is bright by nature, and still far under its note
  assert.ok(Math.max(...high) < 0.12);
  assert.ok(high.at(-1) < 0.05);
  // what is held for long has none at all, and is within 1 dB of the triangle
  assert.ok(smooth.above < smooth.note / 1000);
  assert.ok(Math.abs(smooth.note / waves.at(-1).note - 1) < 0.1);
});
