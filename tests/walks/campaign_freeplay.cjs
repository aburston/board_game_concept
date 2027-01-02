// What follows a level of Freeplay is the map, at Freeplay, where it is won
// and has no stars; and nothing is locked or opened by it.

const { walk, check, said, signIn } = require('./walk.cjs');
const { hand, openLevel, skipped, until } = require('./level.cjs');

walk(async (page, { base, username, password, level }) => {
  await signIn(page, base, username, password);
  await openLevel(page, base, level.key);
  check((await said(page.locator('.level-chapter'))) === 'Freeplay'
    && (await said(page.locator('.level-top h1'))) === `Level ${level.number}`,
        'a level of Freeplay is not named as one');
  check(await page.locator('.level-top .stars').count() === 0, 'it has stars');
  const { press, control } = hand(page);
  await press('fight');
  check(await skipped(page) === 'You win', `${level.name} is not won`);
  check(await page.locator('.earned').count() === 0, 'its result has stars');
  check((await said(control('onward'))).startsWith('TO THE MAP'),
        `after it comes ${await said(control('onward'))}`);
  await press('onward');
  await page.locator('.map[aria-label="Freeplay"]').waitFor();
  const place = page.locator(`.place[data-level="${level.key}"]`);
  // the map is drawn from what is known, and then from what is read
  await until(async () => (await said(place)).endsWith('WON'),
              'the map saying it is won');
  check(await page.locator('.place a').count() === 8,
        'it does not lead to the first half of Freeplay');
});
