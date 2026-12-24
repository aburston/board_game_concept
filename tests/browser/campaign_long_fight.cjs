// The longest fight there is, and the notice that it is being fought.
//
// An account that has won the first seven steps, with step eight's
// reference army arranged, fights step eight: from the moment it asks until
// the result is shown, the screen says the fight is being fought or, once
// it is answered and while its replay is read, how it ended - looked at
// every few milliseconds, there is never a moment with neither - and offers
// no second fight while it waits.

const { walk, check, signIn, said } = require('./walk.cjs');

walk(async (page, { base, username, password }) => {
  await signIn(page, base, username, password);
  await page.goto(`${base}/#/campaign/step/8`);
  await page.locator('.fight-button').waitFor();
  const waiting = page.locator('.being-fought');
  const result = page.locator('.fight-result');
  const started = Date.now();
  await page.locator('.fight-button').click();
  await waiting.waitFor();
  check((await said(waiting)).startsWith('The fight is being fought'),
        `while it is fought the screen says "${await said(waiting)}"`);
  const ended = page.locator('.fight-ended');
  let looks = 0;
  for (;;) {
    const [notice, over, answered, offered] = await Promise.all([
      waiting.count(), ended.count(), result.count(),
      page.locator('.fight-button').count()]);
    if (answered) break;
    check(notice + over === 1, `${Date.now() - started} ms after asking, `
          + 'the screen neither says the fight is being fought nor shows '
          + 'how it ended');
    check(offered === 0, 'a second fight is offered while one is fought');
    looks += 1;
    check(Date.now() - started < 170000, 'the fight was never answered');
    await new Promise((wake) => setTimeout(wake, 20));
  }
  check(looks > 0, 'the fight was answered before the screen was looked at');
  const words = await said(result.locator('.result-words'));
  check(/^You won, in \d+ turns\.$/.test(words),
        `step eight's reference army reads "${words}"`);
  console.log(JSON.stringify({ ms: Date.now() - started, looks }));
});
