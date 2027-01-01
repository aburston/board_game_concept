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

/** Sign out, and wait until it is done: a page asked for before the server has
    answered can still be signed in. */
async function signOut(page) {
  await page.locator('[data-focus="sign-out"]:visible').first().click();
  await page.getByLabel('Username').first().waitFor();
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

/**
 * Look at every button in sight, and every link drawn as one: each has an icon
 * and words that are read, or is one that may be a picture alone. None holds a
 * sign that was typed, and neither its icon nor its words are cut off.
 */
async function dressed(page, where) {
  const wrong = await page.evaluate(() => {
    const LINKS = '.onward, .primary-link, .to-map, .to-saves, .to-lobby';
    const BARE = ['choice', 'step', 'move', 'value', 'settings'];
    const found = [];
    for (const node of document.querySelectorAll(`button, ${LINKS}`)) {
      const box = node.getBoundingClientRect();
      if (!box.width || getComputedStyle(node).visibility === 'hidden') continue;
      const words = node.innerText.replace(/\s+/g, ' ').trim();
      const name = node.getAttribute('aria-label') || words;
      const say = (what) => found.push(`${name || node.className} ${what}`);
      const icons = [...node.querySelectorAll('svg')];
      const drawn = icons.filter((icon) => icon.getBoundingClientRect().width);
      const { bare } = node.dataset;
      if (bare && !BARE.includes(bare)) say(`is bare for ${bare}`);
      if (!bare && !node.querySelector('.button-icon')) say('has no icon');
      if (!bare && !/[a-z0-9]/i.test(words)) say('has no words');
      if (bare === 'settings' && window.innerWidth >= 900
          && !/settings/i.test(words)) say('does not say Settings');
      if (!name) say('has no name');
      if (/\[object/.test(words)) say('shows an object');
      if (!drawn.length && !words) say('shows nothing');
      if (/[\u2190-\u21ff\u2300-\u23ff\u25a0-\u27bf\u00d7\u203a\u2212]/.test(words)) {
        say(`has a typed sign: ${words}`);
      }
      if (icons.some((icon) => !icon.closest('[aria-hidden="true"]'))) {
        say('has an icon that is read out');
      }
      // an icon has room of its own, inside the button
      if (drawn.some((icon) => {
        const at = icon.getBoundingClientRect();
        return at.left < box.left - 1 || at.right > box.right + 1
          || at.top < box.top - 1 || at.bottom > box.bottom + 1;
      })) say('has an icon over its edge');
      if (!bare && (node.scrollWidth > node.clientWidth + 1
                    || node.scrollHeight > node.clientHeight + 1)) {
        say(`is cut off: ${node.scrollWidth}x${node.scrollHeight} in ${
          node.clientWidth}x${node.clientHeight}`);
      }
    }
    return found;
  });
  check(!wrong.length, `${where}: ${wrong.join('; ')}`);
}

/** Whether the keyboard is on the control that names itself `focus`. */
function focused(page) {
  return page.evaluate(() => (document.activeElement
    && document.activeElement.dataset.focus) || null);
}

module.exports = { settingsShut, walk, check, signIn, signOut, turnShown, said, tabTo, focused, dressed };
