// Workshop from its beginning, through the interface alone.
//
// A player with no army wins each level in turn with the army that is
// the level's proof: every type made from a sprite, its statistics pressed,
// its cards built from the tray and its units placed on the board. Each is won
// with three stars, and what is pressed after it is the next level. With
// `keys` nothing is done with a pointer, and on a `phone` the screen has two
// sides and pages.
//
// `freeplay` is one level of Freeplay: it is gone to, has no stars, and the map
// comes after it.
//
// What is redesigned on a level is a version of its own there, so that every
// level fought again at the end goes turn for turn as it was won.

const { walk, check, said, signIn, tabTo } = require('./walk.cjs');
const { army, formation, hand, kept, misfits, openLevel, same, skipped,
        turnedIn, until } = require('./level.cjs');

walk(async (page, { base, username, password, levels, sprites, keys,
                    phone, on, freeplay, shots }) => {
  if (keys) {
    await page.goto(`${base}/`);
    await tabTo(page, page.getByLabel('Username'), 'the username');
    await page.keyboard.type(username);
    await page.keyboard.press('Tab');
    await page.keyboard.type(password);
    await page.keyboard.press('Enter');
  } else await signIn(page, base, username, password);
  const { press, reach, putAway, square, design, card,
          control } = hand(page, keys, phone === 'finger');
  await press('save/1');
  if (freeplay) {
    await page.locator('.level-main, .map').first().waitFor();
    await openLevel(page, base, levels[0].step);
  }
  const picture = async (what, step) => {
    if (shots) await page.screenshot({ path: `${shots}/${step}-${what}.png` });
  };

  const fits = async (what) => {
    if (!phone) return;
    await turnedIn(page);
    const wrong = await page.evaluate(misfits);
    check(!wrong.length, `${what}: ${wrong.slice(0, 6).join('; ')}`);
  };
  /** A fight as it was kept: how it ended, its score and its every turn. */
  const fought = async (step) => {
    const { fight } = await kept(page, `/campaign/steps/${step}/fights/latest`);
    const turns = [];
    for (const turn of fight.turns) {
      turns.push(await kept(page,
                            `/campaign/steps/${step}/fights/latest/turns/${turn}`));
    }
    return { result: fight.result, score: fight.score, turns };
  };
  const wins = {};
  // what this army calls each of the proofs' types: a name that a type kept
  // for an earlier level still has is not free
  const called = {};
  for (const level of levels) {
    const calledNow = (rules) => rules.map((rule) => Object.fromEntries(
      Object.entries(rule).map(([side, part]) => [side, part.squad
        ? { ...part, squad: called[part.squad] || part.squad } : part])));
    await page.locator('.level-top h1', { hasText: `Level ${level.number}` })
      .waitFor();
    await page.locator('.level-main').waitFor();
    await fits('arriving');
    if (await control('icons/away').count()) await press('icons/away');
    const { vocabulary } = await kept(page, '/campaign/vocabulary');
    const held = async () => (await army(page)).types.filter(
      (type) => !type.removed);
    // the version this level uses, or else the last one made
    const mine = async (name) => {
      const versions = (await held()).filter(
        (each) => each.family === (called[name] || name));
      return versions.find((each) => each.used_in.includes(String(level.step)))
        || versions.pop();
    };
    const open = async (name) => {
      await putAway();
      const tab = page.getByRole('button', { name, exact: true });
      // on the board's side of a phone it is chosen beneath the board
      if (await control(`place/${name}`).isVisible()) {
        await press(`place/${name}`);
      } else if (keys) {
        await tabTo(page, tab, `the tab of ${name}`);
        await page.keyboard.press('Enter');
      } else await tab.click();
      await page.locator('.type-name .name', { hasText: name })
        .waitFor({ state: 'attached' });
    };

    // --- the types this level's army has none of make way
    const wanted = level.types.map((type) => called[type.name] || type.name);
    for (const family of new Set((await held()).map((each) => each.family))) {
      if (wanted.includes(family)) continue;
      const type = (await held()).filter((each) => each.family === family)
        .pop();
      const shown = await page.locator('.tabs .tab[aria-pressed]')
        .evaluateAll((tabs) => tabs.map((tab) => tab.title));
      await open(shown.find((name) => name === family
        || name.startsWith(`${family}-`)) || type.name);
      await press('looks');
      await press('remove');
      await press('remove/confirm');
      await until(async () => !(await held()).some(
        (each) => each.family === family), `${family} removed`);
    }
    for (const written of level.types) {
      const type = { ...written, rules: calledNow(written.rules) };
      await putAway();
      let now = await mine(type.name);
      if (!now) {
        const names = (await army(page)).types.map((each) => each.family);
        const name = names.includes(type.name) ? `${type.name}${level.number}`
          : type.name;
        called[type.name] = name;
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
          await page.keyboard.type(name);
          await page.keyboard.press('Enter');
        } else {
          await control('looks/name').fill(name);
          await press('looks/save');
        }
        await page.locator('.over-head .name', { hasText: name })
          .waitFor();
        await putAway();
      } else await open(now.name);
      if (!same(now.rules, type.rules)) {
        for (let left = await page.locator('.rule-card').count(); left > 0;
          left -= 1) {
          if (keys) {
            await reach('card/0');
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
        const kept_ = await mine(type.name);
        return ['attack', 'health', 'energy', 'compute'].every(
          (statistic) => kept_[statistic] === type[statistic])
          && same(kept_.rules, type.rules);
      }, `${type.name} kept as it was designed`);
    }

    // --- its units, where the proof has them
    const standing = async () => (await formation(page, level.step)).units;
    for (const unit of await standing()) {
      await page.locator(`.board .unit.mine[data-x="${unit.x}"]`
        + `[data-y="${unit.y}"]`).waitFor({ state: 'attached' });
      await square(unit.x, unit.y);
      if (keys) await page.keyboard.press('Delete');
      else await press('unit/back');
      await until(async () => !(await standing()).some(
        (each) => each.name === unit.name), `${unit.name} taken back`);
    }
    for (const unit of level.units) {
      const { name } = await mine(unit.type);
      if (!(await page.locator('.type-name .name').allTextContents())
        .includes(name)) await open(name);
      await square(unit.x, unit.y);
      await until(async () => (await standing()).some(
        (each) => each.x === unit.x && each.y === unit.y),
                  `a ${unit.type} at (${unit.x}, ${unit.y})`);
    }
    // once it is drawn there, as somebody looking would wait for
    await page.locator(`.board .unit.mine[data-x="${level.flag.x}"]`
      + `[data-y="${level.flag.y}"]`).waitFor({ state: 'attached' });
    await square(level.flag.x, level.flag.y);
    await page.locator('.line.picked').waitFor();
    if (keys) await page.keyboard.press('f');
    else if (await control('unit/flag').count()) await press('unit/flag');
    await until(async () => (await standing()).some((each) => each.flag
      && each.x === level.flag.x && each.y === level.flag.y), 'the flag given');

    // --- and the fight, won with all three stars
    await until(async () => !(await control('fight').isDisabled()),
                'the fight being offered');
    await picture('army', level.step);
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
    await picture('won', level.step);
    if (!freeplay) check(await page.locator('.earned .met').count() === 3,
          `level ${level.step} was won with ${
            await said(page.locator('.earned'))}`);
    await fits('the end of a fight won');
    if (!keys && !phone) wins[level.step] = await fought(level.step);
    if (keys || phone) {
      // through it once more, turn by turn, and out again
      await press('study');
      await page.locator('.scrubber').waitFor();
      for (let back = 0; back < 2; back += 1) {
        if (keys) await page.keyboard.press('ArrowLeft');
        else await press('study/back');
      }
      await reach('study/c');
      await press('try');
      await control('fight').waitFor();
      await press('map');
      await page.locator('.map').waitFor();
    } else await page.keyboard.press('Enter');
  }
  if (!keys && !phone) {
    // after the last, the next chapter or the map at what is left, unless
    // there are more of its own to go on to
    const { arrive } = (await kept(page, '/campaign')).campaign;
    if (arrive) {
      await page.locator('.level-main').waitFor();
      check(page.url().endsWith(`/level/${arrive}`)
        && /^command/.test(arrive), `after the last comes ${page.url()}`);
      await openLevel(page, base, arrive);
      await press('map');
    } else {
      check(!on, 'there is no level to go on to');
      await page.locator('.map[aria-label="Freeplay"]').waitFor();
    }
    const chapter = freeplay ? 'Freeplay' : /^command/.test(levels[0].step) ? 'Command' : 'Workshop';
    await press(`chapter/${chapter.toLowerCase()}`);
    await page.locator(`.map[aria-label="${chapter}"]`).waitFor();
    if (freeplay) {
      const place = page.locator(`.place[data-level="${levels[0].step}"]`);
      await until(async () => (await said(place)).endsWith('WON'),
                  'the map saying it is won');
    } else check(await page.getByRole('img', { name: '3 of 3 stars' }).count()
      === levels.length, 'the map has not every star');
    // and every level again, with nothing changed on it since
    const { types } = await army(page);
    check(levels.length === 1 || types.some((type) => type.version > 1),
          'no version was made');
    for (const { step } of levels) {
      await openLevel(page, base, step);
      await press('fight');
      const verdict = await skipped(page);
      check(verdict === 'You win', `level ${step} fought again: ${verdict}`);
      check(same(await fought(step), wins[step]),
            `level ${step} fought again was another fight`);
    }
  }
});
