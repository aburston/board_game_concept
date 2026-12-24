// A step's formation is filled in, and changed by dragging and by choosing.
//
// An account with one type opens step one: the formation is already filled
// in, with what it costs against the budget, and the opponent's half is
// greyed. It drags its unit to another square and it is the same unit;
// places a second from the keyboard and reads that the formation is over
// budget, by how much, with no fight offered; moves that one from the
// keyboard; chooses who carries the flag; takes a unit back; places one by
// choosing a square; and puts the proposal back.

const { walk, check, signIn, said, focused } = require('./walk.cjs');

async function centre(page, x, y) {
  const box = await page.locator(
    `.board rect.square[data-x="${x}"][data-y="${y}"]`).boundingBox();
  return { x: box.x + box.width / 2, y: box.y + box.height / 2 };
}

walk(async (page, { base, username, password }) => {
  // tall enough that the whole board is on the screen at once: a drag is
  // made with the mouse, which does not scroll
  await page.setViewportSize({ width: 1000, height: 2400 });
  await signIn(page, base, username, password);
  await page.goto(`${base}/#/campaign/step/1`);
  const formation = page.locator('.formation');
  await formation.waitFor();
  const at = (name, x, y) => page.locator(
    `.board [data-key="2/${name}"][data-x="${x}"][data-y="${y}"]`);

  // --- ready to fight: filled in, costed, the other half greyed
  await at('runner1', 3, 7).waitFor();
  check(await formation.locator('.proposed').count() === 1,
        'a formation not yet arranged is not said to be filled in');
  check((await said(formation.locator('.formation-cost')))
        === 'Costs 17 of 20 points · uses 1 of 1 type',
        `the cost reads "${await said(formation.locator('.formation-cost'))}"`);
  check(await page.locator('.board rect.square.out-of-play').count() === 32,
        'the half that may not be placed on is not greyed');
  check(await page.locator('.board .unit.mine .standard').count() === 1,
        'the proposed formation has no flag carrier drawn');
  check(await page.locator('.fight-button').count() === 1,
        'a formation ready to fight offers no fight');

  // --- rearranging by dragging: the same unit, on another square
  const from = await centre(page, 3, 7);
  const to = await centre(page, 5, 6);
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  await page.mouse.move((from.x + to.x) / 2, (from.y + to.y) / 2, { steps: 4 });
  await page.mouse.move(to.x, to.y, { steps: 4 });
  await page.mouse.up();
  await at('runner1', 5, 6).waitFor();
  check(await page.locator('.board [data-key^="2/"]').count() === 1,
        'dragging a unit made another');
  check(await said(page.locator(
    '.formation-units tr[data-unit="runner1"] .unit-square')) === '(5, 6)',
        'the unit\'s square is not said where it was dropped');
  check(await formation.locator('.proposed').count() === 0,
        'a formation that was changed is still said to be proposed');

  // a drop on the opponent's half is refused, and the unit stays
  const far = await centre(page, 5, 1);
  await page.mouse.move(to.x, to.y);
  await page.mouse.down();
  await page.mouse.move(far.x, far.y, { steps: 6 });
  await page.mouse.up();
  await page.locator('#say:not([hidden])').waitFor();
  await at('runner1', 5, 6).waitFor();

  // --- placing a second unit from the keyboard: over the budget
  await page.getByLabel('column to place on').focus();
  await page.keyboard.type('1');
  await page.keyboard.press('Tab');
  await page.keyboard.type('7');
  await page.keyboard.press('Tab');
  check(await focused(page) === 'place/add',
        'Tab does not go from the row to the button that places');
  await page.keyboard.press('Enter');
  await at('runner2', 1, 7).waitFor();
  const refusal = page.locator('.fighting .refusal');
  await refusal.waitFor();
  check((await said(refusal)) === 'This formation cannot be fought yet: the '
        + 'formation costs 34 points, 14 more than the 20 this fight allows.',
        `over budget reads "${await said(refusal)}"`);
  check(await page.locator('.fight-button').count() === 0,
        'a formation over its budget offers a fight');
  check((await said(formation.locator('.formation-cost'))).startsWith(
    'Costs 34 of 20 points'), 'the cost did not move with the formation');

  // --- moving that one from the keyboard
  await page.getByLabel('column for runner2').focus();
  await page.keyboard.type('6');
  await page.keyboard.press('Tab');
  await page.keyboard.type('4');
  await page.keyboard.press('Tab');
  await page.keyboard.press('Enter');
  await at('runner2', 6, 4).waitFor();
  check(await focused(page) === 'runner2/move',
        `after a move the keyboard is on "${await focused(page)}"`);

  // a square that is taken is refused, in words
  await page.getByLabel('column for runner2').selectOption('5');
  await page.getByLabel('row for runner2').selectOption('6');
  await page.getByRole('button', { name: 'move runner2' }).click();
  const told = page.locator('#say:not([hidden])',
                            { hasText: 'runner1 stands there' });
  await told.waitFor();
  await at('runner2', 6, 4).waitFor();

  // --- choosing the flag carrier
  await page.getByRole('button', { name: 'runner2 carries the flag' }).click();
  await page.locator('.formation-units tr[data-unit="runner2"] .carries')
    .waitFor();
  check(await page.locator('.formation-units .carries').count() === 1,
        'two units carry the flag');
  const flag = page.locator('.board .unit.mine .standard');
  check(await flag.count() === 1, 'the flag is not drawn on its new carrier');

  // --- taking back the carrier leaves none, and that is said
  await page.getByRole('button', { name: 'take back runner2' }).click();
  await at('runner2', 6, 4).waitFor({ state: 'detached' });
  await refusal.waitFor();
  check((await said(refusal)).includes('a unit must carry the flag'),
        `with no carrier the screen says "${await said(refusal)}"`);
  await page.getByRole('button', { name: 'runner1 carries the flag' }).click();
  await page.locator('.fight-button').waitFor();

  // --- placing by choosing a square, and picking a unit up to move it
  await page.locator('.board rect.square[data-x="0"][data-y="7"]').click();
  await at('runner2', 0, 7).waitFor();
  await page.locator('.board [data-key="2/runner2"]').click();
  await page.locator('.board [data-key="2/runner2"] .selected').waitFor();
  await page.locator('.board rect.square[data-x="2"][data-y="5"]').click();
  await at('runner2', 2, 5).waitFor();
  await page.getByRole('button', { name: 'take back runner2' }).click();
  await at('runner2', 2, 5).waitFor({ state: 'detached' });

  // --- the proposal, put back
  await page.getByRole('button', { name: 'Use the proposed formation instead' })
    .click();
  await at('runner1', 3, 7).waitFor();
  check(await formation.locator('.proposed').count() === 1,
        'the proposal put back is not said to be proposed');

  // --- kept as it was left: arranged, left and come back to
  await page.getByLabel('column for runner1').selectOption('2');
  await page.getByRole('button', { name: 'move runner1' }).click();
  await at('runner1', 2, 7).waitFor();
  await page.goto(`${base}/#/campaign`);
  await page.locator('.ladder').waitFor();
  await page.goto(`${base}/#/campaign/step/1`);
  await at('runner1', 2, 7).waitFor();
});
