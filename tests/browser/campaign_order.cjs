// The order of a type's cards, changed by the arrows on each, by dragging with
// a mouse, by dragging with a finger, and from the keyboard. The order on the screen is the order
// that is kept, and a finger that is not on a handle does not move a card.

const { walk, check, signIn, signOut, focused } = require('./walk.cjs');
const { army, hand, openLevel, until } = require('./level.cjs');

walk(async (page, { base, username, many, password }) => {
  const order = async (at) => (await army(at)).types[0].rules
    .map((rule) => rule.do.id).join();
  const shown = (at, wanted) => until(async () => await order(at) === wanted,
                                      `the order ${wanted} being kept`);
  await signIn(page, base, username, password);
  await openLevel(page, base, 2);
  await shown(page, 'forward,sleep,hold');

  // --- the arrows on each card, greyed out where it can go no further
  const arrow = (at, index, way) => at.locator(
    `[data-card="${index}"] .card-move.${way}`);
  const arrows = async (at) => (await at.locator('.rule-card').evaluateAll(
    (cards) => cards.map((card) => [...card.querySelectorAll('.card-move')]
      .map((node) => (node.getAttribute('aria-disabled') === 'true' ? '-'
        : node.classList.contains('up') ? 'u' : 'd')).join('')))).join();
  check(await arrows(page) === '-d,ud,u-', `the arrows are ${await arrows(page)}`);
  check(await arrow(page, 1, 'up').getAttribute('aria-label') === 'move rule 2 up'
    && await arrow(page, 1, 'down').getAttribute('aria-label')
      === 'move rule 2 down', 'a reader is not told what an arrow moves');
  const faint = (index, way) => arrow(page, index, way).evaluate(
    (node) => Number(getComputedStyle(node).opacity));
  check(await faint(0, 'up') < 0.6 && await faint(0, 'down') === 1,
        'an arrow that cannot is not greyed out');
  // pressed again if the page was being drawn again just then
  const inVain = (node, how) => until(() => node[how]({ force: true }).then(
    () => true, () => false), 'an arrow that cannot being pressed');
  // the first two do nothing, or the order after the third would be another
  await inVain(arrow(page, 0, 'up'), 'click');
  await inVain(arrow(page, 2, 'down'), 'click');
  await arrow(page, 2, 'up').click();
  await shown(page, 'forward,hold,sleep');
  check(await focused(page) === 'card/1', 'the card moved has not the keyboard');
  await arrow(page, 1, 'down').click();
  await shown(page, 'forward,sleep,hold');
  check(await arrows(page) === '-d,ud,u-', `they become ${await arrows(page)}`);
  check(await page.locator('.put-away').count() === 0, 'an arrow opened a card');

  // --- where they are: at the right-hand end and in line, whatever is before
  // them, one above the other, and the handle at the other end
  const standing = async (at, what) => {
    const wrong = await at.evaluate(() => {
      const seen = [...document.querySelectorAll('.rule-card')]
        .filter((card) => card.getClientRects().length);
      const edges = new Set();
      const found = [];
      for (const card of seen) {
        const parts = [...card.children];
        const box = (node) => node.getBoundingClientRect();
        const moves = card.querySelector('.card-moves');
        const [up, down] = [...moves.children].map(box);
        edges.add(Math.round(box(moves).right));
        if (parts[0].className !== 'grip') found.push('no handle first');
        if (parts.some((part) => part !== moves
          && box(part).right > box(moves).left)) found.push('not last');
        if (box(card).right - box(moves).right > 12) found.push('not at the edge');
        if (up.bottom > down.top || up.left !== down.left) {
          found.push('not one above the other');
        }
      }
      if (!seen.length || edges.size !== 1) found.push('not in line');
      return found;
    });
    check(!wrong.length, `${what}: the arrows are ${wrong.join(', ')}`);
  };
  await standing(page, 'on cards with nothing at the end');

  // --- a mouse: the third above the first
  const middle = async (at, index, what) => {
    const box = await until(() => at.locator(what).nth(index).boundingBox(),
                            what);
    return { x: box.x + box.width / 2, y: box.y + box.height / 2 };
  };
  let from = await middle(page, 2, '.grip');
  let to = await middle(page, 0, '.rule-card');
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  await page.mouse.move(from.x, to.y + 20, { steps: 4 });
  await page.mouse.move(from.x, to.y - 12, { steps: 4 });
  check(await page.locator('.rule-card.before').count() === 1,
        'where the card would go is not shown');
  await page.mouse.up();
  await shown(page, 'hold,forward,sleep');

  // --- the keyboard, staying on the card that moves
  const { control } = hand(page);
  await control('card/0').focus();
  await page.keyboard.press('Alt+ArrowDown');
  await shown(page, 'forward,hold,sleep');
  check(await focused(page) === 'card/1', 'the keyboard left the card');
  await page.keyboard.press('Alt+ArrowDown');
  await shown(page, 'forward,sleep,hold');
  await page.keyboard.press('Alt+ArrowDown');
  await page.keyboard.press('Alt+ArrowUp');
  await shown(page, 'forward,hold,sleep');
  await page.keyboard.press('Delete');
  await shown(page, 'forward,sleep');

  // --- a finger, on a phone
  const phone = await page.context().browser().newContext({
    viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true });
  try {
    const touch = await phone.newPage();
    touch.setDefaultTimeout(10000);
    await touch.goto(`${base}/`);
    await touch.getByLabel('Username').first().fill(username);
    await touch.getByLabel('Password').first().fill(password);
    await touch.getByRole('button', { name: 'Sign in' }).click();
    await touch.locator('[data-focus="save/1"]').tap();
    await touch.locator('.level-main').waitFor();
    const away = touch.getByRole('button', { name: 'GOT IT' });
    if (await away.count()) await away.click();
    await hand(touch).reach('card/1');
    const session = await phone.newCDPSession(touch);
    const swipe = async (start, end) => {
      const send = (type, y) => session.send('Input.dispatchTouchEvent', {
        type, touchPoints: type === 'touchEnd' ? [] : [{ x: start.x, y }] });
      await send('touchStart', start.y);
      for (let part = 1; part <= 6; part += 1) {
        await send('touchMove', start.y + ((end - start.y) * part) / 6);
      }
      await send('touchEnd');
    };
    from = await middle(touch, 1, '.grip');
    to = await middle(touch, 0, '.rule-card');
    await swipe(from, to.y - 6);
    await shown(touch, 'sleep,forward');
    // anywhere else on it, nothing moves: neither the cards nor the screen
    from = await middle(touch, 1, '.rule-card');
    await swipe(from, from.y - 200);
    check(await touch.evaluate(() => window.scrollY
      + document.querySelector('.shop').scrollTop) === 0,
          'the screen scrolls under a finger');
    check(await order(touch) === 'sleep,forward',
          'a finger that was not on a handle moved a card');

    // --- an arrow under a finger, and both of a card alone
    await arrow(touch, 0, 'down').tap();
    await shown(touch, 'forward,sleep');
    await hand(touch).control('card/0').focus();
    await touch.keyboard.press('Delete');
    await shown(touch, 'sleep');
    check(await arrows(touch) === '--',
          `the arrows of a card alone are ${await arrows(touch)}`);
    await inVain(arrow(touch, 0, 'up'), 'tap');
    await inVain(arrow(touch, 0, 'down'), 'tap');
    check(await touch.locator('.put-away').count() === 0,
          'an arrow that cannot opened a card');

    // --- across the pages: the last of sixteen above the first
    await touch.goto(`${base}/#/campaign`);
    await signOut(touch);
    await signIn(touch, base, many, password);
    await openLevel(touch, base, 8);
    const { reach } = hand(touch);
    const all = (await order(touch)).split(',');
    // with what each costs, and a word on some
    await reach('costs');
    await touch.locator('[data-focus="costs"]').tap();
    await touch.locator('.rule-ticks').first().waitFor({ state: 'attached' });
    check(await touch.locator('.warn-word').count() > 0, 'no card has a word');
    for (const size of [{ width: 360, height: 640 },
                        { width: 1280, height: 800 },
                        { width: 360, height: 740 }]) {
      await touch.setViewportSize(size);
      for (let index = 0; index < 16; index += 1) {
        await reach(`card/${index}`);
        await standing(touch, `card ${index + 1} at ${size.width}`);
      }
    }
    // by an arrow, over the edge of a page and back
    await reach('card/0');
    const second = await touch.locator('.rule-card').evaluateAll((cards) => (
      cards.findIndex((card) => !card.getClientRects().length)));
    check(second > 0, 'sixteen cards are on one page');
    await reach(`card/${second}`);
    // which page it is, and not of how many: that waits on the meter, which
    // comes with the server's price of the cards
    const pageShown = async () => (await touch.locator('.turn-page:visible')
      .innerText()).split(' of ')[0].trim();
    check(await pageShown() === '2', `${second} is on page ${await pageShown()}`);
    await arrow(touch, second, 'up').tap();
    const swapped = [...all];
    [swapped[second - 1], swapped[second]] = [all[second], all[second - 1]];
    await shown(touch, swapped.join());
    await until(() => touch.locator(`[data-card="${second - 1}"]`).isVisible(),
                'the page the card was moved to');
    check(await pageShown() === '1', `it went to page ${await pageShown()}`);
    await arrow(touch, second - 1, 'down').tap();
    await shown(touch, all.join());
    await until(() => touch.locator(`[data-card="${second}"]`).isVisible(),
                'the page it was moved back to');
    check(await pageShown() === '2', `it is back on page ${await pageShown()}`);
    await reach('card/15');
    from = await middle(touch, 15, '.grip');
    const over = await middle(touch, 0, '.turn-page:visible');
    const finger = (type, at) => session.send('Input.dispatchTouchEvent', {
      type, touchPoints: at ? [at] : [] });
    await finger('touchStart', from);
    for (let part = 1; part <= 5; part += 1) {
      await finger('touchMove', { x: from.x + ((over.x - from.x) * part) / 5,
                                  y: from.y + ((over.y - from.y) * part) / 5 });
    }
    await until(() => touch.locator('[data-card="0"]').isVisible(),
                'the page turning under a finger', 9000);
    to = await middle(touch, 0, '.rule-card');
    await finger('touchMove', { x: to.x, y: to.y - 12 });
    await finger('touchEnd');
    await shown(touch, [all[15], ...all.slice(0, 15)].join());
  } finally {
    await phone.close();
  }
});
