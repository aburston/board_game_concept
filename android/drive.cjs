// The installed app, driven: what the unit tests cannot see, because it is
// about a phone. Needs a device or emulator on adb, Node with Playwright, and
// two debug builds, the second with a higher build number, and the game built
// for this machine, which the phone's is compared with:
//
//   node android/drive.cjs first.apk second.apk
//
// The screen is touched through adb, where a finger would be, and not through
// the page. It fails with a sentence the first time the app is not as
// openspec/specs/android-app says, and leaves pictures in android/build/drive.

const { execFileSync, spawn } = require('node:child_process');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const readline = require('node:readline');
const { _android } = require('playwright');

const { basics, ladder } = require('../tests/levels.cjs');

const APP = 'io.github.aburston.boardgameconcept.blood';
const CODE = 'io.github.aburston.boardgameconcept';
const PORT = 45680;
const ROOT = path.join(__dirname, '..');
const LEFT = path.join(__dirname, 'build', 'drive');
const [first, second] = process.argv.slice(2);

const adb = (...args) => execFileSync('adb', args, { encoding: 'utf8' });
const shell = (...args) => adb('shell', ...args);
const sleep = (time) => new Promise((done) => { setTimeout(done, time); });
const say = (what) => console.log(`- ${what}`);

async function until(asked, what, patience = 60000) {
  const end = Date.now() + patience;
  let last;
  while (Date.now() < end) {
    try {
      const answer = await asked();
      if (answer) return answer;
    } catch (error) { last = error; }
    await sleep(250);
  }
  throw new Error(`waited ${patience / 1000}s for ${what}${
    last ? `: ${last.message}` : ''}`);
}

let shots = 0;
function picture(name) {
  shots += 1;
  fs.writeFileSync(
    path.join(LEFT, `${String(shots).padStart(2, '0')}-${name}.png`),
    execFileSync('adb', ['exec-out', 'screencap', '-p'],
                 { maxBuffer: 1 << 26 }));
}

/** Every word on the screen that Android knows of. */
function words() {
  // the tool can crash as it ends, when something on the screen changes just
  // then: what it was asked for is asked for again, and a third crash is told
  for (let left = 2; ; left -= 1) {
    try {
      shell('uiautomator', 'dump', '/sdcard/screen.xml');
      break;
    } catch (error) { if (!left) throw error; }
  }
  return shell('cat', '/sdcard/screen.xml');
}

