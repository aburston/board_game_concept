// The server inside the app, without the phone: `bgc app`, which the app
// starts and reads a line from. What it is told is in blood/commands/app.blood.

const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { createInterface } = require('node:readline');
const { afterEach, test } = require('node:test');

const { aHome, PAGES, PROGRAM } = require('../served.cjs');

// not the app's own, which a phone's worth of it may have on this machine
const PORT = '45688';

const started = [];
// whatever a test that failed has left going is ended
afterEach(() => Promise.all(started.splice(0).map((program) => {
  program.kill();
  return program.exitCode === null && program.signalCode === null
    && new Promise((resolve) => { program.once('exit', resolve); });
})));

function start(home) {
  const program = spawn(PROGRAM, ['app', '--base-path', home, '--port', PORT],
                        { env: { BOARD_GAME_PAGES: PAGES } });
  started.push(program);
  const lines = createInterface({ input: program.stdout })[Symbol.asyncIterator]();
  const ended = new Promise((resolve) => { program.on('exit', resolve); });
  const line = async () => (await lines.next()).value;
  return { program, line, ended,
    async opened() {
      const [url, token, key] = (await line()).split(' ');
      return { url, token, key, ask: async (method, where, body, cookies) => {
        const answer = await fetch(url + where, { method, body: body && JSON.stringify(body),
          headers: { 'Content-Type': 'application/json',
            Cookie: cookies ?? `bgc_session=${token}; bgc_app=${key}` } });
        return { status: answer.status, text: await answer.text() };
      } };
    } };
}

test('it opens signed in, as the same player each time', async () => {
  const home = aHome();
  let app = start(home);
  let held = await app.opened();
  assert.equal(held.url, `http://127.0.0.1:${PORT}/`);
  const { text } = await held.ask('GET', 'accounts/current');
  assert.match(text, /"username": ?"player"/);
  assert.match(text, /"one_player": ?true/);
  assert.match(text, /"multiplayer": ?false/);
  await held.ask('POST', 'campaign/steps/basics-1/fight');
  const won = (await held.ask('GET', 'campaign')).text;
  // signed out, and asked for again by an app whose screen was made again
  assert.equal((await held.ask('DELETE', 'sessions/current')).status < 300, true);
  assert.equal((await held.ask('GET', 'campaign')).status, 401);
  app.program.stdin.write('\n');
  const again = await app.opened();
  assert.equal(again.key, held.key);
  assert.equal((await again.ask('GET', 'campaign')).text, won);
  // it ends when what started it does
  app.program.stdin.end();
  assert.equal(await app.ended, 0);
  app = start(home);
  held = await app.opened();
  assert.equal((await held.ask('GET', 'campaign')).text, won);
  assert.equal((await held.ask('GET', 'campaign', undefined,
    `bgc_session=${again.token}; bgc_app=${held.key}`)).status, 401,
  'the last token still opens it');
  app.program.kill();
  await app.ended;
});

test('nothing is answered without the key, and nobody knows a password', async () => {
  const app = start(aHome());
  const { ask, token } = await app.opened();
  for (const [method, where, body] of [['GET', ''], ['GET', 'static/api.js'],
    ['GET', '_/health'], ['GET', 'campaign'], ['GET', 'nowhere'], ['PUT', 'nowhere'],
    ['POST', 'accounts', { username: 'intruder', password: 'long enough' }]]) {
    for (const cookies of ['', `bgc_session=${token}`, 'bgc_app=guess']) {
      assert.deepEqual(await ask(method, where, body, cookies), { status: 403, text: '' },
                       `${method} /${where}`);
    }
  }
  for (const name of ['admin', 'observer']) {
    assert.equal((await ask('POST', 'sessions',
      { username: name, password: name })).status, 401);
  }
  app.program.kill();
  await app.ended;
});

test('a port somebody else has is told in words', async () => {
  const first = start(aHome());
  await first.opened();
  const second = start(aHome());
  assert.match(await second.line(), new RegExp(`^! port ${PORT} .*already in use`));
  assert.equal(await second.ended, 1);
  first.program.kill();
  await first.ended;
});
