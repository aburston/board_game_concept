// The first attack of the first level is explained where it is fought.
//
// `part` is what is looked at: `sums`, the words and numbers of all five
// bubbles for each of the four ways the attack can go; `fits`, that each is
// whole and leaves its unit in sight, on a phone and on a computer, wherever
// the attack is; `goes`, that the fight waits for them, by a mouse, a finger
// or the keyboard, and goes on at its pace; and `ends`, everything that takes
// them away.

const { dressed, walk, check, signIn, said, focused, tabTo, settingsShut } =
  require('./walk.cjs');
const { kept, misfits, openLevel, until } = require('./level.cjs');

const KEY = 'basics-1';
const TELLS = /you win|you lose|\bwon\b|\blost\b|will (win|lose|fall)|turn \d+/i;

walk(async (page, { base, username, password, part, squares, how }) => {
  const bubble = page.locator('.explains');
  const control = (focus) => page.locator(`[data-focus="${focus}"]`);
  const press = async (focus) => {
    if (how === 'keys') {
      await tabTo(page, control(focus), focus);
      return page.keyboard.press('Enter');
    }
    return how === 'finger' ? control(focus).tap() : control(focus).click();
  };
  const reading = async () => ({
    title: await bubble.locator('h2').textContent(),
    place: await said(bubble.locator('.bubble-ways .muted')),
    lines: await bubble.locator('.sum > div').evaluateAll((rows) => rows.map(
      (row) => [...row.children].map((each) => each.textContent.trim())
        .filter(Boolean).join(' | '))),
    note: await said(bubble.locator('.note')),
  });
  const at = (number) => bubble.locator('.bubble-ways .muted',
                                        { hasText: `${number} of 5` }).waitFor();
  /** Put the Pawn on a square, begin the fight and wait for the first. */
  const reach = async (square) => {
    await openLevel(page, base, KEY);
    if (square) {
      const status = await page.evaluate(([x, y]) => fetch(
        `/campaign/steps/basics-1/formation/units/pawn1`, { method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ x, y }) }).then((answer) => answer.status),
      square);
      check(status === 200, `the Pawn cannot stand on ${square}: ${status}`);
      await page.reload();
      await page.locator('.level-main').waitFor();
    }
    await press('fight');
    await bubble.waitFor();
    await at(1);
  };

  // every turn as the page shows it, and when
  const watch = () => page.evaluate(() => {
    window.shown = [];
    new MutationObserver(() => {
      const now = document.querySelector('.turn-now');
      const turn = document.querySelector('.result') ? 'over'
        : now && Number(now.textContent.replace(/\D/g, ''));
      const last = window.shown[window.shown.length - 1];
      if (!turn || (last && last[0] === turn)) return;
      window.shown.push([turn, performance.now()]);
    }).observe(document.body, { childList: true, subtree: true });
  });

  await signIn(page, base, username, password);

  if (part === 'sums') {
    for (const { square, bubbles } of squares) {
      await reach(square);
      for (const [index, wanted] of bubbles.entries()) {
        await at(index + 1);
        const now = await reading();
        check(JSON.stringify(now.lines) === JSON.stringify(wanted),
              `from ${square}, ${now.title} reads ${
                JSON.stringify(now.lines)}`);
        // the value it comes to is the one the unit on the board shows
        const about = await page.locator('.board .unit:has(.selected)')
          .getAttribute('data-key');
        check(about === (index === 4 ? '1/stray1' : '2/pawn1'),
              `${now.title} is about ${about}`);
        if (index >= 2) {
          const statistic = index === 2 ? 'energy' : 'health';
          const lit = (where) => page.locator(
            `${where} .blocks.${statistic} .lit`).count();
          check(await lit('.explains') === await lit(
            `.board .unit[data-key="${about}"]`),
                `${now.title} and the board show two values`);
        }
        // a reader is told all of it, and nobody how it ends
        const told = await page.locator('#told').textContent();
        for (const line of wanted) {
          check(line.split(' | ').every((each) => told.includes(each)),
                `a reader is not told "${line}": ${told}`);
        }
        const all = `${await page.title()} ${await bubble.innerText()} ${told}`;
        check(!TELLS.test(all), `${now.title} tells "${TELLS.exec(all)}"`);
        if (index < 4) await press('explain/next');
      }
    }
  }

  if (part === 'fits') {
    for (const square of squares) {
      await reach(square);
      for (let number = 1; number <= 5; number += 1) {
        await at(number);
        for (const [width, height] of [[1280, 720], [360, 640]]) {
          await page.setViewportSize({ width, height });
          await page.evaluate(() => new Promise((go) => {
            let left = 5;
            const wait = () => { left -= 1; if (left) requestAnimationFrame(wait); else go(); };
            wait();
          }));
          const what = `bubble ${number} from ${square} at ${width}`;
          await dressed(page, what);
          const wrong = await page.evaluate(misfits);
          check(!wrong.length, `${what}: ${wrong.slice(0, 4).join('; ')}`);
          if (process.env.WALK_SHOTS) {
            await page.screenshot({ path: `${process.env.WALK_SHOTS}/explain-${
              square.join('')}-${number}-${width}.png` });
          }
          const seen = await page.evaluate(() => {
            const box = (node) => node.getBoundingClientRect();
            const over = (one, other) => one.left < other.right - 1
              && one.right > other.left + 1 && one.top < other.bottom - 1
              && one.bottom > other.top + 1;
            const up = box(document.querySelector('.explains'));
            const unit = box(document.querySelector(
              '.board .unit:has(.selected) .frame'));
            const tail = box(document.querySelector('.explains .bubble-tail'));
            const middle = (one) => [one.left + one.width / 2,
                                     one.top + one.height / 2];
            const [[tx, ty], [ux, uy]] = [middle(tail), middle(unit)];
            return { hides: over(up, unit),
                     skip: over(up, box(document.querySelector('.skip'))),
                     points: Math.min(Math.abs(tx - ux), Math.abs(ty - uy)),
                     away: Math.hypot(tx - ux, ty - uy) - unit.width };
          });
          check(!seen.hides, `${what} hides its unit`);
          check(!seen.skip, `${what} hides SKIP`);
          check(seen.points < 6 && seen.away < 10,
                `${what} does not point at its unit: ${JSON.stringify(seen)}`);
        }
        await page.setViewportSize({ width: 1280, height: 720 });
        if (number < 5) await press('explain/next');
      }
    }
  }

  if (part === 'goes') {
    // each turn shown is written down with when it was
    await openLevel(page, base, KEY);
    await watch();
    await press('fight');
    await bubble.waitFor();
    const came = await page.evaluate(() => performance.now()
      - window.shown[window.shown.length - 1][1]);
    check(came >= 450, `the bubble came ${came} ms after its turn`);
    check(await focused(page) === 'explain/next', 'the keyboard is not on next');
    check(await control('explain/back').count() === 0, 'the first has a back');
    await press('explain/next');
    await at(2);
    await press('explain/back');
    await at(1);
    // settings over it and away again change nothing
    await page.locator('.level-top .settings-button').click();
    await page.locator('#settings').waitFor();
    await page.keyboard.press('Escape');
    await settingsShut(page);
    await at(1);
    await page.waitForTimeout(900);
    const { fight } = await kept(page, `/campaign/steps/${KEY}/fights/latest`);
    check(await page.evaluate(() => window.shown.length) === 9,
          'the fight did not wait');
    for (let number = 1; number < 5; number += 1) {
      await at(number);
      await press('explain/next');
    }
    await at(5);
    const pressed = await page.evaluate(() => performance.now());
    await press('explain/next');
    await page.locator('.result').waitFor();
    check(await bubble.count() === 0, 'a bubble is left over the result');
    const shown = await page.evaluate(() => window.shown);
    // the last turn is told with the result, in the same breath
    check(shown.map(([turn]) => turn).join()
      === [...fight.turns.filter((turn) => turn > 0).slice(0, -1),
        'over'].join(),
          `the turns shown were ${shown.map(([turn]) => turn)}`);
    const gaps = shown.slice(1, 9).map(([, when], index) => when
      - shown[index][1]);
    check(gaps.every((gap) => gap > 400 && gap < 900),
          `the turns before it came after ${gaps.map(Math.round)}`);
    const next = shown[9][1] - pressed;
    check(next < 1300, `the turn after it came ${Math.round(next)} ms late`);
  }

  if (part === 'ends') {
    const gone = () => bubble.waitFor({ state: 'detached' });
    // closed, by its button and by Escape, the fight goes on
    await openLevel(page, base, KEY);
    await watch();
    await press('fight');
    await bubble.waitFor();
    await at(1);
    await press('explain/next');
    await at(2);
    await press('explain/away');
    await gone();
    await page.locator('.result').waitFor();
    const { fight } = await kept(page, `/campaign/steps/${KEY}/fights/latest`);
    const shown = await page.evaluate(() => window.shown);
    check(shown.map(([turn]) => turn).join()
      === [...fight.turns.filter((turn) => turn > 0).slice(0, -1),
        'over'].join(),
          `closing it skipped: shown were ${shown.map(([turn]) => turn)}`);
    // fought again it is explained again
    await press('again');
    await at(1);
    await page.keyboard.press('Escape');
    await gone();
    check(await focused(page) === 'skip', 'the keyboard is not on skip');
    await page.locator('.result').waitFor();
    // skipped
    await press('again');
    await at(1);
    await press('skip');
    await page.locator('.result').waitFor();
    check(await bubble.count() === 0, 'a bubble is left after a skip');
    // skipped in the beat before it comes
    await press('again');
    await page.locator('.turn-now', { hasText: 'Turn 9' }).waitFor();
    await press('skip');
    await page.locator('.result').waitFor();
    await page.waitForTimeout(800);
    check(await bubble.count() === 0, 'a bubble came after the end');
    // left
    await press('again');
    await at(1);
    await press('map');
    await page.locator('.map').waitFor();
    await press(`level/${KEY}`);
    await until(() => control('fight').isVisible(), 'the level ready');
    await page.waitForTimeout(800);
    check(await bubble.count() === 0, 'a bubble is there on coming back');
    // a fight studied is not explained, though it is the same turn
    await press('study');
    await page.locator('.scrubber').waitFor();
    for (let turn = 1; turn < 9; turn += 1) await press('study/next');
    await page.locator('.turn-now', { hasText: 'Turn 9' }).waitFor();
    await page.waitForTimeout(800);
    check(await bubble.count() === 0, 'a studied fight is explained');
    // nor is the next level
    await openLevel(page, base, 'basics-2');
    await press('fight');
    await page.locator('.result').waitFor({ timeout: 30000 });
    check(await bubble.count() === 0, 'the second level is explained');
  }
});
