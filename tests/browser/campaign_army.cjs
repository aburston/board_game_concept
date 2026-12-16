// The army is designed in the campaign, and its programs are built by
// choosing.
//
// An account with two steps won and two types designs a third: the cost
// moves as the numbers are chosen, and once the army is full the screen
// says which step makes room and offers no more. It gives the type two
// rules from what is unlocked and nothing else, reorders them, reads what
// each costs and the most a turn can cost against the cap, reads the
// warning when the compute would not carry the program, opens the C and
// the machine code that were folded shut, starts again from a doctrine,
// and removes a type that formations use only once it has confirmed.

const { walk, check, signIn, said } = require('./walk.cjs');

walk(async (page, { base, username, password }) => {
  await signIn(page, base, username, password);
  await page.goto(`${base}/#/campaign/army`);
  const room = page.locator('.army-room');
  await room.waitFor();
  check((await said(room)) === 'The army holds 2 of the 3 types it may hold.',
        `the army's room reads "${await said(room)}"`);

  // --- designing a type: the cost moves with the design
  const form = page.locator('.add-type');
  const cost = form.locator('.type-cost');
  await form.getByLabel('Name').fill('Glaive');
  await form.getByLabel('Symbol (one character)').fill('g');
  check(await said(cost) === '4', `an untouched design costs ${await said(cost)}`);
  await form.getByLabel('Attack (0–10)').fill('5');
  check(await said(cost) === '8', `with attack 5 the cost reads ${await said(cost)}`);
  await form.getByLabel('Health (1–10)').fill('6');
  await form.getByLabel('Energy (0–100)').fill('12');
  await form.getByLabel('Compute (0–10)').fill('2');
  check(await said(cost) === '25', `the design costs ${await said(cost)}, not 25`);
  await form.getByRole('button', { name: 'Add type' }).click();
  const pike = page.locator('.army-type[data-type="Glaive"]');
  await pike.waitFor();

  // --- a full army says which step makes room, and offers no more
  check((await said(room)) === 'The army holds 3 of the 3 types it may hold. '
        + 'Step 4 makes room for another, and winning step 3 opens it.',
        `a full army reads "${await said(room)}"`);
  check(await page.locator('.add-type').count() === 0,
        'a full army still offers to add a type');

  // --- building a program by choosing
  check(await pike.locator('.rule').count() === 0, 'a new type has rules');
  await pike.getByRole('button', { name: 'Add a rule' }).click();
  await pike.locator('.rule').nth(0).waitFor();
  await pike.getByRole('button', { name: 'Add a rule' }).click();
  await pike.locator('.rule').nth(1).waitFor();
  const sentences = () => pike.locator('.rule-sentence strong').allInnerTexts();
  check(JSON.stringify(await sentences()) === JSON.stringify(
    ['always, step forward, not onto my own', 'always, step forward, not onto my own']),
        `two new rules read ${JSON.stringify(await sentences())}`);

  // only what is unlocked is offered
  const offered = (label) => pike.getByLabel(label, { exact: true })
    .locator('option').allInnerTexts();
  check(JSON.stringify(await offered('condition of rule 2')) === JSON.stringify(
    ['always', 'my energy is below', 'no enemy flag is left']),
        `the conditions offered are ${JSON.stringify(
          await offered('condition of rule 2'))}`);
  check(JSON.stringify(await offered('action of rule 2')) === JSON.stringify(
    ['step forward, not onto my own', 'sleep', 'hold',
     'step forward, even onto my own',
     'step towards the enemy flag, not onto my own',
     'step towards the enemy flag, even onto my own',
     'step left, not onto my own', 'step left, even onto my own',
     'step right, not onto my own', 'step right, even onto my own']),
        `the actions offered are ${JSON.stringify(
          await offered('action of rule 2'))}`);

  await pike.getByLabel('condition of rule 2', { exact: true })
    .selectOption({ label: 'my energy is below' });
  await pike.locator('.rule-sentence strong',
                     { hasText: 'when my energy is below a step,' }).waitFor();
  await pike.getByLabel('action of rule 2', { exact: true })
    .selectOption({ label: 'sleep' });
  await pike.locator('.rule-sentence strong',
                     { hasText: 'sleep 1 turn' }).waitFor();
  await pike.getByLabel('condition of rule 2: how much', { exact: true })
    .selectOption({ label: 'a step and a strike' });
  const resting = 'when my energy is below a step and a strike, sleep 1 turn';
  await pike.locator('.rule-sentence strong', { hasText: resting }).waitFor();
  check(JSON.stringify(await sentences()) === JSON.stringify(
    ['always, step forward, not onto my own', resting]),
        `the rules read ${JSON.stringify(await sentences())}`);

  // --- order matters and can be changed
  await pike.getByRole('button', { name: 'move rule 2 up' }).click();
  await pike.locator('.rule').nth(0).locator(
    '.rule-sentence strong', { hasText: resting }).waitFor();
  check(JSON.stringify(await sentences()) === JSON.stringify(
    [resting, 'always, step forward, not onto my own']),
        `after moving up the rules read ${JSON.stringify(await sentences())}`);

  // --- what it costs
  const ticks = await pike.locator('.rule-ticks').allInnerTexts();
  check(ticks.length === 2 && ticks.every(
    (each) => /test \d+ ticks?, action up to \d+/.test(each)),
        `the rules' ticks read ${JSON.stringify(ticks)}`);
  const most = Number(await said(pike.locator('.rule-price .most')));
  const cap = Number(await said(pike.locator('.rule-price .cap')));
  check(most > 0 && cap === 200 && most <= cap,
        `the most a turn can cost reads ${most} against ${cap}`);
  check(await pike.locator('.can-halt').count() === 0,
        'a program that fits is said to halt');

  // --- folded until asked: no C and no machine word on the screen
  const screen = () => page.locator('#screen').innerText();
  check(await page.locator('.rule-c, pre.machine').count() === 0
        && !/#include|unit\.h|int main/.test(await screen()),
        'C is on the screen before anybody asked for it');
  await pike.locator('.fold-c .fold-toggle').click();
  await pike.locator('.rule-c').waitFor();
  const c = await pike.locator('.rule-c').innerText();
  check(c.includes('#include <unit.h>') && c.includes('int main(void)'),
        'the C opened is not a C program');
  check(/\/\* 1: when my energy is below a step and a strike \*\//.test(c)
        && /\/\*\s+sleep 1 turn \*\//.test(c) && /\/\* 2: always \*\//.test(c),
        'the rules\' words do not stand as comments beside their lines');
  check(await pike.locator('.fold-c').locator('textarea, input').count() === 0,
        'the C can be edited where the rules are built');
  await pike.locator('.fold-machine .fold-toggle').click();
  await pike.locator('pre.machine').waitFor();
  check((await pike.locator('pre.machine').innerText()).trim().length > 20,
        'the machine code opened is empty');
  await pike.locator('.fold-c .fold-toggle').click();
  await pike.locator('.fold-machine .fold-toggle').click();
  await pike.locator('.rule-c').waitFor({ state: 'detached' });
  check(await page.locator('.rule-c, pre.machine').count() === 0,
        'a fold shut again still shows what it held');

  // --- too little compute: said, with what would carry it
  await pike.getByRole('button', { name: 'Add a rule' }).click();
  await pike.locator('.rule').nth(2).waitFor();
  const heavy = Number(await said(pike.locator('.rule-price .most')));
  check(heavy > 100 && heavy <= 200,
        `three rules cost at most ${heavy}, which this walk did not expect`);
  await pike.getByLabel('Compute (0–10)').fill('1');
  const warning = pike.locator('.can-halt');
  await warning.waitFor();
  check((await said(warning)).includes('This program can halt.')
        && (await said(warning)).includes('Compute 2 would carry it.'),
        `the warning reads "${await said(warning)}"`);
  check(await said(pike.locator('.type-cost')) === '24',
        'the cost did not move with the compute');
  await pike.getByLabel('Compute (0–10)').fill('2');
  await warning.waitFor({ state: 'detached' });

  // --- starting from a doctrine
  const doctrine = pike.getByLabel('a doctrine for Glaive to start from');
  const names = await doctrine.locator('option').allInnerTexts();
  check(names.length >= 1 && names[0].startsWith('hunter:'),
        `the doctrines offered are ${JSON.stringify(names)}`);
  await doctrine.selectOption({ index: 0 });
  await pike.getByRole('button', { name: 'Use its rules' }).click();
  await pike.locator('.rule-sentence strong',
                     { hasText: 'step towards the enemy flag, not onto my own' }).waitFor();
  check(JSON.stringify(await sentences()) === JSON.stringify(
    [resting, 'always, step towards the enemy flag, not onto my own', 'always, sleep 1 turn']),
        `the hunter's rules read ${JSON.stringify(await sentences())}`);
  // which it may then change
  await pike.getByRole('button', { name: 'remove rule 3' }).click();
  await pike.locator('.rule').nth(2).waitFor({ state: 'detached' });
  check((await sentences()).length === 2, 'a doctrine\'s rule cannot be removed');

  // --- removing a type that formations use is confirmed first
  const used = page.locator('.army-type[data-type="Pike"]');
  await used.getByRole('button', { name: 'Remove Pike' }).click();
  const confirm = used.locator('.confirm-remove');
  await confirm.waitFor();
  check((await said(confirm)).includes('formation of step 2')
        && (await said(confirm)).includes('takes them out'),
        `the confirmation reads "${await said(confirm)}"`);
  check(await page.locator('.army-type[data-type="Pike"]').count() === 1,
        'the type was removed before it was confirmed');
  await used.getByRole('button', { name: 'Keep Pike' }).click();
  await confirm.waitFor({ state: 'detached' });
  await page.reload();
  await page.locator('.army-type[data-type="Pike"]').waitFor();
  await used.getByRole('button', { name: 'Remove Pike' }).click();
  await used.getByRole('button', { name: 'Remove Pike and its units' })
    .click();
  await used.waitFor({ state: 'detached' });
  check((await said(room)) === 'The army holds 2 of the 3 types it may hold.',
        `after removing a type the room reads "${await said(room)}"`);
  check(await page.locator('.add-type').count() === 1,
        'the room a removed type took is not offered again');
});
