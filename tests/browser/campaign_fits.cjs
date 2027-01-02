// Nothing in the campaign scrolls, and nothing is lost for it.
//
// Every state of a level and of the map is opened at each size in `sizes`,
// by an account with eight types, the first of them with sixteen cards. In
// each, nothing visible may hold more than it has room for, stand outside the
// window, or be under something else where it is to be pressed. Where there
// are pages, each is turned to, and every row must be seen once and in order.

const { walk, check, dressed, signIn,
        settingsShut } = require('./walk.cjs');
const { hand, misfits, openLevel, skipped, turnedIn,
        until } = require('./level.cjs');

walk(async (page, { base, username, password, sizes, short }) => {
  await signIn(page, base, username, password);
  let size = '';
  const fits = async (state) => {
    await turnedIn(page);
    const wrong = await page.evaluate(misfits);
    check(!wrong.length, `${state} at ${size}: ${wrong.slice(0, 6).join('; ')}`);
    await dressed(page, `${state} at ${size}`);
  };
  /** Turn through every page there is, and say how many. */
  const pages = async (state) => {
    await fits(state);
    const first = page.locator('.turn-page:visible');
    while (await first.count() && !(await first.innerText())
      .startsWith('1 of')) await first.click();
    const seen = [];
    let count = 1;
    for (let at = 1; at <= count; at += 1) {
      const now = await page.evaluate(() => {
        const paged = [...document.querySelectorAll('.paged')]
          .find((node) => node.getClientRects().length);
        const rows = [...paged.querySelectorAll('[data-row]')];
        const button = paged.querySelector('.turn-page');
        return { all: rows.length, says: button.getClientRects().length
          ? button.textContent : null,
        shown: rows.map((row, index) => (row.getClientRects().length
          ? index : -1)).filter((index) => index >= 0) };
      });
      if (now.says) count = Number(/of (\d+)/.exec(now.says)[1]);
      seen.push(...now.shown);
      if (at > 1) await fits(`${state}, page ${at}`);
      if (at === count) {
        check(seen.join() === Array.from({ length: now.all },
                                         (_each, index) => index).join(),
              `${state} at ${size}: of ${now.all} rows ${seen} are seen`);
      }
      if (now.says) await page.locator('.turn-page:visible').click();
    }
    return count;
  };
  const { press, control } = hand(page);

  for (const [width, height] of sizes) {
    size = `${width} by ${height}`;
    const narrow = width < 900;
    await page.setViewportSize({ width, height });
    await page.goto(`${base}/#/campaign`);
    await page.locator('.place:visible').first().waitFor();
    for (const [chapter, many] of [['basics', 8], ['workshop', 8],
                                   ['command', 8], ['freeplay', 16]]) {
      await page.locator(`[data-focus="chapter/${chapter}"]`).click();
      check(await page.locator('.place').count() === many,
            `${chapter} has not its ${many} levels`);
      await pages(`the map of ${chapter}`);
    }
    await page.goto(`${base}/#/lobby`);
    await page.locator('.campaign-entry').waitFor();
    await page.goto(`${base}/#/campaign`);
    await page.locator('.place:visible').first().waitFor();
    // with every level won it is Freeplay
    check(await page.locator(short ? '.map[aria-label="Freeplay"] .place'
      : '.place[data-level="8"]').first().isVisible(),
          'the level the player has got to is not in sight');

    await openLevel(page, base, 8);
    await control('fight').waitFor();
    await fits('the level');
    // the volume, over it
    await page.locator('.settings-button:visible').click();
    const box = await page.locator('#settings').boundingBox();
    check(box.x >= 0 && box.y >= 0 && box.x + box.width <= width
      && box.y + box.height <= height,
          `at ${size} the volume is at ${JSON.stringify(box)}`);
    check(await page.evaluate(() => document.documentElement.scrollHeight
      <= window.innerHeight), `at ${size} the volume makes the page scroll`);
    await page.keyboard.press('Escape');
    await settingsShut(page);
    const cards = await page.locator('.rule-card').count();
    check(cards === 16, `there are ${cards} cards`);
    if (short) {
      // more types than a row holds are in more rows, and each can be placed
      const seen = new Set();
      for (let row = 0; row < 3; row += 1) {
        const where = narrow ? '.to-place' : '.tabs';
        for (const name of await page.locator(`${where} .tab[aria-pressed]`)
          .evaluateAll((tabs) => tabs.map((tab) => tab.title))) seen.add(name);
        await fits(`row ${row + 1} of the types`);
        await press(narrow ? 'place/more' : 'tab/more');
      }
      check(seen.size === 20, `of 20 types ${[...seen]} can be chosen`);
    }
    if (narrow) await press('flip');
    const many = await pages('the workshop');
    check(narrow ? many > 1 : many >= 1, 'sixteen cards are on one page');
    await press('costs');
    await pages('what thinking costs');
    await press('costs');
    if (short) continue;

    for (const [what, opener] of [
      ['the hint', 'hint'], ['the looks', 'looks'], ['the stock', 'stock'],
      ['a card', 'card/15'], ['the C', 'Type0/fold/c'],
      ['the machine code', 'Type0/fold/machine']]) {
      await press(opener);
      await page.locator('.put-away').waitFor();
      if (/fold/.test(opener)) await page.locator('.listed [data-row]').nth(9)
        .waitFor({ state: 'attached' });
      await pages(what);
      if (what === 'a card') {
        for (const side of ['when', 'do']) {
          await press(`rule/${side}`);
          await pages(`the tray of ${side}`);
        }
      }
      if (what === 'the looks') {
        await press('remove');
        await pages('a removal');
      }
      await page.locator('.put-away').click();
      await page.locator('.put-away').waitFor({ state: 'detached' });
    }

    // --- an enemy, and one of ours picked up
    if (narrow && await control('flip').innerText() === 'BOARD') {
      await press('flip');
    }
    await page.locator('.board .unit.theirs').first().click();
    await page.locator('section.enemy').waitFor();
    await pages('an enemy');
    if (narrow) await press('flip');
    await page.locator('.board .unit.mine').first().click();
    await page.locator('.line.picked').waitFor();
    await fits('a unit picked up');

    // --- a fight, its end, and a study of it
    await press('fight');
    await page.locator('.skip').waitFor();
    await fits('a fight');
    await skipped(page);
    await fits('a result');
    await press('study');
    await page.locator('.scrubber').waitFor();
    await fits('a study');
    // to the first turn anything thinks on
    await page.keyboard.press('Home');
    await page.locator('.turn-now', { hasText: /^Turn 1$/ }).waitFor();
    await page.keyboard.press('ArrowRight');
    await page.locator('.turn-now', { hasText: /^Turn 2$/ }).waitFor();
    if (narrow) await press('flip');
    await until(() => page.locator('.run .rule-card').count(), 'its cards');
    await pages('a unit studied');
    if (await control('study/c').count()) {
      await press('study/c');
      await page.locator('.ran-listing').waitFor();
      await pages('the C that ran');
      await press('close');
    }
    await press('try');

    // --- every tool there is beneath the board, and the small map beside them
    await control('board').waitFor();
    if (narrow && await control('flip').innerText() === 'BOARD') {
      await press('flip');
    }
    for (const tool of ['hint', 'study', 'clear', 'reset', 'zoom']) {
      check(await control(tool).isVisible(), `at ${size} there is no ${tool}`);
    }
    await fits('every tool');
    await press('zoom');
    await page.locator('.board .square[data-x="7"][data-y="12"]').click();
    await page.locator('.small-map').waitFor();
    await fits('every tool and the small map');
    if (process.env.WALK_SHOTS) {
      await page.screenshot({ path: `${process.env.WALK_SHOTS}/tools-${width}x${
        height}.png` });
    }
    await page.locator('.board .unit.mine').first().click();
    await page.locator('.line.picked').waitFor();
    await fits('every tool, and a unit picked up');
    await press('zoom');
    await press('clear');
    await control('clear').waitFor({ state: 'detached' });
    await fits('a cleared board');
    await press('reset');
    await control('reset').waitFor({ state: 'detached' });
    await fits('a board put back');
  }
});
