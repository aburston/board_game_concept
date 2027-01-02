// A board of 16 by 16 on a phone 360 wide, worked with a finger that is wider
// than a square of it.
//
// Every square is in the window while a level is prepared, fought and studied,
// with nothing scrolling. The square under the finger is marked and named
// while it is down and the one it is lifted from is chosen: so a press may be
// put right by sliding, and taken back by leaving the board. The finger is the
// browser's own, by way of its touch events, and not a click in its place.

const { walk, check, signIn, said } = require('./walk.cjs');
const { formation, hand, misfits, openLevel, turnedIn, until } = require('./level.cjs');

const SQUARES = 16 * 16;
const SMALLEST = 20;

walk(async (page, { base, username, password }) => {
  await signIn(page, base, username, password);
  await openLevel(page, base, 1);
  const { press, control } = hand(page, false, true);
  const touch = await page.context().newCDPSession(page);
  const line = page.locator('.level-bar .line');
  const mark = page.locator('.board .under-finger');
  const mine = (x, y) => page.locator(
    `.board .unit.mine[data-x="${x}"][data-y="${y}"]`);
  const unit = async () => (await formation(page, 1)).units[0];

  const middle = async (x, y) => {
    await page.locator('.board.arriving').waitFor({ state: 'detached' });
    const box = await until(() => page.locator(
      `.board .square[data-x="${x}"][data-y="${y}"]`).boundingBox(),
                            `the square (${x}, ${y})`);
    return [box.x + box.width / 2, box.y + box.height / 2];
  };
  const send = (type, at) => touch.send('Input.dispatchTouchEvent', {
    type, touchPoints: at ? [{ x: at[0], y: at[1] }] : [] });
  const down = (at) => send('touchStart', at);
  const move = async (from, to, steps = 6) => {
    for (let step = 1; step <= steps; step += 1) {
      await send('touchMove', from.map((each, way) => (
        each + ((to[way] - each) * step) / steps)));
    }
  };
  const up = () => send('touchEnd');

  /** Every square is in sight, and large enough, and nothing scrolls. */
  const whole = async (what) => {
    await turnedIn(page);
    if (process.env.WALK_SHOTS) {
      await page.screenshot({ path: `${process.env.WALK_SHOTS}/finger-${
        what.replace(/\W+/g, '-')}.png` });
    }
    const got = await page.evaluate(() => {
      const boxes = [...document.querySelectorAll('.board .square[data-x]')]
        .map((node) => node.getBoundingClientRect());
      return { count: boxes.length,
               least: Math.min(...boxes.map((box) => box.width)),
               outside: boxes.filter((box) => box.left < 0 || box.top < 0
                 || box.right > window.innerWidth
                 || box.bottom > window.innerHeight).length };
    });
    check(got.count === SQUARES && !got.outside,
          `${what}: ${got.outside} of ${got.count} squares are out of sight`);
    check(got.least >= SMALLEST,
          `${what}: a square is ${got.least.toFixed(1)} pixels wide`);
    const wrong = await page.evaluate(misfits);
    check(!wrong.length, `${what}: ${wrong.slice(0, 4).join('; ')}`);
  };

  await mine(7, 15).waitFor();
  await whole('preparing');

  // --- a unit picked up by a tap that wobbles, and a square chosen by a slide
  const home = await middle(7, 15);
  await down(home);
  await move(home, [home[0] + 3, home[1]], 2);
  await up();
  await page.locator('.line.picked').waitFor();
  const resting = await said(line);

  const from = await middle(9, 13);
  const to = await middle(10, 12);
  await down(from);
  await mark.waitFor({ state: 'attached' });
  check((await said(line)) === 'Column 10, row 3',
        `the square under the finger reads "${await said(line)}"`);
  await move(from, to);
  await until(async () => (await said(line)) === 'Column 11, row 4',
              'the square it slid to being named');
  check((await unit()).x === 7, 'it was moved before the finger was lifted');
  await whole('a finger down');
  await up();
  await mine(10, 12).waitFor();
  await until(async () => (await unit()).x === 10, 'the slide being kept');
  await until(async () => await mark.count() === 0, 'the mark going');
  check(await page.locator('.line.picked').count() === 0,
        'the tap was taken for two');

  // --- lifted off the board, it chooses nothing
  const there = await middle(10, 12);
  await down(there);
  await up();
  await page.locator('.line.picked').waitFor();
  const edge = await middle(12, 15);
  const box = await page.locator('.board').boundingBox();
  const off = [edge[0], Math.min(box.y + box.height + 14, 636)];
  await down(edge);
  await move(edge, off);
  await until(async () => await mark.count() === 0, 'nothing being marked');
  check((await said(line)) === resting,
        `off the board the line reads "${await said(line)}"`);
  await up();
  await page.waitForTimeout(500);
  check((await unit()).x === 10, 'a press taken back moved the unit');
  check(await page.locator('.line.picked').count() === 1,
        'a press taken back put the unit down');

  // --- as quick as a finger is: down and up again
  const quick = await middle(4, 14);
  await down(quick);
  await up();
  await mine(4, 14).waitFor();
  await until(async () => (await unit()).x === 4, 'a quick tap being kept');

  // --- dragged, with the square it is over named
  const grip = await middle(4, 14);
  const end = await middle(8, 13);
  await down(grip);
  await move(grip, end, 10);
  await until(async () => (await said(line)) === 'Column 9, row 3',
              'the square a unit is dragged over being named');
  await up();
  await mine(8, 13).waitFor();
  await until(async () => (await unit()).x === 8, 'the drag being kept');
  await page.waitForTimeout(450);
  check(await page.locator('.line.picked').count() === 0,
        'the unit was picked up by its own drag');
  check(await page.evaluate(() => window.scrollY) === 0, 'the page scrolled');

  // --- every unit taken back at one tap, and put back at another
  await press('clear');
  await until(async () => !(await unit()), 'the board cleared');
  check(await page.locator('.board .unit.mine').count() === 0,
        'a unit is still drawn');
  await whole('cleared');
  await press('reset');
  await mine(7, 15).waitFor();
  await until(async () => (await unit())?.x === 7, 'the unit put back');

  // --- fought and studied, on the same board
  await press('fight');
  await page.locator('.board').waitFor();
  await whole('fighting');
  await control('skip').tap().catch(() => {});
  await page.locator('.result').waitFor({ timeout: 30000 });
  await press('study');
  await page.locator('.scrubber').waitFor();
  await whole('studying');
});
