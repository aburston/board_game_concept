// A replay shows the turn last asked for, whenever its answers come.
//
// A seat opens a resolved game and goes to the first turn before the final
// one, held back, has been answered: the first is shown, and stays shown when
// the final turn comes. It asks for turn 5 and then turn 6, and turn 5's
// answer is held back until turn 6 is on the screen: turn 6 stays.

const { walk, check, signIn, turnShown, said } = require('./walk.cjs');

walk(async (page, { base, username, password, seat }) => {
  await signIn(page, base, username, password);

  // turns held back, by number: an answer is let go by calling what is kept
  const held = new Map();
  const hold = new Set();
  await page.route('**/turns/*', async (route) => {
    const turn = Number(/turns\/(\d+)/.exec(route.request().url())[1]);
    if (hold.delete(turn)) {
      await new Promise((go) => { held.set(turn, go); });
    }
    await route.continue();
  });
  const comes = async (turn) => {
    const answered = page.waitForResponse(
      (answer) => new RegExp(`turns/${turn}(\\?|$)`).test(answer.url()));
    held.get(turn)();
    await (await answered).finished();
    // time enough for the page to have drawn it, had it been going to
    await page.waitForTimeout(150);
  };
  const waitsFor = async (turn) => {
    for (let look = 0; !held.has(turn); look += 1) {
      check(look < 200, `turn ${turn} was never asked for`);
      await page.waitForTimeout(20);
    }
  };
  const label = page.locator('.turn-label strong');

  // --- opened at its final turn, and moved before that comes
  const listed = page.waitForResponse((answer) => /turns$/.test(answer.url()));
  await page.route('**/turns', async (route) => {
    const answer = await route.fetch();
    hold.add((await answer.json()).turns.slice(-1)[0]);
    await route.fulfill({ response: answer });
  });
  await page.goto(`${base}/#/play/stock/${seat}`);
  const last = (await (await listed).json()).turns.slice(-1)[0];
  check(last > 6, `the game is over by turn ${last}: too short to be asked`);
  await waitsFor(last);
  await page.keyboard.press('Home');
  await turnShown(page, 0);
  await comes(last);
  check(await said(label) === 'Turn 0',
        `the final turn came late and the replay shows ${await said(label)}`);

  // --- turn 5 comes after turn 6 is on the screen
  const goTo = (turn) => page.locator('.scrubber').evaluate((node, value) => {
    node.value = String(value);
    node.dispatchEvent(new Event('input'));
  }, turn);
  hold.add(5);
  await goTo(5);
  await waitsFor(5);
  await goTo(6);
  await turnShown(page, 6);
  await comes(5);
  check(await said(label) === 'Turn 6',
        `turn 5 came late and the replay shows ${await said(label)}`);
});
