// A server of the game to test against: the program `./build.sh` makes, with a
// home of its own that is gone when the test is.
//
// Most of what a test wants there is done as anybody does it, by asking the
// server. What would take too long, such as having won a dozen levels, is
// written into the save.

const { spawn } = require('node:child_process');
const { existsSync, mkdtempSync, rmSync } = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { DatabaseSync } = require('node:sqlite');

const ROOT = path.join(__dirname, '..');
const PROGRAM = process.env.BOARD_GAME_PROGRAM
  || path.join(ROOT, 'build', 'bgc');
const PAGES = path.join(ROOT, 'pages');
const PASSWORD = 'player-secret';
const OBSERVER_PASSWORD = 'observer-secret';

const LEVELS = { basics: 8, workshop: 8, command: 8, hacker: 8 };

// what is left running and lying about when the process ends
const homes = new Set();
const running = new Set();
process.on('exit', () => {
  for (const program of running) program.kill();
  for (const home of homes) rmSync(home, { recursive: true, force: true });
});

/** A directory that is removed when the process ends. */
function aHome() {
  const home = mkdtempSync(path.join(os.tmpdir(), 'bgc-'));
  homes.add(home);
  return home;
}

class Served {
  constructor(home, base, program) {
    Object.assign(this, { home, base, program, tokens: {} });
  }

  stop() {
    return new Promise((resolve) => {
      this.program.once('exit', resolve);
      this.program.kill();
    });
  }

  /** What the server answers `who`, as { status, body }. */
  async ask(who, method, where, body) {
    const headers = {};
    if (who) headers.Authorization = `Bearer ${await this.token(who)}`;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    const answer = await fetch(this.base + where, {
      method, headers, body: body === undefined ? body : JSON.stringify(body) });
    const text = await answer.text();
    return { status: answer.status, body: text ? JSON.parse(text) : null,
             headers: answer.headers };
  }

  /** The same of something that has to be done. */
  async done(who, method, where, body) {
    const answer = await this.ask(who, method, where, body);
    if (answer.status >= 300) {
      throw new Error(`${method} ${where}: ${answer.status} ${
        JSON.stringify(answer.body)}`);
    }
    return answer.body;
  }

  /** The token of an account, which is registered if it is a new name. The
      two that are there from the start are given another password first. */
  async token(who) {
    if (this.tokens[who]) return this.tokens[who];
    const kept = who === 'admin' || who === 'observer';
    const password = who === 'observer' ? OBSERVER_PASSWORD : PASSWORD;
    const signIn = async (given) => {
      const answer = await this.ask(null, 'POST', '/sessions',
                                    { username: who, password: given });
      const held = /bgc_session=([^;]+)/.exec(answer.headers.get('set-cookie'));
      if (!held) throw new Error(`${who} was not signed in: ${answer.status}`);
      this.tokens[who] = held[1];
    };
    if (!kept) {
      await this.done(null, 'POST', '/accounts', { username: who, password });
      await signIn(password);
    } else {
      await signIn(who);
      if (who === 'admin') {
        this.adminHash = this.inFile('accounts.sqlite3', (db) => db.prepare(
          "SELECT password_hash FROM accounts WHERE username = 'admin'").get()
          .password_hash);
      }
      await this.done(who, 'POST', '/accounts/current/password',
                      { current: who, new: password });
      delete this.tokens[who];
      await signIn(password);
    }
    return this.tokens[who];
  }

  // ------------------------------------------------------ games of two or more

  /** Do these to a game as one of its numbers: 0 is the administrator. */
  async change(who, gameno, number, commands, commit = false) {
    const seat = `/games/${gameno}/players/${number}`;
    for (const command of commands) {
      await this.done(who, 'POST', `${seat}/commands`, command);
    }
    if (commit) await this.done(who, 'POST', `${seat}/commit`);
  }

  /** A game set up by the administrator, whose seats go to these accounts. */
  async aGame(gameno, seats, { width = 16, height = 16, budget } = {}) {
    await this.done('admin', 'POST', '/games', { gameno });
    const numbers = Object.keys(seats).map(Number);
    await this.change('admin', gameno, 0, [
      { kind: 'set_board', size_x: width, size_y: height },
      ...numbers.map((number) => ({ kind: 'add_player', number,
                                    ...(budget ? { budget } : {}) })),
    ], true);
    for (const number of numbers) {
      await this.done(seats[number], 'POST', `/games/${gameno}/seats/${number}`);
    }
  }

