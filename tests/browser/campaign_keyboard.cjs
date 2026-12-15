// The whole of one step, from the keyboard alone.
//
// No pointer is used anywhere in this walk: every control is reached with
// Tab and worked with the keys. An account that has won step one signs in,
// goes to the campaign and chooses step two, designs a type, builds its
// rules and changes their order, takes the proposed unit back and places
// it where it wants it, chooses the flag carrier, fights, and steps through
// the replay to read what a unit's rules did.

const { walk, check, said, tabTo, focused, turnShown } = require('./walk.cjs');

async function typeOver(page, text) {
  await page.keyboard.press('Control+A');
  await page.keyboard.type(text);
}

walk(async (page, { base, username, password }) => {
  const go = (locator, what) => tabTo(page, locator, what);

  // --- signing in
  await page.goto(`${base}/`);
  await go(page.getByLabel('Username').first(), 'the username');
  await page.keyboard.type(username);
  await page.keyboard.press('Tab');
  await page.keyboard.type(password);
  await page.keyboard.press('Enter');

  // --- the lobby, the ladder, the step
  await go(page.locator('.campaign-link'), 'the campaign from the lobby');
  await page.keyboard.press('Enter');
  await page.locator('.ladder').waitFor();
  await go(page.locator('.rung[data-step="2"] .rung-link'), 'step two');
  await page.keyboard.press('Enter');
  await page.locator('.formation').waitFor();
  check((await said(page.locator('h1'))).startsWith('Step 2 —'),
        'step two was not opened from the keyboard');

  // --- designing a type
  await go(page.getByRole('link', { name: 'your army' }), 'the army');
  await page.keyboard.press('Enter');
  const form = page.locator('.add-type');
  await form.waitFor();
  await go(form.getByLabel('Name'), 'the name of a new type');
  await page.keyboard.type('Lance');
  await page.keyboard.press('Tab');
  await page.keyboard.type('!');
  for (const number of ['5', '6', '12', '2']) {
    await page.keyboard.press('Tab');
    await typeOver(page, number);
  }
  check(await said(form.locator('.type-cost')) === '25',
        `the design typed costs ${await said(form.locator('.type-cost'))}`);
  await page.keyboard.press('Enter');
  const lance = page.locator('.army-type[data-type="Lance"]');
  await lance.waitFor();
  check(await focused(page) === 'Lance/add',
        `after adding a type the keyboard is on "${await focused(page)}"`);

  // --- building its rules
  const sentences = () => lance.locator('.rule-sentence strong')
    .allInnerTexts();
  await page.keyboard.press('Enter');
  await lance.locator('.rule').nth(0).waitFor();
  check(await focused(page) === 'Lance/rule/0/when',
        `after adding a rule the keyboard is on "${await focused(page)}"`);
  await go(lance.getByRole('button', { name: 'Add a rule' }), 'adding a rule');
  await page.keyboard.press('Enter');
  await lance.locator('.rule').nth(1).waitFor();
  // the second rule: when my energy is below a step and a strike, sleep
  await page.keyboard.press('ArrowDown');
  await lance.locator('.rule-sentence strong',
                      { hasText: 'when my energy is below a step,' }).waitFor();
  check(await focused(page) === 'Lance/rule/1/when',
        'choosing a condition took the keyboard off its chooser');
  await page.keyboard.press('Tab');
  check(await focused(page) === 'Lance/rule/1/when/value',
        'Tab does not go from a condition to its amount');
  await page.keyboard.press('ArrowDown');
  await lance.locator('.rule-sentence strong',
                      { hasText: 'a step and a strike' }).waitFor();
  await page.keyboard.press('Tab');
  check(await focused(page) === 'Lance/rule/1/do',
        'Tab does not go from the amount to the action');
  await page.keyboard.press('ArrowDown');
  await lance.locator('.rule-sentence strong', { hasText: ', hold' }).waitFor();
  await page.keyboard.press('ArrowDown');
  const resting = 'when my energy is below a step and a strike, sleep 1 turn';
  await lance.locator('.rule-sentence strong', { hasText: resting }).waitFor();
  check(JSON.stringify(await sentences()) === JSON.stringify(
    ['always, step forward', resting]),
        `the rules built read ${JSON.stringify(await sentences())}`);

  // --- changing their order
  await go(lance.getByRole('button', { name: 'move rule 2 up' }),
           'moving a rule up');
  await page.keyboard.press('Enter');
  await lance.locator('.rule').nth(0).locator(
    '.rule-sentence strong', { hasText: resting }).waitFor();
  check(JSON.stringify(await sentences()) === JSON.stringify(
    [resting, 'always, step forward']),
        `after moving up the rules read ${JSON.stringify(await sentences())}`);
  check(await focused(page) === 'Lance/rule/0/down',
        `after moving a rule the keyboard is on "${await focused(page)}"`);
  // and the C is opened and shut from the keyboard
  await go(lance.locator('.fold-c .fold-toggle'), 'the C');
  await page.keyboard.press('Enter');
  await lance.locator('.rule-c').waitFor();
  check(await focused(page) === 'Lance/fold/c',
        'opening the C took the keyboard off what opened it');
  await page.keyboard.press('Enter');
  await lance.locator('.rule-c').waitFor({ state: 'detached' });

  // --- back to the step, to arrange the formation
  await go(page.getByRole('link', { name: '← the ladder' }), 'the ladder');
  await page.keyboard.press('Enter');
  await page.locator('.ladder').waitFor();
  await go(page.locator('.rung[data-step="2"] .rung-link'), 'step two');
  await page.keyboard.press('Enter');
  const board = (name, x, y) => page.locator(
    `.board [data-key="2/${name}"][data-x="${x}"][data-y="${y}"]`);
  // proposed: the step before's runner, and a Lance with what is left
  await board('lance1', 3, 6).waitFor();

  // --- placing the unit where it is wanted
  await go(page.getByRole('button', { name: 'take back lance1' }),
           'taking a unit back');
  await page.keyboard.press('Enter');
  await board('lance1', 3, 6).waitFor({ state: 'detached' });
  check(await focused(page) === 'place/add',
        `after taking back the keyboard is on "${await focused(page)}"`);
  await go(page.getByLabel('type to place'), 'the type to place');
  await page.keyboard.type('L');
  await page.keyboard.press('Tab');
  await page.keyboard.type('4');
  await page.keyboard.press('Tab');
  await page.keyboard.type('6');
  await page.keyboard.press('Tab');
  await page.keyboard.press('Enter');
  await board('lance1', 4, 6).waitFor();

  // --- choosing the flag carrier
  await go(page.getByRole('button', { name: 'lance1 carries the flag' }),
           'choosing the flag carrier');
  await page.keyboard.press('Enter');
  await page.locator('.formation-units tr[data-unit="lance1"] .carries')
    .waitFor();
  await go(page.getByRole('button', { name: 'runner1 carries the flag' }),
           'choosing the flag carrier back');
  await page.keyboard.press('Enter');
  await page.locator('.formation-units tr[data-unit="runner1"] .carries')
    .waitFor();

  // --- fighting
  await go(page.locator('.fight-button'), 'the fight');
  await page.keyboard.press('Enter');
  const result = page.locator('.fight-result .result-words');
  await result.waitFor({ timeout: 60000 });
  const words = await said(result);
  const last = Number((/(\d+) turns?\.$|turn (\d+)[.:]/.exec(words) || [])
    .slice(1).find(Boolean));
  check(last > 0, `the fight's end reads "${words}"`);

  // --- stepping through the replay
  await page.locator('.scrubber').waitFor();
  await turnShown(page, last);
  await page.keyboard.press('Home');
  await turnShown(page, 0);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 1);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 2);
  await page.keyboard.press('ArrowLeft');
  await turnShown(page, 1);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 2);
  await go(page.locator('tr.trace', { hasText: 'lance1' }).first(),
           'a unit\'s trace');
  await page.keyboard.press('Enter');
  const run = page.locator('.rule-run');
  await run.waitFor();
  const states = await run.locator('.status-words').allInnerTexts();
  check(JSON.stringify(states) === JSON.stringify(
    ['passed over', 'acted on']),
        `lance1's rules on turn 2 read ${JSON.stringify(states)}`);
  await page.keyboard.press('End');
  await turnShown(page, last);

  // --- and out again
  await go(page.locator('.back-to-step'), 'the way back to the step');
  await page.keyboard.press('Enter');
  await page.locator('.kept-fights .watch-latest').waitFor();
});
