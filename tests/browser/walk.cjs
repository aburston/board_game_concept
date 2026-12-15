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
  await page.getByRole('button', { name: 'Sign out' }).waitFor();
}

/** Run a walk: `steps(page, args)`, with the arguments the test passed. */
function walk(steps) {
  (async () => {
    const args = JSON.parse(process.argv[2] || '{}');
    const browser = await chromium.launch();
    const page = await browser.newPage();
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

module.exports = { walk, check, signIn };
