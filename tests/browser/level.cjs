// What the walks of a campaign's level share: a hand that works its controls,
// with a pointer or with the keyboard and nothing else, and what the server
// has kept.

const { check, dressed, tabTo } = require('./walk.cjs');

/** Something the server has kept, asked for as the page asks. */
const kept = (page, path) => page.evaluate(
  (at) => fetch(at).then((answer) => answer.json()), path);
const army = async (page) => (await kept(page, '/campaign/army')).army;
const formation = async (page, key) =>
  (await kept(page, `/campaign/steps/${key}/formation`)).formation;

/** Wait until `look` answers something true, and answer it. */
async function until(look, what, patience = 8000) {
  const from = Date.now();
  for (;;) {
    const got = await look();
    if (got) return got;
    check(Date.now() - from < patience, `never: ${what}`);
    await new Promise((go) => { setTimeout(go, 25); });
  }
}

/** Wait until a side that is turning in has. */
// A window made another size is told so on its next frame, and what is on it is
// divided into pages then, before it is painted: so that is waited for first.
const turnedIn = (page) => page.evaluate(async () => {
  const frame = () => new Promise((go) => { requestAnimationFrame(go); });
  await frame();
  await frame();
  await Promise.all(document.getAnimations()
    .filter((each) => each.animationName)
    .map((each) => each.finished.catch(() => {})));
});

const NAMES = { attack: 'attack', health: 'health', energy: 'energy',
                compute: 'compute' };