/** Where the page is on the glass. */
function placed() {
  const [left, top, right, bottom] = words().match(
    /class="android\.webkit\.WebView"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"/)
    .slice(1).map(Number);
  return { left, top, right, bottom };
}

const launch = () => shell('am', 'start', '-W', '-n', `${APP}/${CODE}.MainActivity`);
const stop = () => shell('am', 'force-stop', APP);

/** The app opened, and its page once something is on it. */
async function open(device) {
  const began = Date.now();
  launch();
  // by its process, since the page of one just stopped is still listed
  const view = await until(() => {
    const pid = Number(shell('pidof', APP).trim());
    return device.webViews().find((each) => each.pid() === pid);
  }, 'the app to have a page', 90000);
  const page = await view.page();
  await until(() => page.evaluate(
    () => window.location.hash === '#/saves'
      && document.querySelectorAll('[data-save]').length === 3),
  'the saves to be on the screen');
  say(`open after ${((Date.now() - began) / 1000).toFixed(1)}s, at ${
    await page.evaluate(() => window.location.hash)}`);
  assert.equal(await page.locator('input[type=password]').count(), 0,
               'the app asked for a password');
  return page;
}

/** Touch the middle of what this selector finds, on the glass. */
async function touch(page, selector, along = 0.5) {
  const at = await until(() => page.evaluate(([wanted, part]) => {
    // what is not shown is on the page all the same, and is nowhere
    const node = [...document.querySelectorAll(wanted)]
      .find((each) => each.getClientRects().length);
    if (!node || node.disabled) return null;
    const box = node.getBoundingClientRect();
    if (!box.width) return null;
    return { x: (box.x + box.width * part) * window.devicePixelRatio,
             y: (box.y + box.height / 2) * window.devicePixelRatio };
  }, [selector, along]), `${selector} to be there to touch`);
  const { left, top } = placed();
  shell('input', 'tap', String(Math.round(at.x + left)),
        String(Math.round(at.y + top)));
}

const turnNow = (page) => page.evaluate(() => Number(
  document.querySelector('.scrubber').value));

/** Ask a server from where it is asked for real: the page, or here. */
const fromPage = (page) => (method, where, body) => page.evaluate(
  async ([how, to, sent]) => {
    const answer = await fetch(`/${to}`, {
      method: how, headers: { 'Content-Type': 'application/json' },
      body: sent && JSON.stringify(sent) });
    return { status: answer.status, body: await answer.json() };
  }, [method, where, body]);

const fromHere = ({ url, token, key }) => async (method, where, body) => {
  const answer = await fetch(url + where, {
    method, headers: { 'Content-Type': 'application/json',
                       Cookie: `bgc_session=${token}; bgc_app=${key}` },
    body: body && JSON.stringify(body) });
  return { status: answer.status, body: await answer.json() };
};

/** Every socket of the app's that something could connect or send to. */
function accepting() {
  const uid = shell('cmd', 'package', 'list', 'packages', '-U', APP)
    .match(/uid:(\d+)/)[1];
  // listening, for TCP; for UDP, with nobody in particular at the other end
  return [['tcp', '0A'], ['tcp6', '0A'], ['udp', '07'], ['udp6', '07']]
    .flatMap(([kind, state]) => shell('cat', `/proc/net/${kind}`).split('\n')
      .map((line) => line.trim().split(/\s+/))
      .filter((line) => /^\d+:$/.test(line[0]) && line[3] === state
        && line[7] === uid)
      .map((line) => `${kind} ${line[1]}`));
}

/** What the phone says to a connection to the game's port at an address. */
const connect = (address) => shell(
  `timeout 5 nc -w 3 ${address} ${PORT} < /dev/null 2>&1; echo "left $?"`);

/** Win a level with its reference army, and everything that was said. */
async function win(ask, level) {
  const said = [];
  if (!level.given) {
    const { army } = (await ask('GET', 'campaign/army')).body;
    for (const { name } of army.types) {
      await ask('DELETE', `campaign/army/${name}`);
    }
    for (const type of level.types) {
      said.push(await ask('POST', 'campaign/army', type));
    }
  }
  const step = `campaign/steps/${level.key}`;
  const { formation } = (await ask('GET', `${step}/formation`)).body;
  said.push(await ask('PUT', `${step}/formation`,
                      { units: level.units, flag: level.flag || formation.flag }));
  const began = Date.now();
  const fought = await ask('POST', `${step}/fight`);
  const took = Date.now() - began;
  assert.equal(fought.body.fight && fought.body.fight.result, 'won',
               `level ${level.key}: ${JSON.stringify(fought.body)}`);
  // how it went, and not what it was to a campaign that may have won the
  // level before
  const { result, outcome, score, flag_fell: fell, met } = fought.body.fight;
  said.push({ result, outcome, score, fell, met });
  const list = await ask('GET', `${step}/fights/latest/turns`);
  const { turns } = list.body;
  for (const each of turns) {
    const turn = typeof each === 'object' ? each.turn : each;
    said.push(await ask('GET', `${step}/fights/latest/turns/${turn}`));
  }
  assert.ok(turns.length > 1, `level ${level.key} has no turns to compare`);
  return { said, took, turns: turns.length };
}

async function main() {
  fs.mkdirSync(LEFT, { recursive: true });
  const [device] = await _android.devices();
  assert.ok(device, 'there is no device on adb');
  device.setDefaultTimeout(60000);

  // --- a clean phone with no network
  try { adb('uninstall', APP); } catch { /* it was not there */ }
  adb('install', first);
  shell('cmd', 'connectivity', 'airplane-mode', 'enable');
  say('installed, in aeroplane mode');
  const asked = shell('dumpsys', 'package', APP)
    .match(/requested permissions:\s*([\s\S]*?)install permissions/)[1]
    .trim().split(/\s+/);
  assert.deepEqual(asked, ['android.permission.INTERNET']);
  say('the one permission is a socket\'s, which nobody is asked for');

  let page = await open(device);
  picture('first-launch');
  const [, width, height] = shell('wm', 'size').match(/(\d+)x(\d+)/)
    .map(Number);
  const at = placed();
  assert.ok(at.left === 0 && at.right === width && at.top > 0
    && at.bottom < height, `the page is not between the system's bars: ${
    JSON.stringify({ ...at, width, height })}`);

  // --- a level, by touch
  const at_ = (hash, what) => until(() => page.evaluate(
    (wanted) => window.location.hash === wanted, hash), what);
  await touch(page, '[data-focus="save/1"]');
  await at_('#/campaign/level/basics-1', 'a new game to begin');
  await touch(page, '[data-focus="fight"]');
  await touch(page, '[data-focus="skip"]');
  await until(() => page.locator('.result.won').count(), 'the level won');
  picture('won');
  await touch(page, '.result [data-focus="study"]');
  await until(() => page.locator('.scrubber').count(), 'the fight to study');
  await touch(page, '.scrubber', 0.01);
  await until(async () => await turnNow(page) <= 1, 'the first turn');
  const from = await turnNow(page);
  await touch(page, '[data-focus="study/next"]');
  await until(async () => await turnNow(page) === from + 1, 'a turn forward');
  await touch(page, '[data-focus="study/back"]');
  await until(async () => await turnNow(page) === from, 'a turn back');
  await touch(page, '[data-focus="study/play"]');
  await until(async () => await turnNow(page) > from, 'the fight playing');
  await touch(page, '[data-focus="study/play"]');
  await touch(page, '.scrubber', 0.99);
  await until(() => page.evaluate(() => {
    const range = document.querySelector('.scrubber');
    return range.value === range.max;
  }), 'the last turn');
  picture('studied');
  say('a level is fought, and watched a turn at a time, by touch');

  // --- back
  await touch(page, '.to-map');
  await until(() => page.evaluate(
    () => window.location.hash === '#/campaign'), 'the map');
  await touch(page, '[data-focus="level/basics-1"]');
  await until(() => page.evaluate(
    () => window.location.hash.includes('/level/')), 'the level');
  shell('input', 'keyevent', 'KEYCODE_BACK');
  await until(() => page.evaluate(
    () => window.location.hash === '#/campaign'), 'back to give the map');
  picture('map');
  say('back goes from a level to the map');

  // --- settings, over a level, and the phone's back to close it
  const alone = async (what) => assert.deepEqual(await page.evaluate(() => [
    document.querySelectorAll('.to-lobby, a[href="#/lobby"]').length,
    /multiplayer/i.test(document.body.textContent)]), [0, false],
  `${what} leads to multiplayer`);
  // there is only one player, who is not named and cannot sign out
  const nobody = async (what) => assert.deepEqual(await page.evaluate(() => [
    document.querySelectorAll('[data-focus="sign-out"]').length,
    /sign out/i.test(document.body.textContent),
    [...document.querySelectorAll('#whoami, .level-who')].map(
      (node) => node.textContent).join('')]), [0, false, ''],
  `${what} names a player or offers to sign out`);
  await alone('the map');
  await nobody('the map');
  await touch(page, '[data-focus="level/basics-1"]');
  await at_('#/campaign/level/basics-1', 'the level');
  await alone('a level');
  await nobody('a level');
  // what the page draws and plays by is in the app too
  const [sprites, theme, bare] = await page.evaluate(async () => {
    const { SPRITES } = await import('/static/sprites.js');
    const { themeOf } = await import('/static/themes.js');
    return [Object.keys(SPRITES).length, themeOf('basics-1').key,
            [...document.querySelectorAll('button:not([data-bare])')]
              .filter((node) => node.getClientRects().length
                && !node.querySelector('.button-icon'))
              .map((node) => node.textContent)];
  });
  assert.ok(sprites >= 64, `the app has ${sprites} sprites`);
  assert.deepEqual(bare, [], 'buttons in the app have no icon');
  await until(() => page.evaluate((key) => performance
    .getEntriesByName(`music:theme:${key}`).length, theme),
              `the level's own theme, ${theme}`);
  say('the level has its own theme, and its buttons their icons');
  await touch(page, '[data-focus="settings"]');
  const isOpen = () => page.evaluate(
    () => document.getElementById('settings').open);
  await until(isOpen, 'settings to open');
  await until(() => page.locator('#settings .save-says').count(),
              'settings to say which save this is');
  await alone('settings');
  picture('settings');
  shell('input', 'keyevent', 'KEYCODE_BACK');
  await until(async () => !(await isOpen()), 'back to close settings');
  await at_('#/campaign/level/basics-1', 'the level still to be there');
  say('settings opens over a level, and back closes it');
  await page.evaluate(() => { window.location.hash = '#/lobby'; });
  await at_('#/saves', 'the address of the lobby to lead to the saves');
  await alone('the saves');
  say('nothing leads to multiplayer');

  // --- the app answers only to itself
  shell('cmd', 'connectivity', 'airplane-mode', 'disable');
  const addresses = await until(() => {
    const found = [...shell('ip', '-o', '-4', 'addr', 'show', 'up')
      .matchAll(/inet (\d+\.\d+\.\d+\.\d+)/g)].map(([, each]) => each)
      .filter((each) => !each.startsWith('127.'));
    return found.length && found;
  }, 'the phone to be on a network');
  assert.deepEqual(accepting(), [
    `tcp 0100007F:${PORT.toString(16).toUpperCase()}`],
  'it listens on more than its port on the loopback address');
  // that it can be told from a refusal
  assert.doesNotMatch(connect('127.0.0.1'), /refused/i);
  for (const address of addresses) {
    assert.match(connect(address), /refused/i,
                 `the port is open at ${address}`);
  }
  say(`it listens on 127.0.0.1 and nowhere else, and not at ${
    addresses.join(' or ')}`);
  // adb's end of this is a program on the phone that is not the app
  const door = adb('forward', 'tcp:0', `tcp:${PORT}`).trim();
  const intruder = { username: 'intruder', password: 'secret12' };
  for (const [method, where, body] of [
    ['GET', ''], ['GET', '_/health'], ['GET', 'static/api.js'],
    ['POST', 'accounts', intruder], ['POST', 'sessions', intruder]]) {
    const answer = await fetch(`http://127.0.0.1:${door}/${where}`, {
      method, headers: { 'Content-Type': 'application/json' },
      body: body && JSON.stringify(body) });
    assert.equal(answer.status, 403, `${method} /${where} was answered`);
    assert.equal(await answer.text(), '', `${method} /${where} said something`);
  }
  adb('forward', '--remove', `tcp:${door}`);
  assert.equal((await fromPage(page)('POST', 'sessions', intruder)).status, 401,
               'another app registered an account');
  assert.equal(await page.evaluate(() => document.cookie), '',
               'a script can read what proves the page');
  say('another app on the phone is told nothing and leaves nothing');
  shell('cmd', 'connectivity', 'airplane-mode', 'enable');

  // --- the same fights as anywhere else
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'bgc-'));
  const desktop = spawn(path.join(ROOT, 'build', 'bgc'),
                        ['app', '--base-path', home, '--port', String(PORT + 1)],
                        { stdio: ['pipe', 'pipe', 'ignore'],
                          env: { BOARD_GAME_PAGES: path.join(ROOT, 'pages') } });
  const { value } = await readline.createInterface({ input: desktop.stdout })[
    Symbol.asyncIterator]().next();
  const [url, token, key] = value.split(' ');
  const levels = [...basics, ...ladder];
  let longest = { took: 0 };
  for (const level of levels) {
    const here = await win(fromHere({ url, token, key }), level);
    const there = await win(fromPage(page), level);
    assert.deepEqual(there.said, here.said,
                     `level ${level.key} went another way in the app`);
    if (there.took > longest.took) longest = { ...there, key: level.key };
  }
  desktop.stdin.end();
  desktop.once('exit', () => fs.rmSync(home, { recursive: true, force: true }));
  say(`all ${levels.length} levels go turn for turn as on a desktop;`
    + ` the longest, ${longest.key}, took ${longest.took}ms`);
  const wins = async (at) => (await fromPage(at)('GET', 'campaign'))
    .body.campaign.steps.map(({ key, wins: won }) => [key, won]);
  const before = await wins(page);
  assert.ok(before.every(([, won]) => won > 0), JSON.stringify(before));

  // --- signed out, stopped, opened again
  await fromPage(page)('DELETE', 'sessions/current');
  stop();
  page = await open(device);
  assert.deepEqual(await wins(page), before);
  picture('opened-again');
  say('signed out and stopped, it opens signed in with everything still won');

  // --- a second save, and back to the first
  const listed = async () => (await fromPage(page)('GET', 'campaign/saves'))
    .body.saves.map(({ state: kept, playing, won }) => [kept, playing, won]);
  const [[, , won]] = await listed();
  await touch(page, '[data-focus="save/2"]');
  await until(() => page.evaluate(
    () => window.location.hash === '#/campaign/level/basics-1'),
  'a second game to begin');
  stop();
  page = await open(device);
  assert.deepEqual(await listed(), [
    ['kept', false, won], ['kept', true, 0], ['empty', false, undefined]]);
  await touch(page, '[data-focus="save/1"]');
  await until(async () => (await listed())[0][1], 'the first to be played');
  await until(() => page.evaluate(
    () => window.location.hash.startsWith('#/campaign')), 'the first game');
  assert.deepEqual(await wins(page), before);
  await page.evaluate(() => { window.location.hash = '#/saves'; });
  await touch(page, '[data-focus="save/2/clear"]');
  await touch(page, '[data-focus="save/clear"]');
  await until(async () => (await listed())[1][0] === 'empty',
              'the second to be cleared');
  assert.deepEqual(await wins(page), before);
  picture('saves');
  say('a second game is begun, kept, left and cleared, the first unchanged');
  stop();
  page = await open(device);
  const inFront = () => shell('dumpsys', 'activity', 'activities')
    .split('\n').some((line) => /ResumedActivity/.test(line)
      && line.includes(APP));
  assert.ok(inFront(), 'the app is not in front');
  shell('input', 'keyevent', 'KEYCODE_BACK');
  await until(() => !inFront(), 'back to leave the app');
  say('back leaves the app from its first screen');

  // --- a newer build over it
  adb('install', '-r', second);
  page = await open(device);
  assert.deepEqual(await wins(page), before);
  say('a newer build installs over it and loses nothing');

  // --- the licences
  stop();
  assert.match(shell('dumpsys', 'shortcut'), new RegExp(
    `NoticesActivity`), 'the icon offers no licences');
  shell('am', 'start', '-W', '-a', 'android.intent.action.VIEW',
        '-n', `${APP}/${CODE}.NoticesActivity`);
  const notices = await until(() => {
    const now = words();
    return now.includes('Board Game Concept') && now;
  }, 'the licences');
  for (const name of ['Blood', 'bsqlite', 'Unicode License', 'MIT License']) {
    assert.ok(notices.includes(name), `the licences do not name ${name}`);
  }
  picture('licences');
  say('the licences are read on the phone');

  // --- a port somebody else has
  stop();
  const holding = spawn('adb', ['shell', 'nc', '-L', '-s', '127.0.0.1',
                                '-p', String(PORT), 'cat']);
  await sleep(2000);
  launch();
  await until(() => /could not be started[\s\S]*already in use/.test(words()),
              'the app to say why it could not start');
  picture('not-started');
  holding.kill();
  say('it says so when it cannot start');

  stop();
  shell('cmd', 'connectivity', 'airplane-mode', 'disable');
  await device.close();
  console.log('the app is as it should be');
}

main().then(() => process.exit(0), (error) => {
  console.error(error);
  try {
    picture('failed');
    const shown = [...words().matchAll(/ (?:text|content-desc)="([^"]+)"/g)];
    console.error(`on the screen: ${shown.map(([, each]) => each).join(' | ')}`);
    console.error(shell('ps -A -o USER,PID,S,NAME,ARGS | grep -E "boardgame|bgc"'));
  } catch (silent) { console.error(`and then: ${silent.message}`); }
  process.exit(1);
});
