// The order of a type's cards, changed by dragging with a mouse, by dragging
// with a finger, and from the keyboard. The order on the screen is the order
// that is kept, and a finger that is not on a handle does not move a card.

const { walk, check, signIn, focused } = require('./walk.cjs');
const { army, hand, openLevel, until } = require('./level.cjs');

walk(async (page, { base, username, password }) => {
  const order = async (at) => (await army(at)).types[0].rules
    .map((rule) => rule.do.id).join();
  const shown = (at, wanted) => until(async () => await order(at) === wanted,
                                      `the order ${wanted} being kept`);
  await signIn(page, base, username, password);
  await openLevel(page, base, 2);
  await shown(page, 'forward,sleep,hold');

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
    await touch.locator('.level-main').waitFor();
    const away = touch.getByRole('button', { name: 'GOT IT' });
    if (await away.count()) await away.click();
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
    await until(() => touch.locator('.rule-card').nth(1)
      .scrollIntoViewIfNeeded().then(() => true, () => false), 'the card');
    from = await middle(touch, 1, '.grip');
    to = await middle(touch, 0, '.rule-card');
    await swipe(from, to.y - 6);
    await shown(touch, 'sleep,forward');
    // anywhere else on it, the workshop scrolls and the cards stay
    const shop = touch.locator('.shop');
    await shop.evaluate((node) => { node.scrollTop = 0; });
    const box = await until(() => shop.boundingBox(), 'the workshop');
    await swipe({ x: box.x + 60, y: box.y + box.height - 20 }, box.y + 20);
    await until(() => shop.evaluate((node) => node.scrollTop > 20),
                'the workshop scrolling under a finger');
    check(await order(touch) === 'sleep,forward',
          'a finger that was scrolling moved a card');
  } finally {
    await phone.close();
  }
});
