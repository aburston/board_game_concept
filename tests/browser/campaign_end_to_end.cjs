// The campaign from the beginning, through the interface alone.
//
// A new player registers, designs a Runner that walks forward and wins
// step one with it; makes the Runner hold the flag, designs a Pike that
// rests before it fights and wins step two with two Pikes one behind the
// other; designs a Lance that goes at the enemy flag and wins step three
// with two Lances beside the Runner - each army entered by choosing. It
// then changes the Runner, goes back to step one and fights it again, which
// locks nothing, and watches the fight that first won step one, where the
// Runner's rule is the one it carried then. The lobby's list of games is
// what it was before.

const { walk, check, said, turnShown } = require('./walk.cjs');

const STATS = ['Attack (0–10)', 'Health (1–10)', 'Energy (0–100)',
               'Compute (0–10)'];

// the lobby's games, once the lobby has asked for them and for the campaign:
// a page reloaded elsewhere draws the lobby before its list is answered
async function games(page, base) {
  const asked = (path) => page.waitForResponse(
    (answer) => new URL(answer.url()).pathname === path);
  const both = Promise.all([asked('/games'), asked('/campaign')]);
  // a lobby already shown is asked again by reading the page afresh
  if (['', '#/'].includes(new URL(page.url()).hash)) await page.reload();
  else await page.goto(`${base}/#/`);
  await both;
  await page.locator('.campaign-entry').waitFor();
  const listed = page.locator('h2', { hasText: /^Game / });
  await listed.or(page.getByText('No games yet')).first().waitFor();
  return listed.allInnerTexts();
}

// the army, once it has been read: a screen drawn before the answer is
// drawn again when it comes, and what was typed into the first is lost
async function toArmy(page, base) {
  const read = page.waitForResponse(
    (answer) => new URL(answer.url()).pathname === '/campaign/army');
  await page.goto(`${base}/#/campaign/army`);
  await read;
  await page.locator('.army-room').waitFor();
}

async function design(page, name, symbol, numbers) {
  const form = page.locator('.add-type');
  await form.getByLabel('Name').fill(name);
  await form.getByLabel('Symbol (one character)').fill(symbol);
  for (let i = 0; i < STATS.length; i += 1) {
    await form.getByLabel(STATS[i]).fill(String(numbers[i]));
  }
  await form.getByRole('button', { name: 'Add type' }).click();
  const card = page.locator(`.army-type[data-type="${name}"]`);
  await card.waitFor();
  return card;
}

const sentences = (card) => card.locator('.rule-sentence strong')
  .allInnerTexts();

async function choose(card, label, option, reads) {
  await card.getByLabel(label, { exact: true }).selectOption({ label: option });
  await card.locator('.rule-sentence strong', { hasText: reads }).waitFor();
}

async function rulesRead(card, wanted, what) {
  const got = await sentences(card);
  check(JSON.stringify(got) === JSON.stringify(wanted),
        `${what} read ${JSON.stringify(got)}`);
}

// a step's formation emptied and the units placed one by one, by choosing
// their type and square, and the carrier chosen
async function arrange(page, base, key, units, carrier) {
  await page.goto(`${base}/#/campaign/step/${key}`);
  await page.locator('.formation').waitFor();
  for (;;) {
    const rows = page.locator('.formation-units tr[data-unit]');
    if (await rows.count() === 0) break;
    const name = await rows.first().getAttribute('data-unit');
    await page.getByRole('button', { name: `take back ${name}` }).click();
    await page.locator(`.formation-units tr[data-unit="${name}"]`)
      .waitFor({ state: 'detached' });
  }
  for (const [type, x, y, name] of units) {
    await page.getByLabel('type to place').selectOption(type);
    await page.getByLabel('column to place on').selectOption(String(x));
    await page.getByLabel('row to place on').selectOption(String(y));
    await page.locator('.place-unit').getByRole('button', { name: 'Place' })
      .click();
    await page.locator(
      `.board [data-key="2/${name}"][data-x="${x}"][data-y="${y}"]`).waitFor();
  }
  const carries = page.locator(
    `.formation-units tr[data-unit="${carrier}"] .carries`);
  if (await carries.count() === 0) {
    await page.getByRole('button', { name: `${carrier} carries the flag` })
      .click();
    await carries.waitFor();
  }
}

async function fight(page, expected) {
  await page.locator('.fight-button').click();
  await page.locator('.fight-result').waitFor({ timeout: 170000 });
  const words = await said(page.locator('.result-words'));
  check(await page.locator(`.fight-result.${expected}`).count() === 1,
        `the fight was not ${expected}: it reads "${words}"`);
  return words;
}

