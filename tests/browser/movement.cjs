// Units are seen to move, and turns keep the beat.
//
// Every frame, where each unit is drawn is compared with the square it is on.
// A fight and a replay are watched so, forwards and back; a turn far off, and
// any turn for a reader who asks for stillness, is come to at once. Then a
// long replay whose every answer is slow is timed against the beat, with a
// change of speed, a change of whose knowledge is shown, and a page nobody is
// looking at.

const { walk, check, signIn, turnShown } = require('./walk.cjs');
const { hand, openLevel } = require('./level.cjs');

/** Watch every frame: when each turn is shown, and what is on its way. */
const watch = (page) => page.evaluate(() => {
  const seen = { turns: [], frames: [] };
  window.seen = seen;
  const step = 44;   // from one square to the next, as the board is drawn
  // `time` is the frame's own, which is where a slide is drawn as being by then,
  // and `at` is now, which on a slow machine is a good deal later
  const look = (time) => {
    const at = performance.now();
    if (window.seen !== seen) return;
    const label = document.querySelector('.turn-label strong, .turn-now');
    const turn = label && /^Turn \d+$/.test(label.textContent)
      ? Number(label.textContent.slice(5)) : null;
    const last = seen.turns[seen.turns.length - 1];
    if (turn !== null && (!last || last.turn !== turn)) {
      seen.turns.push({ turn, at });
    }
    const board = document.querySelector('.board');
    if (board) {
      let [moving, between] = [0, 0];
      for (const unit of board.querySelectorAll('.unit')) {
        const css = window.getComputedStyle(unit).transform;
        const is = new DOMMatrix(css === 'none' ? undefined : css);
        const [x, y] = unit.getAttribute('transform').match(/[\d.]+/g)
          .map(Number);
        const off = Math.hypot(is.e - x, is.f - y);
        if (off > 0.5) moving += 1;
        // a unit still on the square it left is not on its way yet
        if (off > 0.5 && off < step - 0.5) between += 1;
      }
      const mark = board.querySelector('.clash');
      seen.frames.push({ turn, at, time, moving, between, marked: mark
        && window.getComputedStyle(mark).visibility === 'visible',
        words: [...board.querySelectorAll('title')].some(
          (each) => /cost (others )?\d|fought|destroyed/.test(each.textContent)) });
    }
    requestAnimationFrame(look);
  };
  look(performance.now());
});
const watched = (page) => page.evaluate(() => {
  const { seen } = window;
  window.seen = null;
  return seen;
});

/**
 * The least and the most that can have gone by between a turn being drawn and
 * the first of its frames that `is` true of. A thing that happens between two
 * frames is only known to be after the one and by the other, so how near these
 * two are is how fast the machine draws.
 */
function within(frames, turn, is) {
  const first = frames.findIndex((each) => each.turn === turn);
  const then = frames.findIndex((each, index) => index >= first
    && each.turn === turn && is(each));
  if (first < 1 || then < 0) return null;
  return [then > first ? frames[then - 1].time - frames[first].at : 0,
          frames[then].at - frames[first - 1].at].map(Math.round);
}

/** Wait until a turn has been shown, however briefly, since `watch`. */
const passed = (page, turn) => page.waitForFunction(
  (wanted) => window.seen.turns.some((each) => each.turn >= wanted), turn,
  { polling: 20, timeout: 25000 });

