// Two fingers on the boards of a multiplayer game: the one an army is set up
// on and the one a game is replayed on, by the browser's own touch events.

const { walk, check, signIn } = require('./walk.cjs');
const { until } = require('./level.cjs');

walk(async (page, { base, username, password, seat, shots }) => {
  await signIn(page, base, username, password);
  const touch = await page.context().newCDPSession(page);
  const send = (type, at) => touch.send('Input.dispatchTouchEvent', {
    type, touchPoints: at.map(([x, y], id) => ({ x, y, id })) });
  const move = async (from, to) => {
    for (let step = 1; step <= 8; step += 1) {
      await send('touchMove', from.map((at, which) => at.map(
        (each, way) => each + ((to[which][way] - each) * step) / 8)));
    }
  };
  const pinch = async (from, to) => {
    await send('touchStart', from.slice(0, 1));
    await send('touchStart', from);
    await move(from, to);
    await send('touchEnd', to.slice(0, 1));
    await send('touchEnd', []);
    // what was owed while a finger was down is drawn a little after
    await page.waitForTimeout(250);
  };
  const drag = async (from, to) => {
    await send('touchStart', [from]);
    await move([from], [to]);
    await send('touchEnd', []);
    await page.waitForTimeout(250);
  };
  const beside = ([x, y], by) => [[x - by, y - by], [x + by, y + by]];

  /** The part of the board in view: its first square, how many there are
      whole either way, and the room the board takes on the page. */
  const view = () => page.evaluate(() => {
    const board = document.querySelector('.board');
    const clip = board.querySelector('.part rect');
    const part = clip && clip.getBBox();
    const inside = [...board.querySelectorAll('.square')].filter((node) => {
      const box = node.getBBox();
      return !part || (box.x >= part.x - 1 && box.y >= part.y - 1
        && box.x + box.width <= part.x + part.width + 1
        && box.y + box.height <= part.y + part.height + 1);
    }).map((node) => [Number(node.dataset.x), Number(node.dataset.y)]);
    const of = (way) => [...new Set(inside.map((at) => at[way]))];
    const room = board.getBoundingClientRect();
    return { from: inside[0], wide: of(0).length, high: of(1).length,
             zoomed: Boolean(part),
             room: [Math.round(room.width), Math.round(room.height)] };
  });
  const middle = async (x, y) => {
    // a board drawn again while it is measured is measured again
    const box = await until(() => page.locator(
      `.board .square[data-x="${x}"][data-y="${y}"]`).boundingBox(),
                            `the square (${x}, ${y})`);
    return [box.x + box.width / 2, box.y + box.height / 2];
  };
  // clear of the foot of the window, where the last thing said is shown
  const inTheMiddle = () => page.evaluate(() => document.querySelector(
    '.board').scrollIntoView({ block: 'center' }));
  const open = async (where, gameno) => {
    await page.goto(`${base}/#/${where}/${gameno}/${seat}`);
    await page.locator('h1', { hasText: gameno }).waitFor();
    await page.locator('.board').waitFor();
    await inTheMiddle();
  };
  const picture = (name) => shots && page.screenshot({
    path: `${shots}/multiplayer-${name}.png` });
  const whole = page.locator('[data-focus="whole-board"]');
  const near = ([ax, ay], [bx, by], far, what) => check(
    Math.hypot(ax - bx, ay - by) <= far, `${what}: from ${[ax, ay]} to ${[bx, by]}`);
  const units = () => page.evaluate(() => [
    ...document.querySelectorAll('.board .unit')].map(
    (node) => `${node.dataset.key}@${node.dataset.x},${node.dataset.y}`)
    .sort().join(' '));

  // --- setting up an army
  await open('setup', 'open');
  const before = await units();
  let was = await view();
  check(was.wide === 16 && !was.zoomed, `it opens on ${JSON.stringify(was)}`);
  check(!await whole.count(), 'a way back from nowhere');
  // about a unit, which the first finger is on
  const at = await middle(7, 12);
  await pinch(beside(at, 15), beside(at, 24));
  let now = await view();
  check(now.wide > 8 && now.wide < 13 && now.high === now.wide,
        `pinched in a little: ${JSON.stringify(now)}`);
  check(`${now.room}` === `${was.room}`, 'the board changed its room');
  near(at, await middle(7, 12), 32, 'what was pinched moved');
  check(await units() === before, 'the pinch moved or took back a unit');
  check(await page.evaluate(() => window.visualViewport.scale) === 1,
        'the page was zoomed too');
  await picture('setup');
  await pinch(beside(at, 12), beside(at, 110));
  now = await view();
  check(now.wide === 8 && now.high === 8, `no closer: ${JSON.stringify(now)}`);

  // one finger on an empty square moves the board, and places nothing
  const [x, y] = now.from;
  const empty = await middle(x + 4, y);
  await drag(empty, [empty[0], empty[1] + 90]);
  const moved = await view();
  check(moved.from[1] < y, `dragged from ${[x, y]} to ${moved.from}`);
  const back = await middle(x + 4, moved.from[1] + 5);
  await drag(back, [back[0], back[1] - 150]);
  check(await units() === before, 'looking elsewhere changed the army');
  // and one on a unit moves the unit
  await pinch(beside(at, 60), beside(at, 50));
  const shown = await view();
  const free = [shown.from[0] + 2, 11];
  const stood = await page.evaluate(([left, top, size]) => {
    const node = [...document.querySelectorAll('.board .unit.mine')].find(
      ({ dataset }) => dataset.x >= left + 1 && dataset.x < left + size - 1
        && dataset.y >= top + 1 && dataset.y < top + size);
    return node && { key: node.dataset.key, x: node.dataset.x, y: node.dataset.y };
  }, [...shown.from, shown.wide]);
  check(stood, 'no unit in view');
  check(shown.from[1] <= 11, `no free square in view: ${shown.from}`);
  await drag(await middle(stood.x, stood.y), await middle(...free));
  await page.locator(`.board .unit[data-key="${stood.key}"]`
    + `[data-x="${free[0]}"][data-y="${free[1]}"]`).waitFor();
  await whole.click();
  check(!(await view()).zoomed, 'the whole board by its button');

  // --- a board longer one way than the other keeps its shape and its room
  await open('setup', 'broad');
  was = await view();
  check(was.wide === 16 && was.high === 10 && !was.zoomed,
        `a broad board opens on ${JSON.stringify(was)}`);
  const there = await middle(7, 7);
  await pinch(beside(there, 20), beside(there, 40));
  now = await view();
  check(now.zoomed && now.wide < 14 && now.high < now.wide,
        `a broad board: ${JSON.stringify(now)}`);
  check(`${now.room}` === `${was.room}`, 'a broad board changed its room');
  near(there, await middle(7, 7), 32, 'on a broad board what was pinched moved');
  await pinch(beside(there, 30), beside(there, 8));
  check(!(await view()).zoomed, 'pinched out to the whole');

  // --- the replay: the part lasts from turn to turn
  await open('play', 'stock');
  await page.locator('.scrubber').waitFor();
  check(!(await view()).zoomed, 'another game is zoomed as the last was');
  await page.keyboard.press('Home');
  await page.locator('.turn-label strong', { hasText: /^Turn 0$/ }).waitFor();
  await inTheMiddle();
  const low = await middle(7, 13);
  await pinch(beside(low, 15), beside(low, 110));
  now = await view();
  check(now.wide === 8, `the replay: ${JSON.stringify(now)}`);
  check(!await page.locator('.speech-bubble').count(), 'the pinch chose a unit');
  await page.keyboard.press('ArrowRight');
  await page.locator('.turn-label strong', { hasText: /^Turn 1$/ }).waitFor();
  check(`${(await view()).from}` === `${now.from}`, 'the next turn moved it');
  await picture('replay');

  // a unit is chosen in it, and its bubble is beside it while it is in view
  const mine = await page.evaluate(([left, top]) => {
    const node = [...document.querySelectorAll('.board .unit.mine')].find(
      ({ dataset }) => dataset.x >= left + 1 && dataset.x < left + 7
        && dataset.y >= top && dataset.y < top + 8);
    return [Number(node.dataset.x), Number(node.dataset.y)];
  }, now.from);
  const on = await middle(...mine);
  await send('touchStart', [on]);
  await send('touchEnd', []);
  await page.locator('.speech-bubble.placed:not(.adrift)').waitFor();
  await page.keyboard.press('Escape');
  await page.locator('.speech-bubble').waitFor({ state: 'detached' });
  // the keyboard's square is never out of view
  for (let gone = 0; gone < 16; gone += 1) await page.keyboard.press('w');
  check((await view()).from[1] === 0, 'the view does not go with the keyboard');
  // and a unit chosen from the list is brought into it
  await page.keyboard.press('ArrowRight');
  await page.locator('.turn-label strong', { hasText: /^Turn 2$/ }).waitFor();
  await page.locator('.pane-switch').click();
  await page.locator('tr.trace', { hasText: 'runner1' }).first().click();
  await page.locator('.speech-bubble.placed:not(.adrift)').waitFor();
  check((await view()).wide === 8 && (await view()).from[1] > 0,
        `chosen from the list: ${JSON.stringify(await view())}`);
  await page.keyboard.press('Escape');
  await page.locator('.speech-bubble').waitFor({ state: 'detached' });
  await whole.click();
  check(!(await view()).zoomed, 'the whole replay again');

  // --- one no larger than what is zoomed to is not zoomed: the browser
  // does with two fingers there what it does on the rest of the page
  await open('setup', 'small');
  const centre = await middle(4, 4);
  await pinch(beside(centre, 20), beside(centre, 90));
  check(!(await view()).zoomed, 'a small board was zoomed');
});
