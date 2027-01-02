// The server as anybody reaches it: the page and its files, who is answered
// what, and many asking at once. What it answers the page's requests is held
// to what was recorded, by blood/checks/requests_tests.blood.

const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const { after, before, test } = require('node:test');

const { aHome, PAGES, PROGRAM, serve } = require('../served.cjs');
const { basics, hacker, ladder } = require('../levels.cjs');
const { proofs } = require('../walks/levels.json');

let s;
before(async () => { s = await serve(); });
after(() => s.stop());

const get = (where, headers = {}, options = {}) => fetch(s.base + where,
  { headers, ...options });
/** Ask for an address just as it is written, dots and all. */
const raw = (where) => new Promise((resolve, reject) => {
  const { hostname, port } = new URL(s.base);
  require('node:http').get({ hostname, port, path: where }, (answer) => {
    answer.resume();
    resolve(answer.statusCode);
  }).on('error', reject);
});

test('the page and each of its files are served to anybody', async () => {
  const page = await get('/');
  assert.equal(page.status, 200);
  assert.match(page.headers.get('content-type'), /^text\/html/);
  assert.equal(await page.text(), fs.readFileSync(path.join(PAGES, 'index.html'), 'utf8'));
  for (const name of fs.readdirSync(PAGES)) {
    const file = await get(`/static/${name}`);
    assert.equal(file.status, 200, name);
    const kind = { '.js': /javascript/, '.css': /^text\/css/, '.html': /^text\/html/ };
    assert.match(file.headers.get('content-type'), kind[path.extname(name)], name);
    assert.equal(await file.text(), fs.readFileSync(path.join(PAGES, name), 'utf8'), name);
  }
});

test('a file that has not changed is not sent again', async () => {
  const first = await get('/static/api.js');
  const tag = first.headers.get('etag');
  const again = await get('/static/api.js', tag ? { 'If-None-Match': tag }
    : { 'If-Modified-Since': first.headers.get('last-modified') });
  assert.equal(again.status, 304);
});

test('nothing outside the page\'s files is served', async () => {
  for (const where of ['/static/../blood/workspace.blood', '/static/%2e%2e/build.sh',
    '/static//etc/passwd', '/static/nothing.js', '/static/../accounts.sqlite3']) {
    assert.equal(await raw(where), 404, where);
  }
  // a separator that is hidden is not an address at all
  assert.equal(await raw('/static/..%2fbuild.sh'), 400);
});

test('an address that is the page\'s own is answered with the page', async () => {
  for (const where of ['/login', '/play/1/2', '/setup/1/0', '/lobby', '/anything']) {
    const answer = await get(where);
    assert.equal(answer.status, 200, where);
    assert.match(answer.headers.get('content-type'), /^text\/html/, where);
  }
});

test('an address that is not there is refused in JSON where a program asks', async () => {
  for (const [where, options, status] of [
    ['/accounts/nobody', {}, 404], ['/_/nothing', {}, 404], ['/games', {}, 401],
    ['/login', { headers: { Accept: 'application/json' } }, 404],
    ['/not-a-route', { method: 'POST' }, 404]]) {
    const answer = await fetch(s.base + where, options);
    assert.equal(answer.status, status, where);
    assert.match(answer.headers.get('content-type'), /json/, where);
    assert.equal(typeof (await answer.json()).error, 'string', where);
  }
});

test('what is not JSON, or is not what was wanted, is refused', async () => {
  for (const body of ['', '{', '[]', '7', '{"username": 7}', '\xff\xfe']) {
    const answer = await fetch(`${s.base}/accounts`, { method: 'POST', body,
      headers: { 'Content-Type': 'application/json' } });
    assert.equal(answer.status, 400, JSON.stringify(body));
  }
  assert.equal((await s.ask(null, 'GET', '/_/health')).status, 200);
});

test('the lobby gives a seat to whom it says it will', async () => {
  await s.aGame('lobby', { 1: 'ada' });
  await s.change('admin', 'lobby', 0, []);
  assert.equal((await s.ask('bob', 'POST', '/games/lobby/seats/1')).status, 400);
  assert.equal((await s.ask('observer', 'POST', '/games/lobby/seats/1')).status, 403);
  // one that holds a seat still has the whole game to look at
  await s.done('ada', 'DELETE', '/games/lobby/seats/1');
  assert.equal((await s.ask('admin', 'POST', '/games/lobby/seats/1')).status, 201);
  for (const number of [0, 1, 1000]) {
    assert.equal((await s.ask('admin', 'GET',
      `/games/lobby/players/${number}/views/board`)).status, 200);
  }
  for (const number of [0, 1, 1000]) {
    assert.equal((await s.ask('ada', 'GET',
      `/games/lobby/players/${number}/state`)).status, 403);
  }
});