function hand(page, keys = false, finger = false) {
  const work = (node, options) => (finger ? node.tap(options)
    : node.click(options));
  const control = (focus) => page.locator(`[data-focus="${focus}"]`);
  const at = { x: 7, y: 14 };

  /**
   * Bring the control that names itself `focus` into sight, as somebody
   * looking for it does: by putting away what is open, by flipping the
   * screen, or by turning the page.
   */
  async function reach(focus) {
    const from = Date.now();
    for (;;) {
      const [way, says] = await page.evaluate((wanted) => {
        const seen = (node) => node && node.getClientRects().length > 0;
        const nodes = [...document.querySelectorAll('[data-focus]')]
          .filter((node) => node.dataset.focus === wanted);
        if (nodes.some(seen)) return ['there'];
        const away = document.querySelector('.put-away');
        if (!nodes.length) return [seen(away) ? 'away' : 'wait'];
        const paged = nodes[0].closest('.paged');
        const turner = paged && paged.querySelector('.turn-page');
        return seen(turner) ? ['page', turner.textContent] : ['flip'];
      }, focus);
      if (way === 'there') return;
      check(Date.now() - from < 10000, `${focus} cannot be reached: ${way}`);
      const by = { page: '.turn-page', flip: '.flip',
                   // what was pressed last may still bring it
                   away: Date.now() - from > 400 ? '.put-away' : null }[way];
      const node = by && page.locator(by).filter({ visible: true }).first();
      if (!node || !(await node.count())) {
        await new Promise((go) => { setTimeout(go, 25); });
      } else {
        if (keys) {
          await tabTo(page, node, `the way to ${focus}`);
          await page.keyboard.press('Enter');
        } else await work(node);
        if (way === 'flip') await turnedIn(page);
        if (way === 'page') {
          await until(async () => await node.innerText() !== says,
                      'the page turning');
        }
      }
    }
  }

  /** Work the control that names itself `focus`. */
  async function press(focus) {
    await reach(focus);
    if (!keys) {
      const node = control(focus).first();
      // a card is pressed where it has nothing of its own to press
      if (/^card\/\d/.test(focus)) {
        const x = await until(() => node.evaluate((card) => {
          const { left, width } = card.getBoundingClientRect();
          const moves = card.querySelector('.card-moves');
          if (!moves) return width && width - 14;
          // midway from the last of its halves or its push to its arrows: a
          // finger any nearer to one of them is taken to have meant it
          const last = [...card.querySelectorAll('.card-half, .push')].pop();
          return width && (last.getBoundingClientRect().right
            + moves.getBoundingClientRect().left) / 2 - left;
        }), focus);
        return work(node, { position: { x, y: 14 } });
      }
      // one that says why it cannot is there to be pressed all the same
      if (await node.getAttribute('aria-disabled') !== 'true') {
        return work(node);
      }
      // pressed again if the page was being drawn again just then
      return until(() => work(node, { force: true }).then(() => true,
                                                          () => false), focus);
    }
    await tabTo(page, control(focus), focus);
    return page.keyboard.press('Enter');
  }

  /** Choose a square of the board. */
  async function square(x, y) {
    await reach('board');
    // a unit still on its way to its square is not there to be pressed
    await page.locator('.board.arriving').waitFor({ state: 'detached' });
    if (keys) {
      await tabTo(page, control('board'), 'the board');
      const go = async (key, times) => {
        for (let gone = 0; gone < times; gone += 1) {
          await page.keyboard.press(key);
        }
      };
      await go(x > at.x ? 'ArrowRight' : 'ArrowLeft', Math.abs(x - at.x));
      await go(y > at.y ? 'ArrowDown' : 'ArrowUp', Math.abs(y - at.y));
      at.x = x;
      at.y = y;
      return page.keyboard.press('Enter');
    }
    // a board drawn again while it is measured is measured again
    const box = await until(() => page.locator(
      `.board .square[data-x="${x}"][data-y="${y}"]`).boundingBox(),
                            `the square (${x}, ${y})`);
    return (finger ? page.touchscreen.tap : page.mouse.click).call(
      finger ? page.touchscreen : page.mouse,
      box.x + box.width / 2, box.y + box.height / 2);
  }

  // what the type in the workshop has, whether or not it is in sight
  const figure = async (statistic) => Number(
    await page.locator(`.stat.${statistic} .figure`).textContent());

  async function setTo(statistic, value) {
    for (;;) {
      const now = await figure(statistic);
      if (now === value) return;
      await press(`${NAMES[statistic]}/${now < value ? 'raise' : 'lower'}`);
      await until(async () => (await figure(statistic)) !== now,
                  `${statistic} moving from ${now}`);
    }
  }

  /** Put away what is open, and wait for the cards. */
  async function putAway() {
    if (await page.locator('.put-away').count()) {
      await press(await page.locator('.put-away')
        .getAttribute('data-focus'));
    }
    await page.locator('.put-away').waitFor({ state: 'detached' });
  }

  /** The four statistics, by way of designs that are lawful all through. */
  async function design(wanted) {
    if (await figure('attack') > wanted.attack) {
      await setTo('attack', wanted.attack);
    }
    if (await figure('health') > wanted.health) {
      await setTo('health', wanted.health);
    }
    for (const statistic of ['energy', 'health', 'attack', 'compute']) {
      await setTo(statistic, wanted[statistic]);
    }
  }

  /** A card's number or signal, on the half `side` of the card that is open. */
  async function valued(side, value, entry) {
    if (value === undefined) return;
    if (entry.asks.choices) {
      await press(`rule/${side}/${value}`);
      return;
    }
    const named_ = entry.asks.named || [];
    const named = named_.map((each) => each.value);
    const place = (held) => (named.includes(held) ? named.indexOf(held)
      : named.length + Number(held) - entry.asks.low);
    const words = named.includes(value)
      ? named_.find((each) => each.value === value).words
      : entry.asks.counts ? `${value} ${entry.asks.counts}`
        + `${value === 1 ? '' : 's'}` : String(value);
    // which of the open card's two rows is this half's
    const row = page.locator('.value-row', {
      has: page.locator(`[data-focus="rule/${side}/more"]`) });
    for (let tried = 0; tried < 120; tried += 1) {
      const now = await row.locator('.value-now').innerText();
      if (now === words) return;
      const held = (named_.find((each) => each.words === now)
        || { value: Number.parseInt(now, 10) }).value;
      await press(`rule/${side}/${place(held) < place(value) ? 'more'
                                                              : 'less'}`);
      await until(async () => await row.locator('.value-now')
        .innerText() !== now, `the number moving from ${now}`);
    }
    check(false, `${entry.id} never came to ${words}`);
  }

  /** Choose one of several that stay, and wait for it to be the one. */
  async function chosen(focus) {
    await press(focus);
    await page.locator(`[data-focus="${focus}"][aria-pressed="true"]`)
      .waitFor({ state: 'attached' });
  }

  /** Where an order sends: pressed on the card's board, or stepped to from
      the keyboard. */
  async function placed(side, place) {
    if (place === undefined) return;
    const wanted = [].concat(place);
    const names = wanted.length === 1 ? ['row'] : ['column', 'row'];
    if (!keys) {
      await reach(`rule/${side}/row/more`);
      await work(page.locator(
        `[data-place="${[4].concat(wanted).slice(-2).join()}"]`));
    }
    for (const [at_, name] of names.entries()) {
      const row = page.locator('.place-numbers .value-row', {
        has: page.locator(`[data-focus="rule/${side}/${name}/more"]`) });
      const now = async () => Number(await row.locator('.value-now')
        .textContent());
      if (keys) {
        for (let was = await now(); was !== wanted[at_]; was = await now()) {
          await press(`rule/${side}/${name}/${was < wanted[at_] ? 'more'
                                                               : 'less'}`);
          await until(async () => await now() !== was, `the ${name} moving`);
        }
      } else {
        await until(async () => await now() === wanted[at_],
                    `the ${name} pressed`);
      }
    }
  }

  /** Add a card for a rule, from the tray's icons. */
  async function card(rule, vocabulary) {
    await putAway();
    const { conditions, actions } = vocabulary;
    const when = conditions.find((entry) => entry.id === rule.when.id);
    const act = actions.find((entry) => entry.id === rule.do.id);
    check(when && act, `${rule.when.id} or ${rule.do.id} is not unlocked`);
    const before = await page.locator('.rule-card').count();
    await press('card/add');
    await page.locator(`.rule-card.open[data-card="${before}"]`).waitFor();
    await press(`tray/${when.id}`);
    await press(`tray/${act.twin || act.id}`);
    await page.locator('.tray:not(.orders)').waitFor({ state: 'detached' });
    if (act.twin) {
      await press('rule/push');
      await page.locator('[data-focus="rule/push"][aria-pressed="true"]')
        .waitFor();
    }
    for (const [side, entry] of [['when', when], ['do', act]]) {
      const { squad, value, place } = rule[side];
      if (squad) await chosen(`rule/${side}/squad/${squad}`);
      if (entry.asks && entry.asks.kind === 'order') {
        await chosen(`rule/${side}/order/${value}`);
        await placed(side, place);
      } else await valued(side, value, entry);
    }
  }

  return { press, reach, putAway, square, setTo, figure, design, card, control };
}

