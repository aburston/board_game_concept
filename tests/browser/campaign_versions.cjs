// A type edited on one level is left as it was on the others.
//
// The first edit on a level gives it a version of its own, however quickly
// more follow and however slow the server is, and a notice says so and holds
// nothing up. From the notice the edit can be meant for every level instead,
// and is then until the level is left. The workshop offers the versions a
// level uses and lists the others where the type is named, and removing a type
// says which levels keep it. Nothing scrolls for any of it.

const { walk, check, signIn, said, tabTo, focused } = require('./walk.cjs');
const { army, formation, hand, misfits, openLevel, skipped, turnedIn,
        until } = require('./level.cjs');

walk(async (page, { base, username, password }) => {
  await signIn(page, base, username, password);
  const { press, reach, figure, square, control, putAway } = hand(page);
  const notice = page.locator('.new-version');
  const name = () => said(page.locator('.type-name .name'));
  const names = async () => (await army(page)).types.map((type) => type.name);
  const held = async (wanted) => (await army(page)).types.find(
    (type) => type.name === wanted);
  const stands = async (key) => [...new Set((await formation(page, key)).units
    .map((unit) => unit.type))].sort().join();
  const tabs = () => page.locator('.tabs .tab[aria-pressed]')
    .evaluateAll((all) => all.map((tab) => tab.title));
  const fits = async (what) => {
    for (const [width, height] of [[360, 640], [1280, 800]]) {
      await page.setViewportSize({ width, height });
      await turnedIn(page);
      if (await page.locator('.shop:visible').count() === 0) {
        await page.locator('.flip').click();
        await turnedIn(page);
      }
      const wrong = await page.evaluate(misfits);
      check(!wrong.length, `${what} at ${width} by ${height}: ${
        wrong.slice(0, 5).join('; ')}`);
    }
  };

  // --- three quick presses and a slow server: one version, with all three
  await openLevel(page, base, 4);
  await page.locator('.type-name .name', { hasText: 'Runner' }).waitFor();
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
  const was = await figure('health');
  await control('health/raise').focus();
  for (let more = 0; more < 3; more += 1) await press('health/raise');
  check(await figure('health') === was + 3 && await notice.count() === 0,
        'the screen waits for the server to show a change');
  // a unit placed before the server has answered is of the version too
  await square(4, 15);
  await notice.waitFor();
  check(await focused(page) !== 'version/everywhere',
        'the notice took the keyboard');
  check((await said(notice.locator('p').first()))
    === 'Runner-II is this level\'s. Levels 2 and 3 keep Runner.',
        `the notice says "${await said(notice.locator('p').first())}"`);
  check(/now has Runner-II\. Levels 2 and 3 keep Runner/.test(
    await page.locator('#told').textContent()), 'a reader is not told of it');
  await until(async () => await stands(4) === 'Runner-II'
    && (await held('Runner-II')).health === was + 3, 'the version kept');
  await page.unroute('**/campaign/**', slow);
  check((await names()).join() === 'Runner,Runner-II',
        `three presses made ${await names()} of ${JSON.stringify(sent)}`);
  check((await held('Runner')).health === was && await notice.count() === 1,
        'the old version was changed');
  await until(async () => await name() === 'Runner-II'
    && await figure('health') === was + 3, 'the workshop showing it');
  check((await said(page.locator('.tab .numeral').first())) === 'II',
        'the version is not told by its numeral');
  await fits('the notice');

  // --- nothing waits for an answer to it
  await press('energy/raise');
  const placed = (await formation(page, 4)).units.length;
  await square(11, 15);
  await until(async () => (await formation(page, 4)).units.length
    === placed + 1, 'a unit placed beside the notice');
  check((await names()).length === 2, 'editing on made another version');
  await press('fight');
  await skipped(page);
  await press('onward');
  await openLevel(page, base, 4);

  // --- it goes when the level is left, and the others are as they were
  await openLevel(page, base, 2);
  check(await notice.count() === 0, 'the notice outlived its level');
  await until(async () => await name() === 'Runner'
    && await figure('health') === was, 'the other level as it was');
  check((await tabs()).join() === 'Runner',
        `level 2, which has Runner, offers ${await tabs()}`);
  await openLevel(page, base, 4);
  check(await notice.count() === 0, 'the notice came back');

  // --- put away, and edited on
  await openLevel(page, base, 3);
  await press('attack/raise');
  await notice.waitFor();
  await tabTo(page, control('version/away'), 'the way to put it away');
  await page.keyboard.press('Enter');
  await notice.waitFor({ state: 'detached' });
  await press('attack/raise');
  await until(async () => (await held('Runner-III') || {}).attack === 4,
              'the second edit kept');
  check(await notice.count() === 0, 'an edit of the same version was told');

  // --- meant for every level, from the keyboard, and so until it is left
  await openLevel(page, base, 5);
  await until(async () => await name() === 'Runner-II',
              'the next level going on from the one before');
  await press('energy/raise');
  await notice.waitFor();
  const energy = await figure('energy');
  await tabTo(page, control('version/everywhere'), 'changing it everywhere');
  await page.keyboard.press('Enter');
  await notice.waitFor({ state: 'detached' });
  await until(async () => (await held('Runner-II')).energy === energy
    && !(await held('Runner-IV')), 'it changed everywhere');
  await until(async () => await name() === 'Runner-II', 'it on the screen');
  await press('attack/lower');
  await until(async () => (await held('Runner-II')).attack === 1,
              'the next edit made everywhere');
  await page.waitForTimeout(200);
  check((await names()).length === 3 && await notice.count() === 0,
        `an edit after that made ${await names()}`);
  check(await stands(4) === 'Runner-II' && await stands(5) === 'Runner-II',
        'the levels do not share it');
  await openLevel(page, base, 4);
  await until(async () => await figure('energy') === energy
    && await figure('attack') === 1, 'the edits on the other level');

  // --- the versions this level does not use, where the type is named
  check((await tabs()).join() === 'Runner-II', `it offers ${await tabs()}`);
  await press('looks');
  check((await page.locator('.version').allInnerTexts())
    .map((each) => each.replace(/\s+/g, ' ').trim()).join('|')
    === 'Runner · level 2 Use here|Runner-III · level 3 Use here',
        `the others are ${await page.locator('.version').allInnerTexts()}`);
  check(await control('looks/name').inputValue() === 'Runner',
        'the name offered to be changed has the numeral in it');
  await fits('the versions');
  await press('version/Runner');
  await until(async () => await name() === 'Runner', 'it brought in');
  check((await tabs()).join() === 'Runner,Runner-II',
        `with one brought in it offers ${await tabs()}`);
  const taken = (await formation(page, 4)).units;
  const free = [5, 6, 9, 10].find((x) => !taken.some(
    (unit) => unit.x === x && unit.y === 15));
  await square(free, 15);
  await until(async () => await stands(4) === 'Runner,Runner-II',
              'the one brought in placed beside the other');

  // --- renamed, every version is, and an edit straight after is not lost
  await page.route('**/campaign/**', slow);
  await press('looks');
  // what is chosen in it is still chosen when an answer draws the screen again
  // an answer that comes as it is being chosen draws another in its place
  await until(() => control('looks/name').selectText({ timeout: 1000 })
    .then(() => true, () => false), 'the name chosen');
  await page.evaluate(async () => (await import('/static/app.js')).set({}));
  await page.keyboard.type('Dash');
  check(await control('looks/name').inputValue() === 'Dash',
        `typed over, the name is ${await control('looks/name').inputValue()}`);
  await control('looks/name').fill('Dasher');
  await press('looks/save');
  await putAway();
  await press('health/raise');
  await until(async () => (await names()).join()
    === 'Dasher,Dasher-II,Dasher-III,Dasher-IV', 'the rename and the edit')
    .catch(async (error) => check(false, `${error.message}: ${
      await names()}`));
  await page.unroute('**/campaign/**', slow);
  check(await stands(2) === 'Dasher'
    && await stands(4) === 'Dasher-II,Dasher-IV',
        `renamed, level 4 has ${await stands(4)}`);

  // --- removed here, and kept where it is used
  await press('looks');
  await press('remove');
  check((await said(page.locator('.confirm-remove p').first()))
    === 'Dasher\'s units will leave this level. Levels 2 and 3 keep them.',
        `removal says "${await said(page.locator('.confirm-remove'))}"`);
  await press('remove/confirm');
  await until(async () => await stands(4) === '', 'its units gone');
  check(await stands(2) === 'Dasher' && await stands(3) === 'Dasher-III',
        'it was removed from the other levels');
  await until(async () => (await tabs()).length === 0
    && await page.locator('.sprite-choice').count() > 0,
              'a removed type no longer offered');
  await press('sprite/crab');
  await until(async () => await name() === 'Crab', 'another in its room');
  await press('looks');
  await press('remove');
  check((await said(page.locator('.confirm-remove p').first()))
    === 'Remove Crab and its cards?', 'a type of one level is said otherwise');
  await page.unrouteAll();

  // --- held down as the server's answer comes, a button does what it says
  await openLevel(page, base, 3);
  await reach('card/add');
  const cards = await page.locator('.rule-card').count();
  let answered;
  const answer = new Promise((go) => { answered = go; });
  const reading = new Promise((read) => {
    page.route(/\/campaign\/army/, async (route) => {
      if (route.request().method() === 'GET') {
        read();
        await answer;
      }
      await route.continue();
    });
  });
  await press('health/lower');
  await reading;
  await control('card/add').hover();
  await page.mouse.down();
  const told = page.waitForResponse((each) => /\/campaign\/army/.test(each.url())
    && each.request().method() === 'GET');
  answered();
  await (await told).finished();
  await page.waitForTimeout(200);
  await page.mouse.up();
  await page.locator(`.rule-card.open[data-card="${cards}"]`)
    .waitFor({ timeout: 3000 })
    .catch(() => check(false, 'a card added as an answer came is not open'));
});
