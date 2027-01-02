// What Basics teaches where it happens: what a flag heals, and how far a unit
// sees. Each of the level's moments stops the fight, says its piece in bubbles
// and lets the fight go on.
//
// `moments` is, for each time the fight stops, the bubbles in their order:
// `[title, unit it is about, words it has to say]`.

const { dressed, walk, check, signIn, said } = require('./walk.cjs');
const { misfits, openLevel } = require('./level.cjs');

const SIZES = [[1280, 720], [360, 640]];

/** The page drawn again at its new size, and the bubble put in its place. */
const settled = (page) => page.evaluate(() => new Promise((go) => {
  let left = 5;
  const wait = () => {
    left -= 1;
    if (left) requestAnimationFrame(wait); else go();
  };
  wait();
}));

walk(async (page, { base, username, password, level, moments, outlines }) => {
  const bubble = page.locator('.explains');
  await signIn(page, base, username, password);
  await openLevel(page, base, level);
  await page.locator('[data-focus="fight"]').click();
  for (const [stop, bubbles] of moments.entries()) {
    for (const [index, [title, about, words]] of bubbles.entries()) {
      const what = `${title}, at stop ${stop + 1}`;
      await bubble.waitFor({ timeout: 40000 });
      await bubble.locator('.bubble-ways .muted', {
        hasText: `${index + 1} of ${bubbles.length}` }).waitFor(
        { timeout: 40000 });
      const now = await said(bubble);
      check((await bubble.locator('h2').getAttribute('aria-label')
        || await bubble.locator('h2').textContent()).includes(title),
            `${what} is headed otherwise: ${now}`);
      const on = await page.locator('.board .unit:has(.selected)')
        .getAttribute('data-key');
      check(on === about, `${what} is about ${on} and not ${about}`);
      const told = await page.locator('#told').textContent();
      for (const each of words) {
        check(now.includes(each), `${what} does not say "${each}": ${now}`);
        check(told.includes(each), `a reader is not told "${each}": ${told}`);
      }
      for (const [width, height] of SIZES) {
        await page.setViewportSize({ width, height });
        await settled(page);
        const at = `${what} at ${width}`;
        await dressed(page, at);
        const wrong = await page.evaluate(misfits);
        check(!wrong.length, `${at}: ${wrong.slice(0, 4).join('; ')}`);
        if (process.env.WALK_SHOTS) {
          await page.screenshot({ path: `${process.env.WALK_SHOTS}/${level}-${
            stop}-${index}-${width}.png` });
        }
        const over = await page.evaluate(() => {
          const box = (node) => node.getBoundingClientRect();
          const meet = (one, other) => one.left < other.right - 1
            && one.right > other.left + 1 && one.top < other.bottom - 1
            && one.bottom > other.top + 1;
          const up = box(document.querySelector('.explains'));
          return { unit: meet(up, box(document.querySelector(
            '.board .unit:has(.selected) .frame'))),
          skip: meet(up, box(document.querySelector('.skip'))) };
        });
        check(!over.unit, `${at} hides its unit`);
        check(!over.skip, `${at} hides SKIP`);
      }
      await page.setViewportSize({ width: 1280, height: 720 });
      for (const outline of outlines) {
        check(await page.locator(`.board ${outline}`).count(),
              `${what} has no ${outline} on the board`);
      }
      await page.locator('[data-focus="explain/next"]').click();
    }
  }
  // and the fight goes on to its end, with nothing more explained
  await page.locator('.result').waitFor({ timeout: 40000 });
  check(!await bubble.count(), 'something is explained after the fight');
});
