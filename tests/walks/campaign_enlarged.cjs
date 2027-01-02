// Where a level cannot fit, the page scrolls and nothing is cut off.
//
// In a window of 640 by 360, and with letters twice their size on a phone and
// on a desktop, every row is shown and everything that can be pressed can be
// brought into the window and is under nothing else.

const { walk, check, signIn } = require('./walk.cjs');
const { hand, openLevel, skipped, turnedIn } = require('./level.cjs');

const unreached = (scrolls) => {
  const wrong = [];
  const said = (node) => node.dataset.focus || node.className
    || node.textContent;
  if (scrolls && !document.body.classList.contains('loose')) wrong.push('it is not loose');
  if (scrolls && document.scrollingElement.scrollHeight <= window.innerHeight) {
    wrong.push('the page does not scroll');
  }
  if (document.querySelector('.turn-page')
    && document.querySelector('.turn-page').getClientRects().length) {
    wrong.push('there are pages');
  }
  for (const node of document.querySelectorAll(
    'button, a[href], input, .rule-card, .why, .line, .figure')) {
    if (!node.getClientRects().length || node.closest('[inert]')) continue;
    if (document.querySelector('.result') && !node.closest('.result')) continue;
    node.scrollIntoView({ block: 'center', inline: 'center' });
    const box = node.getBoundingClientRect();
    const [x, y] = [box.left + box.width / 2, box.top + box.height / 2];
    const at = document.elementFromPoint(x, y);
    if (!at || !(node.contains(at) || at.contains(node))) {
      wrong.push(`${said(node)} is ${at ? `under ${said(at)}` : 'cut off'}`);
    }
  }
  return wrong;
};

walk(async (page, { base, username, password }) => {
  await signIn(page, base, username, password);
  const { press, reach } = hand(page);
  for (const [width, height, letters] of [[640, 360, 16], [360, 640, 32],
                                          [1280, 720, 32]]) {
    await page.setViewportSize({ width, height });
    await openLevel(page, base, 8);
    await page.evaluate((size) => {
      document.documentElement.style.fontSize = `${size}px`;
      window.dispatchEvent(new Event('resize'));
    }, letters);
    const reached = async (what, scrolls = true) => {
      await turnedIn(page);
      const wrong = await page.evaluate(unreached, scrolls);
      check(!wrong.length, `${what} at ${width} by ${height} with letters of ${
        letters}: ${wrong.slice(0, 6).join('; ')}`);
    };
    await reached('the level');
    await reach('card/15');
    await reached('the workshop');
    await press('card/15');
    await press('rule/when');
    await reached('a card');
    await press('close');
    await press('fight');
    await skipped(page);
    // on one side of a phone there may be room for that as it is
    await reached('a result', false);
    await press('onward');
    await page.evaluate(() => {
      document.documentElement.style.fontSize = '';
    });
  }
});
