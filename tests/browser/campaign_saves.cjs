// The saves and settings: choosing a save on opening the game, leaving it for
// another, clearing one, and what settings does to the screen beneath it.

const { walk, check, focused, signIn, signOut, said, tabTo,
        settingsShut } = require('./walk.cjs');
const { until, hand, kept, openLevel, skipped } = require('./level.cjs');

walk(async (page, args) => {
  const { base, username, password, part, keys } = args;
  const at = (hash) => until(
    () => new URL(page.url()).hash === hash, `the address ${hash}`);
  const control = (focus) => page.locator(`[data-focus="${focus}"]:visible`);
  const press = async (focus) => {
    if (args.phone === 'finger') return control(focus).tap();
    if (!keys) return control(focus).click();
    await tabTo(page, control(focus), focus);
    return page.keyboard.press('Enter');
  };
  const row = (number) => said(page.locator(`[data-save="${number}"]`));
  const settings = page.locator('#settings');
  const told = () => page.locator('#told').textContent();
  const open = async () => { await press('settings'); await settings.waitFor(); };
  const shut = () => settingsShut(page);
  const win = async (key) => {
    await page.locator('.level-main').waitFor();
    await at(`#/campaign/level/${key}`);
    await press('fight');
    const end = await skipped(page);
    check(/you win/i.test(end), `${key} ended "${end}"`);
  };
  const none = async (what) => {
    check(await page.locator('.to-lobby, a[href="#/lobby"]').count() === 0
      && !/multiplayer/i.test(await page.locator('body').innerText()),
          `${what} leads to multiplayer`);
    if (part === 'alone') {
      check(await control('sign-out').count() === 0
        && !(await page.locator('body').innerText()).includes(username),
            `${what} names the one player, or offers to sign out`);
    }
  };

  await signIn(page, base, username, password);

  if (part === 'choosing') {
    await at('#/saves');
    await control('save/1').waitFor();
    check(await focused(page) === 'save/1', 'the save last played has not the keyboard');
    for (const number of [1, 2, 3]) {
      check(/Empty NEW GAME/i.test(await row(number)),
            `a new player's save ${number} says "${await row(number)}"`);
    }
    await press('save/2');
    await win('basics-1');
    // out of it, and into another
    await press('map');
    await at('#/campaign');
    check((await said(control('saves'))).includes('THIS IS SAVE 2'),
          `the map says "${await said(control('saves'))}"`);
    await press('saves');
    await control('save/2').waitFor();
    check(/LAST PLAYED/.test(await row(2)) && /Basics, level 2/.test(await row(2))
      && /★ 2\/20/.test(await row(2)), `save 2 says "${await row(2)}"`);
    check(/Empty/.test(await row(1)), 'save 1 is not empty');
    check((await control('save/2').getAttribute('aria-label'))
      .startsWith('Play save 2: Basics, level 2, 2 of '), 'a reader is not told of it');
    await press('save/1');
    await at('#/campaign/level/basics-1');
    await page.reload();
    await page.locator('.level-main').waitFor();
    await at('#/campaign/level/basics-1');
    // by way of settings, with a change that is not kept yet
    const at7 = (await kept(page, '/campaign/steps/basics-1/formation'))
      .formation.units[0];
    const slow = async (route) => {
      await new Promise((go) => { setTimeout(go, 500); });
      await route.continue();
    };
    await page.route('**/formation/units/**', slow);
    await hand(page, false, args.phone === 'finger').square(at7.x, at7.y);
    await hand(page, false, args.phone === 'finger').square(at7.x, 13);
    await open();
    await press('settings/saves');
    await shut();
    await press('save/2');
    await at('#/campaign/level/basics-2');
    await page.unroute('**/formation/units/**', slow);
    // the back button leads to where a save was chosen
    await page.goBack();
    await at('#/saves');
    await press('save/1');
    await at('#/campaign/level/basics-1');
    const now = (await kept(page, '/campaign/steps/basics-1/formation'))
      .formation.units[0];
    check(now.y === 13, `the change was not kept in its own save: ${now.y}`);
    return;
  }

  if (part === 'clearing') {
    await open();
    check(!/save/i.test(await said(settings)),
          'settings speaks of a save before one is chosen');
    await settings.locator('input[name="music"]').fill('15');
    await page.keyboard.press('Escape');
    await shut();
    // thought better of, and then not
    check(/Workshop, level 1/.test(await row(1)), `save 1 says "${await row(1)}"`);
    await press('save/1/clear');
    const asked = await said(page.locator('.save-question'));
    check(/Clear save 1\? Workshop, level 1 and 0 stars will be lost for good/
      .test(asked), `it asks "${asked}"`);
    check(await focused(page) === 'save/keep', 'the keyboard is not on KEEP');
    await press('save/keep');
    check(await focused(page) === 'save/1/clear', 'the keyboard was lost');
    check(/Workshop, level 1/.test(await row(1)), 'it was cleared all the same');
    await press('save/2');
    await win('basics-1');
    await press('map');
    await press('saves');
    await press('save/1/clear');
    await press('save/clear');
    await until(async () => /Empty/.test(await row(1)), 'save 1 empty');
    check(await told() === 'Save 1 is cleared.', `a reader is told ${await told()}`);
    check(await focused(page) === 'save/1', 'the keyboard was lost by clearing');
    check(/Basics, level 2/.test(await row(2)), 'the other save changed');
    // the one being played, from settings
    await press('save/2');
    await at('#/campaign/level/basics-2');
    // the button there was is replaced as the level comes
    await page.locator('.level-main').waitFor();
    await open();
    await settings.locator('.save-says').waitFor();
    check(/Save 2 Basics, level 2/.test(await said(settings)),
          `settings says "${await said(settings)}"`);
    await press('settings/clear');
    check(await focused(page) === 'save/keep', 'the keyboard is not on KEEP');
    await press('save/keep');
    check(await focused(page) === 'settings/clear', 'the keyboard was lost');
    await press('settings/clear');
    await press('save/clear');
    await shut();
    await at('#/campaign/level/basics-1');
    await page.locator('.level-main').waitFor();
    check((await told()).startsWith('Save 2 is cleared'), 'a reader is not told');
    const { campaign } = await kept(page, '/campaign');
    check(campaign.arrive === 'basics-1' && campaign.save.number === 2
      && !campaign.basics[0].stars.length, 'it was not begun again');
    await open();
    check(await settings.locator('input[name="music"]').inputValue() === '15',
          'the volume was cleared too');
    return;
  }

  if (part === 'closing') {
    // each way of closing, over each kind of screen, leaves it as it was and
    // leaves going back as it was
    const ways = {
      button: () => settings.locator('.settings-close').click(),
      Escape: () => page.keyboard.press('Escape'),
      back: () => page.goBack(),
    };
    const over = {
      map: ['#/campaign', '.place'],
      lobby: ['#/lobby', '.campaign-reached:has-text("level 1 of Workshop")'],
      replay: [`#/play/stock/${args.seat}`, '.turn-label'],
      level: ['#/campaign/level/1', '.level-main'],
    };
    for (const [name, [hash, there]] of Object.entries(over)) {
      for (const [how, close] of Object.entries(ways)) {
        await page.goto(`${base}/#/saves`);
        await control('save/1').waitFor();
        await page.goto(`${base}/${hash}`);
        await page.locator(there).first().waitFor();
        if (name === 'level') await press('hint');
        const screen = await page.locator('#screen').innerHTML();
        await open();
        await close();
        await shut();
        check(new URL(page.url()).hash === hash, `${how} left the ${name}`);
        const after = await page.locator('#screen').innerHTML();
        check(after === screen,
              `the ${name} was changed by settings, closed by ${how}`);
        check(await focused(page) === 'settings',
              `the keyboard is on ${await focused(page)} after ${how}`);
        await page.goBack();
        await at('#/saves');
      }
    }
    return;
  }

  if (part === 'waiting') {
    // a fight, and a replay, wait for it and take none of its keys
    const drawn = () => page.evaluate(() => {
      const began = window.turns;
      window.turns = [];
      window.turnWas = null;
      if (began) return;
      const look = () => {
        const node = document.querySelector('.turn-now, .turn-label strong');
        const now = node && node.textContent.match(/\d+/);
        if (now && now[0] !== window.turnWas) {
          window.turnWas = now[0];
          window.turns.push({ turn: Number(now[0]), at: performance.now() });
        }
        requestAnimationFrame(look);
      };
      look();
    });
    const waits = async (turn, what) => {
      await until(() => page.evaluate((n) => window.turns.length
        && window.turns[window.turns.length - 1].turn >= n, turn), what, 15000);
      await control('settings').click();
      await settings.waitFor();
      const seen = () => page.evaluate(() => window.turns.length);
      await page.waitForTimeout(100);
      const before = await seen();
      for (const key of [' ', 'ArrowLeft', 'ArrowRight', 'Home', 'End', 'k']) {
        await settings.locator('h1').click();
        await page.keyboard.press(key);
      }
      await page.waitForTimeout(1200);
      check(await seen() === before, `${what} went on behind settings`);
      await page.keyboard.press('Escape');
      await until(async () => await seen() >= before + 3, `${what} going on`);
      const { turns } = await page.evaluate(() => ({ turns: window.turns }));
      turns.forEach((each, index) => check(!index
        || each.turn === turns[index - 1].turn + 1,
        `${what} went ${turns.map((one) => one.turn)}`));
      // on the beat: a whole number of halves of one from the turn before
      const gap = turns[before].at - turns[before - 1].at;
      const off = Math.abs(gap / 250 - Math.round(gap / 250)) * 250;
      check(off < 45, `${what} went on ${Math.round(off)} ms off the beat`);
      check(turns[before + 1].at - turns[before].at > 400, `${what} hurried`);
    };
    await openLevel(page, base, 1);
    await drawn();
    await control('fight').click();
    await waits(5, 'the fight');
    await page.goto(`${base}/#/play/stock/${args.seat}`);
    await page.locator('.turn-label').waitFor();
    await page.keyboard.press('Home');
    await page.locator('.speed').selectOption('2');
    await page.waitForTimeout(300);
    await drawn();
    await page.locator('.replay-buttons .primary').click();
    await waits(8, 'the replay');
    return;
  }

  if (part === 'tabs') {
    await press('save/1');
    await at('#/campaign/level/1');
    await page.locator('.level-main').waitFor();
    const context = await page.context().browser().newContext({
      storageState: await page.context().storageState() });
    const other = await context.newPage();
    const inOther = (focus) => other.locator(`[data-focus="${focus}"]:visible`);
    // the page is loaded once: again, it would take away what was chosen since
    let loads = 0;
    other.on('request', (each) => {
      if (each.url().endsWith('/accounts/current')) loads += 1;
    });
    await other.goto(`${base}/`);
    await inOther('save/2').waitFor();
    check(loads === 1, `the page was loaded ${loads} times on being opened`);
    await inOther('save/2').click();
    await other.locator('.level-main').waitFor();
    const read = () => kept(other, '/campaign');
    const [before, saves] = [await read(), await kept(other, '/campaign/saves')];
    await page.bringToFront();
    await press('fight');
    await page.locator('#say', { hasText: 'Another save is being played' })
      .waitFor();
    await at('#/campaign/level/basics-1');
    await page.locator('.level-main').waitFor();
    check(JSON.stringify([await read(), await kept(other, '/campaign/saves')])
      === JSON.stringify([before, saves]), 'a save was changed from another tab');
    // cleared there, and a unit moved here
    await other.bringToFront();
    await inOther('settings').click();
    await inOther('settings/clear').click();
    await inOther('save/clear').click();
    await other.locator('#settings').waitFor({ state: 'hidden' });
    await other.locator('.level-main').waitFor();
    const fresh = JSON.stringify(await read());
    await page.bringToFront();
    const unit = (await kept(other, '/campaign/steps/basics-1/formation'))
      .formation.units[0];
    await hand(page).square(unit.x, unit.y);
    await hand(page).square(unit.x, 13);
    await page.locator('#say', { hasText: 'Another save is being played' })
      .waitFor();
    await page.locator('.level-main').waitFor();
    check(JSON.stringify(await read()) === fresh, 'the new game was changed');
    // and what is on the screen now can be played
    await win('basics-1');
    // the lobby speaks of the save being played, whichever tab chose it
    // and what the map had asked of the one before, refused after the map was
    // left, takes nobody away from it. What was said of the change before has to
    // be gone first, or it is taken for what is said of this one
    const notice = page.locator('#say', { hasText: 'Another save is being played' });
    await notice.waitFor({ state: 'hidden' });
    const late = async (route) => {
      await new Promise((go) => { setTimeout(go, 700); });
      await route.continue();
    };
    await page.route('**/campaign?save=*', late);
    const refused = page.waitForResponse((each) => each.status() === 409);
    const asked = page.waitForRequest('**/campaign?save=*');
    await press('map');
    await at('#/campaign');
    await asked;
    await other.evaluate(() => fetch('/campaign/saves/1/play', { method: 'POST' }));
    await page.goto(`${base}/#/lobby`);
    await refused;
    // it is said once the lobby has been read again. A request that is lost is
    // given up after 15 seconds and asked again, which is not a failure
    await notice.waitFor({ timeout: 25000 });
    await at('#/lobby');
    await page.locator('.campaign-reached', { hasText: 'level 1 of Workshop' })
      .waitFor({ timeout: 25000 });
    return;
  }

  if (part === 'icons') {
    // what a level unlocks is what it opens with, until it is put away
    const fresh = async (key) => {
      await page.goto(`${base}/#/campaign/level/${key}`);
      await page.reload();
      await page.locator('.level-main').waitFor();
      return page.locator('.new-icons').count();
    };
    // kept by the account alone, as it was before there were saves
    await page.evaluate((names) => localStorage.setItem('board-game/icons-seen',
      JSON.stringify(Object.fromEntries(names.map((each) => [each, ['1']])))),
    [username, args.begunAgain]);
    check(!(await fresh('1')), 'cards seen before the update are shown as new');
    check(await fresh('2'), 'cards never seen are not shown as new');
    await press('icons/away');
    check(!(await fresh('1')) && !(await fresh('2')), 'cards are new twice');
    await signOut(page);
    // a save that was cleared is a campaign that has shown nothing
    await signIn(page, base, args.begunAgain, password);
    check(await fresh('1'), 'a save begun again does not show its cards as new');
    return;
  }

  if (part === 'fits') {
    for (const [width, height] of [[360, 640], [900, 480], [1280, 800],
                                   [640, 360]]) {
      await page.setViewportSize({ width, height });
      await page.goto(`${base}/#/saves`);
      await control('save/1').waitFor();
      const small = height < 480;
      const whole = async (what) => {
        const lost = await page.evaluate((loose) => {
          const box = document.getElementById('settings');
          if (!loose && box.scrollHeight > box.clientHeight + 1) return 'it scrolls';
          if (box.scrollWidth > box.clientWidth + 1) return 'it scrolls sideways';
          const out = [...box.querySelectorAll('button, input, p')]
            .filter((node) => node.getClientRects().length).find((node) => {
              if (loose) node.scrollIntoView();
              const at_ = node.getBoundingClientRect();
              return at_.left < -1 || at_.right > window.innerWidth + 1
                || at_.top < -1 || at_.bottom > window.innerHeight + 1;
            });
          return out && out.textContent;
        }, small);
        check(!lost, `at ${width} by ${height} ${what}: ${lost}`);
      };
      if (args.shots) await page.screenshot({ path: `${args.shots}/saves-${width}.png` });
      check(await page.evaluate(() => document.documentElement.scrollWidth
        <= window.innerWidth), `the saves scroll sideways at ${width}`);
      await page.goto(`${base}/#/campaign/level/1`);
      await page.locator('.level-main').waitFor();
      // the save is told of when it is known, and nothing that may be under a
      // hand by then moves for it
      const late = async (route) => {
        await new Promise((go) => { setTimeout(go, 400); });
        await route.continue();
      };
      await page.route('**/campaign/saves', late);
      await open();
      const volume = settings.locator('input[name="effects"]');
      await settings.getByText('Loading').waitFor();
      const { x: wasX, y: wasY } = await volume.boundingBox();
      await settings.locator('.save-says').waitFor();
      const { x: isX, y: isY } = await volume.boundingBox();
      check(wasX === isX && wasY === isY,
            `at ${width} by ${height} the volume moved by ${isY - wasY}`);
      await page.unroute('**/campaign/saves', late);
      await whole('settings');
      if (args.shots) await page.screenshot({ path: `${args.shots}/settings-${width}.png` });
      await press('settings/clear');
      await whole('the question');
      if (args.shots) await page.screenshot({ path: `${args.shots}/question-${width}.png` });
      await page.keyboard.press('Escape');
      await shut();
    }
    return;
  }

  if (part === 'observer') {
    await at('#/lobby');
    await open();
    check(await settings.locator('input').count() === 2, 'the sound is not there');
    check(!/save/i.test(await said(settings)), 'the observer has a save');
    return;
  }

  if (part === 'unreachable') {
    await press('save/1');
    await page.locator('.level-main').waitFor();
    await page.route('**/campaign/**', (route) => route.abort());
    await open();
    await settings.getByText('cannot be read now').waitFor();
    await settings.locator('input[name="effects"]').fill('35');
    check(JSON.parse(await page.evaluate(() => localStorage.getItem(
      'board-game/sound'))).effects === 0.35, 'the volume cannot be changed');
    return;
  }

  if (part === 'alone') {
    // a server that offers no multiplayer
    await none('where a save is chosen');
    await press('save/1');
    await at('#/campaign');
    for (const chapter of ['basics', 'workshop', 'command', 'freeplay']) {
      await press(`chapter/${chapter}`);
      await none(`the map of ${chapter}`);
    }
    await open();
    await settings.locator('.save-says').waitFor();
    await none('settings');
    await page.keyboard.press('Escape');
    await shut();
    for (const key of args.levels) {
      await openLevel(page, base, key);
      await none(`level ${key}`);
    }
    await openLevel(page, base, 'basics-1');
    await press('fight');
    await skipped(page);
    await none('a result');
    for (const hash of ['#/lobby', '#/setup/stock/1', '#/play/stock/2',
                        '#/nowhere']) {
      await page.goto(`${base}/${hash}`);
      await at('#/saves');
      await page.reload();
      await control('save/1').waitFor();
      await none(hash);
    }
    return;
  }

  check(false, `there is no part called ${part}`);
});
