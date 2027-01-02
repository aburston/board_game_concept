// What is changed is kept at once, in order, and a fight waits for it.
//
// With a server that is slow, a statistic raised five times and a fight asked
// for straight after are one request or two and then the fight, with what the
// screen showed. Leaving at once loses nothing. With a server that does not
// answer, it is said, what is kept is shown again, and no fight is begun.

const { walk, check, signIn, said } = require('./walk.cjs');
const { army, hand, kept, openLevel, skipped, until } = require('./level.cjs');

walk(async (page, { base, username, password }) => {
  await signIn(page, base, username, password);
  await openLevel(page, base, 1);
  const { press, figure } = hand(page);

  // --- a level seen before is on the screen before it is read again, and a
  // fight begun there by then is not put off by what comes in. What comes
  // may say how it ends, and that is not told yet
  await page.goto(`${base}/#/lobby`);
  await page.locator('.campaign-entry').waitFor();
  let answered = 0;
  const late = (wait) => async (route) => {
    if (route.request().method() === 'GET') {
      await new Promise((go) => { setTimeout(go, wait); });
      const answer = await route.fetch().catch(() => null);
      if (!answer) return;
      await route.fulfill({ response: answer }).catch(() => {});
      answered += 1;
    } else await route.continue();
  };
  const [who, all] = [late(400), late(500)];
  await page.route('**/accounts/current', who);
  await page.route(/\/campaign(\?|$)/, all);
  await openLevel(page, base, 1);
  const stars = () => page.locator('.level-top .stars').first()
    .getAttribute('aria-label');
  const atFirst = await stars();
  await press('fight');
  await until(() => answered >= 2, 'the level being read again');
  await page.waitForTimeout(100);
  check(await page.locator('.skip').count() === 1,
        'reading the level put off the fight begun on it');
  check(await stars() === atFirst, 'the stars told how the fight ends');
  await skipped(page);
  await page.unroute('**/accounts/current', who);
  await page.unroute(/\/campaign(\?|$)/, all);
  await press('workshop');

  // --- a slow server, a hurried player
  const sent = [];
  const slow = async (route) => {
    const request = route.request();
    if (request.method() !== 'GET') {
      sent.push(`${request.method()} ${new URL(request.url()).pathname}`);
      await new Promise((go) => { setTimeout(go, 300); });
    }
    await route.continue().catch(() => {});
  };
  await page.route('**/campaign/**', slow);
  const was = await figure('energy');
  for (let more = 0; more < 3; more += 1) await press('energy/raise');
  check(await figure('energy') === was + 3,
        'the screen waits for the server to show a change');
  await press('fight');
  await skipped(page);
  const fight = sent.findIndex((each) => each.endsWith('/fight'));
  check(fight === sent.length - 1 && fight >= 1 && fight <= 2,
        `three presses and a fight were ${JSON.stringify(sent)}`);
  const fought = await kept(page, '/campaign/steps/1/fights/latest');
  check(fought.fight.types[0].energy === was + 3,
        'the fight was not fought with what the screen showed');

  // --- leaving at once
  await press('workshop');
  await press('energy/lower');
  await page.evaluate(() => { window.location.hash = '#/campaign'; });
  await page.locator('.map').waitFor();
  await openLevel(page, base, 1);
  check(await figure('energy') === was + 2,
        'a change was lost by leaving at once');
  await page.unroute('**/campaign/**', slow);

  // --- closing the tab while something is waiting is asked about
  let let_ = null;
  const stuck = async (route) => {
    if (route.request().method() === 'PUT') {
      await new Promise((go) => { let_ = go; });
    }
    await route.continue().catch(() => {});
  };
  await page.route('**/campaign/army/**', stuck);
  const asks = () => page.evaluate(() => {
    const leaving = new Event('beforeunload', { cancelable: true });
    window.dispatchEvent(leaving);
    return leaving.defaultPrevented;
  });
  await until(async () => !(await asks()),
              'leaving with nothing waiting not being asked about');
  await press('energy/lower');
  await until(() => let_, 'the change being sent');
  check(await asks(), 'leaving is not asked about with a change waiting');
  // what is kept is read again after it, and here that takes its time: what
  // fails next is put back to what was kept, and not to what was read last
  await page.route('**/campaign/army?*', async (route) => {
    await new Promise((go) => { setTimeout(go, 700); });
    await route.continue().catch(() => {});
  });
  let_();
  await until(async () => !(await asks()), 'the change being kept');
  await page.unroute('**/campaign/army/**', stuck);

  // --- a server that does not answer: said, put back, and no fight
  const before = await figure('energy');
  let fights = 0;
  await page.route('**/campaign/**', async (route) => {
    if (new URL(route.request().url()).pathname.endsWith('/fight')) fights += 1;
    // long enough for the fight to be asked for before the change is lost
    await new Promise((go) => { setTimeout(go, 400); });
    await route.abort().catch(() => {});
  });
  await press('energy/raise');
  await press('fight');
  await until(async () => (await said(page.locator('#say')))
    .includes('is not kept'), 'it being said that the change is not kept')
    .catch(async (error) => check(false, `${error.message}: ${
      await said(page.locator('body'))}`));
  await page.locator('.offline').waitFor();
  check(await page.locator('.result').count() === 0 && fights === 0,
        'a fight was begun without the change before it');
  await until(async () => await figure('energy') === before,
              'what is not kept being put back');
  await page.unroute('**/campaign/**');
  await page.locator('.offline').waitFor({ state: 'detached' });
  check(await figure('energy') === before
    && (await army(page)).types[0].energy === before,
        'what is shown is not what is kept');
});
