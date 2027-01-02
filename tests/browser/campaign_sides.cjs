// The two sides of a level in a narrow window, and the pages of the workshop.
//
// The button at the bottom flips the screen, stays where it is with the one
// that fights, and is not there in a wide window. A side is as it was left. A
// press flips to where it is answered, and picking a unit up does not. What
// is opened has the workshop to itself and goes back to where it was opened
// from. A dragged card is taken to another page by the button that turns it.

const { walk, check, focused, said, signIn } = require('./walk.cjs');
const { army, hand, openLevel, skipped, turnedIn,
        until } = require('./level.cjs');

walk(async (page, { base, username, password }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await signIn(page, base, username, password);
  const { press, reach, putAway, control, square, card } = hand(page);
  const side = () => page.evaluate(() => {
    const up = (what) => document.querySelector(what)
      .getClientRects().length > 0;
    return up('.stage') ? (up('.shop') ? 'both' : 'board') : 'shop';
  });
  const isUp = async (wanted, when) => {
    await until(async () => await side() === wanted,
                `${when} the side being ${wanted}`);
    await turnedIn(page);
  };
  const place = async (what) => {
    await turnedIn(page);
    return JSON.stringify(await until(
      () => page.locator(what).boundingBox(), what));
  };
  const turner = page.locator('.turn-page:visible');
  const told = () => page.locator('#told').textContent();

  // --- flipping, at both narrow sizes, and nothing to flip in a wide one
  for (const [width, height] of [[360, 640], [768, 1024]]) {
    await page.setViewportSize({ width, height });
    await openLevel(page, base, 8);
    await isUp('board', 'arriving');
    const was = [await place('.flip'), await place('.fight')];
    check(await said(page.locator('.flip')) === 'UNITS', 'it says not where');
    await press('flip');
    await isUp('shop', 'flipped,');
    check(await said(page.locator('.flip')) === 'BOARD', 'it says not where');
    const now = [await place('.flip'), await place('.fight')];
    check(now.join() === was.join(), `the buttons moved: ${was} ${now}`);
    check(await focused(page) === 'flip' && await told() === 'The workshop',
          'the keyboard moved, or a reader is not told the side');
    await press('flip');
    await isUp('board', 'flipped back,');
  }
  await page.setViewportSize({ width: 1280, height: 720 });
  await isUp('both', 'at 1280');
  check(!(await page.locator('.flip').isVisible()),
        'there is a button to flip a wide window');
  await page.setViewportSize({ width: 360, height: 640 });

  // --- a side is as it was left, and widening the window keeps the type
  await press('place/Type0');
  await isUp('board', 'choosing a type to place,');
  await press('flip');
  await press('page');
  const second = await turner.innerText();
  check(second.startsWith('2 of'), `the second page says ${second}`);
  check(await focused(page) === 'page' && /^Page 2 of/.test(await told()),
        'the keyboard left the button, or a reader is not told the page');
  await press('flip');
  await press('flip');
  check(await turner.innerText() === second, 'flipping turned the page');
  await page.setViewportSize({ width: 1280, height: 720 });
  await isUp('both', 'widened,');
  check(await said(page.locator('.type-name .name')) === 'Type0',
        'widening changed the type');
  await page.setViewportSize({ width: 360, height: 640 });

  // --- it turns in when it is flipped, and at no other time
  const turning = () => page.evaluate(() => document.getAnimations()
    .filter((each) => each.animationName === 'turn-in').length);
  await reach('card/0');
  await page.waitForTimeout(250);
  const flips = (focus) => page.evaluate((what) => {
    document.querySelector(`[data-focus="${what}"]`).click();
    return new Promise((done) => { requestAnimationFrame(() => done(
      document.getAnimations().filter((each) => each.animationName
        === 'turn-in').length)); });
  }, focus);
  check(await flips('flip') === 1, 'the side does not turn in');
  await page.waitForTimeout(250);
  check(await flips('place/Type1') === 0 && await turning() === 0,
        'the side turns in when it was only drawn again');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  check(await flips('flip') === 0,
        'the side turns for a reader who asked for stillness');
  await page.emulateMedia({ reducedMotion: null });
  await press('flip');

  // --- placing another type without leaving the board
  const mine = page.locator('.board .unit.mine');
  await press('place/Type2');
  await square(4, 15);
  await until(async () => await mine.count() === 3, 'a third unit');
  await isUp('board', 'placing a unit,');

  // --- what a press asks for: a unit of one's own, and an enemy
  await square(7, 15);
  await page.locator('.line.picked').waitFor();
  await isUp('board', 'picking a unit up,');
  await square(7, 14);
  await until(() => page.locator('.unit.mine[data-x="7"][data-y="14"]').count(),
              'it moved');
  await square(7, 14);
  await press('unit/back');
  await until(async () => await mine.count() === 2, 'it taken back');
  await press('reset');
  // as the level before was left, which has no units, with nothing added to it
  await until(async () => await mine.count() === 0, 'the formation put back');
  await isUp('board', 'resetting,');
  await press('place/Type2');
  await square(5, 14);
  await square(6, 14);
  await until(async () => await mine.count() === 2, 'two units placed');
  // taken back at one press, without leaving the board
  await press('clear');
  await until(async () => await mine.count() === 0, 'the board cleared');
  await isUp('board', 'clearing,');
  check(await control('clear').count() === 0, 'an empty board can be cleared');
  await press('place/Type0');
  await square(4, 13);
  await until(() => page.locator('.unit.mine[data-x="4"][data-y="13"]').count(),
              'one of the first type placed');
  if (!(await control('fight').isEnabled())) {
    await mine.first().click();
    await press('unit/flag');
    await until(() => control('fight').isEnabled(), 'the flag given')
      .catch(async (error) => check(false, `${error.message}: ${
        await said(page.locator('.line'))}`));
  }
  await page.locator('.board .unit.theirs').first().click();
  await page.locator('section.enemy').waitFor();
  await isUp('shop', 'reading an enemy,');
  await press('flip');

  // --- the hint goes back to the side it was asked for on
  await press('hint');
  await isUp('shop', 'reading the hint,');
  check(await page.locator('.tabs, .stats').count() === 0
    && await focused(page) === 'hint/away', 'the hint has not the workshop');
  const saysOf = async (what, words) => {
    const away = page.locator('.put-away');
    const icon = await away.locator('svg').getAttribute('data-icon');
    check(await said(away) === words
      && icon === (words === 'DONE' ? 'confirm' : 'close'),
          `${what} is put away by "${await said(away)}" with ${icon}`);
  };
  await saysOf('the hint', 'CLOSE');
  await press('hint/away');
  await isUp('board', 'the hint put away,');
  check(await focused(page) === 'hint', 'the keyboard is not on Hint');

  // --- each thing opens alone, and goes back to the page it was opened from
  await press('place/Type0');
  await press('flip');
  for (const focus of ['looks', 'stock', 'card/9', 'Type0/fold/c',
                       'Type0/fold/machine']) {
    await reach(focus);
    const on = await turner.innerText();
    await press(focus);
    await page.locator('.put-away').waitFor();
    check(await page.locator('.put-away').count() === 1
      && await page.locator('.tabs').count() === 0
      && await page.locator('.rule-card').count() <= 1,
          `${focus} has not the workshop to itself`);
    await saysOf(focus, focus === 'card/9' ? 'DONE' : 'CLOSE');
    if (focus === 'Type0/fold/c') await page.keyboard.press('Escape');
    else await press('close');
    await page.locator('.put-away').waitFor({ state: 'detached' });
    check(await turner.innerText() === on && await focused(page) === focus,
          `${focus} put away shows ${await turner.innerText()}, not ${on}`);
  }

  // --- done with a card, its number is as it was changed
  const numbers = async () => (await army(page)).types[0].rules
    .map((rule) => rule.when.value);
  const was = await numbers();
  const numbered = was.findIndex((value) => typeof value === 'number');
  check(numbered >= 0, 'no card has a number');
  await press(`card/${numbered}`);
  await press('rule/when/more');
  await press('close');
  await page.locator('.put-away').waitFor({ state: 'detached' });
  await until(async () => (await numbers())[numbered] > was[numbered],
              'the number being kept');
  check(await said(control(`card/${numbered}`).locator('.card-half.when'))
    === String((await numbers())[numbered]), 'the list shows another number');

  // --- every type keeps its own page
  await reach('card/9');
  const tenth = await turner.innerText();
  await page.locator('.tabs .tab').nth(1).click();
  await page.locator('.type-name .name', { hasText: 'Type1' }).waitFor();
  check(!(await page.locator('.turn-page:visible').count())
    || (await turner.innerText()).startsWith('1 of'),
        'another type opens at the page of the last');
  await page.locator('.tabs .tab').nth(0).click();
  check(await turner.innerText() === tenth, 'a type forgot its page');

  // --- a card added is on the page that is shown when it has been made
  await press('Type0/fold/c');
  await putAway();
  await press('card/15');
  await press('rule/remove');
  await until(async () => (await army(page)).types[0].rules.length === 15,
              'a card taken out');
  const { vocabulary } = await page.evaluate(() => fetch('/campaign/vocabulary')
    .then((answer) => answer.json()));
  const marked = { when: { id: 'always' }, do: { id: 'hold' } };
  await card(marked, vocabulary);
  await putAway();
  check(await control('card/15').isVisible(), 'the new card is out of sight');

  // --- dragged across the pages, the last is made the first
  const middle = async (what) => {
    const box = await until(() => what.boundingBox(), 'a place on the screen');
    return [box.x + box.width / 2, box.y + box.height / 2];
  };
  const order = async () => (await army(page)).types[0].rules
    .map((rule) => `${rule.when.id} ${rule.do.id}`);
  const last = await until(async () => {
    const now = await order();
    return now.length === 16 && now[15] === 'always hold' ? now : null;
  }, 'the new card kept last');
  const grip = page.locator('[data-focus="card/15"] .grip');
  await page.mouse.move(...await middle(grip));
  await page.mouse.down();
  await page.mouse.move(...await middle(turner), { steps: 4 });
  await until(() => control('card/0').isVisible(), 'the page turning', 9000);
  check(await page.locator('.rule-card.held').count() === 1,
        'the card is no longer held');
  const [x, y] = await middle(control('card/0'));
  await page.mouse.move(x, y - 10, { steps: 4 });
  check(await page.locator('.rule-card.before').count() === 1,
        'where the card would go is not shown');
  await page.mouse.up();
  await until(async () => (await order())[0] === 'always hold',
              'the last card made the first');
  check((await order()).slice(1).join() === last.slice(0, 15).join(),
        'the other cards are in another order');
  await until(async () => await focused(page) === 'card/0'
    && await control('card/0').isVisible(), 'the card in sight');

  // --- let go elsewhere, it is where it was
  const before = (await order()).join();
  await page.mouse.move(...await middle(
    page.locator('[data-focus="card/0"] .grip')));
  await page.mouse.down();
  await page.mouse.move(...await middle(turner), { steps: 4 });
  await until(async () => !(await control('card/0').isVisible()),
              'the page turning');
  await page.mouse.move(...await middle(page.locator('.level-top')),
                        { steps: 4 });
  await page.mouse.up();
  check(await control('card/0').isVisible()
    && await page.locator('.held, .lifted').count() === 0,
        'the card is not back where it was');
  await page.waitForTimeout(200);
  check((await order()).join() === before, 'letting go elsewhere moved it');

  // --- from the keyboard, past the end of its page
  await control('card/0').focus();
  for (let to = 1; to < 16; to += 1) {
    await page.keyboard.press('Alt+ArrowDown');
    check(await focused(page) === `card/${to}`
      && await control(`card/${to}`).isVisible(),
          `moved to ${to + 1}, the card is out of sight`);
  }
  await until(async () => (await order()).join() === last.join(),
              'the first card made the last');

  // --- a fight from the workshop's side, and back to it
  const on = await turner.innerText();
  check(await control('fight').isEnabled(), `it cannot be fought: ${
    await said(page.locator('.line'))}`);
  await press('fight');
  await page.locator('.skip').waitFor();
  await isUp('board', 'fighting,');
  const board = await place('.board');
  await skipped(page);
  check(await place('.board') === board, 'the board moved at the end');
  await press('onward');
  await isUp('shop', 'trying again,');
  check(await turner.innerText() === on
    && await said(page.locator('.type-name .name')) === 'Type0',
        'trying again is not where it was left');

  // --- studying: a unit's cards, the turn stepped from there
  await press('flip');
  check(await place('.board') === board, 'the board moved before a fight');
  await press('study');
  await page.locator('.scrubber').waitFor();
  await isUp('board', 'studying,');
  check(await place('.board') === board, 'the board moved in a study');
  await page.keyboard.press('ArrowRight');
  await page.locator('.turn-now', { hasText: /^Turn 2$/ }).waitFor();
  // one with cards enough for more pages than one
  const { units } = await page.evaluate(() => fetch(
    '/campaign/steps/8/fights/latest/turns/2')
    .then((answer) => answer.json()).then((answer) => answer.turn));
  const one = units.find((each) => each.player === 2 && each.type === 'Type0');
  check(one, 'none of the first type is left to study');
  await square(one.x, one.y);
  await isUp('shop', 'studying a unit,');
  await page.locator('.run .rule-card').first().waitFor();
  await press('page');
  const studied = await turner.innerText();
  await press('study/back');
  await page.locator('.turn-now', { hasText: /^Turn 1$/ }).waitFor();
  await press('study/next');
  await page.locator('.turn-now', { hasText: /^Turn 2$/ }).waitFor();
  check(await turner.innerText() === studied, 'stepping turned the page');
  await press('try');
  await isUp('board', 'done with studying,');

  // --- a press is answered at once, with as many cards as there may be
  await press('place/Type0');
  await press('flip');
  await reach('health/raise');
  const took = await page.evaluate(async () => {
    const times = [];
    for (let time = 0; time < 8; time += 1) {
      const way = time % 2 ? 'lower' : 'raise';
      const from = performance.now();
      document.querySelector(`[data-focus="health/${way}"]`).click();
      await new Promise((done) => { queueMicrotask(done); });
      document.body.getBoundingClientRect();
      times.push(performance.now() - from);
      await new Promise((done) => { setTimeout(done, 30); });
    }
    return times.sort((one, other) => one - other)[4];
  });
  check(took < 100, `a press took ${Math.round(took)} ms`);

  // --- a server that is lost: said, with everything still on the screen
  await page.route('**/campaign/**', (route) => route.abort());
  await press('health/raise');
  await page.locator('.offline').waitFor();
  check(await page.evaluate(() => !document.body.classList.contains('loose')
    && document.scrollingElement.scrollHeight <= window.innerHeight
    && document.querySelector('.level').getBoundingClientRect().bottom
      <= window.innerHeight + 1), 'the notice of a lost server does not fit');
  await page.unroute('**/campaign/**');
});
