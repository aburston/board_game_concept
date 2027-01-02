// The one dark scheme, held to the contrast the interface promises.

import assert from 'node:assert/strict';
import test from 'node:test';

import { found, lacks, light, source } from './page.mjs';

const SHEET = source('style.css');
const TOKENS = { black: '#000000', white: '#ffffff',
  ...Object.fromEntries(found(/(--[\w-]+):\s*(#[0-9a-f]{6});/g, SHEET)) };

const PLAYERS = ['--mine', '--theirs', '--third', '--fourth'];
const STATISTICS = ['--attack', '--health', '--energy', '--compute'];
const SOFT = ['--mine-soft', '--theirs-soft', '--accent-soft', '--warn-soft',
              '--danger-soft'];

function contrast(one, other) {
  const [dim, bright] = [light(TOKENS[one]), light(TOKENS[other])]
    .sort((a, b) => a - b);
  return (bright + 0.05) / (dim + 0.05);
}

/** Hold that each of some colours stands out from each of some others. */
function standsOut(drawn, behind, least) {
  for (const one of drawn) {
    for (const other of behind) {
      const by = contrast(one, other);
      assert.ok(by >= least, `${one} on ${other} is ${by}`);
    }
  }
}

test('the measure is right', () => {
  assert.ok(Math.abs(contrast('black', 'white') - 21) < 1e-6);
});

test('there is one scheme and it is dark', () => {
  lacks(SHEET, 'prefers-color-scheme');
  assert.deepEqual(found(/color-scheme:\s*([^;]+);/g, SHEET), [['dark']]);
  assert.ok(light(TOKENS['--page']) < 0.01);
});

test('text can be read', () => {
  standsOut(['--ink', '--ink-soft', '--accent', '--warn', '--danger',
             ...PLAYERS, ...STATISTICS], ['--page', '--card'], 4.5);
});

test('text can be read on a tint', () => {
  standsOut(['--ink', '--ink-soft'], SOFT, 4.5);
});

test('a colour can be read on its own tint', () => {
  for (const tint of SOFT) standsOut([tint.replace(/-soft$/, '')], [tint], 4.5);
});

test('the words on a main button can be read', () => {
  standsOut(['--page'], ['--accent'], 4.5);
});

test('what is drawn can be seen', () => {
  standsOut([...PLAYERS, ...STATISTICS, '--edge'],
            ['--page', '--card', ...SOFT], 3);
});

test('every colour a rule names is defined', () => {
  const defined = found(/(--[\w-]+):/g, SHEET).flat();
  const missing = found(/var\((--[\w-]+)/g, SHEET).flat()
    .filter((each) => !defined.includes(each));
  // set on the element that uses them rather than in the theme
  for (const each of missing) {
    assert.ok(['--letters', '--tail'].includes(each), each);
  }
});

// nothing pressed, chosen or gone wrong is coloured as a player
test('a player\'s colour means ownership and nothing else', () => {
  for (const selector of ['button\\.primary', 'button\\.danger', '\\.lost',
                          '\\.board \\.selected',
                          '\\.replay-controls \\.scrubber',
                          'ul\\.feed li\\.fought']) {
    const rules = found(new RegExp(`${selector}\\s*\\{([^}]*)\\}`, 'g'), SHEET);
    assert.ok(rules.length, selector);
    lacks(rules.flat().join(''), ...PLAYERS.map((token) => `var(${token}`));
  }
});
