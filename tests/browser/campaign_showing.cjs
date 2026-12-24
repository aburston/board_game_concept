// A fight is shown at once, at one pace, and its end is told only at its end.
//
// Everything on the page is written down at every turn shown: its words, its
// title, its labels and what a reader is told. A win, watched through, has
// every turn from the first, half a second apart, and nothing written down
// before the last tells how it ends or how far off that is. A turn that is
// slow to come is waited for with the one before it still up, and none is
// left out; the same for a reader who asks for stillness. Then a loss, a
// stalemate cut short and a draw, each with its reason, and what each offers
// next with the keyboard already on it.

const { walk, check, signIn, said, focused } = require('./walk.cjs');
const { hand, kept, openLevel, skipped, until } = require('./level.cjs');

// writes down the page each time it shows another turn
const watch = (page) => page.evaluate(() => {
  if (window.watcher) window.watcher.disconnect();
  window.shown = [];
  const look = () => {
    const now = document.querySelector('.level-bar.showing .turn-now');
    const over = document.querySelector('.result');
    const turn = over ? 'over'
      : now && /^Turn \d+$/.test(now.textContent)
        ? Number(now.textContent.slice(5)) : now && now.textContent;
    const last = window.shown[window.shown.length - 1];
    if (turn === null || (last && last.turn === turn)) return;
    window.shown.push({
      turn, at: performance.now(), title: document.title,
      words: document.body.textContent,
      labels: [...document.querySelectorAll('[aria-label], [title], '
        + '[aria-valuetext]')].map((node) => ['aria-label', 'title',
        'aria-valuetext'].map((name) => node.getAttribute(name) || '')
        .join(' ')).join(' | '),
      controls: [...document.querySelectorAll('button, a, input')].filter(
        (node) => node.getClientRects().length && !node.closest('[inert]')
          && !node.closest('.level-top'))
        .map((node) => node.textContent),
    });
  };
  window.watcher = new MutationObserver(look);
  window.watcher.observe(document.body, { childList: true, subtree: true,
                                          characterData: true });
});

const TELLS = /you win|you lose|\bdraw\b|stalemate|\bwon\b|\blost\b|turn \d+ of|of \d+ turns|next level|try again|[1-3] of 3 stars/i;

/** Watch the fight being shown to its end, and say what was written down. */
async function watched(page, patience = 25000) {
  await page.locator('.result').waitFor({ timeout: patience })
    .catch(async () => check(false, `no end was shown, after ${
      JSON.stringify(await page.evaluate(() => window.shown.map(
        (each) => [each.turn, Math.round(each.at)])))}: ${
      await said(page.locator('body'))}`));
  const shown = await page.evaluate(() => window.shown);
  const turns = shown.filter((each) => typeof each.turn === 'number');
  check(turns.map((each) => each.turn).join()
    === turns.map((_each, index) => index + 1).join(),
        `the turns shown were ${turns.map((each) => each.turn)}`);
  // the last turn is told with the result, in the same breath
  for (const each of shown.filter((one) => one.turn !== 'over')) {
    const all = `${each.title} ${each.words} ${each.labels}`;
    const told = TELLS.exec(all);
    check(!told, `turn ${each.turn} tells "${told && told[0]}"`);
    check(each.controls.join() === 'SKIP ▶▶',
          `turn ${each.turn} offers ${JSON.stringify(each.controls)}`);
  }
  const gaps = turns.slice(1).map((each, index) => each.at - turns[index].at);
  return { turns, gaps };
}

