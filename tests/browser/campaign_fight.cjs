// A step is fought, and its fight is watched.
//
// An account fights step one: it is told the fight is being fought until
// it is answered, then that it won and in how many turns, that step two is
// open and its army has room for another type, and the fight opens in the
// replay, where its unit's rule reads "acted on", by a word and a sign,
// in a bubble on the board pointing at the unit.
// The ladder then shows step one won; the step offers the fight that first
// won it and the latest, each opened at its final turn, and the step is
// reached again from below the board. Step two, fought by a lone Runner,
// is lost: it is told so and on which turn its flag fell. A second
// account's program halts, and the rule it halted in reads "halted here".

const { walk, check, signIn, said, turnShown } = require('./walk.cjs');

walk(async (page, { base, username, password, halter }) => {
  await signIn(page, base, username, password);
  await page.goto(`${base}/#/campaign/step/1`);
  await page.locator('.fight-button').waitFor();

  // --- fighting: said to be being fought until it is answered
  await page.route('**/campaign/steps/1/fight', async (route) => {
    await new Promise((wake) => setTimeout(wake, 800));
    await route.continue();
  });
  await page.locator('.fight-button').click();
  const waiting = page.locator('.being-fought');
  await waiting.waitFor();
  check((await said(waiting)).startsWith('The fight is being fought'),
        `while it is fought the screen says "${await said(waiting)}"`);
  check(await page.locator('.fight-button').count() === 0,
        'a second fight is offered while the first is being fought');

  // --- winning: how it ended, what it opened, and the replay
  const result = page.locator('.fight-result');
  await result.waitFor({ timeout: 60000 });
  const words = await said(result.locator('.result-words'));
  const turns = Number((/^You won, in (\d+) turns\.$/.exec(words) || [])[1]);
  check(turns > 1, `a won fight reads "${words}"`);
  const opened = await said(result.locator('.opened'));
  check(opened.includes('Step 2 is now open')
        && opened.includes('your army has room for another type'),
        `what the win opened reads "${opened}"`);
  check(/Scored 17 points, \d+ turns and \d+ ticks/.test(
    await said(result.locator('.score'))), 'the score is not said');
  await page.locator('.scrubber').waitFor();
  await turnShown(page, turns);

  // --- why the unit did what it did: its rule, and what the turn did
  await page.keyboard.press('Home');
  await turnShown(page, 0);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 1);
  // what the turn did is told for the opponent's units as well as its own
  const happened = page.locator('.card', { has: page.locator('h2', { hasText: 'What happened' }) });
  check((await said(happened)).includes('post1 is placed at (3, 0)'),
        `the turn's account reads "${await said(happened)}"`);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 2);
  await page.locator('tr.trace', { hasText: 'runner1' }).first().click();
  const run = page.locator('.rule-run');
  await run.waitFor();
  const rule = run.locator('.rule-status').first();
  check((await said(rule.locator('.rule-said'))) === 'always, step forward, not onto my own',
        `the rule shown reads "${await said(rule.locator('.rule-said'))}"`);
  check((await said(rule.locator('.status-words'))) === 'acted on',
        `the rule reads "${await said(rule.locator('.status-words'))}"`);
  check((await said(rule.locator('.sign'))) === '▶',
        'a rule acted on carries no sign');
  check((await rule.getAttribute('class')).includes('acted-on'),
        'a rule acted on is not marked as one');
  // beside the ticks and the order the trace already shows
  const detail = await said(page.locator('.trace-detail'));
  check(/thought for \d+ ticks/.test(detail) && detail.includes('move north'),
        `the trace reads "${detail}"`);
  // all of it in a bubble over the board, its tail at the unit's square
  const bubble = page.locator('.board-stage .speech-bubble.placed');
  await bubble.waitFor();
  check(await bubble.locator('.rule-run').count() === 1
        && await bubble.locator('.trace-detail').count() === 1,
        'the unit\'s rules and trace are not in the bubble');
  check((await said(bubble.locator('.unit-stats'))).startsWith(
    'Runner · attack 2 · health 4 · energy '),
        `the unit's numbers read "${await said(bubble.locator('.unit-stats'))}"`);
  const pointsAt = async (key) => {
    const tail = await bubble.locator('.bubble-tail').boundingBox();
    const unit = await page.locator(`.board [data-key="${key}"]`)
      .boundingBox();
    const middle = tail.x + tail.width / 2;
    return middle > unit.x && middle < unit.x + unit.width;
  };
  check(await pointsAt('2/runner1'), 'the bubble does not point at the unit');
  // no trace, and so no rules, of the opponent's
  check(await page.locator('tr.trace').count() === 1,
        'a trace of the opponent\'s is shown');
  // the bubble is put away by its close button, and may then be opened
  // over another unit
  await bubble.getByRole('button', { name: 'close runner1' }).click();
  await bubble.waitFor({ state: 'detached' });
  await page.locator('.board [data-key="1/post1"]').click();
  await bubble.waitFor();
  check(await run.count() === 0, 'the post\'s bubble shows rules');
  check(await page.locator('.trace-detail').count() === 0,
        'choosing an opposing unit shows a trace');
  // its type and numbers are shown, and its program is not
  check((await said(bubble.locator('.unit-stats')))
        === 'Post · attack 0 · health 6 · energy 1 · at (3, 0) · carries the flag',
        `the opponent's numbers read "${await said(bubble.locator('.unit-stats'))}"`);
  check((await said(bubble.locator('.not-traced')))
        === 'Not yours: its program and how it thinks are not shown.',
        `the opponent's bubble reads "${await said(bubble)}"`);
  check(await bubble.locator('.fold-toggle').count() === 0,
        'the opponent\'s program is offered');
  check(await pointsAt('1/post1'), 'the bubble does not point at the post');
  await bubble.getByRole('button', { name: 'close post1' }).click();
  await bubble.waitFor({ state: 'detached' });

  // the C is there for whoever asks, marked the same way
  await page.locator('tr.trace', { hasText: 'runner1' }).first().click();
  await run.waitFor();
  check(await page.locator('.ran-listing').count() === 0,
        'the C is shown in the replay before it is asked for');
  await bubble.locator('.fold-toggle').click();
  await page.locator('.tray-pane .chosen-unit .ran-listing tr.ran').first()
    .waitFor();

  // on a narrow screen, where the board and the traces are shown one at a
  // time, the bubble is on the board and the C under its controls
  const wide = page.viewportSize();
  await page.setViewportSize({ width: 390, height: 844 });
  const narrowBubble = page.locator('.board-pane .speech-bubble.placed');
  await narrowBubble.locator('.rule-run').waitFor();
  check(await narrowBubble.isVisible(), 'a narrow screen hides the bubble');
  await page.locator('.board-pane .chosen-unit .ran-listing').waitFor();
  check(await page.locator('.rule-run').count() === 1
        && await page.locator('.ran-listing').count() === 1,
        'the chosen unit is drawn twice');
  await page.locator('.board [data-key="2/runner1"]').click();
  await narrowBubble.waitFor({ state: 'detached' });
  // a unit chosen in the traces is shown on the board, in its bubble
  await page.locator('.pane-switch').click();
  await page.locator('tr.trace', { hasText: 'runner1' }).first().click();
  await narrowBubble.locator('.rule-run').waitFor();
  check((await said(narrowBubble.locator('.rule-said').first()))
        === 'always, step forward, not onto my own', 'the bubble is not the unit\'s');
  await page.setViewportSize(wide);
  await page.locator('.tray-pane .chosen-unit .ran-listing').waitFor();

  // --- the way back is offered below the board as well as above it, and
  // the step it leads to opens at its top
  const below = page.locator('.replay-ways .back-to-step');
  check(await below.count() === 1, 'no way back is offered below the board');
  await below.scrollIntoViewIfNeeded();
  await below.click();
  await page.locator('.kept-fights').waitFor();
  check(await page.evaluate(() => window.scrollY) === 0,
        'the step opened partway down the page');

  // --- the ladder: one won with its best, the next open
  await page.goto(`${base}/#/campaign`);
  await page.locator('.ladder').waitFor();
  const rungs = page.locator('.ladder > .rung');
  check(await said(rungs.nth(0).locator('.rung-state')) === 'won',
        'step one is not shown as won');
  check((await said(rungs.nth(0).locator('.rung-best')))
        === `Best: 17 points · ${turns} turns · `
          + `${(await said(rungs.nth(0).locator('.rung-best')))
            .split(' · ')[2]}`, 'step one\'s best is not its fight');
  check(await said(rungs.nth(1).locator('.rung-state')) === 'open',
        'step two is not open after step one is won');

  // --- watching an earlier fight: the first win and the latest
  await rungs.nth(0).locator('.rung-link').click();
  const kept = page.locator('.kept-fights');
  await kept.waitFor();
  check(await kept.locator('.watch-first_win').count() === 1
        && await kept.locator('.watch-latest').count() === 1,
        'a won step does not offer its first win and its latest fight');
  await kept.locator('.watch-first_win').click();
  await page.locator('.scrubber').waitFor();
  check((await said(page.locator('h1'))).endsWith(
    'the fight that first won it'), 'the first win is not what is shown');
  check((await said(page.locator('.result-words'))) === words,
        'the first win is not shown as it ended');
  check(await page.locator('.fight-result .opened').count() === 0,
        'a fight watched again says again that it opened a step');
  // at its final turn, with no unit chosen: not at the turn and the unit
  // last looked at in the fight before
  await turnShown(page, turns);
  check(await page.locator('.trace-detail').count() === 0,
        'a fight opened again shows the unit last chosen');

  // --- losing: told so, and on which turn the flag fell. The Runner
  // alone carries the flag into the Keep, which destroys it in one blow
  await page.goto(`${base}/#/campaign/step/2`);
  await page.locator('.formation').waitFor();
  const second = page.getByRole('button', { name: 'take back runner2' });
  if (await second.count()) {
    await second.click();
    await page.locator('.formation-units tr[data-unit="runner2"]')
      .waitFor({ state: 'detached' });
  }
  await page.locator('.fight-button').click();
  await result.waitFor({ timeout: 60000 });
  await page.locator('.fight-result.lost').waitFor();
  const lost = await said(page.locator('.result-words'));
  check(/^You lost: your flag fell on turn \d+\.$/.test(lost),
        `a lost fight reads "${lost}"`);
  check(await page.locator('.fight-result .opened').count() === 0,
        'a lost fight is said to have opened a step');
  await page.locator('.scrubber').waitFor();
  await turnShown(page, Number(/turn (\d+)/.exec(lost)[1]));
  await page.goto(`${base}/#/campaign`);
  await page.locator('.ladder').waitFor();
  check(await said(page.locator('.ladder > .rung').nth(1)
    .locator('.rung-state')) === 'open', 'a lost step is no longer open');

  // --- a halt is shown where it happened
  await page.getByRole('button', { name: 'sign out' }).click();
  await signIn(page, base, halter, password);
  await page.goto(`${base}/#/campaign/step/1`);
  await page.locator('.fight-button').click();
  await result.waitFor({ timeout: 60000 });
  await page.locator('.scrubber').waitFor();
  await page.keyboard.press('Home');
  await turnShown(page, 0);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 1);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 2);
  await page.locator('tr.trace.halted', { hasText: 'mite1' }).click();
  await run.waitFor();
  const states = await run.locator('.status-words').allInnerTexts();
  check(JSON.stringify(states) === JSON.stringify(
    ['tried and passed on', 'halted here']),
        `the halted unit's rules read ${JSON.stringify(states)}`);
  const halted = run.locator('.rule-status.halted-here');
  check(await halted.count() === 1
        && (await said(halted.locator('.sign'))) === '✖',
        'the rule it halted in carries no sign of its own');
  check((await said(page.locator('.trace-detail'))).includes('ordered nothing'),
        'a unit that halted is not said to have given no order');
});