  /** A game of two default armies, played to its end. */
  async aStockGame(gameno, who, size = 16) {
    await this.aGame(gameno, { 1: 'rival', 2: who }, { width: size, height: size });
    await this.change('rival', gameno, 1, [], true);
    await this.change(who, gameno, 2, [], true);
  }

  /** Change what is in a file of this home. */
  inFile(name, body) {
    const db = new DatabaseSync(path.join(this.home, name));
    try { return body(db); } finally { db.close(); }
  }

  /** Make the administrator one that nobody has signed in as, whose password
      is still to be changed. */
  freshAdmin() {
    this.inFile('accounts.sqlite3', (db) => db.prepare(`UPDATE accounts
      SET password_hash = ?, must_change = 1 WHERE username = 'admin'`)
      .run(this.adminHash));
  }

  // ------------------------------------------------------ the campaign

  async account(who) {
    await this.token(who);
    return this.inFile('accounts.sqlite3', (db) => db.prepare(
      'SELECT id FROM accounts WHERE username = ?').get(who).id);
  }

  /** Rewrite the save an account is playing. */
  async inSave(who, body) {
    const account = await this.account(who);
    await this.done(who, 'GET', '/campaign');
    const root = `campaigns/${account}`;
    let file = `${root}/campaign.sqlite3`;
    if (existsSync(path.join(this.home, root, 'saves.sqlite3'))) {
      const index = JSON.parse(this.inFile(`${root}/saves.sqlite3`,
        (db) => db.prepare('SELECT document FROM campaign').get().document));
      const save = index.saves[index.playing];
      if (save !== 1) file = `${root}/saves/${save}/campaign.sqlite3`;
    }
    this.inFile(file, (db) => {
      const held = JSON.parse(
        db.prepare('SELECT document FROM campaign').get().document);
      body(held);
      db.prepare('UPDATE campaign SET document = ?').run(JSON.stringify(held));
    });
  }

  /** Say the first so many levels of these chapters are won. */
  async havingWon(who, won) {
    await this.inSave(who, (held) => {
      for (const [chapter, levels] of Object.entries(won)) {
        for (let level = 1; level <= levels; level += 1) {
          if (chapter === 'workshop') {
            if (!held.won.includes(level)) held.won.push(level);
          } else {
            held.steps[`${chapter}-${level}`] = {
              ...held.steps[`${chapter}-${level}`], fought: 1, won: 1 };
          }
        }
      }
    });
  }

  addType(who, design, rules) {
    return this.done(who, 'POST', '/campaign/army', { ...design, rules });
  }

  arrange(who, level, units, flag) {
    return this.done(who, 'PUT', `/campaign/steps/${level}/formation`,
                     { units, flag });
  }

  /** Make an account's army the one that is known to win a level. */
  async armed(who, proof) {
    const { army } = await this.done(who, 'GET', '/campaign/army');
    const wanted = new Set(proof.types.map(({ name }) => name));
    const held = new Set();
    for (const { name } of army.types) {
      if (wanted.has(name)) held.add(name);
      else await this.done(who, 'DELETE', `/campaign/army/${name}`);
    }
    for (const type of proof.types) {
      const design = { symbol: type.name[0], ...type };
      if (held.has(type.name)) {
        await this.done(who, 'PUT', `/campaign/army/${type.name}`, design);
      } else await this.addType(who, design, type.rules);
    }
    await this.arrange(who, proof.step, proof.units, proof.flag.name);
  }
}

/** Start a server with a home of its own, or this one. */
async function serve({ home = aHome(), flags = [], port = 0, role = 'apiserver' } = {}) {
  const program = spawn(PROGRAM, [role, '--port', String(port),
                                  '--base-path', home, ...flags],
                        { env: { ...process.env, BOARD_GAME_PAGES: PAGES },
                          stdio: ['pipe', 'pipe', 'pipe'] });
  running.add(program);
  program.once('exit', () => running.delete(program));
  const base = await new Promise((resolve, reject) => {
    let said = '';
    const hear = (words) => {
      said += words;
      const where = /(http:\/\/127\.0\.0\.1:\d+)\//.exec(said);
      if (where) resolve(where[1]);
    };
    program.stderr.on('data', hear);
    program.stdout.on('data', hear);
    program.on('error', reject);
    program.on('exit', (code) => reject(new Error(
      `the server ended with ${code}: ${said}`)));
  });
  return new Served(home, base, program);
}

module.exports = { aHome, serve, LEVELS, OBSERVER_PASSWORD, PAGES, PASSWORD,
                   PROGRAM, ROOT };