walk(async (page, { base, username, password, seat, part }) => {
  await signIn(page, base, username, password);
  const replay = async () => {
    await page.goto(`${base}/#/play/stock/${seat}`);
    await page.locator('.turn-label').waitFor();
  };
  const speed = (value) => page.locator('.speed').selectOption(String(value));
  const settle = () => page.waitForTimeout(400);
  const playPause = () => page.locator('.replay-buttons .primary').click();

  if (part === 'fight') {
    await openLevel(page, base, 1);
    await watch(page);
    await hand(page).press('fight');
    await page.locator('.result').waitFor({ timeout: 25000 });
    const { frames, turns } = await watched(page);
    check(frames.filter((each) => each.moving).length > 10,
          'no unit of a fight was seen between two squares');
    for (const { turn, at } of turns) {
      const late = frames.filter((each) => each.turn === turn && each.moving
        && each.at - at > 300);
      check(!late.length, `units were still coming ${late.length
        && Math.round(late[0].at - at)} ms into turn ${turn}`);
    }
  }

  if (part === 'slides') {
    await replay();
    const moves = async (keys, what, slides) => {
      await settle();
      await watch(page);
      await keys();
      await settle();
      // a slide takes a quarter of a second from when it is first drawn, which
      // on a slow machine is a while after the key
      if (slides) await settle();
      const { frames } = await watched(page);
      // seen on the way at all is a slide and not a jump: how many frames show
      // it is how fast the machine draws, and says nothing of the game
      const moving = frames.filter((each) => each.moving).length;
      const between = frames.filter((each) => each.between).length;
      check(slides ? between > 0 : moving === 0,
            `${what}: of ${frames.length} frames ${moving} had a unit off its `
            + `square, ${between} of them between two`);
      return frames;
    };
    const key = (name) => () => page.keyboard.press(name);
    await moves(key('Home'), 'going to the first turn', false);
    await moves(key('ArrowRight'), 'the units being placed', false);
    await moves(key('ArrowRight'), 'a step forward', true);
    await moves(key('ArrowLeft'), 'a step back', true);
    await moves(key('End'), 'going to the final turn', false);
    await moves(key('Home'), 'going back to the first', false);
    await key('ArrowRight')();
    await moves(async () => {
      await key('ArrowRight')();
      await turnShown(page, 2);
      await page.waitForTimeout(80);
      // chosen on the way: neither begun again nor cut short
      await page.evaluate(() => { window.began = performance.now(); });
      await key('Enter')();
    }, 'a unit chosen as it moves', true).then((frames) => {
      const lasted = within(frames, 2, (each) => !each.moving);
      check(lasted, 'the slide was not seen out');
      check(lasted[1] > 180 && lasted[0] < 290,
            `the slide lasted between ${lasted.join(' and ')} ms`);
    });
    // what turn 4 fought is marked as the units arrive, and is in words before
    const marks = (frames) => {
      const of = frames.filter((each) => each.turn === 4);
      check(of[0].words, 'what was fought is not in words from the start');
      const marked = within(frames, 4, (each) => each.marked);
      check(marked, 'what was fought is never marked');
      return marked;
    };
    await key('ArrowRight')();
    await turnShown(page, 3);
    const [after, by] = marks(await moves(key('ArrowRight'), 'a battle', true));
    check(by > 180 && after < 300, `a fight is marked ${after} to ${by} ms in`);
    await key('Home')();
    await turnShown(page, 0);
    await page.emulateMedia({ reducedMotion: 'reduce' });
    const [still] = marks(await moves(async () => {
      for (const turn of [1, 2, 3, 4]) {
        await key('ArrowRight')();
        await turnShown(page, turn);
      }
    }, 'steps in stillness', false));
    check(still <= 0, `a fight is marked ${still} ms in for stillness`);
  }

  const slowly = () => page.route('**/turns/*', async (route) => {
    await new Promise((go) => { setTimeout(go, 100); });
    await route.continue();
  });
  const from = async (value) => {
    await replay();
    await page.keyboard.press('Home');
    await turnShown(page, 0);
    await speed(value);
  };

  if (part === 'pace') {
    await slowly();
    await from(2);
    await watch(page);
    await playPause();
    await passed(page, 31);
    const { turns } = await watched(page);
    const first = turns[1].at;
    turns.slice(1).forEach(({ turn, at }, index) => {
      const off = at - first - index * 500;
      check(turn === index + 1, `turn ${index + 1} was left out`);
      check(Math.abs(off) < 100, `turn ${turn} is ${Math.round(off)} ms off`);
    });
  }

  if (part === 'speeds') {
    await slowly();
    await from(1);
    await watch(page);
    await playPause();
    await passed(page, 3);
    await speed(4);
    await passed(page, 14);
    await speed(1);
    await passed(page, 17);
    const { turns, frames } = await watched(page);
    const at = (turn) => turns.find((each) => each.turn === turn).at;
    const first = at(1);
    for (const { turn, at: when } of turns.slice(1)) {
      const off = (when - first) / 250;
      check(Math.abs(off - Math.round(off)) < 0.3,
            `turn ${turn} is off the beat by ${off - Math.round(off)}`);
    }
    check(Math.abs(at(13) - at(5) - 2000) < 100,
          `eight turns at four a second took ${at(13) - at(5)} ms`);
    check(Math.abs(at(17) - at(16) - 1000) < 100,
          `a turn at one a second took ${at(17) - at(16)} ms`);
    // each is on its square before the next is shown
    for (const { turn } of turns.filter((each) => each.turn > 5
      && each.turn < 13)) {
      const last = frames.filter((each) => each.turn === turn).slice(-3);
      check(last.every((each) => !each.moving),
            `units had not arrived by the end of turn ${turn}`);
    }
  }

  if (part === 'known') {
    await slowly();
    await from(2);
    await page.evaluate(() => {
      window.wrong = [];
      new MutationObserver(() => {
        const tick = document.querySelector('#known-toggle');
        const board = document.querySelector('.board');
        const label = document.querySelector('.turn-label strong');
        // the turn that was up is read again, and stays until it comes
        if (tick && board && window.toggled !== label.textContent
            && tick.checked !== board.classList.contains('known')) {
          window.wrong.push(label.textContent);
        }
      }).observe(document.body, { childList: true, subtree: true });
    });
    // the turn that is up is the one that is up as the key is pressed
    await page.evaluate(() => window.addEventListener('keydown', (event) => {
      if (event.key !== 'k') return;
      window.toggled = document.querySelector('.turn-label strong').textContent;
    }, true));
    await watch(page);
    await playPause();
    await passed(page, 3);
    await page.keyboard.press('k');
    const pressed = await page.evaluate(() => Number(window.toggled.slice(5)));
    await passed(page, pressed + 4);
    const wrong = await page.evaluate(() => window.wrong);
    check(!wrong.length, `drawn the other way: ${wrong}`);
    check(await page.locator('.board.known').count() === 1,
          'what the army knew is not shown');
  }

  if (part === 'hidden') {
    await from(4);
    const hide = (hidden) => page.evaluate((is) => {
      Object.defineProperty(document, 'hidden', { configurable: true,
                                                  get: () => is });
      document.dispatchEvent(new Event('visibilitychange'));
    }, hidden);
    await watch(page);
    await playPause();
    await passed(page, 5);
    await hide(true);
    await page.waitForTimeout(300);
    const up = () => page.locator('.turn-label strong').innerText();
    const was = await up();
    await page.waitForTimeout(1500);
    check(await up() === was, `${was} became ${await up()} unseen`);
    await hide(false);
    const next = Number(was.slice(5)) + 1;
    await passed(page, next);
    const { turns } = await watched(page);
    turns.forEach((each, index) => check(each.turn === index,
      `turn ${index} was left out`));
  }
});