test('a game is played by two, each shown what it may see', async () => {
  await s.aGame('two', { 1: 'ada', 2: 'bob' });
  await s.change('ada', 'two', 1, [], true);
  const waiting = s.ask('ada', 'GET', '/games/two/players/1/wait/turn?budget=20');
  const early = await s.done('bob', 'GET', '/games/two/players/2/views/units');
  assert.ok(early.units.every(({ player }) => player === 2), 'bob sees ada\'s setup');
  await s.change('bob', 'two', 2, [], true);
  assert.equal((await waiting).status, 200);
  const turns = [];
  for (const [who, number] of [['ada', 1], ['bob', 2], ['observer', 1000]]) {
    const where = `/games/two/players/${number}/turns`;
    turns.push((await s.done(who, 'GET', where)).turns);
    assert.equal((await s.ask(who, 'GET', `${where}/999`)).status, 404);
  }
  assert.ok(turns[0].length > 1);
  assert.deepEqual(turns[1], turns[0]);
  assert.deepEqual(turns[2], turns[0]);
});

test('many asking at once are all answered', async () => {
  const proof = proofs['1'];
  await s.havingWon('many', { basics: 8 });
  await s.armed('many', proof);
  await s.done('many', 'POST', '/campaign/steps/1/fight');
  const seen = {};
  await Promise.all(Array.from({ length: 12 }, async (_, who) => {
    for (let each = 0; each < 40; each += 1) {
      const fights = who === 0 && each % 8 === 0;
      const { status } = await s.ask('many', fights ? 'POST' : 'GET',
        fights ? '/campaign/steps/1/fight'
          : who % 3 ? `/campaign/steps/1/fights/latest/turns/${1 + (each % 5)}`
            : '/campaign');
      seen[status] = (seen[status] || 0) + 1;
    }
  }));
  assert.deepEqual(seen, { 200: 480 });
});

test('every level can be won, a chapter after another', async () => {
  const who = 'champion';
  const win = async (level) => {
    const { fight } = await s.done(who, 'POST', `/campaign/steps/${level}/fight`);
    assert.equal(fight.result, 'won', level);
  };
  for (const { key, units, flag } of basics) {
    const { formation } = await s.done(who, 'GET', `/campaign/steps/${key}/formation`);
    await s.arrange(who, key, units, flag || formation.flag);
    await win(key);
  }
  assert.equal(ladder.length, 24);
  for (const { key, types, units, flag } of ladder) {
    await s.armed(who, { step: key, types, units, flag: { name: flag } });
    await win(key);
  }
  await s.havingWon(who, { hacker: 7 });
  const where = '/campaign/steps/hacker-8';
  for (const type of hacker.types) await s.done(who, 'POST', `${where}/types`, type);
  await s.arrange(who, 'hacker-8', hacker.units, hacker.flag.name);
  await win('hacker-8');
});

test('what was written is there when the server is started again', async () => {
  const home = aHome();
  const first = await serve({ home });
  await first.havingWon('ada', { basics: 3 });
  const before_ = await first.done('ada', 'GET', '/campaign');
  const token = await first.token('ada');
  await first.stop();
  const second = await serve({ home });
  second.tokens.ada = token;
  assert.deepEqual(await second.done('ada', 'GET', '/campaign'), before_);
  await second.stop();
});

test('what the Python game kept in YAML is refused by name and left alone', async () => {
  const home = aHome();
  const keep = (name) => {
    fs.mkdirSync(path.dirname(path.join(home, name)), { recursive: true });
    fs.writeFileSync(path.join(home, name), 'old');
  };
  keep('accounts/accounts.yaml');
  const other = await serve({ home });
  const who = { username: 'admin', password: 'admin' };
  const refused = async (answer, name) => {
    assert.ok(answer.status >= 400);
    assert.match(answer.body.error, /YAML/);
    assert.ok(answer.body.error.includes(name), answer.body.error);
  };
  await refused(await other.ask(null, 'POST', '/sessions', who), 'accounts/accounts.yaml');
  assert.deepEqual(fs.readdirSync(home), ['accounts']);
  fs.rmSync(path.join(home, 'accounts'), { recursive: true });
  keep('games/_7/data/board.yaml');
  const where = '/games/7/players/0/views/board';
  await refused(await other.ask('admin', 'GET', where), 'games/_7/data/board.yaml');
  const account = await other.account('ada');
  keep(`campaigns/${account}/campaign.yaml`);
  await refused(await other.ask('ada', 'GET', '/campaign'), 'campaign.yaml');
  await other.stop();
});

test('a server that cannot start says why', () => {
  const { port } = new URL(s.base);
  for (const [words, why] of [[['--port', port], /another program may have it/],
    [['--port', '70000'], /up to 65535/], [['--host', 'nowhere'], /takes an address/],
    [['--nonsense'], /--nonsense/]]) {
    const { status, stderr } = spawnSync(PROGRAM, ['apiserver', '--base-path', aHome(),
      ...words], { encoding: 'utf8', timeout: 10000 });
    assert.ok(status > 0, words.join(' '));
    assert.match(stderr, why);
  }
});
