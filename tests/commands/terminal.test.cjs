// The commands where somebody is at the keyboard: the keys that complete and
// correct a line, a password that is not shown, and what a shell offers.

const assert = require('node:assert/strict');
const { spawn, spawnSync } = require('node:child_process');
const { mkdirSync, symlinkSync } = require('node:fs');
const path = require('node:path');
const { after, before, test } = require('node:test');

const { aHome, PROGRAM, ROOT, serve } = require('../served.cjs');

const home = aHome();
const names = path.join(home, 'names');
let s;

before(async () => {
  mkdirSync(names);
  for (const name of ['bgc', 'bgcclient', 'bgcserver', 'bgcobserver']) {
    symlinkSync(PROGRAM, path.join(names, name));
  }
  s = await serve();
  await s.aGame('7', { 1: 'ada', 2: 'bob' });
  await s.aGame('75', { 1: 'ada', 2: 'bob' });
});
after(() => s.stop());

/** Type each of these at a command on a terminal, once it asks for it: pairs
    of what to wait for and the keys. What is typed while a command is still
    at work is lost, so it is a prompt on a line of its own to wait for. Answers all that was shown. */
function typing(command, pairs) {
  return new Promise((resolve, reject) => {
    // `script` is a terminal for it to be at
    const shell = process.platform === 'darwin'
      ? ['-q', '/dev/null', 'sh', '-c', command] : ['-qec', command, '/dev/null'];
    const program = spawn('script', shell, { cwd: home,
      env: { PATH: `${names}:${process.env.PATH}`, TERM: 'xterm' } });
    const waiting = [...pairs];
    let shown = '';
    let from = 0;
    const late = setTimeout(() => {
      program.kill();
      reject(new Error(`still waiting for ${JSON.stringify(waiting[0])} after ${
        JSON.stringify(shown)}`));
    }, 15000);
    program.stdout.setEncoding('utf8').on('data', (words) => {
      shown += words;
      while (waiting.length && shown.indexOf(waiting[0][0], from) >= 0) {
        const [wanted, keys] = waiting.shift();
        from = shown.indexOf(wanted, from) + wanted.length;
        program.stdin.write(keys);
      }
    });
    program.on('close', () => { clearTimeout(late); resolve(shown); });
  });
}

test('a line is completed, corrected and said again', async () => {
  const shown = await typing('BOARD_GAME_NO_REDIRECT=1 bgcserver -g 9', [
    ['bgcserver> ', 'se\t'], ['set ', 'b\t'], ['set board ', '5 5\r'],
    // up, for the line before; then back over a letter, and another in it
    ['\nbgcserver> ', '\x1b[A'], ['set board 5 5', '\x1b[D\x7f\x7f7 \r'],
    ['\nbgcserver> ', 'show board\rexit\r']]);
  assert.match(shown, /(\+-){7}\+\r\n/);
  assert.equal(shown.match(/(\+-)+\+\r\n/g).length, 6);
});

test('somebody signs in at the prompt, and the password is not shown', async () => {
  const shown = await typing(`bgcclient 7 1 --server ${s.base}`, [
    ['sername', 'ada\r'], ['assword', 'player-secret\r'],
    ['bgcclient> ', 'whoami\r'], ['\nbgcclient> ', 'exit\r']]);
  assert.match(shown, /ada/);
  assert.ok(!shown.includes('player-secret'), 'the password is on the screen');
});

test('a wrong password opens nothing', async () => {
  const shown = await typing(`bgcclient 7 1 --server ${s.base}`, [
    ['sername', 'ada\r'], ['assword', 'not it at all\r']]);
  assert.match(shown, /do not match/);
  assert.ok(!shown.includes('bgcclient> '));
});

test('an account plays its own seat and no other', async () => {
  const ask = async (who, number) => spawnSync(PROGRAM, ['client', '7', number,
    '--server', s.base], { encoding: 'utf8', input: 'show players\n',
    env: { BOARD_GAME_TOKEN: await s.token(who) } });
  // the server is in this process's hands and not its thread, so this can wait
  const own = await ask('ada', '1');
  assert.match(own.stdout, /1 +active +320/);
  const other = await ask('ada', '2');
  assert.equal(other.status, 1);
  assert.match(other.stdout + other.stderr, /2/);
  assert.doesNotMatch(other.stdout, /active/);
});

test('a command with no terminal and no token says it cannot sign in', () => {
  const { status, stdout, stderr } = spawnSync(PROGRAM, ['client', '7', '1',
    '--server', s.base], { encoding: 'utf8', input: '', env: {} });
  assert.notEqual(status, 0);
  assert.match(stdout + stderr, /sign|token/i);
});

/** What bash offers for a line whose last word is being typed. */
function offered(...words) {
  const { stdout, stderr } = spawnSync('bash', ['-c', `
    source ${ROOT}/completions/bgc.bash
    COMP_WORDS=(${words.map((word) => `'${word}'`).join(' ')})
    COMP_CWORD=${words.length - 1}
    spec=$(complete -p ${words[0]}); way=\${spec#*-F }; \${way%% *} ${words[0]}
    echo "\${COMPREPLY[@]}"`], { cwd: s.home, encoding: 'utf8',
    env: { PATH: `${names}:${process.env.PATH}` } });
  assert.equal(stderr, '');
  return stdout.trim().split(' ').filter(Boolean);
}

test('a shell offers the games here and the players of one', () => {
  assert.deepEqual(offered('bgcclient', ''), ['7', '75']);
  assert.deepEqual(offered('bgcclient', '75'), ['75']);
  assert.deepEqual(offered('bgcclient', '7', ''), ['1', '2']);
  assert.deepEqual(offered('bgc', 'client', '7', ''), ['1', '2']);
  assert.deepEqual(offered('bgcobserver', '7'), ['7', '75']);
  assert.deepEqual(offered('bgcserver', '-g', ''), ['7', '75']);
  assert.deepEqual(offered('bgcserver', '--g'), ['--game-number']);
  assert.deepEqual(offered('bgc', 'obs'), ['observer']);
});
