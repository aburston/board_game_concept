// A board of 16 by 16 looked at 8 by 8 squares at a time.
//
// Zoomed in on where a press says, dragged to look elsewhere and moved by its
// small map, with a unit chosen, carried across the board and dropped out of
// view; through a fight and the study of it, and out again. `how` is a mouse,
// a finger by the browser's own touch events, or the keyboard.

const { walk, check, signIn, said, tabTo } = require('./walk.cjs');
const { formation, hand, misfits, openLevel, skipped, turnedIn, until } = require('./level.cjs');

walk(async (page, { base, username, password, how, shots }) => {
  await signIn(page, base, username, password);
  await openLevel(page, base, 1);
  const finger = how === 'finger';
  const keys = how === 'keys';
  const { press } = hand(page, keys, finger);
  const touch = finger && await page.context().newCDPSession(page);
  const zoom = page.locator('[data-focus="zoom"]:visible');
  const unit = async () => (await formation(page, 1)).units[0];
  const stands = (x, y, what) => until(async () => {
    const now = await unit();
    return now.x === x && now.y === y;
  }, what);

  /** The squares in view: the first and last of them, and how wide each is. */
  const view = async () => {
    await turnedIn(page);
    return page.evaluate(() => {
      const board = document.querySelector('.board');
      const part = board.querySelector('.part rect');
      const clip = part && part.getBBox();
      const boxes = [...board.querySelectorAll('.square[data-x]')]
        .filter((node) => {
          const box = node.getBBox();
          return !clip || (box.x >= clip.x - 1 && box.y >= clip.y - 1
            && box.x + box.width <= clip.x + clip.width + 1
            && box.y + box.height <= clip.y + clip.height + 1);
        });
      const on = boxes.map((node) => node.getBoundingClientRect());
      return { count: boxes.length,
               from: [Number(boxes[0].dataset.x), Number(boxes[0].dataset.y)],
               least: Math.min(...on.map((box) => box.width)),
               outside: on.filter((box) => box.left < 0 || box.top < 0
                 || box.right > window.innerWidth
                 || box.bottom > window.innerHeight).length };
    });
  };
  const sees = async (from, what) => {
    await until(async () => `${(await view()).from}` === `${from}`,
                `${what}: ${from}, not ${(await view()).from}`);
    const got = await view();
    check(got.count === 64 && !got.outside && got.least >= 40,
          `${what}: ${JSON.stringify(got)}`);
    const wrong = await page.evaluate(misfits);
    check(!wrong.length, `${what}: ${wrong.slice(0, 5).join('; ')}`);
    if (shots) {
      await page.screenshot({ path: `${shots}/zoom-${how}-${
        what.replace(/\W+/g, '-')}.png` });
    }
  };

  const middle = async (x, y) => {
    await page.locator('.board.arriving').waitFor({ state: 'detached' });
    const box = await until(() => page.locator(
      `.board .square[data-x="${x}"][data-y="${y}"]`).boundingBox(),
                            `the square (${x}, ${y})`);
    return [box.x + box.width / 2, box.y + box.height / 2];
  };
  const send = (type, at) => touch.send('Input.dispatchTouchEvent', {
    type, touchPoints: at ? [{ x: at[0], y: at[1] }] : [] });
  const drag = async (from, to) => {
    if (finger) await send('touchStart', from);
    else {
      await page.mouse.move(...from);
      await page.mouse.down();
    }
    for (let step = 1; step <= 8; step += 1) {
      const at = from.map((each, way) => each + ((to[way] - each) * step) / 8);
      if (finger) await send('touchMove', at);
      else await page.mouse.move(...at);
    }
    if (finger) await send('touchEnd');
    else await page.mouse.up();
  };
  // by the same hand as the drags: the browser makes no click of a tap that is
  // sent another way after one
  const touchAt = async (at) => {
    if (finger) {
      await send('touchStart', at);
      await send('touchEnd');
    } else await page.mouse.click(...at);
  };
  const tap = async (x, y) => {
    const at = await middle(x, y);
    await touchAt(at);
  };

  /** Two fingers from two places to two others, the second a little after the
      first. */
  const pinch = async (from, to) => {
    const points = (at) => at.map(([x, y], id) => ({ x, y, id }));
    const together = (type, at) => touch.send('Input.dispatchTouchEvent', {
      type, touchPoints: points(at) });
    await together('touchStart', from.slice(0, 1));
    await together('touchStart', from);
    for (let step = 1; step <= 8; step += 1) {
      await together('touchMove', from.map((at, which) => at.map(
        (each, way) => each + ((to[which][way] - each) * step) / 8)));
    }
    await together('touchEnd', to.slice(0, 1));
    await together('touchEnd', []);
  };
  const beside = ([x, y], by) => [[x - by, y - by], [x + by, y + by]];
  const chosen = () => page.locator('.board .selected').count();

  /** Zooming with two fingers, ending on the part in view it began on. */
  const pinches = async (from) => {
    const before = await unit();
    // closed on a unit that is picked up by the first finger, as far as the
    // whole board and no further
    const on = await middle(before.x, before.y);
    const whole = async (what) => until(
      async () => (await view()).count === 256, what);
    await pinch([on, [on[0] - 120, on[1] + 120]], [on, [on[0] - 15, on[1] + 15]]);
    await whole('pinched out to the whole board');
    await stands(before.x, before.y, 'the unit a finger of the pinch was on');
    check(!await chosen(), 'the pinch chose something');
    check(await page.evaluate(() => window.visualViewport.scale) === 1,
          'the page was zoomed too');

    // opened about a square, which stays where it was, and no closer than 8
    const at = await middle(4, 11);
    const wide = (await view()).least;
    await pinch(beside(at, 15), beside(at, 21));
    await until(async () => (await view()).count < 256, 'pinched in a little');
    const some = Math.sqrt((await view()).count);
    check(some > 9 && some < 14, `${some} squares across`);
    const now = await middle(4, 11);
    check(Math.hypot(now[0] - at[0], now[1] - at[1]) < 1.5 * wide,
          `what was pinched went from ${at} to ${now}`);
    if (shots) await page.screenshot({ path: `${shots}/zoom-pinched.png` });
    // a part of that size is moved, and played on, as any other
    await drag(await middle(4, 11), await middle(5, 11));
    check(Math.sqrt((await view()).count) === some, 'a drag changed its size');
    await tap(before.x, before.y);
    await until(chosen, 'the unit chosen');
    await tap(before.x, before.y);
    await until(async () => !await chosen(), 'the unit let go');
    const middleOfIt = await middle(5, 11);
    await pinch(beside(middleOfIt, 12), beside(middleOfIt, 90));
    await until(async () => (await view()).count === 64, 'pinched in all the way');

    // and back to where it was
    await zoom.click();
    await whole('zoomed out');
    await press('zoom');
    await tap(from[0] + 4, from[1] + 4);
    await sees(from, 'as before the pinches');
  };

  const first = await unit();
  check((await view()).count === 256, 'it does not open on the whole board');

  if (keys) {
    const board = page.locator('[data-focus="board"]');
    await tabTo(page, board, 'the board');
    await page.keyboard.press('z');
    // its square is (7, 14)
    await sees([3, 8], 'zoomed in about the keyboard');
    for (let gone = 0; gone < 7; gone += 1) await page.keyboard.press('ArrowLeft');
    await sees([0, 8], 'the view goes with the keyboard');
    await page.keyboard.press('z');
    await until(async () => (await view()).count === 256, 'zoomed out');
    // by the button, and the arrows to say where
    await press('zoom');
    await tabTo(page, board, 'the board');
    for (let gone = 0; gone < 14; gone += 1) await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Enter');
    await sees([8, 8], 'zoomed in where the arrows led');
    return;
  }

  // --- where a press says, and no further than the board goes
  await press('zoom');
  await page.locator('.board .aim').waitFor({ state: 'attached' });
  check(/Press the part/.test(await said(page.locator('.level-bar .line'))),
        'it is not said what to do');
  if (shots) await page.screenshot({ path: `${shots}/zoom-${how}-aiming.png` });
  await tap(0, 15);
  await sees([0, 8], 'a corner');
  check((await unit()).x === first.x && (await unit()).y === first.y,
        'the press placed a unit too');
  await zoom.click();
  await until(async () => (await view()).count === 256, 'zoomed out');
  await press('zoom');
  await tap(7, 12);
  await sees([3, 8], 'the middle');

  // --- dragged to look elsewhere: it settles on whole squares
  const wide = (await view()).least;
  const at = await middle(6, 10);
  await drag(at, [at[0] + 2.3 * wide, at[1]]);
  await sees([1, 8], 'dragged');
  check((await page.locator('.board .unit.mine .selected').count()) === 0,
        'the drag chose something');
  await drag(await middle(2, 9), await middle(8, 15));
  await sees([0, 2], 'dragged to the edge');

  // --- by the small map
  const map = await page.locator('.small-map').boundingBox();
  const spot = [map.x + map.width * 0.99, map.y + map.height * 0.97];
  await touchAt(spot);
  await sees([8, 8], 'the small map');
  check(await page.locator('.small-map .mine').count() === 1,
        'the small map does not show the unit');

  // --- a unit picked up, and put down where it could not be seen from
  await zoom.click();
  await press('zoom');
  await tap(4, 12);
  await sees([0, 8], 'the left');
  if (first.x > 7) await drag(await middle(7, 9), await middle(3, 9));
  await tap(first.x, first.y);
  await page.locator('.board .selected').waitFor({ state: 'attached' });
  await drag(await middle(6, 9), await middle(1, 9));
  check(await page.locator('.board .selected').count() === 1,
        'it was put down by looking elsewhere');
  await tap(11, 12);
  await stands(11, 12, 'the unit carried across');

  // --- dragged within the view, and past its edge
  await drag(await middle(11, 12), await middle(10, 10));
  await stands(10, 10, 'the unit dragged');
  const { from } = await view();
  const edge = await middle(from[0], 10);
  await drag(await middle(10, 10), [Math.max(edge[0] - wide, 2), edge[1] + 9 * wide]);
  await page.waitForTimeout(300);
  await stands(10, 10, 'the unit dropped out of view');

  if (finger) await pinches(from);

  // --- through the fight and the study of it
  await press('fight');
  await page.locator('.level-bar .turn-now', { hasText: /Turn/ }).waitFor();
  await sees(from, 'the fight');
  await skipped(page);
  await press('study');
  await page.locator('[data-focus="study/play"]:visible').waitFor();
  await sees(from, 'the study');
  await zoom.click();
  await until(async () => (await view()).count === 256, 'the whole again');
  check((await view()).outside === 0, 'the whole board is not in the window');
});