walk(async (page, { base, username, loser, password }) => {
  await signIn(page, base, username, password);
  await openLevel(page, base, 1);
  const { press, control, design, square } = hand(page);
  const verdict = page.locator('.result .verdict .said');
  const why = page.locator('.result .why');

  // --- a win, watched through at its pace
  await watch(page);
  await press('fight');
  const { gaps } = await watched(page);
  // nor does the workshop, where a win makes room for another type
  check(await page.evaluate(() => window.shown.every((each) => each.turn
    === 'over' || !each.words.includes('+ TYPE'))),
        'room for another type is told before the win');
  const sorted = gaps.slice().sort((one, other) => one - other);
  check(sorted[0] >= 450, `a turn was up for ${sorted[0]} ms only`);
  check(sorted[Math.floor(sorted.length / 2)] < 640,
        `the pace is ${sorted[Math.floor(sorted.length / 2)]} ms a turn`);
  check((await said(verdict)) === 'You win'
    && /^Their flag fell on turn \d+$/.test(await said(why)),
        `a win reads "${await said(verdict)}: ${await said(why)}"`);
  check(await page.locator('.earned .met').count() === 3
    && (await said(page.locator('.earned'))).includes('17 points'),
        'the stars and what was scored are not told');
  check((await said(page.locator('#told'))).startsWith('You win.'),
        'a reader is not told the player won');
  await page.locator('.level-top').getByRole('img', { name: '3 of 3 stars' })
    .waitFor();
  check(await focused(page) === 'onward', 'the keyboard is not on what is next');
  check((await said(control('onward'))).startsWith('NEXT LEVEL'),
        'the next level is not offered first');

  // --- again, with a turn that is slow to come, and in stillness
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.route('**/turns/3', async (route) => {
    await new Promise((go) => { setTimeout(go, 1900); });
    await route.continue();
  });
  await watch(page);
  await press('again');
  await page.locator('.result').waitFor({ state: 'detached' });
  // the heading keeps the stars of the fight before this one
  const slow = await page.evaluate(() => new Promise((done) => {
    const wait = () => (document.querySelector('.result')
      ? done(window.shown.map(({ turn, at }) => [turn, at]))
      : window.setTimeout(wait, 50));
    wait();
  }));
  const turns = slow.filter(([turn]) => typeof turn === 'number');
  check(turns.map(([turn]) => turn).join()
    === turns.map((_each, index) => index + 1).join(),
        `a slow turn left some out: ${turns.map(([turn]) => turn)}`);
  check(turns[2][1] - turns[1][1] > 700,
        'the turn before a slow one did not stay up');
  check(turns.slice(3).every(([, at], index) => at - turns[index + 2][1]
    >= 450), 'the turns after a slow one were hurried');
  const slide = await page.evaluate(() => window.getComputedStyle(
    document.querySelector('.board .unit')).transitionDuration);
  check(slide === '0s',
        `units slide for ${slide} for a reader who asked for stillness`);
  await page.unroute('**/turns/3');
  await page.emulateMedia({ reducedMotion: null });

  // --- on to the next level, which has room for a type; back, and a
  //     stalemate cut short
  await page.keyboard.press('Enter');
  await page.locator('.level-top h1', { hasText: 'Level 2' }).waitFor();
  await press('icons/away');
  await control('tab/add').waitFor();
  await openLevel(page, base, 1);
  await design({ attack: 0, health: 4, energy: 3, compute: 1 });
  await press('fight');
  await page.locator('.skip').waitFor();
  check(await focused(page) === 'skip', 'the keyboard is not on skip');
  // a press that lasts across a turn being drawn is a press all the same:
  // with it the turns between are left out, however long the last is coming
  await watch(page);
  await page.locator('.turn-now', { hasText: /^Turn/ })
    .waitFor({ timeout: 60000 });
  const skip = await page.locator('.skip').boundingBox();
  await page.mouse.move(skip.x + skip.width / 2, skip.y + skip.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(800);
  await page.mouse.up();
  await page.locator('.result').waitFor({ timeout: 25000 });
  const reached = Math.max(...await page.evaluate(() => window.shown
    .map((each) => each.turn).filter((turn) => typeof turn === 'number')));
  check((await skipped(page)) === 'Stalemate', 'a quiet fight is no stalemate');
  check((await said(why)) === 'Nothing more was going to happen',
        `a stalemate's reason is "${await said(why)}"`);
  const { fight } = await kept(page, '/campaign/steps/1/fights/latest');
  check(reached < fight.shown_until - 1,
        'a press of skip was lost to a turn being drawn');
  check(fight.shown_until < fight.turns[fight.turns.length - 1],
        'the stalemate was not worth cutting short');
  check(await page.locator('.earned').count() === 0, 'a stalemate has stars');
  await press('study');
  check((await said(page.locator('.turn-now'))) === `Turn ${fight.shown_until}`,
        'the showing did not stop at the last turn worth showing');
  await page.keyboard.press('End');
  await page.locator('.turn-now', { hasText:
    `Turn ${fight.turns[fight.turns.length - 1]}` }).waitFor();

  // --- skip pressed before the fight is answered is not forgotten
  await press('try');
  await page.route('**/campaign/steps/1/fight', async (route) => {
    await new Promise((go) => { setTimeout(go, 700); });
    await route.continue();
  });
  await watch(page);
  await press('fight');
  await page.locator('.turn-now', { hasText: 'Get ready' }).waitFor();
  await press('skip');
  await page.locator('.result').waitFor({ timeout: 25000 });
  check(await page.evaluate(() => window.shown.every((each) => typeof each.turn
    !== 'number' || each.turn <= 2)), 'a skip pressed early was forgotten');
  await page.unroute('**/campaign/steps/1/fight');
  await press('study');
  await page.locator('.scrubber').waitFor();

  // --- trying again finds everything as it was left
  await press('try');
  await control('fight').waitFor();
  check(await focused(page) === 'fight', 'the keyboard is not on Fight');
  check((await said(page.locator('.stat.energy .figure'))) === '3',
        'the workshop is not as it was left');

  // --- a loss, watched through, with one press to try again
  await page.getByRole('button', { name: 'Sign out' }).click();
  await signIn(page, base, loser, password);
  await openLevel(page, base, 2);
  await watch(page);
  await press('fight');
  await watched(page);
  check((await said(verdict)) === 'You lose'
    && /^Your flag fell on turn \d+$/.test(await said(why)),
        `a loss reads "${await said(verdict)}: ${await said(why)}"`);
  check(await focused(page) === 'onward', 'the keyboard is not on Try again');
  await page.keyboard.press('Enter');
  await control('fight').waitFor();
  check(await page.locator('.board .square.out-of-play').count() === 32,
        'the level is not ready to be changed');

  // --- a draw: with another of them behind it, both flags fall together
  await square(3, 6);
  await page.locator('.board .unit.mine[data-y="6"]').waitFor();
  await press('fight');
  check((await skipped(page)) === 'Draw'
    && /^Both were out on turn \d+$/.test(await said(why)),
        `a draw reads "${await said(verdict)}: ${await said(why)}"`);
});
