// The music and the turns keep together.
//
// Every kick leaves a mark at the moment it is heard, and every sound of a
// fight one of its own. Turns are watched as they come on the screen, and set
// against them: at every speed, with answers that are slow, when the music is
// brought in while they play, and where there is no more of it. A theme leaves
// a mark as it begins, which says which level's it is.

const { walk, check, signIn, turnShown,
        settingsShut } = require('./walk.cjs');
const { hand, openLevel, until } = require('./level.cjs');

// a turn is timed as it is put on the page. The next frame after that is as far
// off as the machine is busy, which says nothing of the beat
const watch = (page) => page.evaluate(() => {
  performance.clearMarks();
  const seen = [];
  window.seen = seen;
  const look = () => {
    if (window.seen !== seen) return;
    const label = document.querySelector('.turn-label strong, .turn-now');
    const turn = label && /^Turn \d+$/.test(label.textContent)
      ? Number(label.textContent.slice(5)) : null;
    const last = seen[seen.length - 1];
    if (turn !== null && (!last || last.turn !== turn)) {
      seen.push({ turn, at: performance.now() });
    }
  };
  new MutationObserver(look).observe(document.body, {
    childList: true, subtree: true, characterData: true });
  look();
});
const marks = (page, start) => page.evaluate((wanted) => performance
  .getEntriesByType('mark').filter((each) => each.name.startsWith(wanted))
  .map((each) => each.startTime), start);
const passed = (page, turn, timeout = 60000) => page.waitForFunction(
  (wanted) => window.seen.some((each) => each.turn >= wanted), turn,
  { polling: 20, timeout });
const off = (time, beats, length = 500) => {
  const from = (time - beats[0]) / length;
  return (from - Math.round(from)) * length;
};

/** Every turn after the first is on a beat, and the beats never change. */
async function together(page, what, { half = false, skip = 1 } = {}) {
  const turns = (await page.evaluate(() => window.seen)).slice(skip);
  const kicks = await marks(page, 'music:kick');
  check(kicks.length > 3, `${what}: there were ${kicks.length} kicks`);
  // a machine too busy to place a beat leaves it out, and the next is where it
  // would have been. That is now and then: any other gap is never
  let missed = 0;
  kicks.slice(1).forEach((at, index) => {
    const gap = at - kicks[index];
    const beats = Math.max(1, Math.round(gap / 500));
    check(Math.abs(gap - beats * 500) < 12,
          `${what}: a beat lasted ${gap} ms`);
    missed += beats - 1;
  });
  check(missed <= Math.max(1, kicks.length / 20),
        `${what}: ${missed} beats of ${kicks.length} were left out`);
  // a turn may be begun up to 50 ms late and is then still to be drawn, so on
  // a busy machine one now and then is seen later. A beat that was drifting
  // would have all of them so
  const late = turns.map(({ turn, at }) => ({
    turn, by: Math.round(off(at, kicks, half ? 250 : 500)) }));
  const slow = late.filter(({ by }) => Math.abs(by) >= 50);
  check(slow.length <= Math.max(1, turns.length / 20)
    && slow.every(({ by }) => Math.abs(by) < 100),
        `${what}: from their beats by ${JSON.stringify(slow)}`);
  return { turns, kicks };
}

