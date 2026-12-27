// A fight is studied: any turn of it, and what each card did.
//
// The latest fight of a level is stepped, played and stopped, and moved
// through from the keyboard. A unit's cards are shown with the one it acted on
// told by a word and a sign, beside its thinking and its order; an enemy shows
// what can be seen of it and nothing else; a unit that slept has no card
// marked. The first win is studied after the type has changed, with the cards
// it was won with. A card in which thinking halted says so.

const { walk, check, signIn, said } = require('./walk.cjs');
const { hand, openLevel, skipped } = require('./level.cjs');

walk(async (page, { base, username, sleeper, halter, password }) => {
  const { press, square, control } = hand(page);
  const now = page.locator('.turn-now');
  const shown = (turn) => page.locator('.turn-now',
    { hasText: new RegExp(`^Turn ${turn}$`) }).waitFor();
  const does = async () => (await page.locator('.rule-card .did')
    .allInnerTexts()).map((words) => words.replace(/\s+/g, ' ').trim());
  const again = async (who, level) => {
    await page.getByRole('button', { name: 'Sign out' }).click();
    await signIn(page, base, who, password);
    await openLevel(page, base, level);
    await press('fight');
    await skipped(page);
    await press('study');
    await page.locator('.scrubber').waitFor();
  };

  await signIn(page, base, username, password);
  await openLevel(page, base, 1);
  await press('fight');
  check((await skipped(page)) === 'You win', 'the first fight is not won');
  await press('study');
  await page.locator('.scrubber').waitFor();

  // --- the turns: the buttons, the keys, and play that can be stopped
  const last = Number((await said(now)).slice(5));
  check(last > 2 && await control('study/next').isDisabled(),
        'studying does not begin where the showing ended');
  await press('study/back');
  await shown(last - 1);
  await page.keyboard.press('Home');
  await shown(1);
  check((await said(page.locator('.shop'))).includes(
    'thinks from the next turn on'),
        `turn 1 reads "${await said(page.locator('.shop'))}"`);
  await press('study/next');
  await shown(2);
  await press('study/play');
  await shown(4);
  await press('study/play');
  const stopped = await said(now);
  await page.waitForTimeout(900);
  check((await said(now)) === stopped, 'it was stopped and played on');
  await page.locator('.scrubber').fill('2');
  await shown(2);

  // --- why the unit did what it did
  check((await said(page.locator('.type-name'))).startsWith('Runner 1 at (3, 6)'),
        `the unit reads "${await said(page.locator('.type-name'))}"`);
  check((await does()).join() === '▶ did this',
        `its card says ${JSON.stringify(await does())}`);
  check(await page.locator('.rule-card.acted-on').count() === 1,
        'the card it acted on is not marked');
  check((await said(page.locator('.rule-card .said')))
    === 'rule 1 of 1: always, step forward, not onto my own',
        'a reader is not told the card');
  const thought = await said(page.locator('.trace-detail'));
  check(/thought for \d+ ticks/.test(thought) && thought.includes('move north'),
        `its thinking reads "${thought}"`);
  check(await page.locator('.shop .step, .shop .grip, .card-add').count() === 0,
        'what a fight was fought with can be changed');
  await press('study/c');
  await page.locator('.ran-listing tr.ran').first()
    .waitFor({ state: 'attached' });
  await press('close');

  // --- an enemy: what can be seen of it
  await square(3, 0);
  const shop = page.locator('.shop');
  await shop.locator('.not-shown').waitFor();
  const enemy = await said(shop);
  check(enemy.includes('Post 1') && enemy.includes('at (3, 0)')
    && await shop.locator('.statistic').count() === 3
    && await shop.locator('.rule-card, .trace-detail').count() === 0,
        `the enemy reads "${enemy}"`);

  // --- the first win, after the cards have changed and it is lost
  await press('try');
  await press('card/0');
  await press('rule/remove');
  await press('fight');
  check((await skipped(page)) === 'Stalemate', 'with no cards it is not stuck');
  await press('onward');
  await press('study');
  await page.locator('.scrubber').waitFor();
  check((await said(shop)).includes('It had no cards'),
        'the latest fight is not the latest');
  await press('study/first_win');
  await page.locator('[data-focus="study/first_win"][aria-pressed="true"]')
    .waitFor();
  await page.keyboard.press('ArrowRight');
  await page.locator('.rule-card').waitFor();
  check((await said(page.locator('.rule-card .said')))
    === 'rule 1 of 1: always, step forward, not onto my own',
        'the first win is not shown with what it was won with');

  // --- a unit asleep
  await again(sleeper, 1);
  await page.keyboard.press('Home');
  await shown(1);
  await page.keyboard.press('ArrowRight');
  await shown(2);
  check((await does()).join() === '▶ did this,· not reached',
        `the turn it lay down reads ${JSON.stringify(await does())}`);
  await page.keyboard.press('ArrowRight');
  await shown(3);
  await page.locator('.asleep').waitFor();
  check((await said(page.locator('.asleep'))).startsWith(
    'It was asleep on turn 3'), 'it is not said to be asleep');
  check((await does()).length === 0
    && await page.locator('.rule-card.acted-on').count() === 0
    && await page.locator('.rule-card').count() === 2,
        'a card of a sleeping unit is marked');

  // --- moved on from before the turn it opens on has come: every press is
  // counted from the turn last asked for, and a unit is chosen all the same
  await press('try');
  const slow = async (route) => {
    await new Promise((go) => { setTimeout(go, 400); });
    await route.continue().catch(() => {});
  };
  await press('study');
  await page.locator('.scrubber').waitFor();
  const end = Number((await said(now)).slice(5));
  await press('try');
  await page.route('**/turns/*?*', slow);
  await press('study');
  await page.locator('.scrubber').waitFor();
  check((await said(now)) === `Turn ${end}`,
        `it opens on turn ${end} and reads "${await said(now)}"`);
  await page.keyboard.press('Home');
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowRight');
  await shown(3);
  await page.locator('.type-name', { hasText: 'Runner 1' }).waitFor();
  await page.unroute('**/turns/*?*', slow);

  // --- a halt, where it happened
  await again(halter, 1);
  await page.keyboard.press('Home');
  await shown(1);
  await page.keyboard.press('ArrowRight');
  await shown(2);
  await square(3, 7);
  await page.locator('.type-name', { hasText: 'Mite 1' }).waitFor();
  check((await does()).join() === '↷ tried,✖ stopped here',
        `a halt reads ${JSON.stringify(await does())}`);
  check((await said(page.locator('.trace-detail'))).includes('ordered nothing'),
        'a halted unit gave an order');
});
