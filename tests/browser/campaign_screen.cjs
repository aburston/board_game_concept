// A level is one screen: what is in view on it, and that its board does not
// move.
//
// At 1280 by 800, with one type and with eight, the whole board, the chosen
// type's statistics and the button are in view and the page does not scroll.
// At 360 by 740 the button still is when the last card is reached, and one
// press shows the whole board. The board is where it was and as large before a fight,
// through it, at its end and while it is studied.

const { walk, check, signIn } = require('./walk.cjs');
const { hand, openLevel, skipped, turnedIn } = require('./level.cjs');

walk(async (page, { base, few, many, password }) => {
  const inView = (what) => page.evaluate((selector) => {
    const node = document.querySelector(selector);
    const box = node.getBoundingClientRect();
    const top = document.elementFromPoint(box.left + box.width / 2,
                                          box.top + box.height / 2);
    return box.top >= 0 && box.left >= 0 && box.bottom <= window.innerHeight
      && box.right <= window.innerWidth && box.width > 0
      && Boolean(top) && (node.contains(top) || top.contains(node));
  }, what);
  const still = async (where) => {
    const over = await page.evaluate(() => {
      const root = document.scrollingElement;
      return [root.scrollWidth - window.innerWidth,
              root.scrollHeight - window.innerHeight];
    });
    check(over[0] <= 0 && over[1] <= 0, `the page scrolls ${where}: ${over}`);
  };
  const place = async () => JSON.stringify(
    // found and measured at once: the board may be drawn again in between
    await page.evaluate(() => {
      const { x, y, width, height } = document.querySelector('.board')
        .getBoundingClientRect();
      return [x, y, width, height].map(Math.round);
    }));

  for (const [who, level, types] of [[few, 1, 1], [many, 8, 8]]) {
    await page.setViewportSize({ width: 1280, height: 800 });
    await signIn(page, base, who, password);
    await openLevel(page, base, level);
    const { press, reach, control } = hand(page);
    check(await page.locator('.tabs .tab:not(.add)').count() === types,
          `there are not ${types} types`);
    for (const what of ['.board', '.fight', '.stat.attack', '.stat.compute',
                        '.level-bar .line']) {
      check(await inView(what), `${what} is out of view with ${types} types`);
    }
    await still(`at 1280 with ${types} types`);

    await page.setViewportSize({ width: 360, height: 740 });
    const last = `card/${await page.locator('.rule-card').count() - 1}`;
    await reach(last);
    check(await control(last).isVisible() && await inView('.fight'),
          'the button is out of view at the last card');
    await still('at 360');
    await press('flip');
    await turnedIn(page);
    for (const what of ['.board', '.fight']) {
      check(await inView(what), `${what} is out of view on a phone`);
    }

    // through a fight, on both
    for (const size of [{ width: 360, height: 740 },
                        { width: 1280, height: 800 }]) {
      await page.setViewportSize(size);
      const was = await place();
      const same = async (when) => check(await place() === was,
        `at ${size.width} the board moved ${when}: ${was} ${await place()}`);
      await page.locator('.board .unit.mine').first().click();
      await same('when a unit was picked up');
      await press('fight');
      await page.locator('.skip').waitFor();
      await same('when the fight began');
      await skipped(page);
      await same('when the fight ended');
      check(await inView('.onward'), 'what comes next is out of view');
      await still('with a result');
      await press('study');
      await page.locator('.scrubber').waitFor();
      await same('when it was studied');
      check(await inView('.scrubber') && await inView('[data-focus="try"]'),
            'the way through the turns is out of view');
      await still('while studying');
      await press('try');
      await page.locator('.fight').waitFor();
      await same('back in the workshop');
    }
    await page.getByRole('button', { name: 'Sign out' }).click();
    await page.getByRole('button', { name: 'Sign in' }).waitFor();
  }
});
