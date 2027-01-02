// The page and its modules, which are served as they were written: no build step
// and no package manager.

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';

import { MODULES, found, has, lacks, names, source } from './page.mjs';

// everything it draws it fetches through the guarded contract
test('the page holds no game state', () => {
  lacks(source('index.html'), 'units', 'password_hash', 'seats', 'board.rows');
});

// nothing under `pages/` is generated, and nothing needs installing
test('there is no build step', () => {
  assert.deepEqual(names('pages').sort(), [...[
    'app', 'api', 'board', 'lobby', 'armoury', 'play', 'sprites', 'blocks',
    'campaign', 'rules', 'level', 'workshop', 'pages', 'program-editor',
    'turns', 'zooming', 'beat', 'voices', 'sounds', 'sound', 'sound-control',
    'music', 'themes', 'works', 'settings', 'saves', 'covered', 'explain',
    'soundtrack'].map((name) => `${name}.js`), 'index.html', 'style.css'].sort());
});

// a missing sibling is a blank page, and nothing else would catch it
test('every module the page imports exists', () => {
  const held = names('pages');
  for (const name of [...MODULES, 'index.html']) {
    const said = source(name);
    for (const [asked] of [...found(/from\s+'\.\/([\w.-]+)'/g, said),
                           ...found(/src="\/static\/([\w./]+)"/g, said)]) {
      assert.ok(held.includes(asked), `${name} asks for ${asked}`);
    }
  }
});

test('the page loads its entry module', () => {
  has(source('index.html'), 'type="module"', '/static/app.js');
});

// a syntax error in one module is a blank page, and nothing else here would say
// which
test('every module parses as a module', () => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'pages-'));
  try {
    for (const name of MODULES) {
      // named so that it is read as a module, as a browser reads it
      const copy = path.join(folder, name.replace(/\.js$/, '.mjs'));
      fs.writeFileSync(copy, source(name));
      const done = spawnSync(process.execPath, ['--check', copy],
                             { encoding: 'utf8' });
      assert.equal(done.status, 0, done.stderr);
    }
  } finally {
    fs.rmSync(folder, { recursive: true, force: true });
  }
});

// inline, so a browser asking for one does not miss on every page
test('the page carries its own icon', () => {
  has(source('index.html'), 'rel="icon"', 'data:image/svg+xml');
});
