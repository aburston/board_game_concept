// The campaign is offered in the lobby, shows its ladder, and briefs a step.
//
// A new account's lobby offers the campaign beside its games with the step
// it has reached; the ladder shows the first step open and the rest not yet
// open, each saying which step opens it; a step not open offers no fight;
// the campaign is come back to by its address; step one's briefing is what
// the step's file says, with the opponent drawn on its own half. An account
// that has won two steps reads them as won with their bests. The observer
// is offered no campaign.

const { walk, check, signIn, said } = require('./walk.cjs');

walk(async (page, args) => {
  const { base, password, step, steps } = args;

  // --- a new account: the lobby's entry, beside the games
  await signIn(page, base, args.username, password);
  const entry = page.locator('.campaign-entry');
  await entry.waitFor();
  check((await said(entry)).includes(`You have reached step 1 of ${steps}.`),
        `the lobby says "${await said(entry)}"`);
  check(await page.locator('h2', { hasText: `Game ${args.gameno}` }).count()
        === 1, 'the games are not listed beside the campaign');

  // --- the ladder
  await page.locator('.campaign-link').click();
  await page.locator('.ladder').waitFor();
  const rungs = page.locator('.ladder > .rung');
  check(await rungs.count() === steps,
        `the ladder shows ${await rungs.count()} steps, not ${steps}`);
  check(await said(rungs.nth(0).locator('.rung-state')) === 'open',
        'step one is not open to a new account');
  check(await rungs.nth(0).locator('.rung-link').count() === 1,
        'step one offers nothing to open');
  for (let at = 1; at < steps; at += 1) {
    const rung = rungs.nth(at);
    check(await said(rung.locator('.rung-state')) === 'not yet open',
          `step ${at + 1} reads "${await said(rung.locator('.rung-state'))}"`);
    check((await said(rung.locator('.rung-opens')))
            === `Opens when step ${at} is won.`,
          `step ${at + 1} does not say which step opens it`);
    check(await rung.locator('a, button').count() === 0,
          `step ${at + 1} is not open and offers something to do`);
  }

  // --- a step not yet open, chosen by its address
  await page.goto(`${base}/#/campaign/step/2`);
  const closed = page.locator('.not-open');
  await closed.waitFor();
  check((await said(closed)) === 'Step 2 is not open: step 1 must be won first.',
        `a step not open says "${await said(closed)}"`);
  check(await page.locator('.fight-button').count() === 0,
        'a step not open offers a fight');
  check(await page.locator('.formation').count() === 0,
        'a step not open shows a formation');

  // --- returning by address
  await page.goto(`${base}/#/campaign`);
  await page.locator('.ladder').waitFor();
  await page.reload();
  await page.locator('.ladder').waitFor();
  check(await page.locator('.ladder > .rung').count() === steps,
        'the campaign is not shown again at its address');

  // --- step one's briefing, against the step's file
  await page.locator('.ladder > .rung').nth(0).locator('.rung-link').click();
  const brief = page.locator('.briefing');
  await brief.waitFor();
  check((await said(page.locator('h1'))) === `Step 1 — ${step.name}`,
        `the step is headed "${await said(page.locator('h1'))}"`);
  check((await said(brief.locator('.lesson'))) === step.lesson,
        'the briefing does not say what the step teaches');
  const limits = await said(brief.locator('.limits'));
  check(limits === `${step.budget} points to spend on at most 1 type.`,
        `the limits read "${limits}"`);
  const unlocked = await brief.locator('.unlocks li strong').allInnerTexts();
  check(JSON.stringify(unlocked) === JSON.stringify(step.unlocks),
        `the briefing unlocks ${JSON.stringify(unlocked)}`);
  for (const type of step.types) {
    const row = brief.locator('table.compare tr.theirs',
                              { hasText: type.name });
    const cells = await row.locator('td').allInnerTexts();
    check(JSON.stringify(cells.slice(1, 6)) === JSON.stringify(
      [type.name, type.symbol, String(type.attack), String(type.health),
       String(type.energy)]), `${type.name} is listed as ${cells.join(' ')}`);
  }
  for (const unit of step.units) {
    const drawn = page.locator(`.board [data-key="1/${unit.name}"]`);
    check(await drawn.count() === 1, `${unit.name} is not on the board`);
    check(await drawn.getAttribute('data-x') === String(unit.x)
          && await drawn.getAttribute('data-y') === String(unit.y),
          `${unit.name} is not drawn at (${unit.x}, ${unit.y})`);
    const square = page.locator(
      `.board rect.square[data-x="${unit.x}"][data-y="${unit.y}"]`);
    check((await square.getAttribute('class')).includes('out-of-play'),
          `${unit.name} does not stand on the opponent's half`);
  }
  check(await page.locator('.board .unit.theirs .standard').count() === 1,
        'the opponent\'s flag is not drawn');
  const everything = await said(page.locator('#screen'));
  check(!/compute \d|program/i.test(await said(brief)),
        'the briefing speaks of compute or a program');
  check(everything.includes('The opponent:'), 'the opponent is not named');

  // --- an account that has won two steps
  await page.getByRole('button', { name: 'sign out' }).click();
  await signIn(page, base, args.veteran, password);
  await page.locator('.campaign-entry').waitFor();
  const reached = await said(page.locator('.campaign-reached'));
  check(reached.includes('with 2 won'), `the veteran's lobby says "${reached}"`);
  await page.locator('.campaign-link').click();
  await page.locator('.ladder').waitFor();
  const theirs = page.locator('.ladder > .rung');
  for (const at of [0, 1]) {
    check(await said(theirs.nth(at).locator('.rung-state')) === 'won',
          `step ${at + 1} is not shown as won`);
    const best = await said(theirs.nth(at).locator('.rung-best'));
    check(/^Best: \d+ points · \d+ turns · \d+ ticks$/.test(best),
          `step ${at + 1}'s best reads "${best}"`);
  }
  if (steps > 2) {
    check(await said(theirs.nth(2).locator('.rung-state'))
            === (args.veteranOpen ? 'open' : 'won'),
          'the step after the two won is not open');
  }
  for (let at = 3; at < steps; at += 1) {
    check(await said(theirs.nth(at).locator('.rung-state')) === 'not yet open',
          `step ${at + 1} is open to an account that has won two`);
  }

  // --- the observer: no campaign
  await page.getByRole('button', { name: 'sign out' }).click();
  await signIn(page, base, 'observer', args.observerPassword);
  await page.locator('h1', { hasText: 'Games' }).waitFor();
  check(await page.locator('.campaign-entry').count() === 0,
        'the observer is offered the campaign');
  check(await page.locator('h2', { hasText: `Game ${args.gameno}` }).count()
        === 1, 'the observer is not shown the games');
  await page.goto(`${base}/#/campaign`);
  await page.locator('h1', { hasText: 'Campaign' }).waitFor();
  check((await said(page.locator('#screen'))).includes('has no campaign'),
        'the observer is not told it has no campaign');
  check(await page.locator('.ladder').count() === 0,
        'the observer is shown a ladder');
});
