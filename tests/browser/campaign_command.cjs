// The screens that are Command's own.
//
// `on`: from the last level of Workshop, won, through the first two of Command
// with a finger, taking the headquarters and the soldier ready made.
// `card`: a card that gives an order, built with a pointer, a finger or the
// keyboard: who it is for, what they are to do, and a row or a square.
// `warned`: level six as it stalls, each card that cannot work warned of and
// mended as its warning says, and the level won.
// `study`: what stood for a unit on a turn, and who told it so.

const { walk, check, said, signIn, tabTo } = require('./walk.cjs');
const { army, formation, hand, kept, misfits, openLevel, sentences, skipped, turnedIn,
        until } = require('./level.cjs');

walk(async (page, { base, username, password, part, keys, phone, second,
                    shots, size, hardcore }) => {
  if (size) await page.setViewportSize({ width: size[0], height: size[1] });
  await signIn(page, base, username, password);
  const { press, reach, putAway, square, setTo, card, control } = hand(
    page, keys, phone === 'finger');
  let shot = 0;
  /** Nothing scrolls, on this page or any other of what is open. */
  const fits = async (what) => {
    const turner = page.locator('.turn-page:visible');
    for (let many = 1, at = 1; at <= many; at += 1) {
      await turnedIn(page);
      const wrong = await page.evaluate(misfits);
      check(!wrong.length, `${what}: ${wrong.slice(0, 6).join('; ')}`);
      shot += 1;
      if (shots) {
        await page.screenshot({ path: `${shots}/${part}-${phone || (keys
          ? 'keys' : 'mouse')}-${String(shot).padStart(2, '0')}.png` });
      }
      if (!(await turner.count())) return;
      many = Number(/of (\d+)/.exec(await turner.innerText())[1]);
      if (keys) {
        await tabTo(page, turner, 'the pages');
        await page.keyboard.press('Enter');
      } else await turner.click();
    }
  };
  /** Have a type in the workshop, whichever is there. */
  const shown = async (name) => press(await control(`place/${name}`).isVisible()
    ? `place/${name}` : await control(`tab/${name}`).count() ? `tab/${name}`
      : 'tab');
  const typesOf = async () => (await army(page)).types;

  if (part === 'on') {
    await press('save/1');
    // the last of Workshop, whose army is there
    await page.locator('.level-main').waitFor();
    if (await control('icons/away').count()) await press('icons/away');
    await press('fight');
    check(await skipped(page) === 'You win', 'the last of Workshop is not won');
    check((await said(control('onward'))).startsWith('NEXT LEVEL'),
          'there is no level after it');
    await press('onward');
    await page.waitForURL(/level\/command-1$/);
    await page.locator('.new-icons').waitFor();
    check(await said(page.locator('.level-chapter')) === 'Command',
          'it is not of Command');
    for (const words of ['do as I was told', 'the order: hold']) {
      check(await page.locator('.new-icons li:has(.rule-icon)', {
        hasText: words }).count() === 1, `"${words}" is not shown as new`);
    }
    await fits('what is new');
    await press('ready');
    await until(async () => (await typesOf()).some(
      (type) => type.name === 'Post'), 'the pair in the army');
    await until(async () => (await formation(page, 'command-1')).units
      .length === 4, 'the pair in the formation');
    // offered no more, once what was taken has been read and drawn
    await page.locator('.shop .ready').waitFor({ state: 'detached' });
    await page.locator('.board .unit.mine').nth(3)
      .waitFor({ state: 'attached' });
    await fits('the level with the pair in it');
    await press('fight');
    check(await skipped(page) === 'You win', 'the pair does not win');
    await fits('the end of it');
    await press('onward');
    await page.waitForURL(/level\/command-2$/);
    await page.locator('.new-icons').waitFor();
    await press('icons/away');
    // what the level wants, on top of what the army has
    const { vocabulary } = await page.evaluate(() => fetch(
      '/campaign/vocabulary').then((answer) => answer.json()));
    // the server answers none of it until the cards are out
    let answer;
    const answered = new Promise((go) => { answer = go; });
    await page.route(/\/campaign\//, async (route) => {
      if (route.request().method() !== 'GET') await answered;
      await route.continue().catch(() => {});
    });
    await press('place/Post');
    for (let left = await page.locator('.rule-card').count(); left; left -= 1) {
      await press('card/0');
      await press('rule/remove');
      await until(async () => await page.locator('.rule-card').count()
        === left - 1, 'a card taken out');
    }
    // the notice that comes of it moves nothing a finger may be on its way to
    const standing = () => page.evaluate(() => Object.fromEntries(
      [...document.querySelectorAll('.shop [data-focus]')]
        .filter((node) => node.getClientRects().length
          && !node.closest('.new-version'))
        .map((node) => {
          const { x, y, width, height } = node.getBoundingClientRect();
          return [node.dataset.focus, [x, y, width, height].map(Math.round)];
        })));
    await reach('card/add');
    const stood = await standing();
    check(await page.locator('.new-version').count() === 0,
          'there is a notice before the server has answered');
    answer();
    await page.locator('.new-version').waitFor();
    await turnedIn(page);
    const stands = await standing();
    for (const focus of ['card/add', 'stock', 'page', 'looks']) {
      // a page button is as wide as the number on it
      check(stood[focus] && stands[focus] && stood[focus].every(
        (each, index) => Math.abs(each - stands[focus][index]) <= 3),
            `the notice moves ${focus}: ${stood[focus]} to ${stands[focus]}`);
    }
    const [x, y, width, height] = stood['card/add'];
    await page.touchscreen.tap(x + width / 2, y + height / 2);
    await page.locator('.rule-card.open[data-card="0"]').waitFor();
    await press('rule/remove');
    await until(async () => await page.locator('.rule-card').count() === 0,
                'the card taken out again');
    await fits('the notice over the foot');
    for (const rule of second.rules) await card(rule, vocabulary);
    await putAway();
    // the army has another version of it by now
    await until(async () => (await typesOf()).some((type) => (
      type.family === 'Post' && type.rules.length === second.rules.length
        && type.used_in.includes('command-2'))), 'the orders kept');
    await fits('the second level');
    await press('fight');
    const how = await skipped(page);
    check(['You win', 'You lose', 'Draw', 'Stalemate'].includes(how),
          `the second is not fought: ${how}`);
    return;
  }

  if (part === 'card') {
    await openLevel(page, base, 'command-8');
    await shown('Post');
    await putAway();
    const before = await page.locator('.rule-card').count();
    await press('card/add');
    // the notice takes room, and what is beneath it goes over to other pages
    await page.locator('.new-version').waitFor({ state: 'attached' });
    await press('tray/always');
    await press('tray/order');
    // it is first for a squad that is there, and is no code to type
    const open = page.locator('.rule-card.open');
    check((await sentences(page))[0]
      === 'always, order the Lance squad to take their flag',
          `it begins as "${(await sentences(page))[0]}"`);
    await fits('a card with an order');
    await press('rule/do/squad/everyone');
    await until(async () => (await sentences(page))[0]
      === 'always, order everyone to take their flag', 'everyone');
    await press('rule/do/squad/Lance');
    await press('rule/do/order/line');
    await page.locator('.place-board').waitFor({ state: 'attached' });
    // of the enemy a hardcore save knows of a flag, and so does the card
    const theirs = await page.locator('.place-board .theirs').count();
    check((hardcore ? theirs === 1 : theirs > 1) && await page.locator('.place-board .own').count(),
          'the board of the card shows other units than it should');
    check(await page.locator('.place-square.on').count() === 16,
          'a row is not shown whole');
    // sixteen choices of row, and no more
    while (await control('rule/do/row/more')
      .getAttribute('aria-disabled') !== 'true') {
      const was = (await sentences(page))[0];
      await press('rule/do/row/more');
      await until(async () => (await sentences(page))[0] !== was, 'a row on');
    }
    await until(async () => /on row 16$/.test((await sentences(page))[0]),
                'the last row');
    check(await control('rule/do/row/more')
      .getAttribute('aria-disabled') === 'true', 'there is a seventeenth row');
    await press('rule/do/order/goto');
    await page.locator('[data-focus="rule/do/column/more"]')
      .waitFor({ state: 'attached' });
    if (keys) {
      await press('rule/do/column/less');
      await press('rule/do/row/less');
      await press('rule/do/row/less');
    } else {
      await reach('rule/do/row/more');
      const at = page.locator('[data-place="7,14"]');
      if (phone) await at.tap();
      else await at.click();
    }
    await until(async () => (await sentences(page))[0]
      === 'always, order the Lance squad to go to column 7, row 14',
                'the square');
    check(await page.locator('.place-square.on').count() === 1
      && await page.locator('.place-square.on').getAttribute('data-place')
        === '7,14', 'the square is not marked');
    await fits('an order to a square');
    check(await open.locator('.sprite-picture').count() === 1
      && await open.locator('.rule-icon').count() === 3
      && await said(open.locator('.card-half.do .rule-value')) === '7, 14',
          'the card does not show who, what and where');
    await until(async () => (await typesOf()).some((type) => type.rules.some(
      ({ do: act }) => act.id === 'order' && act.value === 'goto'
        && act.squad === 'Lance' && `${act.place}` === '7,14')), 'it kept');

    // --- a condition about a squad
    await press('rule/when');
    await press('tray/fewer_left');
    await press('rule/when/more');
    await until(async () => /^when the Lance squad has fewer than 2 left, /
      .test((await sentences(page))[0]), 'the condition');
    check(await control('rule/when/squad/everyone').count() === 0,
          'a question may be asked of everyone');
    await fits('a question about a squad');

    // --- a squad with nobody on the board
    await press('rule/when/squad/Moth');
    await until(async () => await page.locator('.squad-gone').count() === 1,
                'saying that it is gone');
    check(/No Moth is on the board, so this is never so/.test(
      await page.locator('.squad-gone').textContent())
      && await said(open.locator('.gone-word')) === 'gone'
      && /; no Moth is on the board$/.test(await open.getAttribute(
        'aria-label')), 'a squad that is not here is not said to be gone');
    await fits('a squad that is gone');
    await putAway();
    check(await page.locator('.rule-card').count() === before + 1
      && await page.locator('.rule-card .gone-word').count() === 1,
          'the card beside the others does not say it');
    await fits('the cards');
    check(await control('fight').isEnabled(), 'it cannot be fought');

    // --- renamed, it is still who the card is for
    await shown('Lance');
    await press('looks');
    await reach('looks/name');
    await control('looks/name').fill('Spear');
    await press('looks/save');
    await until(async () => (await typesOf()).some((type) => type.rules.some(
      ({ do: act }) => act.squad === 'Spear')), 'the card after the renaming');
    return;
  }

  if (part === 'warned') {
    await openLevel(page, base, 'command-6');
    /** The word on each card that has one, by the card's number. */
    const warned = () => page.locator('.rule-card').evaluateAll(
      (cards) => cards.map((node, at) => {
        const word = node.querySelector('.warn-word');
        return word ? `${at + 1} ${word.textContent}` : null;
      }).filter(Boolean).join(', '));
    const warns = async (what) => {
      let now;
      await until(async () => {
        now = await warned();
        return now === what;
      }, `"${what}" on the cards, last ${now}`);
    };
    /** Open a card that has a warning, read why, and go on with it open. */
    const read = async (at, why) => {
      await press(`card/${at}`);
      const text = page.locator('.card-warning');
      await until(async () => await text.count() === 1
        && why.test(await text.textContent()), `why: ${why}`);
      const spoken = await page.locator('.rule-card.open')
        .getAttribute('aria-label');
      check(why.test(spoken), `a reader is told only "${spoken}"`);
      await fits('a card with a warning');
    };
    await shown('Post');
    await putAway();
    await warns('2 blocked');
    await fits('the cards of a headquarters that stalls');
    // no fight is refused for it, and it stalls
    check(await control('fight').isEnabled(), 'it cannot be fought');
    await read(1, /card 1 always orders the Lance squad first, so this order is never given\. Move this above card 1/i);
    await press('rule/up');
    await putAway();
    // what was hidden behind it: the soldiers report too late
    await warns('1 unheard');
    await read(0, /no Lance reports, so this is never so\. Give the Lance "always, report to headquarters" as its first card/i);
    await putAway();
    await shown('Lance');
    await putAway();
    await warns('2 too late');
    await read(1, /a unit in its place stops at card 1, so headquarters never hears that it is there\. Move this above card 1/i);
    await press('rule/up');
    await putAway();
    await warns('');
    await shown('Post');
    await warns('');
    // nobody left who does as it was told
    await shown('Lance');
    await press('card/1');
    await press('rule/remove');
    await until(async () => await page.locator('.rule-card').count() === 2,
                'obeying taken out');
    await shown('Post');
    await putAway();
    await warns('1 ignored, 2 ignored');
    await read(1, /no Lance does as it was told, so nobody carries this out\. Give the Lance "always, do as I was told"/i);
    await putAway();
    await shown('Lance');
    await card({ when: { id: 'always' }, do: { id: 'obey' } },
               (await kept(page, '/campaign/vocabulary')).vocabulary);
    await putAway();
    await warns('3 blocked');
    await read(2, /card 2 always ends the turn first, so this is never reached\. Move this above card 2/i);
    await press('rule/up');
    await putAway();
    await warns('');
    await press('fight');
    check(await skipped(page) === 'You win', 'mended, it is not won');

    // the longest card there is, with its ticks beside its warning
    await page.reload();
    await openLevel(page, base, 'command-6');
    await shown('Post');
    await putAway();
    await press('card/0');
    await press('rule/when');
    await press('tray/fewer_left');
    await press('rule/do/order/goto');
    await until(async () => /has fewer than 1 left, .* to go to column/
      .test((await sentences(page))[0]), 'the longest card');
    await putAway();
    await warns('');
    await shown('Lance');
    await press('card/0');
    await press('rule/remove');
    await shown('Post');
    await putAway();
    await warns('1 unheard');
    await press('costs');
    await page.locator('.rule-ticks').first().waitFor({ state: 'attached' });
    await fits('the longest card, with its warning and its ticks');

    // below the same condition with a number that takes in its own, and one
    // that the unit's figures never meet
    await page.reload();
    await openLevel(page, base, 'command-6');
    await shown('Lance');
    const { vocabulary } = await kept(page, '/campaign/vocabulary');
    await putAway();
    for (let left = await page.locator('.rule-card').count(); left;
      left -= 1) {
      await press('card/0');
      await press('rule/remove');
      await until(async () => await page.locator('.rule-card').count()
        === left - 1, 'a card taken out');
      await putAway();
    }
    for (const [id, value, act] of [['turn', 5, 'hold'], ['turn', 9, 'forward'],
      ['energy_below', 2, 'hold']]) {
      await card({ when: { id, value }, do: { id: act } }, vocabulary);
    }
    await putAway();
    await warns('2 blocked, 3 unmet');
    await press('costs');
    await page.locator('.rule-ticks').first().waitFor({ state: 'attached' });
    await fits('a card another blocks, and one that is never met');
    await read(2, /never begins a turn with less than 2 energy, so this is never so\. Ask for below 3 or more/i);
    await putAway();
    await read(1, /card 1 ends the turn first, so this is never reached\. Move this above card 1/i);
    await press('rule/up');
    await putAway();
    await warns('3 unmet');
    // and what is said follows the unit's figures
    await card({ when: { id: 'energy_below', value: 14 }, do: { id: 'hold' } },
               vocabulary);
    await card({ when: { id: 'always' }, do: { id: 'forward' } }, vocabulary);
    await putAway();
    await warns('3 unmet');
    await setTo('energy', 13);
    await warns('3 unmet, 5 blocked');
    await setTo('energy', 14);
    await warns('3 unmet');
    return;
  }

  // --- study
  await openLevel(page, base, 'command-1');
  await press('fight');
  check(await skipped(page) === 'You win', 'it is not won');
  await press('study');
  await page.locator('.scrubber').waitFor();
  await page.keyboard.press('Home');
  await page.locator('.turn-now', { hasText: /^Turn 1$/ }).waitFor();
  const turn = async (number) => {
    for (;;) {
      const now = Number(/\d+/.exec(await page.locator('.turn-now')
        .innerText())[0]);
      if (now >= number) return;
      await press('study/next');
      await page.locator('.turn-now', { hasText: `Turn ${now + 1}` })
        .waitFor();
    }
  };
  const told = page.locator('.told');
  await turn(2);
  await square(7, 15);
  await until(async () => /This turn it ordered the Lance squad to take their flag/
    .test(await told.textContent().catch(() => '')), 'the order sent');
  await turn(3);
  // where the record has a soldier on that turn, once it is drawn there
  const { turn: { units } } = await kept(
    page, '/campaign/steps/command-1/fights/latest/turns/3');
  const soldier = units.find((unit) => unit.type === 'Lance');
  const lance = [soldier.x, soldier.y];
  if (phone && await control('flip').innerText() === 'BOARD') {
    await press('flip');
  }
  await page.locator(`.board .unit.mine[data-x="${lance[0]}"]`
    + `[data-y="${lance[1]}"]`).waitFor();
  await square(...lance);
  await until(async () => /^Ordered to take their flag on turn 2 by Post 1/
    .test((await told.textContent().catch(() => '')).trim()), 'the order heard');
  check(await told.locator('.rule-icon').count() === 1, 'it has no picture');
  await fits('a unit under orders');
});
