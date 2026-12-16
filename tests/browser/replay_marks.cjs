// The replay marks what a program ran.
//
// A seat chooses one of its own units on a turn of a resolved game and
// reads the type's listing with the lines that ran marked, by a sign and a
// word; it chooses an opposing unit and is shown no program; and in a game
// recorded before lines were kept it reads the listing unmarked, told why.

const { walk, check, signIn } = require('./walk.cjs');

async function openTurn(page, base, gameno, seat, turn) {
  await page.goto(`${base}/#/play/${gameno}/${seat}`);
  // the game asked for, and not the one that was on the screen before it
  await page.locator('h1', { hasText: `Game ${gameno} ` }).waitFor();
  await page.locator('.scrubber').waitFor();
  await page.locator('.turn-label strong').waitFor();
  const shown = (number) => page.locator(
    '.turn-label strong', { hasText: new RegExp(`^Turn ${number}$`) }).waitFor();
  await page.keyboard.press('Home');
  await shown(0);
  // a step is read from the server before the next is taken
  for (let at = 1; at <= turn; at += 1) {
    await page.keyboard.press('ArrowRight');
    await shown(at);
  }
}

walk(async (page, { base, username, password, seat, unit, enemy }) => {
  await signIn(page, base, username, password);

  // --- an own unit: the listing, marked
  await openTurn(page, base, 'stock', seat, 2);
  await page.locator('tr.trace', { hasText: unit }).first().click();
  await page.locator('.ran-listing').waitFor();
  const ran = page.locator('.ran-listing tr.ran');
  const notRun = page.locator('.ran-listing tr.not-run');
  check(await ran.count() > 0, 'no line of the listing is marked as run');
  check(await notRun.count() > 0,
        'every line is marked as run: the branch not taken is missing');
  const mark = await ran.first().locator('td.mark').innerText();
  check(mark.includes('▶') && mark.includes('ran'),
        `a line that ran is marked "${mark}", not by a sign and a word`);
  const idle = await notRun.first().locator('td.mark').innerText();
  check(idle.includes('not run'), `a line not run is marked "${idle}"`);
  const heading = await page.locator('.program-run h3').innerText();
  check(/program on turn 2/.test(heading), `the listing is headed "${heading}"`);

  // --- an opposing unit: no trace, and so no program. The bubble over the
  // board is put away first, as it may cover the unit
  await page.keyboard.press('Escape');
  await page.locator('.speech-bubble').waitFor({ state: 'detached' });
  await page.locator(`[data-key="${enemy}"]`).first().click();
  await page.locator(`[data-key="${enemy}"].selected, .board`).first().waitFor();
  check(await page.locator('.ran-listing').count() === 0,
        'a program is shown for a unit of another seat');
  check(await page.locator('.trace-detail').count() === 0,
        'a trace is shown for a unit of another seat');

  // --- a game recorded before lines were kept: shown, unmarked, and says so
  await openTurn(page, base, 'old', seat, 2);
  await page.locator('tr.trace', { hasText: unit }).first().click();
  await page.locator('.ran-listing').waitFor();
  check(await page.locator('.ran-listing tr.ran').count() === 0,
        'lines are marked in a game that kept none');
  check(await page.locator('.ran-listing tbody tr').count() > 10,
        'the listing of the old game is not shown');
  const told = await page.locator('.marked-listing').innerText();
  check(told.includes('recorded before the lines a controller ran were kept'),
        'the old game does not say why its listing is unmarked');
});