walk(async (page, { base, username, password, seat, part, third }) => {
  await page.addInitScript(() => {
    window.contexts = [];
    window.begun = 0;
    const Real = window.AudioContext;
    window.AudioContext = class extends Real {
      constructor(...given) { super(...given); window.contexts.push(this); }

      // one that says it runs, and whose clock stands still
      get currentTime() { return window.still || super.currentTime; }

      getOutputTimestamp() {
        return window.still ? { contextTime: window.still,
                                performanceTime: performance.now() }
          : super.getOutputTimestamp();
      }
    };
    // and how far anything is turned down, which is how room is made
    window.dips = [];
    const { setTargetAtTime } = AudioParam.prototype;
    AudioParam.prototype.setTargetAtTime = function turn(to, ...given) {
      window.dips.push(to);
      return setTargetAtTime.call(this, to, ...given);
    };
    const { start } = AudioScheduledSourceNode.prototype;
    AudioScheduledSourceNode.prototype.start = function begin(...given) {
      window.begun += 1;
      return start.apply(this, given);
    };
  });
  await signIn(page, base, username, password);
  const volume = async (kind, value) => {
    await page.locator('.settings-button:visible').click();
    await page.locator(`#settings input[name="${kind}"]`)
      .evaluate((node, to) => {
        node.value = String(to);
        node.dispatchEvent(new Event('input'));
      }, value);
    await page.keyboard.press('Escape');
    await settingsShut(page);
  };
  const from = async (speed) => {
    await page.goto(`${base}/#/play/stock/${seat}`);
    await page.locator('.turn-label').waitFor();
    await page.keyboard.press('Home');
    await turnShown(page, 0);
    await page.locator('.speed').selectOption(String(speed));
    // the music has come up
    await page.waitForTimeout(500);
  };
  const play = () => page.locator('.replay-buttons .primary').click();

  if (part === 'fight') {
    await openLevel(page, base, 1);
    await page.waitForTimeout(700);
    await watch(page);
    await hand(page).press('fight');
    await page.locator('.result').waitFor({ timeout: 25000 });
    await page.waitForTimeout(2300);
    const { turns, kicks } = await together(page, 'a fight', { skip: 0 });
    check(Math.abs(kicks[0] - turns[0].at) < 50,
          `the kick came in ${Math.round(kicks[0] - turns[0].at)
          } ms from the first turn`);
    // out again within a bar of the end
    const last = turns[turns.length - 1].at;
    const after = kicks[kicks.length - 1] - last;
    check(after < 2600, `there was a kick ${after} ms after the end`);
    await page.evaluate(() => performance.clearMarks());
    await page.waitForTimeout(1200);
    check(!(await marks(page, 'music:kick')).length,
          'the kick goes on with no turns playing');
    return;
  }

  if (part === 'stalled') {
    await openLevel(page, base, 1);
    await page.waitForTimeout(700);
    const stall = (is) => page.evaluate((so) => {
      window.still = 0;
      if (so) window.still = window.contexts[0].currentTime;
    }, is);
    await stall(true);
    await watch(page);
    await hand(page).press('fight');
    await passed(page, 3, 6000);
    // and comes back, on whatever beat the turns have by then
    await stall(false);
    await page.locator('.result').waitFor({ timeout: 25000 });
    const turns = await page.evaluate(() => window.seen);
    turns.slice(1).forEach(({ turn, at }, index) => {
      const took = at - turns[index].at;
      check(turn === turns[index].turn + 1 && took < 1100,
            `turn ${turn} came ${Math.round(took)} ms after ${
              turns[index].turn}`);
    });
    return;
  }

  if (part === 'long') {
    await from(2);
    await watch(page);
    await play();
    await passed(page, 70);
    const { turns, kicks } = await together(page, 'seventy turns');
    // a turn that is late under a busy machine is a beat late, and no more
    const took = turns[69].at - turns[0].at;
    check(took < 40000, `seventy turns took ${Math.round(took)} ms`);
    const falls = (await marks(page, 'sound:explosion')).length;
    const dips = await page.evaluate(
      () => window.dips.filter((to) => to === 0.55).length);
    check(falls && dips === falls,
          `the music made room ${dips} times for ${falls} explosions`);
    const strikes = await marks(page, 'sound:strike');
    check(strikes.length > 5, 'there was no fighting');
    for (const at of strikes) {
      // up to four begin a hair apart
      const late = off(at - 250, kicks);
      check(late > -20 && late < 65,
            `a strike is ${Math.round(late)} ms from halfway`);
    }
    return;
  }

  if (part === 'speeds') {
    await page.route('**/turns/9', async (route) => {
      await new Promise((go) => { setTimeout(go, 1700); });
      await route.continue();
    });
    await from(1);
    await watch(page);
    await play();
    await passed(page, 3);
    await page.locator('.speed').selectOption('4');
    await passed(page, 14);
    await page.locator('.speed').selectOption('0.5');
    await passed(page, 16);
    await together(page, 'every speed and a late turn', { half: true });
    // paused, it is sparse within a bar, and goes on from there
    await page.locator('.replay-buttons .primary').click();
    await page.waitForTimeout(2200);
    await watch(page);
    await page.waitForTimeout(700);
    check(!(await marks(page, 'music:kick')).length, 'a pause has a kick');
    await page.locator('.speed').selectOption('2');
    await play();
    await passed(page, 20);
    await together(page, 'playing again');
    return;
  }

  if (part === 'brought in') {
    // turned down to nothing the turns keep their pace, and it comes in on it
    await from(2);
    await volume('music', 0);
    await watch(page);
    await play();
    await passed(page, 5);
    check(!(await marks(page, 'music:kick')).length, 'music at nothing plays');
    await volume('music', 60);
    await passed(page, 14);
    const { turns } = await together(page, 'music brought in');
    turns.slice(1).forEach(({ turn, at }, index) => check(
      Math.abs(at - turns[index].at - 500) < 100,
      `turn ${turn} came after ${Math.round(at - turns[index].at)} ms`));
    // taken away from under them: the page keeps the time itself
    await page.evaluate(() => { window.gone = window.seen.length; });
    await page.evaluate(() => window.contexts[0].suspend());
    await passed(page, 22);
    const later = (await page.evaluate(() => window.seen.slice(window.gone)));
    later.slice(1).forEach(({ turn, at }, index) => {
      check(turn === later[index].turn + 1, `turn ${turn} followed ${
        later[index].turn}`);
      check(Math.abs(at - later[index].at - 500) < 100,
            `without music turn ${turn} took ${Math.round(
              at - later[index].at)} ms`);
    });
    return;
  }

  if (part === 'themes') {
    // the levels whose themes have begun, in order, and when
    const begun = () => page.evaluate(() => performance
      .getEntriesByType('mark')
      .filter(({ name }) => name.startsWith('music:theme:'))
      .map(({ name, startTime }) => ({ theme: name.slice(12), at: startTime })));
    const last = async () => (await begun()).pop();
    await page.goto(`${base}/#/campaign`);
    await page.locator('.place:visible').first().waitFor();
    await until(async () => (await begun()).length, 'a theme on the map');
    // one level of each chapter, and two in the same place of theirs: every
    // level has its own
    const { LEVELS } = await page.evaluate(() => import('/static/themes.js'));
    for (const key of ['basics-1', 'basics-6', '6', 'command-3', third,
                       'hacker-1']) {
      const level = LEVELS[key];
      check(level, `${key} has no theme`);
      await openLevel(page, base, key);
      const from = await page.evaluate(() => performance.now());
      await until(async () => (await last()).theme === level,
                  `the theme of ${key}`, 3500);
      check((await last()).at < from + 2300,
            `the theme of ${key} was more than a bar in coming`);
    }
    // a level's own stays, and the map's is dealt from the shuffle
    let had = (await begun()).length;
    await page.goto(`${base}/#/campaign`);
    await page.locator('.map > .place a').first().waitFor();
    await until(async () => (await begun()).length === had + 1,
                'another theme on the map');
    check((await last()).theme !== LEVELS['hacker-1'], 'a theme followed itself');
    had += 1;
    await page.goto(`${base}/#/play/stock/${seat}`);
    await page.locator('.turn-label').waitFor();
    await page.waitForTimeout(2300);
    check((await begun()).length === had,
          'from the map to a replay the theme changed');

    // a replay begins it again with its first turn, and a speed does not
    const { theme } = await last();
    await page.keyboard.press('Home');
    await turnShown(page, 0);
    await watch(page);
    await play();
    await passed(page, 2);
    await page.locator('.speed').selectOption('4');
    await passed(page, 8);
    // `watch` cleared what there was before it
    const again = await begun();
    check(again.length === 1 && again[0].theme === theme,
          `playing began ${JSON.stringify(again)}, after ${theme}`);
    const [first] = await marks(page, 'music:kick');
    check(Math.abs(again[0].at - first) < 5,
          'the theme did not begin with the first beat');

    // and so does a fight, twice, over a beat that goes on
    await openLevel(page, base, 1);
    await until(async () => (await last()).theme === LEVELS['1'], 'level 1 again');
    await page.waitForTimeout(700);
    await page.evaluate(() => performance.clearMarks());
    for (const round of [1, 2]) {
      if (round === 1) await hand(page).press('fight');
      await page.locator('.skip').waitFor();
      await page.locator('.result').waitFor({ timeout: 25000 });
      const themes = await begun();
      check(themes.length === round && themes.every(
        (each) => each.theme === LEVELS['1']), `fight ${round} began ${
        JSON.stringify(themes)}`);
      if (round === 1) {
        await page.waitForTimeout(2300);
        await page.locator('[data-focus="again"]').click();
      }
    }
    const kicks = await marks(page, 'music:kick');
    kicks.forEach((at) => check(Math.abs(off(at, kicks)) < 12,
                                'a second fight shifted the beat'));
    return;
  }

  // --- which screens have it
  const notes = async () => {
    await page.evaluate(() => { window.begun = 0; });
    // longer than the longest rest there is
    await page.waitForTimeout(1200);
    return page.evaluate(() => window.begun);
  };
  await page.goto(`${base}/#/campaign`);
  await page.locator('.place:visible').first().waitFor();
  await until(async () => await notes() > 0, 'music on the map');
  await openLevel(page, base, 1);
  check(await notes() > 0, 'no music on a level');
  await page.goto(`${base}/#/lobby`);
  await page.locator('.campaign-entry').waitFor();
  await page.waitForTimeout(2000);
  check(await notes() === 0, 'music in the lobby');
  await page.goto(`${base}/#/play/stock/${seat}`);
  await page.locator('.turn-label').waitFor();
  await page.waitForTimeout(300);
  check(await notes() > 0, 'no music with a replay');
  await page.goto(`${base}/#/play/open/${seat}`);
  await page.getByText('Game open').first().waitFor();
  await page.waitForTimeout(2000);
  check(await notes() === 0, 'music with a game that is not resolved');
  await page.goto(`${base}/#/campaign`);
  await page.locator('.place:visible').first().waitFor();
  check(await notes() > 0, 'the music does not come back');
  await page.getByRole('button', { name: 'sign out' }).click();
  await page.getByLabel('Username').first().waitFor();
  await page.waitForTimeout(2000);
  check(await notes() === 0, 'music with nobody signed in');
});
