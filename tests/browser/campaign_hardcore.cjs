// A hardcore save: begun from the saves, prepared with the opponent's half
// unknown, fought, and studied as the army knew it.

const { walk, check, focused, signIn, said, tabTo, signOut,
        settingsShut } = require('./walk.cjs');
const { until, hand, kept, skipped, openLevel, misfits } = require('./level.cjs');

walk(async (page, args) => {
  const { base, username, password, keys, shots } = args;
  const finger = args.phone === 'finger';
  const at = (hash) => until(
    () => new URL(page.url()).hash === hash, `the address ${hash}`);
  const control = (focus) => page.locator(`[data-focus="${focus}"]:visible`);
  const press = async (focus) => {
    if (finger) return control(focus).tap();
    if (!keys) return control(focus).click();
    await tabTo(page, control(focus), focus);
    return page.keyboard.press('Enter');
  };
  let shot = 0;
  const look = async (what) => {
    shot += 1;
    if (shots) await page.screenshot({
      path: `${shots}/hardcore-${args.how}-${shot}-${what.replace(/\W/g, '-')}.png` });
    // what is beneath settings is meant to be under it
    // and below the saves, once one is played, a way elsewhere is scrolled to
    if (what === 'settings') return;
    if (what === 'the saves again') {
      const at_ = await page.locator('#about-hardcore').boundingBox();
      check(at_.y + at_.height <= page.viewportSize().height,
            'the saves do not fit the window');
      return;
    }
    const wrong = await page.evaluate(misfits);
    check(!wrong.length, `${what}: ${wrong.join('; ')}`);
  };
  // the board is what is being looked at, whichever side is shown
  const board = page.locator('.stage .board');
  const count = (what) => board.locator(what).count();

  await signIn(page, base, username, password);
  await at('#/saves');
  await control('save/1').waitFor();
  check(await focused(page) === 'save/1', 'hardcore is offered first');
  const about = await said(page.locator('#about-hardcore'));
  check(/you see only what your units see/.test(about), `it says "${about}"`);
  await look('three empty saves');
  await press('save/2/hardcore');
  await at('#/campaign/level/basics-1');
  await page.locator('.level-main').waitFor();
  check(/HARDCORE/.test(await page.locator('.level-top').textContent()),
        'the level does not say it is hardcore');

  // --- before the fight
  await until(() => count('.unit.mine'), 'the board drawn');
  check(await count('.unit.theirs') === 0, 'an enemy is drawn');
  check(await count('.flag.theirs') === 1, 'their flag is not drawn');
  check(await count('.square.unknown') === 128
    && await count('.unknown-mark') === 127, 'their half is not unknown');
  await look('preparing');
  const works = hand(page, keys, finger);
  await works.square(6, 0);
  const refused = () => page.locator('#say, .say, #told, [role="status"]')
    .allInnerTexts();
  await until(async () => (await refused()).some(
    (words) => /nothing is known there/.test(words)), 'being told of the unknown');
  // that is a flag, and nothing more
  await works.square(7, 0);
  await until(async () => (await refused()).some(
    (words) => /What carries it is not known/.test(words)), 'the flag told of');
  await works.square(7, 15);
  if (keys) {
    // what is said of a square, to somebody who is read the page
    for (let gone = 0; gone < 15; gone += 1) await page.keyboard.press('ArrowUp');
    await until(async () => /^\(7, 0\): the opponent's flag, unknown, the opponent's half$/.test(
      await page.locator('#told').textContent()), 'the unknown said');
    for (let gone = 0; gone < 15; gone += 1) await page.keyboard.press('ArrowDown');
    await page.keyboard.press('Escape');
  } else {
    await works.square(7, 15);
    if (!finger) {
      const middle = async (x, y) => {
        // a board drawn again while it is measured is measured again
        const box = await until(() => page.locator(
          `.board .square[data-x="${x}"][data-y="${y}"]`).boundingBox(),
                                'the square');
        return [box.x + box.width / 2, box.y + box.height / 2];
      };
      await page.mouse.move(...await middle(7, 15));
      await page.mouse.down();
      await page.mouse.move(...await middle(7, 1), { steps: 5 });
      await page.mouse.up();
      check(await board.locator('.unit.mine[data-x="7"][data-y="15"]').count(),
            'a unit was dropped on the unknown');
    }
  }

  // --- the fight, and the bubbles of its first attack
  await works.press('fight');
  await page.locator('.explains').waitFor({ timeout: 20000 });
  check(await count('.unit.theirs') === 1, 'the enemy met is not drawn');
  await look('the first attack');
  const end = await skipped(page);
  check(/you win/i.test(end), `it ended "${end}"`);
  check(/Their flag fell/.test(await said(page.locator('.result'))),
        'it does not say how');
  await look('won');

  // --- studied
  await works.press('study');
  await control('study/play').waitFor();
  await until(() => count('.square.unknown'), 'the study drawn');
  const { turns } = (await kept(page,
    '/campaign/steps/basics-1/fights/latest')).fight;
  await page.evaluate(() => performance.clearMarks());
  await page.keyboard.press('Home');
  const shown = () => page.locator('.turn-now').innerText();
  for (const turn of turns.filter((each) => each > 0)) {
    await until(async () => new RegExp(`\\b${turn}\\b`).test(await shown()),
                `turn ${turn}, not "${await shown()}"`);
    await page.locator('.board.arriving').waitFor({ state: 'detached' });
    const { units, map, hardcore, events } = (await kept(page,
      `/campaign/steps/basics-1/fights/latest/turns/${turn}`)).turn;
    const theirs = units.filter((unit) => unit.player === 1);
    check(hardcore, 'the turn is told whole');
    check(await count('.unit.theirs') === theirs.length,
          `turn ${turn} draws ${await count('.unit.theirs')} enemies`);
    check(await count('.remembered-enemy') <= map.enemies.length,
          `turn ${turn} draws other marks than there are`);
    if (!theirs.length && turn === 1) {
      check(await count('.flag.theirs') === 1, 'their flag is not drawn');
      await look('studying');
    }
    // nothing is heard of what is not told
    if (!events.some((event) => event.fighting)) {
      check(!(await page.evaluate(() => performance.getEntriesByType('mark')
        .some((each) => /^sound:(strike|explosion|flag)$/.test(each.name)))),
            `turn ${turn} sounds of a fight that is not told`);
    }
    await page.evaluate(() => performance.clearMarks());
    await page.keyboard.press('ArrowRight');
  }

  // --- marked wherever the save is, and hardcore still when it is cleared
  await page.goto(`${base}/#/campaign`);
  await page.locator('.place-unknown').first().waitFor();
  check(await page.locator('.place .sprite-picture').count() === 0,
        'the map pictures whom a level is against');
  // what was refused is said for a while, over the foot of the page
  await page.locator('#say').waitFor({ state: 'hidden' });
  await look('the map');
  await press('settings');
  await page.locator('#settings .save-says').waitFor();
  check(/Save 2 .*HARDCORE/i.test(await said(page.locator('#settings'))),
        'settings does not say it is hardcore');
  await look('settings');
  await press('settings/clear');
  await press('save/clear');
  await settingsShut(page);
  await at('#/campaign/level/basics-1');
  await page.locator('.level-top .hardcore').waitFor();
  await page.goto(`${base}/#/saves`);
  await control('save/2').waitFor();
  check((await control('save/2').getAttribute('aria-label'))
    .startsWith('Play save 2: hardcore, Basics, level 1'), 'a reader is not told');
  await look('the saves again');
  // an ordinary one beside it is as it ever was
  await press('save/1');
  await at('#/campaign/level/basics-1');
  await until(() => count('.unit.theirs'), 'the enemy of an ordinary save');
  check(await count('.square.unknown') === 0, 'an ordinary level is unknown');
  check(await page.locator('.level-top .hardcore').count() === 0,
        'an ordinary level says it is hardcore');

  // --- a level of a whole army, where most of it is never seen
  const other = args.other;
  await page.goto(`${base}/#/saves`);
  await control('save/1').waitFor();
  await signOut(page);
  await signIn(page, base, args.veteran, password);
  // the longest heading there is
  await openLevel(page, base, '1');
  await look('a level of Workshop');
  await openLevel(page, base, other);
  check(await count('.unit.theirs') === 0, 'an enemy of a full army is drawn');
  await look('a full army');
  await works.press('fight');
  await skipped(page);
  await works.press('study');
  await control('study/play').waitFor();
  await until(() => count('.square.unknown'), 'the second study');
  const long = (await kept(page,
    `/campaign/steps/${other}/fights/latest`)).fight.turns;
  let marked = 0;
  let seen = null;
  let remembered = null;
  for (const turn of long.filter((each) => each > 0)) {
    const view = (await kept(page,
      `/campaign/steps/${other}/fights/latest/turns/${turn}`)).turn;
    marked += view.map.enemies.length;
    // one in sight, and another remembered where nobody stands now
    const memory = view.map.enemies.find(([x, y]) => !view.units.some(
      (unit) => unit.x === x && unit.y === y) && !view.events.some(
      ({ fighting, detail }) => fighting && detail.x === x
        && detail.y === y));
    if (!seen && memory
        && view.units.some((unit) => unit.player === 1)) {
      seen = turn;
      remembered = memory;
    }
  }
  check(marked && seen, 'nothing was ever remembered');
  await page.keyboard.press('Home');
  for (let turn = 1; turn < seen; turn += 1) {
    await page.keyboard.press('ArrowRight');
  }
  await until(async () => new RegExp(`\\b${seen}\\b`).test(await shown()),
              `turn ${seen}`);
  await until(() => count('.remembered-enemy'), 'an enemy remembered');
  await page.locator('.board.arriving').waitFor({ state: 'detached' });
  await look('an enemy remembered');
  // one that is chosen, and then lost sight of, is not said to be destroyed
  const foe = board.locator('.unit.theirs').first();
  const [x, y] = [await foe.getAttribute('data-x'),
                  await foe.getAttribute('data-y')].map(Number);
  if (keys) {
    // the arrows go through the turns here
    await tabTo(page, control('board'), 'the board');
    for (const [key, times] of [['a', 16], ['w', 16], ['d', x], ['s', y]]) {
      for (let gone = 0; gone < times; gone += 1) await page.keyboard.press(key);
    }
    await page.keyboard.press('Enter');
  } else await works.square(x, y);
  await page.keyboard.press('Home');
  const shop = () => page.locator('.shop').textContent();
  await until(async () => /Not seen on this turn/.test(await shop()),
              'the unseen said to be unseen');
  check(/Built with attack \d+, health \d+ and energy \d+/.test(await shop())
    && /How it thinks is not shown/.test(await shop()),
        'what was learned of it is not kept');
  check(await page.locator('.shop .type-name .name').first().evaluate(
    (node) => node.scrollWidth <= node.clientWidth), 'its name is cut short');
  await look('an enemy studied on another turn');
  // every enemy met is listed, and each leads to where it was met
  const { met } = (await kept(page,
    `/campaign/steps/${other}/fights/latest`)).fight;
  await works.press('study/met');
  await page.locator('.met').waitFor();
  await look('the enemies met');
  await works.press(`met/${met[0].name}`);
  await until(async () => new RegExp(`\\b${met[0].seen[0].turn}\\b`)
    .test(await shown()), 'the turn it was met on');
  // and so does a mark on the board, whoever it was
  const [mx, my] = remembered;
  await (async () => {
    await page.keyboard.press('Home');
    for (let turn = 1; turn < seen; turn += 1) {
      await page.keyboard.press('ArrowRight');
    }
    await until(async () => new RegExp(`\\b${seen}\\b`).test(await shown()),
                `turn ${seen} again`);
  })();
  if (!keys) {
    await works.square(mx, my);
    await until(async () => (await shop()).includes(`at (${mx}, ${my})`),
                'what a mark is of');
  }
});