/** The sentences of the cards on the screen, as a reader is told them. */
const sentences = async (page) => (await page.locator('.rule-card')
  .evaluateAll((cards) => cards.map((node) => node.getAttribute('aria-label')
    || node.textContent))).map((said) => said.replace(/^rule \d+ of \d+: /, ''));

/** Open a level, and put its new icons away where they are shown. */
async function openLevel(page, base, key) {
  await page.goto(`${base}/#/campaign/level/${key}`);
  await page.locator('.level-main').waitFor();
  const away = page.getByRole('button', { name: 'GOT IT' });
  if (await away.count()) await away.click();
  await dressed(page, `level ${key}`);
}

/** Go to the end of the fight being shown, and wait for how it ended. */
async function skipped(page) {
  await until(async () => await page.locator('.result').count()
    || /Turn/.test(await page.locator('.turn-now').innerText()
      .catch(() => '')), 'the fight being shown', 170000);
  if (await page.locator('.skip').count()) {
    await page.locator('.skip').click().catch(() => {});
  }
  await page.locator('.result').waitFor();
  return (await page.locator('.result .verdict .said').innerText()).trim();
}

/** Whether two answers say the same, whatever order their keys are in. */
function same(one, other) {
  if (Array.isArray(one) && Array.isArray(other)) {
    return one.length === other.length
      && one.every((each, index) => same(each, other[index]));
  }
  if (one && other && typeof one === 'object' && typeof other === 'object') {
    const keys = Object.keys(one);
    return keys.length === Object.keys(other).length
      && keys.every((key) => same(one[key], other[key]));
  }
  return one === other;
}

/** What does not fit in what is on the screen, in words: to be run in
    the page. */
const misfits = () => {
  const wrong = [];
  const name = (node) => `${node.tagName.toLowerCase()}.${
    node.getAttribute('class') || ''}${node.dataset.focus
    ? `[${node.dataset.focus}]` : ''}`;
  const root = document.scrollingElement;
  if (document.body.classList.contains('loose')) wrong.push('it is loose');
  if (root.scrollHeight > window.innerHeight
      || root.scrollWidth > window.innerWidth) wrong.push('the page scrolls');
  for (const node of document.body.querySelectorAll('*')) {
    // spaces at the end of a carried line hang outside it, and are not seen
    // and a program is scrolled, up and down, within its editor
    if (node.closest('.code-page')) continue;
    if (node.closest('svg, .said, .say, code') || node.tagName === 'INPUT'
        || !node.getClientRects().length) continue;
    const style = getComputedStyle(node);
    if (style.visibility === 'hidden') continue;
    // a bubble's tail sticks out of it, and that is meant: its body does not
    if (style.display !== 'inline' && !node.matches('.speech-bubble')) {
      // a long name is cut short with an ellipsis, and that is meant
      const wide = node.scrollWidth > node.clientWidth + 1
        && style.textOverflow !== 'ellipsis';
      const high = !node.matches('.code-sheet')
        && node.scrollHeight > node.clientHeight + 1
        && node.clientHeight > 0;
      if (wide) wrong.push(`${name(node)} is ${node.scrollWidth} wide in ${node.clientWidth}`);
      if (high) wrong.push(`${name(node)} is ${node.scrollHeight} high in ${node.clientHeight}`);
    }
    const box = node.getBoundingClientRect();
    if (box.left < -1 || box.top < -1 || box.right > window.innerWidth + 1
        || box.bottom > window.innerHeight + 1) {
      wrong.push(`${name(node)} is outside the window`);
    }
    if (!['BUTTON', 'A'].includes(node.tagName)) continue;
    if (node.closest('[inert]') || node.tabIndex < 0) continue;
    const at = document.elementFromPoint(box.left + box.width / 2,
                                         box.top + box.height / 2);
    if (at && !node.contains(at) && !at.contains(node)
        && !document.querySelector('.result')) {
      wrong.push(`${name(node)} is under ${name(at)}`);
    }
  }
  return wrong;
};

module.exports = { army, same, formation, kept, until, hand, sentences,
                   openLevel, skipped, turnedIn, misfits };
