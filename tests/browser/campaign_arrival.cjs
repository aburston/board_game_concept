// Where a player arrives, the map, and the campaign's old addresses.
//
// A new player arrives at the first level of Basics, with every other level
// locked, and turns the map from chapter to chapter; one who has won two
// levels of Workshop at the third; one who has won them all at the map. The
// administrator and the observer arrive in the lobby, which stays when it is
// read again. A seat's address opens the seat. The old addresses lead to the
// level, without catching the back button, and a locked level says what opens
// it. The map tells stars and locks in words as well as in pictures.

const { walk, check, focused, signIn, said, tabTo } = require('./walk.cjs');
const { until } = require('./level.cjs');

walk(async (page, args) => {
  const { base, password, steps } = args;
  const at = (hash) => until(
    () => new URL(page.url()).hash === hash, `the address ${hash} (it is ${
      new URL(page.url()).hash})`);
  const out = async () => {
    await page.getByRole('button', { name: 'Sign out' }).click();
    await page.getByRole('button', { name: 'Sign in' }).waitFor();
  };

  /** Turn the map to a chapter. */
  const chapter = async (name) => {
    await page.getByRole('button', { name, exact: true }).click();
    await page.locator(`.map[aria-label="${name}"]`).waitFor();
  };
  /** Choose a save, which is what is asked on arriving. */
  const choose = (number) => page.locator(`[data-focus="save/${number}"]`)
    .click();
  const heading = () => said(page.locator('.chapter-head'));

  // --- registering: a new player is at the first level of Basics
  await page.goto(`${base}/`);
  await page.getByRole('button', { name: 'Register instead' }).click();
  await page.getByLabel('New username').fill('newcomer');
  await page.getByLabel('New password (8 or more)').fill(password);
  await page.getByRole('button', { name: 'Register', exact: true }).click();
  await at('#/saves');
  await choose(1);
  await at('#/campaign/level/basics-1');
  await page.locator('.level-main').waitFor();
  check((await said(page.locator('.level-top h1'))) === 'Level 1'
    && (await said(page.locator('.level-chapter'))) === 'Basics',
        'level one of Basics is not named');

  // --- a locked level, by its address
  for (const [key, says] of [
    ['basics-2', 'Level 2 of Basics is locked: win level 1 first.'],
    ['1', 'Level 1 of Workshop is locked: win level 8 of Basics first.'],
    ['doctrine-bulwark',
     'Level 2 of Freeplay is locked: win level 8 of Workshop first.'],
    ['command-3', 'Level 3 of Command is locked: win level 2 first.'],
    ['freeplay-9',
     'Level 9 of Freeplay is locked: win level 8 of Command first.']]) {
    await page.goto(`${base}/#/campaign/level/${key}`);
    await page.locator('.not-open', { hasText: says.split(':')[0] }).waitFor();
    check((await said(page.locator('.not-open'))) === says,
          `a locked level says ${await said(page.locator('.not-open'))}`);
    check(await page.locator('.fight, .board, .shop').count() === 0,
          'a locked level can be played');
  }

  // --- the map: one to play, the rest locked, and nothing to do with those
  await page.getByRole('link', { name: 'MAP' }).click();
  const places = page.locator('.map > .place');
  await places.nth(steps - 1).waitFor();
  check((await heading()).startsWith('Basics'), 'a new player\'s map is not at '
    + `Basics: ${await heading()}`);
  check(await places.count() === steps, 'the map has not every level');
  check((await said(places.nth(0))).includes('PLAY'), 'level one is not open');
  for (let index = 1; index < steps; index += 1) {
    const words = await said(places.nth(index));
    check(words.includes(`Win level ${index}`) && words.includes('locked'),
          `level ${index + 1} reads "${words}"`);
    check(await places.nth(index).locator('a, button').count() === 0,
          `level ${index + 1} is locked and can be pressed`);
  }
  for (const [name, opens, many, first] of [
    ['Workshop', 'Win level 8 of Basics', steps, 'Win level 8 of Basics'],
    ['Command', 'Win level 8 of Workshop', steps, 'Win level 8 of Workshop'],
    ['Freeplay', 'Win level 8 of Workshop', 2 * steps,
     'Win level 8 of Workshop']]) {
    await chapter(name);
    check((await heading()).includes(`${opens} to open it`),
          `${name} says "${await heading()}"`);
    check(await places.count() === many
      && await page.locator('.place.not-yet-open').count() === many
      && await page.locator('.place a').count() === 0,
          `${name} is not ${many} locked levels`);
    check((await said(places.first())).includes(first),
          `the first of ${name} reads "${await said(places.first())}"`);
  }

  // --- from the keyboard, with a reader told which chapter is shown
  await tabTo(page, page.locator('[data-focus="chapter/basics"]'), 'Basics');
  for (const [key, name] of [['basics', 'Basics'], ['workshop', 'Workshop']]) {
    if (key !== 'basics') await page.keyboard.press('Tab');
    await page.keyboard.press('Enter');
    await page.locator(`.map[aria-label="${name}"]`).waitFor();
    await until(async () => await focused(page) === `chapter/${key}`,
                `the keyboard staying on the way to ${name}`);
    const told = await page.locator('#told').textContent();
    check(told.startsWith(`${name}. `), `a reader is told "${told}"`);
    check(await page.locator(`[data-focus="chapter/${key}"]`)
      .getAttribute('aria-pressed') === 'true', `${name} is not said to be up`);
  }

  // --- a chapter turned to while the map is still being read stays
  await page.locator('.to-lobby').click();
  await page.locator('.campaign-entry .campaign-link').waitFor();
  let answer;
  const held = new Promise((go) => { answer = go; });
  await page.route(/\/campaign(\?|$)/, async (route) => {
    await held;
    await route.continue();
  });
  await page.locator('.campaign-entry .campaign-link').click();
  await chapter('Workshop');
  const read = page.waitForResponse(/\/campaign(\?|$)/);
  answer();
  await read;
  await page.waitForTimeout(300);
  check((await heading()).startsWith('Workshop'),
        `a slow answer turned the map to ${await heading()}`);
  await page.unroute(/\/campaign(\?|$)/);

  // --- to the lobby and back, the lobby staying when it is read again
  await page.locator('.to-lobby').click();
  await at('#/lobby');
  const entry = page.locator('.campaign-entry');
  await entry.waitFor();
  await page.reload();
  await entry.waitFor();
  check((await said(entry)).includes('You have reached level 1 of Basics.'),
        `the lobby says "${await said(entry)}"`);
  check(await page.locator('h2', { hasText: `Game ${args.gameno}` }).count()
    === 1, 'the games are not listed beside the campaign');
  await entry.locator('.campaign-link').click();
  await places.first().waitFor();
  await out();

  // --- a player who has won two
  await signIn(page, base, 'veteran', password);
  await at('#/saves');
  await choose(1);
  await at('#/campaign/level/3');
  await page.goto(`${base}/#/campaign`);
  await places.first().waitFor();
  check(await places.nth(0).getByRole('img', { name: '2 of 3 stars' }).count()
    === 1, 'level one is not said to have two stars of three');
  check(await places.nth(0).locator('.mark-picture.star').count() === 2
    && await places.nth(0).locator('.mark-picture.hollowStar').count() === 1,
        'two stars of three are not two whole and one hollow');
  check(await places.nth(1).getByRole('img', { name: '3 of 3 stars' }).count()
    === 1, 'level two is not said to have all its stars');
  check((await said(places.nth(2))).includes('PLAY'), 'level three is not open');
  await chapter('Freeplay');
  check(await page.locator('.place a').count() === 0,
        'Freeplay is offered before the last level is won');
  await page.locator('.to-lobby').click();
  await entry.waitFor();
  check((await said(entry)).includes('You have reached level 3 of Workshop.'),
        `the lobby says "${await said(entry)}"`);

  // --- the old addresses, with the back button not caught by them
  for (const [old, now] of [
    ['step/2', 'level/2'], ['step/3/fight/latest', 'level/3'],
    ['army', 'level/3']]) {
    await page.goto(`${base}/#/lobby`);
    await entry.waitFor();
    await page.goto(`${base}/#/campaign/${old}`);
    await at(`#/campaign/${now}`);
    await page.locator('.level-main').waitFor();
    await page.goBack();
    await at('#/lobby');
    await entry.waitFor();
  }

  // --- signing in at the address of a seat
  await out();
  await page.goto(`${base}/#/setup/${args.gameno}/1`);
  await page.reload();
  await page.getByLabel('Username').first().fill('veteran');
  await page.getByLabel('Password').first().fill(password);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.locator('h1', { hasText: args.gameno }).waitFor()
    .catch(async () => check(false, `a seat's address opens ${page.url()}: ${
      await said(page.locator('body'))}`));
  await at(`#/setup/${args.gameno}/1`);
  await out();

  // --- one who had won Workshop: the first level of Command, with half of
  // Freeplay open and what opens the other half said on each of it
  await signIn(page, base, 'finisher', password);
  await choose(1);
  await at('#/campaign/level/command-1');
  await page.goto(`${base}/#/campaign`);
  await places.first().waitFor();
  check((await heading()).startsWith('Command'),
        `the map is at ${await heading()}`);
  check((await said(places.nth(0))).includes('PLAY')
    && (await said(places.nth(1))).includes('Win level 1'),
        'the levels of Command are not open one by one');
  await chapter('Freeplay');
  check(await page.locator('.place a').count() === steps,
        'the first half of Freeplay is not open');
  for (let index = steps; index < 2 * steps; index += 1) {
    const words = await said(places.nth(index));
    check(words.includes('locked') && words.includes('Win level 8 of Command'),
          `level ${index + 1} of Freeplay reads "${words}"`);
  }
  await out();

  // --- one who has won them all: the map, at Freeplay
  await signIn(page, base, 'master', password);
  await choose(1);
  await at('#/campaign');
  await places.first().waitFor();
  check((await heading()).startsWith('Freeplay')
    && await page.locator('.place a').count() === 2 * steps,
        `the map is at ${await heading()}`);
  check(await page.locator('.map .stars').count() === 0, 'a doctrine has stars');
  await page.locator('.to-lobby').click();
  await entry.waitFor();
  check((await said(entry)).includes('You have reached Freeplay, with 0 of its 16'),
        `the lobby says "${await said(entry)}"`);
  await entry.locator('.campaign-link').click();
  await places.first().locator('a').click();
  await page.locator('.level-main').waitFor();
  check(await page.locator('.level-top .stars').count() === 0,
        'a doctrine\'s level has stars');
  await out();

  // --- the administrator and the observer
  await signIn(page, base, 'admin', password);
  await at('#/lobby');
  await entry.waitFor();
  await out();
  await signIn(page, base, 'observer', args.observerPassword);
  await at('#/lobby');
  await page.locator('h1', { hasText: 'Games' }).waitFor();
  check(await entry.count() === 0, 'the observer is offered the campaign');
  await page.goto(`${base}/#/campaign`);
  await page.getByText('has no campaign').waitFor();
});