walk(async (page, { base, username, password }) => {
  // --- registering
  await page.goto(`${base}/`);
  await page.getByRole('button', { name: 'Register instead' }).click();
  await page.getByLabel('New username').fill(username);
  await page.getByLabel('New password (8 or more)').fill(password);
  await page.getByRole('button', { name: 'Register', exact: true }).click();
  await page.getByRole('button', { name: 'Sign out' }).waitFor();
  const before = await games(page, base);
  check(before.length > 0, 'the lobby lists no game to compare with');
  check((await said(page.locator('.campaign-entry')))
    .includes('You have reached step 1 of 8.'),
        'a new player is not at step one of eight');

  // --- step one: a Runner that walks forward
  await toArmy(page, base);
  const runner = await design(page, 'Runner', 'r', [2, 4, 10, 1]);
  await runner.getByRole('button', { name: 'Add a rule' }).click();
  await runner.locator('.rule').first().waitFor();
  await rulesRead(runner, ['always, step forward, not onto my own'], 'the Runner\'s rules');
  await arrange(page, base, '1', [['Runner', 3, 7, 'runner1']], 'runner1');
  const first = await fight(page, 'won');

  // --- step two: the Runner holds the flag, two Pikes rest before they
  // fight and walk in one behind the other
  await toArmy(page, base);
  await choose(runner, 'action of rule 1', 'hold', 'always, hold');
  const pike = await design(page, 'Pike', 'p', [5, 1, 7, 1]);
  for (let i = 0; i < 2; i += 1) {
    await pike.getByRole('button', { name: 'Add a rule' }).click();
    await pike.locator('.rule').nth(i).waitFor();
  }
  await choose(pike, 'condition of rule 1', 'my energy is below',
               'when my energy is below');
  await choose(pike, 'action of rule 1', 'sleep', 'sleep 1 turn');
  const resting = 'when my energy is below a step and a strike, sleep 1 turn';
  await choose(pike, 'condition of rule 1: how much', 'a step and a strike',
               resting);
  await rulesRead(pike, [resting, 'always, step forward, not onto my own'],
                  'the Pike\'s rules');
  await arrange(page, base, '2', [['Runner', 2, 7, 'runner1'],
                                  ['Pike', 3, 6, 'pike1'],
                                  ['Pike', 3, 7, 'pike2']], 'runner1');
  await fight(page, 'won');

  // --- step three: a third type, Lances that go at the enemy flag
  await toArmy(page, base);
  const lance = await design(page, 'Lance', '!', [5, 6, 12, 2]);
  for (let i = 0; i < 3; i += 1) {
    await lance.getByRole('button', { name: 'Add a rule' }).click();
    await lance.locator('.rule').nth(i).waitFor();
  }
  await choose(lance, 'condition of rule 1', 'my energy is below',
               'when my energy is below');
  await choose(lance, 'action of rule 1', 'sleep', 'sleep 1 turn');
  await choose(lance, 'condition of rule 1: how much', 'a step and a strike',
               resting);
  await choose(lance, 'action of rule 2', 'step towards the enemy flag, not onto my own',
               'always, step towards the enemy flag, not onto my own');
  await choose(lance, 'action of rule 3', 'sleep', 'always, sleep 1 turn');
  await page.reload();
  await lance.waitFor();
  await rulesRead(lance, [resting, 'always, step towards the enemy flag, not onto my own',
                          'always, sleep 1 turn'],
                  'after a reload the Lance\'s rules');
  await arrange(page, base, '3', [['Runner', 3, 7, 'runner1'],
                                  ['Lance', 3, 6, 'lance1'],
                                  ['Lance', 4, 6, 'lance2']], 'runner1');
  await fight(page, 'won');
  await page.goto(`${base}/#/campaign`);
  await page.locator('.ladder').waitFor();
  const states = await page.locator('.ladder > .rung .rung-state')
    .allInnerTexts();
  check(JSON.stringify(states.slice(0, 4))
        === JSON.stringify(['won', 'won', 'won', 'open']),
        `after three wins the ladder reads ${JSON.stringify(states)}`);

  // --- a type changed, and step one fought again: nothing is locked
  await toArmy(page, base);
  await runner.getByLabel('Energy (0–100)').fill('8');
  await runner.locator('.type-cost', { hasText: '15' }).waitFor();
  await runner.getByRole('button', { name: 'Save Runner' }).click();
  await page.locator('#say', { hasText: 'Runner saved.' }).waitFor();
  await page.reload();
  await runner.locator('.type-cost').waitFor();
  check(await runner.getByLabel('Energy (0–100)').inputValue() === '8',
        'the Runner\'s energy was not kept');
  await page.goto(`${base}/#/campaign/step/1`);
  await page.locator('.formation').waitFor();
  const again = await fight(page, 'undecided');
  check(again !== first, 'a holding Runner won as the walking one did');
  await page.goto(`${base}/#/campaign`);
  await page.locator('.ladder').waitFor();
  check(JSON.stringify((await page.locator('.ladder > .rung .rung-state')
    .allInnerTexts()).slice(0, 4))
        === JSON.stringify(['won', 'won', 'won', 'open']),
        'fighting step one again changed what is won or open');

  // --- the fight that first won step one, as it was fought
  await page.goto(`${base}/#/campaign/step/1`);
  await page.locator('.kept-fights .watch-first_win').click();
  await page.locator('.scrubber').waitFor();
  check((await said(page.locator('.result-words'))) === first,
        'the first win is not shown as it ended');
  await page.keyboard.press('Home');
  await turnShown(page, 0);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 1);
  await page.keyboard.press('ArrowRight');
  await turnShown(page, 2);
  await page.locator('tr.trace', { hasText: 'runner1' }).first().click();
  const rule = page.locator('.rule-run .rule-status').first();
  await rule.waitFor();
  check((await said(rule.locator('.rule-said'))) === 'always, step forward, not onto my own',
        'the first win does not show the rule the Runner carried then');

  // --- and the lobby's games are as they were
  const after = await games(page, base);
  check(JSON.stringify(after) === JSON.stringify(before),
        `the lobby listed ${JSON.stringify(before)} and now lists `
        + JSON.stringify(after));
});
