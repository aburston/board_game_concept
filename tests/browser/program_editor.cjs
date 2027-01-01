// The armoury's program editor, which the levels of Hacker write in too.
//
// What is typed before a type's stored program has come is kept. A program is
// typed a key at a time, is refused at a line and cannot be sent,
// is mended, and is carried by its type. The machine code stays open and
// follows the text.

const { walk, check, signIn } = require('./walk.cjs');
const { until } = require('./level.cjs');

walk(async (page, { base, username, password, gameno, seat, shots }) => {
  await signIn(page, base, username, password);
  const code = page.locator('#program-text');

  // --- typed before the stored program has come: what was typed stays, and
  // so does the keyboard
  let come;
  const held = new Promise((go) => { come = go; });
  const stored = '**/programs/*';
  await page.route(stored, async (route) => {
    await held;
    await route.continue();
  });
  await page.goto(`${base}/#/setup/${gameno}/${seat}`);
  await code.waitFor();
  await code.click();
  await page.keyboard.type('// mine');
  const answered = page.waitForResponse(stored);
  come();
  await (await answered).finished();
  await page.waitForTimeout(200);
  await page.keyboard.type('!');
  check(await code.inputValue() === '// mine!',
        `the stored program took the place of what was typed: "${
          (await code.inputValue()).slice(0, 40)}"`);
  await page.unroute(stored);

  // --- and where nothing is typed it is put in the editor
  await page.reload();
  await until(async () => /main/.test(await code.inputValue()),
              'the stored program');
  const send = page.getByRole('button', { name: 'Set program' });
  const verdict = page.locator('.code-verdict:not(.stale)');
  const name = await page.locator('#program-type').inputValue();

  await code.click();
  await page.keyboard.press('Control+A');
  await page.keyboard.type('#include <unit.h>\nint main(void) {\nhold()\n}');
  check(await code.inputValue()
    === '#include <unit.h>\nint main(void) {\nhold()\n}',
        'a key was lost while it was typed');
  await until(async () => await verdict.count()
    && /line 3: expected ';'/.test(await verdict.textContent()), 'a refusal');
  check(await page.locator('.code-line.bad .code-at').textContent() === '✖3',
        'the line is not marked');
  check(await send.isDisabled(), 'it can be sent as it is');

  await page.getByText('The machine code', { exact: true }).click();
  await code.focus();
  await code.evaluate((node) => {
    const at = node.value.indexOf('hold()') + 'hold()'.length;
    node.setSelectionRange(at, at);
  });
  await page.keyboard.type(';');
  await until(() => send.isEnabled(), 'it can be sent');
  check(/hold/.test(await page.locator('pre.machine').innerText()),
        'the machine code did not follow the text');
  check(await page.locator('.code-line').nth(2).locator('.code-ticks')
    .textContent() === '1', 'the line has no cost');
  if (shots) await page.screenshot({ path: `${shots}/armoury.png` });
  await send.click();
  await page.getByText(`${name} carries this program.`).waitFor();
  check((await code.inputValue()).includes('hold();'), 'it is not shown');
  await page.reload();
  await until(async () => (await code.inputValue().catch(() => ''))
    .includes('hold();'), 'it kept');
});
