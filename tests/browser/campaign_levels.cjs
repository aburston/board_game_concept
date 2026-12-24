// The campaign from its beginning, through the interface alone.
//
// A new player registers and wins each level in turn with the army that is
// the level's proof: every type made from a sprite, its statistics pressed,
// its cards built from the tray and its units placed on the board. Each is won
// with three stars, and what is pressed after it is the next level. With
// `keys` nothing is done with a pointer.

const { walk, check, said, signIn, tabTo } = require('./walk.cjs');
const { army, formation, hand, kept, same, skipped,
        until } = require('./level.cjs');

walk(async (page, { base, username, password, levels, sprites, keys }) => {
  if (levels[0].step === 1) {
    await page.goto(`${base}/`);
    await page.getByRole('button', { name: 'Register instead' }).click();
    await page.getByLabel('New username').fill(username);
    await page.getByLabel('New password (8 or more)').fill(password);
    await page.getByRole('button', { name: 'Register', exact: true }).click();
  } else if (keys) {
    await page.goto(`${base}/`);
    await tabTo(page, page.getByLabel('Username'), 'the username');
    await page.keyboard.type(username);
    await page.keyboard.press('Tab');
    await page.keyboard.type(password);
    await page.keyboard.press('Enter');
  } else await signIn(page, base, username, password);
  const { press, square, design, card, control } = hand(page, keys);

  for (const level of levels) {
    await page.locator('.level-top h1', { hasText: `Level ${level.step}` })
      .waitFor();
    await page.locator('.level-main').waitFor();
    if (await control('icons/away').count()) await press('icons/away');
    const { vocabulary } = await kept(page, '/campaign/vocabulary');
    const held = async () => (await army(page)).types;
    const open = async (name) => {
      const tab = page.getByRole('button', { name, exact: true });
      if (keys) {
        await tabTo(page, tab, `the tab of ${name}`);
        await page.keyboard.press('Enter');
      } else await tab.click();
      await page.locator('.type-name .name', { hasText: name }).waitFor();
    };

    // --- the types this level's army has none of make way
    const wanted = level.types.map((type) => type.name);
    for (const type of await held()) {
      if (wanted.includes(type.name)) continue;
      await open(type.name);
      await press('looks');
      await press('remove');
      await press('remove/confirm');
      await until(async () => !(await held()).some(
        (each) => each.name === type.name), `${type.name} removed`);
    }
    for (const type of level.types) {
      let now = (await held()).find((each) => each.name === type.name);
      if (!now) {
        const taken = (await held()).map((each) => each.sprite);
        const sprite = sprites.find((each) => !taken.includes(each));
        if (await control('tab/add').count()
            && !(await page.locator('.sprite-choice').count())) {
          await press('tab/add');
        }
        await press(`sprite/${sprite}`);
        now = await until(async () => (await held()).find(
          (each) => each.sprite === sprite), `a type of ${sprite}`);
        await page.locator('.type-name .name', { hasText: now.name }).waitFor();
        await press('looks');
        if (keys) {
          await tabTo(page, control('looks/name'), 'the name');
          await page.keyboard.press('Control+A');
          await page.keyboard.type(type.name);
          await page.keyboard.press('Enter');
        } else {
          await control('looks/name').fill(type.name);
          await press('looks/save');
        }
        await page.locator('.type-name .name', { hasText: type.name })
          .waitFor();
        await press('looks');
      } else await open(type.name);
      if (!same(now.rules, type.rules)) {
        for (let left = await page.locator('.rule-card').count(); left > 0;
          left -= 1) {
          if (keys) {
            await tabTo(page, control('card/0'), 'the first card');
            await page.keyboard.press('Delete');
          } else {
            await press('card/0');
            await press('rule/remove');
          }
          await until(async () => await page.locator('.rule-card').count()
            === left - 1, 'a card taken out');
        }
      }
      await design(type);
      if (!same(now.rules, type.rules)) {
        for (const rule of type.rules) await card(rule, vocabulary);
      }
      await until(async () => {
        const [kept_] = (await held()).filter(
          (each) => each.name === type.name);
        return ['attack', 'health', 'energy', 'compute'].every(
          (statistic) => kept_[statistic] === type[statistic])
          && same(kept_.rules, type.rules);
      }, `${type.name} kept as it was designed`);
    }

    // --- its units, where the proof has them
    const standing = async () => (await formation(page, level.step)).units;
    for (const unit of await standing()) {
      await page.locator(`.board .unit.mine[data-x="${unit.x}"]`
        + `[data-y="${unit.y}"]`).waitFor();
      await square(unit.x, unit.y);
      if (keys) await page.keyboard.press('Delete');
      else await press('unit/back');
      await until(async () => !(await standing()).some(
        (each) => each.name === unit.name), `${unit.name} taken back`);
    }
    for (const unit of level.units) {
      if (!(await page.locator('.type-name .name', { hasText: unit.type })
        .count())) await open(unit.type);
      await square(unit.x, unit.y);
      await until(async () => (await standing()).some(
        (each) => each.x === unit.x && each.y === unit.y),
                  `a ${unit.type} at (${unit.x}, ${unit.y})`);
    }
    // once it is drawn there, as somebody looking would wait for
    await page.locator(`.board .unit.mine[data-x="${level.flag.x}"]`
      + `[data-y="${level.flag.y}"]`).waitFor();
    await square(level.flag.x, level.flag.y);
    await page.locator('.line.picked').waitFor();
    if (keys) await page.keyboard.press('f');
    else if (await control('unit/flag').count()) await press('unit/flag');
    await until(async () => (await standing()).some((each) => each.flag
      && each.x === level.flag.x && each.y === level.flag.y), 'the flag given');

    // --- and the fight, won with all three stars
    await until(async () => !(await control('fight').isDisabled()),
                'the fight being offered');
    await press('fight');
    let verdict;
    if (keys) {
      await page.locator('.turn-now', { hasText: 'Turn' })
        .waitFor({ timeout: 170000 });
      await page.keyboard.press('Enter');
      await page.locator('.result').waitFor();
      verdict = await said(page.locator('.verdict .said'));
    } else verdict = await skipped(page);
    check(verdict === 'You win', `level ${level.step}: ${verdict}, ${
      await said(page.locator('.result .why'))}`);
    check(await page.locator('.earned .met').count() === 3,
          `level ${level.step} was won with ${
            await said(page.locator('.earned'))}`);
    if (keys) {
      // through it once more, turn by turn, and out again
      await press('study');
      await page.locator('.scrubber').waitFor();
      await page.keyboard.press('ArrowLeft');
      await page.keyboard.press('ArrowLeft');
      await page.locator('.rule-card').first().waitFor();
      await press('try');
      await control('fight').waitFor();
      await press('map');
      await page.locator('.map').waitFor();
    } else await page.keyboard.press('Enter');
  }
  if (!keys) {
    // after the last, the map
    await page.locator('.map-screen .doctrines').waitFor();
    check(await page.getByRole('img', { name: '3 of 3 stars' }).count()
      === levels.length, 'the map has not every star');
  }
});
