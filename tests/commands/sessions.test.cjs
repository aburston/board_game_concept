// The commands, held to the sessions in sessions.txt: what is typed at each,
// and every word it answers.
//
// A session begins with `$` and the command, a line typed at it begins with
// `>`, and what follows is what was said, whichever way it was said. They are
// run in order in one directory, so a later one finds what an earlier left.
//
//     UPDATE=1 node --test tests/commands/
//
// writes down what is said now, to be read through before it is kept.

const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { copyFileSync, readFileSync, readdirSync, writeFileSync } = require('node:fs');
const path = require('node:path');
const { test } = require('node:test');

const { aHome, PROGRAM } = require('../served.cjs');

const KEPT = path.join(__dirname, 'sessions.txt');
const home = aHome();
for (const name of readdirSync(path.join(__dirname, 'files'))) {
  copyFileSync(path.join(__dirname, 'files', name), path.join(home, name));
}

const sessions = readFileSync(KEPT, 'utf8').split(/^(?=\$ )/m).map((text) => {
  const lines = text.split('\n');
  const title = lines[0].startsWith('#') ? '' : lines[0];
  return { text, title, typed: lines.filter((line) => line.startsWith('> '))
    .map((line) => line.slice(2)) };
});

/** Run a session to its end, or until it only waits for somebody else. */
function run(role, words, typed) {
  return new Promise((resolve, reject) => {
    const program = spawn(PROGRAM, [role, ...words], { cwd: home,
      env: { PATH: process.env.PATH, BOARD_GAME_NO_REDIRECT: '1' } });
    const quiet = setTimeout(() => program.kill(), 3000);
    const said = { stdout: '', stderr: '' };
    for (const way of ['stdout', 'stderr']) {
      program[way].setEncoding('utf8').on('data', (words_) => {
        said[way] += words_;
        quiet.refresh();
      });
    }
    program.on('error', reject);
    program.on('close', (status) => {
      clearTimeout(quiet);
      resolve({ ...said, status });
    });
    program.stdin.on('error', () => { /* it ended before it read it all */ });
    program.stdin.end(typed.map((line) => `${line}\n`).join(''));
  });
}

/** Run one and write it out as the file has it. */
async function held({ title, typed }) {
  const [, role, ...words] = title.slice(2).split(' ');
  const { stdout, stderr, status } = await run(role, words, typed);
  const prompt = `bgc${role}> `;
  const [before, ...answers] = stdout.split(prompt);
  const said = [title, before.trimEnd()];
  answers.forEach((answer, index) => {
    if (index < typed.length) said.push(`> ${typed[index]}`);
    said.push(answer.trimEnd());
  });
  said.push(stderr.trimEnd(), status ? `(ended with ${status})` : '');
  return `${said.filter(Boolean).join('\n')}\n\n`
    .replaceAll(home, '<home>');
}

test('every session is as it was', async () => {
  const now = [];
  for (const each of sessions) {
    now.push(each.title ? await held(each) : each.text);
    if (!process.env.UPDATE) assert.equal(now.at(-1).trimEnd(), each.text.trimEnd());
  }
  if (process.env.UPDATE) writeFileSync(KEPT, `${now.join('').trimEnd()}\n`);
});
