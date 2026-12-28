// What every browser walk shares: a browser, signing in, and a way to fail.
//
// A walk is a script that drives the served interface the way a person
// does and exits non-zero, saying why, the first time the page is not as it
// should be. `tests/test_browser_walks.py` serves a deployment, runs each
// walk against it and fails with whatever the walk said.

const { chromium } = require('playwright');

class WalkFailed extends Error {}

function check(condition, message) {
  if (!condition) throw new WalkFailed(message);
}

async function signIn(page, base, username, password) {
  await page.goto(`${base}/`);
  await page.getByLabel('Username').first().fill(username);
  await page.getByLabel('Password').first().fill(password);
  await page.getByRole('button', { name: 'Sign in' }).click();
  // the page's heading is there for an account and for nobody else, though a
  // level has one of its own in its place
  await page.locator('#chrome:not([hidden])').waitFor({ state: 'attached' });
}

/** Wait until settings is closed, and gone back over the step in the history
    that opening it took: that is not at once, and an address gone to before it
    is gone back from. */
async function settingsShut(page) {
  await page.locator('#settings').waitFor({ state: 'hidden' });
  await page.waitForFunction(() => !window.history.state);
}

/** Run a walk: `steps(page, args)`, with the arguments the test passed. */
function walk(steps) {
  (async () => {
    const args = JSON.parse(process.argv[2] || '{}');
    const browser = await chromium.launch();
    // `phone` is a small screen worked with a finger, or with the keyboard
    const page = await browser.newPage(args.phone ? {
      viewport: { width: 360, height: 640 }, isMobile: true,
      hasTouch: args.phone === 'finger' } : {});
    page.setDefaultTimeout(10000);
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    try {
      await steps(page, args);
      check(!errors.length, `the page threw: ${errors.join('; ')}`);
    } finally {
      await browser.close();
    }
  })().then(() => process.exit(0), (error) => {
    console.error(error instanceof WalkFailed ? `FAILED: ${error.message}`
                                              : error);
    process.exit(1);
  });
}

/** Wait until the replay says it is showing this turn. */
function turnShown(page, number) {
  return page.locator('.turn-label strong',
                      { hasText: new RegExp(`^Turn ${number}$`) }).waitFor();
}

/** The text of a locator on one line, for comparing and for saying. */
async function said(locator) {
  return (await locator.innerText()).replace(/\s+/g, ' ').trim();
}

/**
 * Move the keyboard to `locator` with Tab and nothing else, as somebody
 * with no pointer does, and fail if it cannot be reached that way.
 */
async function tabTo(page, locator, what) {
  await locator.first().waitFor();
  for (let pressed = 0; pressed < 400; pressed += 1) {
    const there = await locator.first().evaluate(
      (node) => node === document.activeElement).catch(() => false);
    if (there) return;
    await page.keyboard.press('Tab');
  }
  throw new WalkFailed(`the keyboard cannot reach ${what || 'a control'}`);
}

/** Whether the keyboard is on the control that names itself `focus`. */
function focused(page) {
  return page.evaluate(() => (document.activeElement
    && document.activeElement.dataset.focus) || null);
}

module.exports = { settingsShut, walk, check, signIn, turnShown, said, tabTo, focused };
