// A type is made in the workshop: from a sprite, by pressing blocks and
// choosing icons.
//
// A new player is shown the first level's icons once. They choose a sprite
// and have a type of it on the board; press its blocks and its buttons, and
// are told why what cannot be raised cannot; build cards of every kind the
// level has, and none it has not; read the meter, the costs and, when they
// ask, the C. Another, with two levels won, fills the army, renames a type,
// gives it another look, turns the push on and off, starts from a stock
// doctrine and removes a type once they have confirmed.

const { walk, check, signIn, signOut, said, tabTo } = require('./walk.cjs');
const { army, formation, hand, kept, misfits, openLevel, same, sentences,
        turnedIn, until } = require('./level.cjs');

walk(async (page, { base, username, veteran, password }) => {
  await signIn(page, base, username, password);
  const { press, putAway, setTo, figure, card, control } = hand(page);
  const toast = page.locator('#say');
  await press('save/1');

  // --- the new icons, with the words of each, and once
  const icons = page.locator('.new-icons li');
  await icons.first().waitFor();
  check(await icons.count() === 4 && (await said(icons.nth(1)))
    === 'step forward, not onto my own', 'the new icons are not four');
  await press('icons/away');
  await page.locator('.new-icons').waitFor({ state: 'detached' });
  await page.reload();
  await page.locator('.sprite-choice').first().waitFor();
  check(await icons.count() === 0, 'the new icons are shown twice');

  // --- a type begins with a sprite
  check(await page.locator('.fight').isDisabled(),
        'a fight is offered with no army');
  await press('sprite/crab');
  await page.locator('.type-name .name', { hasText: 'Crab' }).waitFor();
  await page.locator('.board .unit.mine').waitFor();
  check(await page.locator('.board .unit.mine').count() === 1,
        'the first type is not on the board');
  check((await said(page.locator('.army-full')))
    === 'Level 2 makes room for another type.', 'a full army is not said');
  check(await control('tab/add').count() === 0,
        'a full army is offered another type');
  const left = async () => Number(/^(-?\d+) left/.exec(
    await said(page.locator('.budget p')))[1]);
  const before = await left();

  // --- statistics, by the button and by the block
  await press('health/raise');
  await until(async () => await left() === before - 1,
              'the budget following health');
  check(await figure('health') === 3
    && await page.locator('.stat.health .pip.on').count() === 3,
        'health raised to 3 is not three blocks and a 3');
  await page.locator('.stat.attack [data-point="7"]').click();
  await until(async () => (await army(page)).types[0].attack === 7,
              'attack kept at 7');
  check(await figure('attack') === 7, 'the seventh block is not an attack of 7');
  await setTo('attack', 0);
  await press('attack/lower');
  await toast.waitFor();
  check((await said(toast)).includes('0 is the least attack'),
        `lowering an attack of 0 says "${await said(toast)}"`);

  // --- what the server refuses is taken off again, and said
  await press('attack/raise');
  await setTo('energy', 1);
  // kept first: two presses close together are asked for as one, and what is
  // put back then is what was kept before them both
  await until(async () => (await army(page)).types[0].energy === 1,
              'energy kept at 1');
  await press('energy/lower');
  await until(async () => /energy/i.test(await said(toast)),
              'a refusal in the server\'s words');
  await until(async () => await figure('energy') === 1,
              'a refused energy put back');
  check((await army(page)).types[0].energy === 1, 'a refused energy was kept');
  await setTo('energy', 10);

  // --- cards: only what is unlocked, every kind of number
  await press('card/add');
  check(await page.locator('.tray-icon').count() === 2,
        'the first level\'s tray has not two conditions');
  check((await said(control('tray/always'))) === 'always',
        'an icon in the tray does not say its words');
  await press('tray/energy_below');
  await control('tray/forward').waitFor();
  check(await page.locator('.tray-icon').count() === 2,
        'the first level\'s tray has not two actions');
  await press('tray/sleep');
  await press('rule/when/more');
  await page.locator('.card-sentence', { hasText: 'a step and a strike' })
    .waitFor();
  check(await page.locator('.rule-card').count() === 1
    && await page.locator('.stats, .tabs').count() === 0,
        'the card being changed has not the workshop to itself');
  // which for so small a unit is no more than it always has, and is said so
  const unmet = '; unmet: this unit never begins a turn with less than 2 '
    + 'energy, so this is never so. Ask for below 3 or more';
  await until(async () => same(await sentences(page), [
    `when my energy is below a step and a strike, sleep 1 turn${unmet}`]),
              'the first card reading as it was built');
  check(await page.locator('.rule-card .card-half').nth(0)
    .locator('.rule-value').innerText() === 'step + strike'
    && await page.locator('.rule-card .card-half').nth(1)
      .locator('.rule-value').innerText() === '1',
        'the card does not show a number for each half');
  check(await page.locator('.push').count() === 0,
        'the push is offered before it is unlocked');
  const vocabulary = (await kept(page, '/campaign/vocabulary')).vocabulary;
  await card({ when: { id: 'always' }, do: { id: 'forward' } }, vocabulary);
  await until(async () => (await army(page)).types[0].rules.length === 2,
              'both cards kept');

  // --- a card pointed at is said as a sentence
  await page.keyboard.press('Escape');
  await page.locator('.put-away').waitFor({ state: 'detached' });
  await control('card/0').hover();
  check((await said(page.locator('.saying')))
    === 'when my energy is below a step and a strike, sleep 1 turn',
        `the card pointed at reads "${await said(page.locator('.saying'))}"`);
  check(await control('card/0').getAttribute('aria-label')
    === 'rule 1 of 2: when my energy is below a step and a strike, '
      + `sleep 1 turn${unmet}`, 'a reader is not told the card\'s place and sentence');

  // --- compute, with cards to run
  await setTo('compute', 1);
  await press('compute/lower');
  await until(async () => /take its cards out first/.test(await said(toast)),
              'the last point of compute kept for the cards');
  check(await figure('compute') === 1, 'compute went to nothing with cards');

  // --- one meter, and the prices and the C only when they are asked for
  const meter = page.locator('.meter-says');
  await until(async () => await said(meter) === 'thinking fits',
              'the meter saying it fits');
  const lit = await page.locator('.meter i.on').count();
  check(lit > 0 && lit < 20, `${lit} parts of the meter are lit`);
  check(await page.locator('.rule-ticks, .most-cost, .rule-c, pre.machine')
    .count() === 0, 'prices or C are shown before they are asked for');
  await press('costs');
  const ticks = page.locator('.rule-ticks');
  await ticks.first().waitFor();
  check(await ticks.count() === 2 && /^\d+ \+ \d+$/.test(
    await said(ticks.first())), 'the cards do not show what each costs');
  await press('Crab/fold/c');
  const c = page.locator('.rule-c');
  await c.waitFor();
  check((await c.textContent()).includes('int main(void)'),
        'the C is not a program');
  check(await page.locator('.shop textarea, .shop input').count() === 0,
        'the C can be edited');
  await press('close');
  await c.waitFor({ state: 'detached' });
  await press('Crab/fold/machine');
  await page.locator('pre.machine').waitFor();
  await putAway();

  // --- more than the compute can carry
  await card({ when: { id: 'always' }, do: { id: 'forward' } }, vocabulary);
  await putAway();
  await page.locator('.can-halt').waitFor({ state: 'attached' });
  check(/Compute \d+ would carry these cards/.test(
    await page.locator('.can-halt').textContent()),
        'it is not said what would do');
  await press('card/2');
  await press('rule/remove');
  await page.locator('.can-halt').waitFor({ state: 'detached' });

  // --- left, and come back to, with nothing pressed to save it
  await page.goto(`${base}/#/campaign`);
  await page.locator('.map').waitFor();
  await openLevel(page, base, 1);
  check((await sentences(page)).length === 2, 'the cards are not as they were');

  // --- with no compute there are no cards, and it says why
  await press('card/1');
  await press('rule/remove');
  await press('card/0');
  await press('rule/remove');
  await press('compute/lower');
  await page.locator('.no-controller').waitFor();
  check(await control('card/add').count() === 0,
        'a type that cannot think is offered cards');

  // --- signed out of as soon as something is changed, on a slow connection:
  // it is kept first, and nothing is drawn of a level that is gone
  const slow = async (route) => {
    await new Promise((done) => { setTimeout(done, 400); });
    await route.continue();
  };
  await until(async () => (await army(page)).types[0].compute === 0,
              'no compute kept');
  await page.route('**/campaign/**', slow);
  const last = await figure('energy') - 1;
  await press('energy/lower');
  await signOut(page);
  await page.waitForTimeout(1000);
  await page.unroute('**/campaign/**', slow);
  await signIn(page, base, username, password);
  await openLevel(page, base, 1);
  check(await figure('energy') === last,
        `changed and signed out, the energy is ${await figure('energy')}`);

  // --- another player, with two levels won: a third type fills the army
  await signOut(page);
  await signIn(page, base, veteran, password);
  await openLevel(page, base, 3);
  await press('tab/add');
  await press('sprite/ghost');
  await page.locator('.type-name .name', { hasText: 'Ghost' }).waitFor();
  check((await said(page.locator('.army-full'))).startsWith('Level 4'),
        'the army of three is not said to be full');
  check(await page.locator('.tabs .tab').count() === 3, 'there are not three types');
  await page.locator('.tabs .tab').first().click();
  const first = (await army(page)).types[0].name;
  await page.locator('.type-name .name', { hasText: first }).waitFor();
  await page.locator('.tabs .tab', { has: page.locator('svg') }).nth(2).click();

  // --- its name, its symbol and its look
  await press('looks');
  await control('looks/name').fill(first);
  await press('looks/save');
  await until(async () => (await said(toast)).includes('already has a type'),
              'a name in use refused');
  await control('looks/name').fill('Spook');
  await control('looks/symbol').fill('%');
  await press('looks/save');
  await press('sprite/moth');
  await until(async () => {
    const [held] = (await army(page)).types.slice(-1);
    return held.name === 'Spook' && held.symbol === '%'
      && held.sprite === 'moth';
  }, 'the new name, symbol and look kept');
  await putAway();

  // --- all of the sprites, a page at a time: by the keyboard in one window
  // and by the pointer in the other. The one the type has is come back to
  const turner = page.locator('.turn-page:visible');
  const seen = () => page.locator('.sprite-choice:visible').evaluateAll(
    (nodes) => nodes.map((node) => node.dataset.focus.slice(7)));
  const wide = page.viewportSize();
  for (const [width, height, last] of [[360, 640, 'jester'],
                                       [1280, 720, 'samurai']]) {
    const at = `at ${width} by ${height}`;
    const small = width < 900;
    await page.setViewportSize({ width, height });
    if (small) await press('flip');
    await press('looks');
    const fits = async (what) => {
      await turnedIn(page);
      const wrong = await page.evaluate(misfits);
      check(!wrong.length, `${what} ${at}: ${wrong.slice(0, 4).join('; ')}`);
    };
    const press_ = async (node) => {
      if (small) {
        await tabTo(page, node, 'a button of the looks');
        await page.keyboard.press('Enter');
      } else await node.click();
    };
    while (!(await turner.innerText()).startsWith('1 of')) await press_(turner);
    const pages = Number(/of (\d+)/.exec(await turner.innerText())[1]);
    const all = [];
    for (let number = 1; number <= pages; number += 1) {
      await fits(`page ${number} of the looks`);
      all.push(...await seen());
      await press_(turner);
    }
    check(all.length >= 64 && new Set(all).size === all.length,
          `${at} ${all.length} sprites are offered: ${all}`);
    while (!(await seen()).includes(last)) await press_(turner);
    await press_(control(`sprite/${last}`));
    await until(async () => (await army(page)).types.slice(-1)[0].sprite
      === last, `${last} kept`);
    await putAway();
    await press('looks');
    await fits('the looks opened again');
    check((await seen()).includes(last) && await control(`sprite/${last}`)
      .getAttribute('aria-pressed') === 'true',
          `${at} the looks open at ${await seen()}, and the type is a ${last}`);
    await putAway();
    if (small) await press('flip');
  }
  await page.setViewportSize(wide);

  // --- the push, on the card and off again
  const now = (await kept(page, '/campaign/vocabulary')).vocabulary;
  await setTo('compute', 3);
  await card({ when: { id: 'always' }, do: { id: 'force_forward' } }, now);
  check(same(await sentences(page), ['always, step forward, even onto my own']),
        `the pushed card reads ${await sentences(page)}`);
  const mark = page.locator('.rule-card .push');
  check((await said(mark)) === 'PUSH'
    && await mark.getAttribute('aria-pressed') === 'true',
        'the card has no push mark');
  await mark.click();
  await until(async () => same(await sentences(page), [
    'always, step forward, not onto my own']), 'the push taken off');
  await press('rule/do');
  check(await page.locator('.tray-icon').count() > 2
    && await page.locator('.tray-icon[data-icon^="force"]').count() === 0,
        'a forced move is offered as an icon of its own');
  await putAway();

  // --- a stock doctrine to start from
  await press('stock');
  const stock = page.locator('.stock .doctrine');
  check(await stock.count() >= 1, 'no stock doctrine is offered');
  await stock.first().click();
  await until(async () => (await sentences(page))[0]
    === 'when my energy is below a step and a strike, sleep 1 turn',
              'the doctrine\'s cards');
  const given = (await sentences(page)).length;
  await press('card/0');
  await press('rule/remove');
  await until(async () => (await sentences(page)).length === given - 1,
              'a doctrine\'s card taken out');

  // --- removing it, once confirmed
  await until(async () => (await formation(page, 3)).units.length > 0,
              'a formation');
  await press('looks');
  await press('remove');
  await page.locator('.confirm-remove').waitFor();
  check(/Remove Spook|units will leave this level/.test(
    await said(page.locator('.confirm-remove'))), 'removal is not explained');
  await press('remove/keep');
  check((await army(page)).types.length === 3, 'keeping it removed it');
  await press('remove');
  await press('remove/confirm');
  await until(async () => (await army(page)).types.length === 2, 'it removed');
  await control('tab/add').waitFor();

  // --- a type in use: which level loses units by it, and which keep them
  await press('looks');
  await press('remove');
  check(/units will leave this level\. Level 2 keeps them\./.test(
    await said(page.locator('.confirm-remove'))),
        `a type in use: "${await said(page.locator('.confirm-remove'))}"`);
});
