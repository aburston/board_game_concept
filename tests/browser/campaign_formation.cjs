// A formation is arranged on the level's own board, and an enemy read there.
//
// It has one unit when the level is opened, with its cost and the opponent's
// half greyed. A unit is dragged, picked up and put down, taken back and
// placed by choosing a square; every unit is taken back at once, by mouse
// and by key; the flag is given to another; a formation over
// its points or with nobody carrying the flag says so, says how to mend it
// and offers no fight. An enemy that is chosen shows its attack, health and
// energy and nothing of how it thinks.

const { walk, check, signIn, said } = require('./walk.cjs');
const { army, formation, hand, openLevel, until } = require('./level.cjs');

walk(async (page, { base, username, password, enemies }) => {
  await signIn(page, base, username, password);
  await openLevel(page, base, 1);
  const { press, square, control } = hand(page);
  const line = page.locator('.level-bar .line');
  const mine = (x, y) => page.locator(
    `.board .unit.mine[data-x="${x}"][data-y="${y}"]`);
  const fight = page.locator('.fight');

  // --- as it was proposed
  await mine(7, 15).waitFor();
  check((await said(page.locator('.budget p'))) === '3 left of 20 points',
        `the budget reads "${await said(page.locator('.budget p'))}"`);
  check(await page.locator('.board .square.out-of-play').count() === 128,
        'the opponent\'s half is not greyed');
  check(await page.locator('.board .unit.mine .standard').count() === 1,
        'nobody carries the flag');
  check((await said(line)) === 'Walk up to their flag and destroy it.',
        `the line reads "${await said(line)}"`);
  check(await control('reset').count() === 0, 'nothing is arranged yet');

  // --- the opponent, where it will stand, and what is told of it
  for (const unit of enemies) {
    check(await page.locator(`.board .unit.theirs[data-x="${unit.x}"]`
      + `[data-y="${unit.y}"]`).count() === 1, `${unit.name} is not drawn`);
  }
  await square(enemies[0].x, enemies[0].y);
  const enemy = page.locator('.enemy');
  await enemy.waitFor();
  const told = await said(enemy);
  check(told.includes('Post') && told.includes('How it thinks is not shown'),
        `the enemy reads "${told}"`);
  check(await enemy.locator('.statistic').count() === 3
    && await enemy.locator('.blocks').count() === 3
    && !/compute|rule/i.test(told) && await enemy.locator('.compute').count()
      === 0, `more than three statistics are told: "${told}"`);
  check(await page.locator('.shop .rule-card').count() === 0,
        'cards are shown for an enemy');
  await square(7, 15);
  await page.locator('.type-name .name', { hasText: 'Runner' }).waitFor();
  check(await enemy.count() === 0, 'choosing one\'s own keeps the enemy up');

  // --- picked up, and put down
  check((await said(line)).startsWith('Runner 1 has the flag: choose a square'),
        `a unit picked up reads "${await said(line)}"`);
  await square(9, 13);
  await mine(9, 13).waitFor();
  await until(async () => (await formation(page, 1)).units[0].x === 9,
              'the move being kept');

  // --- dragged: the same unit, elsewhere
  const middle = async (x, y) => {
    const box = await until(() => page.locator(
      `.board .square[data-x="${x}"][data-y="${y}"]`).boundingBox(),
                            'the square');
    return [box.x + box.width / 2, box.y + box.height / 2];
  };
  await page.mouse.move(...await middle(9, 13));
  await page.mouse.down();
  await page.mouse.move(...await middle(8, 14), { steps: 5 });
  await page.mouse.move(...await middle(6, 14), { steps: 5 });
  await page.mouse.up();
  await mine(6, 14).waitFor();
  await until(async () => {
    const { units } = await formation(page, 1);
    return units.length === 1 && units[0].name === 'runner1'
      && units[0].x === 6 && units[0].y === 14;
  }, 'the drag being kept, of the same unit');
  // dragged while the last move is still being kept, which draws the board
  // again: not under the unit that is held
  const slow = async (route) => {
    await new Promise((go) => { setTimeout(go, 250); });
    await route.continue().catch(() => {});
  };
  await page.route('**/campaign/**', slow);
  await press('health/raise');
  await page.mouse.move(...await middle(6, 14));
  await page.mouse.down();
  await page.mouse.move(...await middle(7, 14), { steps: 3 });
  await page.waitForTimeout(900);
  await page.mouse.move(...await middle(6, 13), { steps: 3 });
  await page.mouse.up();
  await mine(6, 13).waitFor();
  await until(async () => (await formation(page, 1)).units[0].y === 13,
              'a unit dragged while something was being kept');
  await page.unroute('**/campaign/**', slow);
  await press('health/lower');
  await square(6, 13);
  await square(6, 14);
  await until(async () => (await formation(page, 1)).units[0].y === 14,
              'it put back');
  // and not onto the other half
  await page.mouse.move(...await middle(6, 14));
  await page.mouse.down();
  await page.mouse.move(...await middle(6, 1), { steps: 5 });
  await page.mouse.up();
  await until(async () => (await said(page.locator('#say')))
    .includes('opponent'), 'the other half being refused');
  check(await mine(6, 14).count() === 1, 'it was dropped on the other half');

  // --- a second, by choosing a square: over the points
  await square(8, 15);
  await mine(8, 15).waitFor();
  await until(async () => (await said(line)).startsWith(
    '14 points over this level\'s 20:'), 'how far over it is');
  check((await said(line)).includes('take a unit back'),
        'it is not said how to mend it');
  check(await fight.isDisabled(), 'a fight is offered over the points');
  check((await said(page.locator('.budget p'))).startsWith('14 over'),
        'the budget does not say it is over');

  // --- the flag to the other, and that one taken back
  await square(8, 15);
  await press('unit/flag');
  await until(async () => (await formation(page, 1)).flag === 'runner2',
              'the flag given');
  check(await mine(8, 15).locator('.standard').count() === 1
    && await mine(6, 14).locator('.standard').count() === 0,
        'the flag is not drawn on whoever has it');
  await press('unit/back');
  await mine(8, 15).waitFor({ state: 'detached' });
  await until(async () => (await said(line)).startsWith('Nobody carries'),
              'nobody carrying the flag being said');
  check(await fight.isDisabled(), 'a fight is offered with no flag');

  // --- put back as it began
  await press('reset');
  await mine(7, 15).waitFor();
  await control('reset').waitFor({ state: 'detached' });
  check(!(await fight.isDisabled()), 'it cannot be fought as it was proposed');

  // --- every unit taken back at one press, and nothing asked
  page.on('dialog', (dialog) => {
    check(false, `it asks "${dialog.message()}"`);
  });
  for (const way of [press, hand(page, true).press]) {
    await square(5, 13);
    await until(async () => (await formation(page, 1)).units.length === 2,
                'a second unit placed');
    check(await control('clear').getAttribute('aria-label')
      === 'take every unit back', 'a reader is not told what Clear does');
    await way('clear');
    await until(async () => (await formation(page, 1)).units.length === 0,
                'the board cleared');
    check(await page.locator('.board .unit.mine').count() === 0,
          'a unit is still drawn');
    check((await said(page.locator('.budget p'))) === '20 left of 20 points',
          `cleared, the budget reads "${
            await said(page.locator('.budget p'))}"`);
    check((await said(line)).startsWith('No unit is on the board'),
          `cleared, the line reads "${await said(line)}"`);
    check(await fight.isDisabled(), 'a fight is offered with no units');
    check(await control('clear').count() === 0,
          'an empty board can be cleared');
    check(await page.evaluate(() => document.activeElement.dataset.focus)
      === 'board', 'the keyboard is left nowhere');
    check((await army(page)).types.length === 1, 'the type went too');
    // it is still clear when it is come back to
    await page.goto(`${base}/#/campaign`);
    await page.locator('.map').waitFor();
    await openLevel(page, base, 1);
    await control('reset').waitFor();
    check(await page.locator('.board .unit.mine').count() === 0,
          'the units came back by themselves');
    check(await control('reset').getAttribute('aria-label')
      === 'put back the formation this level began with',
          'a reader is not told what Reset does');
    await press('reset');
    await mine(7, 15).waitFor();
    await control('reset').waitFor({ state: 'detached' });
  }

  // --- and as it was left, when it is come back to
  await square(7, 15);
  await square(4, 12);
  await until(async () => (await formation(page, 1)).units[0].x === 4,
              'the last move being kept');
  await page.goto(`${base}/#/campaign`);
  await page.locator('.map').waitFor();
  await openLevel(page, base, 1);
  await mine(4, 12).waitFor();

  // --- what is pressed while a level come back to is still being read
  await page.goto(`${base}/#/campaign`);
  await page.locator('.map').waitFor();
  await page.route('**/campaign/**', slow);
  await page.goto(`${base}/#/campaign/level/1`);
  await control('hint').waitFor();
  // the same button all through, as under a hand that is on its way to it
  const drawn = await control('hint').elementHandle();
  await page.waitForTimeout(120);
  if (await drawn.evaluate((node) => node.isConnected)) await drawn.click();
  else await press('hint');
  await page.locator('.lesson').waitFor({ timeout: 4000 }).catch(() => check(
    false, 'a press was lost while the level was being read'));
  await page.unroute('**/campaign/**', slow);
  await press('hint/away');
  await page.locator('.lesson').waitFor({ state: 'detached' });
  // and a change made then is not taken off again by what was read before it
  await page.goto(`${base}/#/campaign`);
  await page.locator('.map').waitFor();
  const late = async (route) => {
    const answer = await route.fetch();
    const reads = route.request().method() === 'GET';
    await new Promise((go) => { setTimeout(go, reads ? 700 : 0); });
    await route.fulfill({ response: answer }).catch(() => {});
  };
  await page.route('**/campaign/army?*', late);
  const asked = page.waitForRequest('**/campaign/army?*');
  await page.goto(`${base}/#/campaign/level/1`);
  await asked;
  await page.waitForTimeout(150);
  const health = () => page.locator('.stat.health .figure').innerText();
  const before = Number(await health());
  await press('health/raise');
  for (const from = Date.now(); Date.now() - from < 2600;) {
    const now = Number(await health().catch(() => before + 1));
    check(now === before + 1, `a change was taken off again: ${now}`);
    await page.waitForTimeout(20);
  }
  await page.unroute('**/campaign/army?*', late);
  await press('health/lower');
  await until(async () => (await army(page)).types[0].health === before,
              'the change put back');

  // --- the hint: not before it is asked for
  check(await page.locator('.lesson').count() === 0, 'the lesson is shown');
  await press('hint');
  check((await said(page.locator('.lesson'))).startsWith(
    'A unit is four numbers and its rules.'), 'the hint is not the lesson');
  const targets = await said(page.locator('.targets'));
  check(/17 points .* 20 turns .* 1300 thinking/.test(targets),
        `the targets read "${targets}"`);
  await press('hint/away');
  await page.locator('.lesson').waitFor({ state: 'detached' });
});
