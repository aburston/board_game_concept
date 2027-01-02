// Basics from registering, through the interface alone, and on into Workshop.
//
// A new player arrives at the first level and wins each of the eight in turn
// with the units it gives, changing nothing but where they stand, which of
// them carry the flag and, from the fifth level, which of them there are. Each
// is won with every star it has, and what is pressed after it is the next: after
// the eighth the first level of Workshop, where a first type is made and wins.
//
// On the way the given units are found to be there to be read and not changed.
// `how` is the hand it is done with: a mouse, a finger on a phone, or the
// keyboard and nothing else.

const { walk, check, said, tabTo } = require('./walk.cjs');
const { formation, hand, kept, misfits, same, sentences, skipped, turnedIn,
        until } = require('./level.cjs');

// everything a type of the army's own is changed with
const CHANGES = ['.stat .step', '.pip', '.sprite-choice', '.card-add', '.grip',
                 '.push:not(span)', '.shop .card-half button', '.listings',
                 'button.card-half',
                 ...['looks', 'tab/add', 'stock', 'costs', 'card/add', 'remove']
                   .map((focus) => `[data-focus="${focus}"]`)].join();

walk(async (page, { base, username, password, levels, first, how }) => {
  const keys = how === 'keys';
  const phone = how === 'finger';
  // a level opens with the keyboard's square where it always begins, and so a
  // hand is made anew for each
  let { press, reach, putAway, square, design, card,
        control } = hand(page, keys, phone);
  const again = () => {
    ({ press, reach, putAway, square, design, card,
       control } = hand(page, keys, phone));
  };
  const type = async (label, text) => {
    if (!keys) return page.getByLabel(label).fill(text);
    await tabTo(page, page.getByLabel(label), label);
    return page.keyboard.type(text);
  };
  const button = async (name) => {
    const node = page.getByRole('button', { name, exact: true });
    if (!keys) return node.click();
    await tabTo(page, node, name);
    return page.keyboard.press('Enter');
  };

  // --- registering
  await page.goto(`${base}/`);
  await button('Register instead');
  await type('New username', username);
  await type('New password (8 or more)', password);
  await button('Register');
  // which save to play is asked first, and the first has the keyboard
  await press('save/1');

  /** Fight, go to the end of it, and say how it ended. */
  const fight = async () => {
    await until(async () => !(await control('fight').isDisabled()),
                'the fight being offered');
    await press('fight');
    if (!keys) return skipped(page);
    await page.locator('.turn-now', { hasText: 'Turn' })
      .waitFor({ timeout: 60000 });
    await page.keyboard.press('Enter');
    await page.locator('.result').waitFor();
    return said(page.locator('.verdict .said'));
  };

  for (const level of levels) {
    const { key, number, exact, stars } = level;
    const what = `level ${number} of Basics`;
    again();
    await until(async () => new URL(page.url()).hash
      === `#/campaign/level/${key}`, `the address of ${what}`);
    await page.locator('.level-main').waitFor();
    await page.locator('.level-top h1', { hasText: `Level ${number}` })
      .waitFor();
    check((await said(page.locator('.level-chapter'))) === 'Basics',
          `${what} does not say its chapter`);
    check((await said(page.locator('.level-bar .line'))) === level.asks,
          `${what} asks "${await said(page.locator('.level-bar .line'))}"`);
    if (phone) {
      await turnedIn(page);
      const wrong = await page.evaluate(misfits);
      check(!wrong.length, `${what}: ${wrong.slice(0, 6).join('; ')}`);
    }

    // --- as many stars as it has targets, there and in the hint
    check(await page.locator('.level-top .stars')
      .getAttribute('aria-label') === `0 of ${stars} stars`
      && await page.locator('.level-top .hollowStar').count() === stars,
          `${what} has not ${stars} stars to win`);
    await press('hint');
    await page.locator('.targets').waitFor({ state: 'attached' });
    check(await page.locator('.targets li').count() === stars,
          `the hint of ${what} has not ${stars} targets`);
    await press('hint/away');

    // --- the units are given: each is read, and nothing changes it
    check(await page.locator(CHANGES).count() === 0,
          `${what} offers a way to change a type`);
    check(await page.locator('.tabs .tab').count() === number,
          `${what} does not give ${number} types`);
    const choose = async (name) => press(await page.locator(
      `.tabs .tab[title="${name}"]`).getAttribute('data-focus'));
    await choose(level.new.name);
    await page.locator('.type-name .name', { hasText: level.new.name })
      .waitFor();
    check(await page.locator(CHANGES).count() === 0,
          `${level.new.name} can be changed`);
    const figures = await page.locator('.statistics .figure').allInnerTexts();
    check(same(figures.map((each) => each.trim()), level.new.figures),
          `${level.new.name} is said to have ${figures}`);
    check(same(await sentences(page), level.new.sentences),
          `the cards of ${level.new.name} read ${await sentences(page)}`);
    if (level.new.sentences.length) {
      const face = page.locator('.rule-card').first();
      if (keys) await tabTo(page, face, 'a card');
      else if (phone) await face.tap();
      else await face.hover();
      check((await said(page.locator('.saying'))) === level.new.sentences[0],
            `pointed at, a card says "${await said(page.locator('.saying'))}"`);
      // a number it asks for is on its face, though nothing is unlocked yet
      check(!/[a-z]_[a-z]/.test(await face.innerText()),
            `a card's face reads ${await face.innerText()}`);
    }
    check(await page.locator('.shop .budget').count() === (exact ? 0 : 1),
          `${what} ${exact ? 'shows a budget' : 'shows no budget'}`);

    const units = async () => (await formation(page, key)).units;
    const placed = async () => (await units()).map(
      ({ name, x, y }) => `${name} ${x} ${y}`).sort().join();
    const before = await placed();
    const free = level.free;
    check(await control('clear').count() === (exact ? 0 : 1),
          `${what} ${exact ? 'can' : 'cannot'} be cleared`);
    if (exact) {
      // nothing is added to it and nothing taken away
      check(await page.locator('.to-place .tab').count() === 0,
            `${what} offers a type to place`);
      await square(free.x, free.y);
      await page.locator('#say', { hasText: 'Choose a unit first' }).waitFor();
      const unit = level.opens[0];
      await square(unit.x, unit.y);
      await page.locator('.line.picked').waitFor();
      check(await control('unit/back').count() === 0,
            `${what} offers to take a unit back`);
      if (keys) {
        await page.keyboard.press('Delete');
        await page.locator('#say', { hasText: 'is fought with' }).waitFor();
      }
      await square(unit.x, unit.y);
      await page.locator('.line.picked').waitFor({ state: 'detached' });
      check(await placed() === before, `${what} was changed: ${await placed()}`);
    } else if (number === 5) {
      // a type is chosen and a free square pressed; and it is taken back
      const left = async () => Number.parseInt(
        await page.locator('.shop .budget strong').textContent(), 10);
      const had = await left();
      await square(free.x, free.y);
      await until(async () => (await units()).length === level.opens.length + 1,
                  `a ${level.new.name} placed`);
      await until(async () => await left() === had - level.new.cost,
                  `the budget of ${had} being less by ${level.new.cost}`);
      await page.locator(`.board .unit.mine[data-x="${free.x}"]`
        + `[data-y="${free.y}"]`).waitFor({ state: 'attached' });
      await square(free.x, free.y);
      await press('unit/back');
      await until(async () => await placed() === before, 'it taken back');
    }

    // --- from what it opens with to what wins it
    const arrange = async () => {
      for (const { unit, to } of level.moves) {
        await square(unit.x, unit.y);
        await page.locator('.line.picked').waitFor();
        await square(to.x, to.y);
        await until(async () => (await units()).some((each) => (
          each.name === unit.name && each.x === to.x && each.y === to.y)),
                    `${unit.name} at (${to.x}, ${to.y})`);
        await page.locator(`.board .unit.mine[data-x="${to.x}"]`
          + `[data-y="${to.y}"]`).waitFor({ state: 'attached' });
      }
      for (const unit of level.back) {
        await square(unit.x, unit.y);
        if (keys) await page.keyboard.press('Delete');
        else await press('unit/back');
        await until(async () => !(await units()).some(
          (each) => each.name === unit.name), `${unit.name} taken back`);
      }
      for (const unit of level.added) {
        if (await control(`place/${unit.type}`).isVisible()) {
          await press(`place/${unit.type}`);
        } else await choose(unit.type);
        await square(unit.x, unit.y);
        await until(async () => (await units()).some(
          (each) => each.type === unit.type && each.x === unit.x),
                    `a ${unit.type} at (${unit.x}, ${unit.y})`);
      }
      if (level.flag) {
        await square(level.flag.x, level.flag.y);
        await page.locator('.line.picked').waitFor();
        if (keys) await page.keyboard.press('f');
        else await press('unit/flag');
        await until(async () => (await units()).some(
          (each) => each.flag && each.name === level.flag.name), 'the flag');
      }
    };
    if (number === 2) {
      // as it opens it is lost: that offers another go and no way on, and the
      // way on by address is shut
      check(await fight() === 'You lose', 'level 2 is not lost as it opens');
      check((await said(control('onward'))) === 'TRY AGAIN',
            'a loss offers something else first');
      await press('onward');
      await control('fight').waitFor();
    }
    await arrange();
    if (number === 3) {
      // put back as it began, and arranged again
      await press('reset');
      await until(async () => await placed() === before, 'the level put back');
      await page.locator('[data-focus="reset"]').waitFor({ state: 'detached' });
      await arrange();
    }
    check(await fight() === 'You win', `${what} is not won`);
    check(await page.locator('.earned li').count() === stars
      && await page.locator('.earned .met').count() === stars,
          `${what} was won with ${await said(page.locator('.earned'))}`);
    if (phone) {
      const wrong = await page.evaluate(misfits);
      check(!wrong.length, `${what} won: ${wrong.slice(0, 6).join('; ')}`);
    }
    if (number === 4) {
      // a kept fight is studied, with its cards read as they ran
      await press('study');
      await page.locator('.scrubber').waitFor();
      // to the first turn anything thinks on
      await page.locator('.scrubber').press('Home');
      await page.locator('.turn-now', { hasText: /^Turn 1$/ }).waitFor();
      await press('study/next');
      await page.locator('.turn-now', { hasText: /^Turn 2$/ }).waitFor();
      await reach('study/c');
      await page.locator('.run .rule-card .did').first().waitFor();
      await press('try');
      await control('fight').waitFor();
      check(await fight() === 'You win', `${what} is not won again`);
    }
    await press('onward');
  }

  // --- and on into Workshop, where a first type is made
  again();
  await until(async () => new URL(page.url()).hash === '#/campaign/level/1',
              'the first level of Workshop');
  await page.locator('.level-chapter', { hasText: 'Workshop' }).waitFor();
  await page.locator('.level-main').waitFor();
  if (await control('icons/away').count()) await press('icons/away');
  const { vocabulary } = await kept(page, '/campaign/vocabulary');
  await press('sprite/crab');
  await page.locator('.type-name .name').waitFor();
  const [wanted] = first.types;
  await design(wanted);
  for (const rule of wanted.rules) await card(rule, vocabulary);
  await putAway();
  const standing = async () => (await formation(page, '1')).units;
  const [unit] = first.units;
  if (!(await standing()).length) {
    await square(unit.x, unit.y);
    await until(async () => (await standing()).length, 'a unit');
    await page.locator('.board .unit.mine').waitFor();
    await square(unit.x, unit.y);
    await press('unit/flag');
  }
  check(await fight() === 'You win', 'the first level of Workshop is not won');
  check(await page.locator('.earned .met').count() === 3,
        'the first level of Workshop is not won with three stars');

  // --- the map says so, with as many stars to a level as it can have
  await press('map');
  await page.locator('.map[aria-label="Workshop"]').waitFor();
  await press('chapter/basics');
  await page.locator('.map[aria-label="Basics"]').waitFor();
  const told = await page.locator('.place .stars')
    .evaluateAll((all) => all.map((each) => each.getAttribute('aria-label')));
  check(same(told, levels.map(({ stars }) => `${stars} of ${stars} stars`)),
        `the map says ${told}`);
});
