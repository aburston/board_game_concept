// What is heard, when, and how it is turned down.
//
// A sound leaves a mark in the browser's own record of the page, with its name
// and the moment it is for, and what is given to the audio to play is written
// down beside it. So nothing here listens: that a strike sounds like one is
// for a person, with `listen.html`.

const { walk, check, signIn, turnShown, focused,
        settingsShut } = require('./walk.cjs');
const { hand, openLevel, skipped, until } = require('./level.cjs');

const heard = (page) => page.evaluate(() => performance
  .getEntriesByType('mark').filter((each) => each.name.startsWith('sound:'))
  .map((each) => ({ name: each.name.slice(6), at: each.startTime })));
const names = async (page) => (await heard(page)).map((each) => each.name);
const forget = (page) => page.evaluate(() => performance.clearMarks());
const FIGHTING = ['strike', 'explosion', 'flag'];
const fighting = (list) => list.filter((each) => FIGHTING.includes(each));

walk(async (page, { base, username, password, seat, part, quiet, loser,
                    phone }) => {
  const speaker = page.locator('.settings-button:visible');
  const panel = page.locator('#settings');
  const slider = page.locator('#settings input[name="effects"]');
  const key = (name) => page.keyboard.press(name);
  const shut = async () => { await key('Escape'); await settingsShut(page); };
  const replay = async (game = 'stock') => {
    await page.goto(`${base}/#/play/${game}/${seat}`);
    await page.locator('.turn-label').waitFor();
  };
  const step = async (name, turn) => {
    await key(name);
    await turnShown(page, turn);
  };

  if (part === 'press') {
    await page.addInitScript(() => {
      window.contexts = [];
      const Real = window.AudioContext;
      window.AudioContext = class extends Real {
        constructor(...given) { super(...given); window.contexts.push(this); }
      };
    });
    await signIn(page, base, username, password);
    await replay();
    // opened by its address, and nothing pressed since
    await page.reload();
    await page.locator('.turn-label').waitFor();
    await page.waitForTimeout(300);
    check(await page.evaluate(() => window.contexts.length) === 0,
          'the audio was begun before anything was pressed');
    check(!(await names(page)).length, 'something was heard before a press');
    await page.locator('.replay-buttons button').first().click();
    await turnShown(page, 0);
    check((await names(page)).join() === 'press',
          `the first press was heard as ${await names(page)}`);
    await until(() => page.evaluate(() => window.contexts[0].state
      === 'running'), 'the audio running');
    // a page nobody is looking at is silent
    const hide = (hidden) => page.evaluate((is) => {
      Object.defineProperty(document, 'hidden', { configurable: true,
                                                  get: () => is });
      document.dispatchEvent(new Event('visibilitychange'));
    }, hidden);
    await hide(true);
    await until(() => page.evaluate(() => window.contexts[0].state
      === 'suspended'), 'the audio stopping with the page hidden');
    await hide(false);
    await until(() => page.evaluate(() => window.contexts[0].state
      === 'running'), 'the audio going on with the page seen');

    // --- buttons, choices, and what is off
    await forget(page);
    await page.locator('.replay-buttons .primary').focus();
    await key('Enter');
    check((await names(page))[0] === 'press', 'Enter on a button is not heard');
    await page.locator('.replay-buttons .primary').click();
    await forget(page);
    await page.locator('.speed').selectOption('4');
    await page.locator('.board .square').first().click();
    check((await names(page)).join() === 'choose,choose',
          `a value and a square are heard as ${await names(page)}`);
    return;
  }

  if (part === 'none') {
    await page.addInitScript(() => {
      delete window.AudioContext;
      delete window.webkitAudioContext;
      window.AudioContext = undefined;
      window.webkitAudioContext = undefined;
    });
    await signIn(page, base, username, password);
    await replay();
    await step('Home', 0);
    for (const turn of [1, 2, 3, 4]) await step('ArrowRight', turn);
    check(await speaker.getAttribute('aria-label') === 'settings, sound is not available',
          'settings does not say there is no sound');
    await speaker.click();
    await page.getByText('SOUND IS NOT AVAILABLE').waitFor();
    return;
  }

  await signIn(page, base, username, password);

  if (part === 'fighting') {
    // without the music, whose notes would be written down among them
    await page.evaluate(() => localStorage.setItem('board-game/sound',
      JSON.stringify({ music: 0 })));
    await page.reload();
    // when the audio is told to begin each note, in the page's time
    await page.evaluate(() => {
      window.begun = [];
      const { start } = AudioScheduledSourceNode.prototype;
      AudioScheduledSourceNode.prototype.start = function begin(time) {
        const at = this.context.getOutputTimestamp();
        window.begun.push(at.performanceTime
          + (time - at.contextTime) * 1000);
        return start.call(this, time);
      };
      window.marked = [];
      const look = () => {
        const mark = document.querySelector('.board:not(.arriving) .clash');
        const turn = document.querySelector('.turn-label strong');
        const last = window.marked[window.marked.length - 1];
        if (mark && (!last || last.turn !== turn.textContent)) {
          window.marked.push({ turn: turn.textContent, at: performance.now() });
        }
        requestAnimationFrame(look);
      };
      look();
    });
    await replay();
    await step('Home', 0);
    await page.waitForTimeout(300);
    await forget(page);
    for (const turn of [1, 2, 3]) await step('ArrowRight', turn);
    check(!fighting(await names(page)).length, 'a march sounds like a fight');
    await page.evaluate(() => { window.marked = []; window.begun = []; });
    await step('ArrowRight', 4);
    await page.waitForTimeout(400);
    const strikes = await heard(page);
    check(strikes.map((each) => each.name).join()
      === 'strike,strike,strike,strike',
          `eight squares were heard as ${strikes.map((each) => each.name)}`);
    const { marked, begun } = await page.evaluate(
      () => ({ marked: window.marked, begun: window.begun }));
    check(Math.abs(strikes[0].at - marked[0].at) < 40,
          `heard ${Math.round(strikes[0].at - marked[0].at)
          } ms from when it is marked`);
    check(Math.abs(Math.min(...begun) - strikes[0].at) < 30,
          `played ${Math.round(Math.min(...begun) - strikes[0].at)
          } ms from when it was to be`);
    // a unit chosen draws the turn again
    await forget(page);
    await page.locator('.board .unit').first().click();
    check((await names(page)).join() === 'choose', 'a redraw is heard again');
    await forget(page);
    await step('ArrowRight', 5);
    check((await names(page)).includes('explosion'),
          `turn 5, where units fall, is heard as ${await names(page)}`);
    // back, far off, and dragged across
    await forget(page);
    await step('ArrowLeft', 4);
    await step('End', 78);
    await step('Home', 0);
    await page.locator('.scrubber').evaluate(async (node) => {
      for (let turn = 1; turn < 9; turn += 1) {
        node.value = String(turn);
        node.dispatchEvent(new Event('input'));
        await new Promise((go) => { setTimeout(go, 60); });
      }
    });
    check(!(await names(page)).length,
          `going about is heard as ${await names(page)}`);
    // and playing, with each turn that has something in it heard
    await step('Home', 0);
    await page.locator('.speed').selectOption('4');
    await forget(page);
    await page.locator('.replay-buttons .primary').click();
    await page.waitForTimeout(3200);
    check(fighting(await names(page)).length > 12, 'playing is not heard');
    return;
  }

  if (part === 'told') {
    // two others fight on a turn this seat is told nothing of
    await replay('three');
    await step('Home', 0);
    await page.locator('.scrubber').evaluate((node, turn) => {
      node.value = String(turn);
      node.dispatchEvent(new Event('input'));
    }, quiet - 1);
    await turnShown(page, quiet - 1);
    await forget(page);
    await step('ArrowRight', quiet);
    check(!(await names(page)).length,
          `a fight this seat was not told of is heard: ${await names(page)}`);
    return;
  }

  if (part === 'result') {
    await openLevel(page, base, 1);
    const { press, design } = hand(page);
    await forget(page);
    await press('fight');
    await page.locator('.result').waitFor({ timeout: 25000 });
    const all = await names(page);
    check(all.filter((each) => each === 'won').length === 1
      && !all.some((each) => ['lost', 'drawn', 'stalemate'].includes(each)),
          `a win is heard as ${all}`);
    check(all.indexOf('won') === all.length - 1, 'the win is told early');
    check(all.includes('flag'), 'their flag fell unheard');
    // skipped: the end and nothing of what was passed over
    await forget(page);
    await press('again');
    await skipped(page);
    const after = (await names(page)).filter((each) => each !== 'press');
    check(after.join() === 'won', `a skipped win is heard as ${after}`);
    await page.goto(`${base}/#/lobby`);
    await page.locator('.campaign-entry').waitFor();
    await openLevel(page, base, 1);
    await design({ attack: 0, health: 4, energy: 3, compute: 1 });
    await forget(page);
    await press('fight');
    await skipped(page);
    check((await names(page)).includes('stalemate'),
          `a stalemate is heard as ${await names(page)}`);
    // the same fight, said to have been drawn
    await page.goto(`${base}/#/lobby`);
    await page.locator('.campaign-entry').waitFor();
    const drawn = async (route) => {
      const answer = await route.fetch();
      const body = (await answer.text())
        .replace(/"result":\s*"(undecided|won|lost)"/g, '"result":"drawn"');
      await route.fulfill({ response: answer, body });
    };
    await page.route('**/fight?*', drawn);
    await openLevel(page, base, 1);
    await forget(page);
    await press('fight');
    await skipped(page);
    check((await names(page)).includes('drawn'),
          `a draw is heard as ${await names(page)}`);
    await page.unroute('**/fight?*', drawn);
    await page.goto(`${base}/#/lobby`);
    await page.getByRole('button', { name: 'sign out' }).click();
    await signIn(page, base, loser, password);
    await openLevel(page, base, 2);
    await forget(page);
    await press('fight');
    await skipped(page);
    check((await names(page)).includes('lost'),
          `a loss is heard as ${await names(page)}`);
    return;
  }

  if (part === 'units') {
    await openLevel(page, base, 1);
    const sounds = async (what, wanted) => {
      const got = (await names(page)).join();
      check(got === wanted, `${what} is heard as ${got}`);
      await forget(page);
    };
    const mine = page.locator('.board .unit.mine').first();
    await forget(page);
    await mine.click();
    await sounds('picking a unit up', 'lift');
    await page.locator('.board .square:not(.out-of-play)').last().click();
    await sounds('putting it down', 'drop');
    await mine.click();
    await forget(page);
    // the other half takes no press: it is refused from the keyboard
    await page.locator('.field').focus();
    for (let up = 0; up < 8; up += 1) await key('ArrowUp');
    await key('Enter');
    await sounds('the other half', 'refused');
    // by dragging
    await page.keyboard.press('Escape');
    await forget(page);
    const from = await until(() => mine.boundingBox(), 'a unit to drag');
    await page.mouse.move(from.x + from.width / 2, from.y + from.height / 2);
    await page.mouse.down();
    await page.mouse.move(from.x - from.width * 1.5, from.y + from.height / 2,
                          { steps: 6 });
    await page.mouse.up();
    await sounds('a unit dragged', 'lift,drop');
    return;
  }

  if (part === 'armoury') {
    await page.goto(`${base}/#/lobby`);
    await page.locator('.campaign-entry').waitFor();
    // it is drawn again once the games are read
    await page.waitForTimeout(400);
    await forget(page);
    await page.locator('.campaign-entry a').focus();
    await key('Enter');
    check((await names(page))[0] === 'press', 'a link by key is not heard');
    await page.goto(`${base}/#/setup/open/${seat}`);
    const square = (x, y) => page.locator(
      `.board .square[data-x="${x}"][data-y="${y}"]`);
    await square(1, 15).waitFor();
    const sounds = async (what, wanted) => {
      await until(async () => (await names(page)).length
        >= wanted.split(',').length, `${what} being heard`);
      const got = (await names(page)).join();
      check(got === wanted, `${what} is heard as ${got}`);
      await forget(page);
    };
    const commit = page.getByRole('button', { name: 'Commit setup' });
    check(await commit.isDisabled(), 'there is a flag to commit already');
    await forget(page);
    await commit.click({ force: true });
    await page.waitForTimeout(150);
    check(!(await names(page)).length, 'a button that is off is heard');
    await square(1, 15).click();
    await sounds('a unit deployed', 'drop');
    const unit = page.locator('.board .unit').first();
    await square(6, 15).scrollIntoViewIfNeeded();
    const from = await until(() => unit.boundingBox(), 'a unit to drag');
    const to = await until(() => square(6, 15).boundingBox(), 'a square');
    await page.mouse.move(from.x + from.width / 2, from.y + from.height / 2);
    await page.mouse.down();
    await page.mouse.move(to.x + to.width / 2, to.y + to.height / 2,
                          { steps: 6 });
    await page.mouse.up();
    await sounds('a unit dragged', 'lift,drop');
    await page.locator('.board .unit').first().click();
    await sounds('a unit taken back', 'lift');
    return;
  }

  if (part === 'unkept') {
    // a browser that keeps nothing holds it for as long as the page is open
    await page.addInitScript(() => {
      Storage.prototype.setItem = () => { throw new Error('full'); };
      Storage.prototype.getItem = () => { throw new Error('barred'); };
    });
    await page.reload();
    await speaker.waitFor();
    // the key does nothing until the page knows who is there
    await until(async () => {
      await key('m');
      return await speaker.getAttribute('aria-label') === 'settings, sound is off';
    }, 'the sound to be turned off');
    await page.goto(`${base}/#/campaign`);
    await page.locator('.place:visible').first().waitFor();
    check(await speaker.getAttribute('aria-label') === 'settings, sound is off',
          'it is forgotten between screens');
    return;
  }

  // --- the control under a finger, which has no M to press
  if (part === 'finger') {
    await speaker.tap();
    await slider.waitFor();
    check(!(await panel.locator('kbd').isVisible()),
          'a phone is told of a key it has not got');
    return;
  }

  // --- the control
  // as it was kept before there was music, which begins at its own volume
  const music = page.locator('#settings input[name="music"]');
  await page.evaluate(() => localStorage.setItem('board-game/sound',
    JSON.stringify({ effects: 0.8, off: false })));
  await page.goto(`${base}/#/lobby`);
  await page.reload();
  await page.locator('.campaign-entry').waitFor();
  await speaker.click();
  check(await slider.inputValue() === '80' && await music.inputValue() === '40',
        `an old entry is read as ${await slider.inputValue()
        } and ${await music.inputValue()}`);
  if (!phone) {
    check(await panel.locator('kbd').isVisible(),
          'nothing says that M turns it off');
  }
  await music.fill('70');
  check(await slider.inputValue() === '80', 'the music moves the effects');
  await slider.fill('50');
  check(await music.inputValue() === '70', 'the effects move the music');
  await shut();
  await key('m');
  await key('m');
  await speaker.click();
  check(await slider.inputValue() === '50' && await music.inputValue() === '70',
        'M does not bring both volumes back');
  await shut();
  await openLevel(page, base, 1);
  const where = () => until(() => page.locator('.board').boundingBox(), 'a board')
    .then((box) => JSON.stringify(box));
  // a side of a narrow window may still be turning in
  await page.waitForTimeout(300);
  const was = await where();
  await speaker.click();
  await panel.waitFor();
  check(await where() === was,
        `the board moved for the volume: ${was} to ${await where()}`);
  check(await page.evaluate(() => document.documentElement.scrollHeight
    <= window.innerHeight), 'the page scrolls with the volume open');
  const box = await panel.boundingBox();
  const { width, height } = page.viewportSize();
  check(box.x >= 0 && box.x + box.width <= width && box.y + box.height <= height,
        `the volume is outside the window: ${JSON.stringify(box)}`);
  await shut();
  check(!(await panel.isVisible()) && await focused(page) === 'settings',
        'Escape does not put the volume away and the keyboard back');

  // held through a fight, which waits for it with the turn it was on left up
  await hand(page).press('fight');
  await page.locator('.skip').waitFor();
  await speaker.click();
  const bar = await slider.boundingBox();
  await page.mouse.move(bar.x + bar.width / 2, bar.y + bar.height / 2);
  await page.mouse.down();
  const turn = () => page.locator('.turn-now').innerText();
  await page.waitForTimeout(300);
  const before = await turn();
  await page.mouse.move(bar.x + bar.width * 0.3, bar.y + bar.height / 2);
  await page.waitForTimeout(1300);
  check(await turn() === before, 'the fight went on behind settings');
  await page.mouse.move(bar.x + 2, bar.y + bar.height / 2);
  await page.mouse.up();
  check(Number(await slider.inputValue()) <= 5,
        `the drag was let go of at ${await slider.inputValue()}`);
  await shut();
  await until(async () => await turn() !== before, 'the fight going on', 3000);
  await page.locator('.result').waitFor({ timeout: 25000 });

  // --- one key, on every screen, and what the browser keeps
  const says = () => speaker.getAttribute('aria-label');
  await key('m');
  check(await says() === 'settings, sound is off', 'M does not turn it off');
  await forget(page);
  await page.locator('.settings-button:visible').click();
  await shut();
  check(!(await names(page)).length, 'something is heard with the sound off');
  await page.reload();
  await page.locator('.settings-button:visible').waitFor();
  check(await says() === 'settings, sound is off', 'the browser forgot it was off');
  for (const screen of ['#/campaign', '#/lobby', `#/play/stock/${seat}`]) {
    await page.goto(`${base}/${screen}`);
    await speaker.waitFor();
    check(await says() === 'settings, sound is off', `${screen} says ${await says()}`);
  }
  await key('m');
  check(await says() === 'settings, sound is on', 'M does not turn it on again');
  await speaker.click();
  check(Number(await slider.inputValue()) <= 5, 'the volume was forgotten');
  // from the keyboard, and it is typed where something is being typed
  await slider.focus();
  await key('ArrowRight');
  await key('ArrowRight');
  check(Number(await slider.inputValue()) >= 10, 'the keyboard does not move it');
  await shut();
  await openLevel(page, base, 1);
  await hand(page).press('looks');
  const text = page.locator('.shop input').first();
  await text.focus();
  await key('m');
  check(await says() === 'settings, sound is on', 'M in a field turned the sound off');
  check(/m/.test(await text.inputValue()), 'the letter was not typed');
});
