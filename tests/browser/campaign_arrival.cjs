// Where a player arrives, the map, and the campaign's old addresses.
//
// A new player arrives at level one, with the ladder's other levels locked;
// one who has won two at the third; one who has won them all at the map. The
// administrator and the observer arrive in the lobby, which stays when it is
// read again. A seat's address opens the seat. The old addresses lead to the
// level, without catching the back button, and a locked level says what opens
// it. The map tells stars and locks in words as well as in pictures.

const { walk, check, signIn, said } = require('./walk.cjs');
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

  // --- registering: a new player is at level one
  await page.goto(`${base}/`);
  await page.getByRole('button', { name: 'Register instead' }).click();
  await page.getByLabel('New username').fill('newcomer');
  await page.getByLabel('New password (8 or more)').fill(password);
  await page.getByRole('button', { name: 'Register', exact: true }).click();
  await at('#/campaign/level/1');
  await page.locator('.level-main').waitFor();
  check((await said(page.locator('.level-top h1'))) === 'Level 1',
        'level one is not named');

  // --- a locked level, by its address
  await page.goto(`${base}/#/campaign/level/2`);
  await page.locator('.not-open').waitFor();
  check((await said(page.locator('.not-open')))
    === 'Level 2 is locked: win level 1 first.', 'a locked level says '
    + await said(page.locator('.not-open')));
  check(await page.locator('.fight, .board, .shop').count() === 0,
        'a locked level can be played');

  // --- the map: one to play, the rest locked, and nothing to do with those
  await page.getByRole('link', { name: 'MAP' }).click();
  const places = page.locator('.map > .place');
  await places.nth(steps - 1).waitFor();
  check(await places.count() === steps, 'the map has not every level');
  check((await said(places.nth(0))).includes('PLAY'), 'level one is not open');
  for (let index = 1; index < steps; index += 1) {
    const words = await said(places.nth(index));
    check(words.includes(`Win level ${index}`) && words.includes('locked'),
          `level ${index + 1} reads "${words}"`);
    check(await places.nth(index).locator('a, button').count() === 0,
          `level ${index + 1} is locked and can be pressed`);
  }

  // --- to the lobby and back, the lobby staying when it is read again
  await page.locator('.to-lobby').click();
  await at('#/lobby');
  const entry = page.locator('.campaign-entry');
  await entry.waitFor();
  await page.reload();
  await entry.waitFor();
  check((await said(entry)).includes(`You have reached level 1 of ${steps}.`),
        `the lobby says "${await said(entry)}"`);
  check(await page.locator('h2', { hasText: `Game ${args.gameno}` }).count()
    === 1, 'the games are not listed beside the campaign');
  await entry.locator('.campaign-link').click();
  await places.first().waitFor();
  await out();

  // --- a player who has won two
  await signIn(page, base, 'veteran', password);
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
  check(await page.locator('.doctrines').count() === 0,
        'the doctrines are offered before the last level is won');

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

  // --- one who has won them all: the map, with the doctrines after it
  await signIn(page, base, 'master', password);
  await at('#/campaign');
  const doctrines = page.locator('.doctrines > .place');
  await doctrines.first().waitFor();
  check(await page.locator('.doctrines .stars').count() === 0,
        'a doctrine has stars');
  await doctrines.first().locator('a').click();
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
