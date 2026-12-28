// Every button of every screen has an icon and its words.
//
// Each screen that is not a level of the campaign, whose own walks look at
// theirs, is come to as somebody would: signing in, the lobby, the armoury, a
// replay, the saves, settings, the administrator's setup, and a level of
// Hacker. Play becomes pause in its icon and in its word, the settings say
// what they are where there is room, and a button made without an icon is
// refused.

const { walk, check, dressed, said, settingsShut,
        signIn } = require('./walk.cjs');
const { until } = require('./level.cjs');

walk(async (page, { base, username, password, size, seat, shots }) => {
  const [width, height] = size;
  await page.setViewportSize({ width, height });
  let shot = 0;
  const look = async (what) => {
    await dressed(page, `${what} at ${width} by ${height}`);
    check(await page.evaluate(() => document.documentElement.scrollWidth
      <= window.innerWidth), `${what} scrolls sideways at ${width}`);
    if (shots) {
      shot += 1;
      await page.screenshot({ fullPage: true,
        path: `${shots}/buttons-${width}-${shot}-${what.replace(/\W/g, '-')}.png` });
    }
  };
  const go = async (hash, wait) => {
    await page.goto(`${base}/${hash}`);
    await page.locator(wait).first().waitFor();
  };

  await go('', 'form');
  await look('signing in');
  // the page makes no button without an icon, or without words
  const refused = await page.evaluate(async () => {
    const { button, submit, linkButton } = await import('/static/app.js');
    const nothing = () => {};
    return [() => button('no-such', 'Go', nothing), () => button(null, 'Go', nothing),
            () => button('next', '', nothing), () => submit(null, 'Go'),
            () => linkButton('next', null, '#/lobby'),
            () => button(null, 'Go', nothing, { bare: 'haste' })]
      .map((make) => { try { make(); return false; } catch { return true; } });
  });
  check(refused.every(Boolean), `of bad buttons were refused ${refused}`);
  await page.getByRole('button', { name: 'Register instead' }).click();
  await look('registering');

  // --- a player
  await signIn(page, base, username, password);
  await go('#/lobby', '.campaign-entry');
  await look('the lobby');
  const gear = page.locator('.settings-button:visible');
  check(/^settings, sound is /.test(await gear.getAttribute('aria-label')),
        'the settings button has lost its name');
  check(/Settings/.test(await gear.innerText()) === (width >= 900),
        `at ${width} the settings button says "${await gear.innerText()}"`);
  await go('#/saves', '[data-focus="save/1"]');
  await look('the saves');
  await page.locator('[data-focus="save/1/clear"]').click();
  await page.locator('[data-focus="save/keep"]').waitFor();
  await look('a save about to be cleared');
  await page.locator('[data-focus="save/keep"]').click();
  await go('#/campaign', '.place:visible');
  await look('the map');
  await gear.click();
  await page.locator('[data-focus="settings/clear"]').waitFor();
  await look('settings');
  const sound = page.locator('.sound-switch');
  const switched = async () => [await said(sound), await sound
    .locator('.button-icon').getAttribute('data-icon')];
  const [on, off] = [await switched(), (await sound.click(), await switched())];
  check(on[0] !== off[0] && on[1] !== off[1],
        `the sound switch was ${on} and is ${off}`);
  await sound.click();
  await page.keyboard.press('Escape');
  await settingsShut(page);

  // --- the armoury, and what a seat sees of a game
  await go(`#/setup/open/${seat}`, '#program-text');
  await look('the armoury');
  // every sprite is there to choose, and the keyboard goes round to the last
  const picks = page.locator('.sprite-picker input');
  check(await picks.count() >= 65, `${await picks.count()} sprites are offered`);
  await picks.first().focus();
  await page.keyboard.press('ArrowLeft');
  check(await picks.last().isChecked(), 'the last sprite cannot be reached');
  await go(`#/play/open/${seat}`, '.primary-link');
  await look('a game not begun');
  await go(`#/play/stock/${seat}`, '.turn-label');
  await look('a replay');
  const play = page.locator('.control.primary');
  const playing = async () => [await said(play), await play
    .locator('.button-icon').getAttribute('data-icon')].join();
  await page.keyboard.press('Home');
  check(await playing() === 'play,play', `play is ${await playing()}`);
  await play.click();
  await until(async () => await playing() === 'pause,pause',
              'play to become pause');
  await look('a replay that is played');
  await play.click();
  await until(async () => await playing() === 'play,play', 'pause to become play');
  const row = await page.locator('.replay-buttons').boundingBox();
  check(row.x >= 0 && row.x + row.width <= width, 'the controls are cut off');
  await page.keyboard.press('End');
  await page.locator('.board .unit.mine').first().click();
  await page.locator('.bubble-close').first().waitFor();
  await look('a unit asked about');

  // --- a level of Hacker
  await go('#/campaign/level/hacker-1', '.level-main');
  const away = page.getByRole('button', { name: 'GOT IT' });
  if (await away.count()) await away.click();
  if (width < 900) await page.locator('[data-focus="flip"]').click();
  await page.locator('[data-focus="code/costs"]').waitFor();
  await look('a level of Hacker');
  await page.locator('[data-focus="numbers"]').click();
  await page.locator('.put-away').waitFor();
  await look('the figures of a type');
  await page.evaluate(() => fetch('/sessions/current', { method: 'DELETE' }));

  // --- the administrator, who has a password to change first
  await page.context().clearCookies();
  await page.evaluate(() => { localStorage.clear(); sessionStorage.clear(); });
  await signIn(page, base, 'admin', 'admin');
  await page.getByLabel('Current password').waitFor();
  await look('a password to change');
  await page.getByLabel('Current password').fill('admin');
  await page.getByLabel('New password').fill(password);
  await page.getByRole('button', { name: 'Change it' }).click();
  await page.getByRole('button', { name: 'Create' }).waitFor();
  await look('the lobby of the administrator');
  await go('#/setup/bare/0', 'form');
  await page.getByRole('button', { name: /^(Set|Resize) board$/ }).click();
  await page.getByRole('button', { name: 'Resize board' }).waitFor();
  await page.getByRole('button', { name: 'Add seat' }).click();
  await page.getByRole('button', { name: 'remove' }).waitFor();
  await look('a game being set up');
});
