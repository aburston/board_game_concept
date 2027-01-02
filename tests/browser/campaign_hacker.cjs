// A level of Hacker, where the types are written in C.
//
// `first`: a new player goes to it from the map, fights with what it gives, is
// refused by the compiler, mends the program, and wins with three stars.
// `types`: its types are designed, named, added, brought in from Workshop and
// removed, none of which the army of Workshop hears of.
// `study`: a kept fight, with the lines that ran marked.
// `typing`: the caret, the keyboard, the costs and what scrolls while a program
// is typed and the server is slow.
// `sizes`: the text of a program made smaller and larger, and kept so.
// `last`: the last level, won with every type of its solution typed in.

const { walk, check, focused, said, signIn, tabTo } = require('./walk.cjs');
const { army, formation, hand, kept, misfits, openLevel, skipped, turnedIn,
        until } = require('./level.cjs');

walk(async (page, { base, username, password, part, keys, phone, programs,
                    solution, shots, size }) => {
  if (size) await page.setViewportSize({ width: size[0], height: size[1] });
  await signIn(page, base, username, password);
  const { press, reach, putAway, square, design, control } = hand(
    page, keys, phone === 'finger');
  const code = page.locator('.code-text');
  const verdict = page.locator('.code-verdict');
  let shot = 0;
  /** Nothing but the program scrolls, on any page of what is open. */
  const fits = async (what) => {
    const turner = page.locator('.turn-page:visible');
    for (let many = 1, at = 1; at <= many; at += 1) {
      await turnedIn(page);
      const wrong = await page.evaluate(misfits);
      shot += 1;
      if (shots) {
        await page.screenshot({ path: `${shots}/hacker-${part}-${phone || (keys
          ? 'keys' : 'mouse')}-${String(shot).padStart(2, '0')}.png` });
      }
      check(!wrong.length, `${what}: ${wrong.slice(0, 6).join('; ')}`);
      if (!(await turner.count())) return;
      many = Number(/of (\d+)/.exec(await turner.innerText())[1]);
      if (keys) {
        await tabTo(page, turner, 'the pages');
        await page.keyboard.press('Enter');
      } else await turner.click();
    }
  };
  const typesOf = async (key) => (await kept(
    page, `/campaign/steps/${key}/types`)).army.types;
  const programOf = async (key, name) => (await typesOf(key)).find(
    (type) => type.name === name).program;
  /** Put the keyboard in the program. */
  const enter = async () => {
    await reach('code');
    if (keys) await tabTo(page, code, 'the program');
    else if (phone) await code.tap({ position: { x: 150, y: 10 } });
    else await code.click({ position: { x: 150, y: 10 } });
  };
  /** Type a program in place of the one there. */
  const write = async (text) => {
    await enter();
    await page.keyboard.press('Control+A');
    await page.keyboard.insertText(text);
    check(await code.inputValue() === text, 'it is not what was typed');
  };
  /** Wait for the compiler to have spoken of what is there. */
  const judged = (words) => until(async () => (
    await page.locator('.code-verdict:not(.stale)').count()
      && words.test(await verdict.textContent())), `the verdict ${words}`);
  /** The cost beside a line. */
  const beside = async (line) => (await page.locator('.code-line')
    .nth(line - 1).locator('.code-costs').textContent());

  if (part === 'first') {
    await press('save/1');
    await page.locator('.level-main').waitFor();
    if (await control('icons/away').count()) await press('icons/away');
    await press('map');
    await press('chapter/hacker');
    await page.locator('.map[aria-label="Hacker"]').waitFor();
    check(await page.locator('.place').count() === 8
      && await page.locator('.place.open').count() === 1,
          'not just the first of eight levels is open');
    await fits('the map');
    await press('level/hacker-1');
    await page.waitForURL(/level\/hacker-1$/);
    await page.locator('.level-main').waitFor();
    check(!(await page.locator('.new-icons').count()), 'cards are unlocked');
    check(await said(page.locator('.level-chapter')) === 'Hacker',
          'it is not of Hacker');
    await reach('code');
    check(await code.inputValue() === programs.first, 'not the given program');
    await judged(/ticks straight through/);
    await fits('the first level');
    for (const [way, css] of [['numbers', '.over.numbers'], ['code/costs', '.costs-read'],
                              ['code/words', '.listed'], ['hint', '.hint']]) {
      await press(way);
      await page.locator('.put-away').waitFor();
      if (css !== '.over.numbers') await page.locator(css).first().waitFor();
      await fits(`${way} opened`);
      await putAway();
    }

    // --- what it is given wins
    await press('fight');
    check(await skipped(page) === 'You win', 'what is given does not win');
    await fits('the end of it');
    await press('workshop');

    // --- refused, and not fought
    const broken = programs.walk.replace('move(NORTH);', 'move(NORTH)');
    check(broken !== programs.walk, 'there is nothing to break');
    const at = broken.split('\n').findIndex(
      (line) => line.includes('move(NORTH)')) + 1;
    await write(broken);
    await judged(new RegExp(`line ${at}: expected ';'`));
    check((await beside(at)).startsWith(`✖${at}`)
      && await page.locator('.code-line.bad').count() === 1,
          'the line is not marked');
    await fits('a program that is refused');
    await until(async () => new RegExp(`Runner: line ${at}: expected ';'`)
      .test(await page.locator('.line').textContent()), 'the refusal');
    check(await control('fight').isDisabled(), 'it may be fought');
    await fits('a fight that is refused');

    // --- mended, and won with everything
    await write(programs.walk);
    await until(() => control('fight').isEnabled(), 'it may be fought again');
    await press('fight');
    check(await skipped(page) === 'You win', 'the short one does not win');
    check(await page.locator('.earned .met').count() === 3,
          `it earns ${await said(page.locator('.earned'))}`);
    check((await said(control('onward'))).startsWith('NEXT LEVEL'),
          'there is no level after it');
    await press('onward');
    await page.waitForURL(/level\/hacker-2$/);
    await page.locator('.level-main').waitFor();
    await reach('code');
    check(await code.inputValue() === programs.walk,
          'the second is not begun from the first');
    await fits('the second level');
    return;
  }

  if (part === 'types') {
    const key = 'hacker-1';
    const before = JSON.stringify(await army(page));
    await openLevel(page, base, key);
    await press('numbers');
    await design({ attack: 1, health: 5, energy: 12, compute: 2 });
    await putAway();
    await until(async () => (await typesOf(key))[0].health === 5
      && (await typesOf(key))[0].compute === 2, 'the statistics kept');
    await judged(/at most 200 a turn/);
    await press('looks');
    await reach('looks/name');
    if (keys) {
      await tabTo(page, control('looks/name'), 'the name');
      await page.keyboard.press('Control+A');
      await page.keyboard.type('Scout');
      await page.keyboard.press('Enter');
    } else {
      await control('looks/name').fill('Scout');
      await press('looks/save');
    }
    await until(async () => (await typesOf(key))[0].name === 'Scout'
      && (await formation(page, key)).units.every(
        (unit) => unit.type === 'Scout'), 'the name kept');
    await fits('its looks');
    await putAway();

    // --- without compute there is nothing to write
    await press('numbers');
    await press('compute/lower');
    await press('compute/lower');
    await putAway();
    await page.locator('.no-controller').waitFor({ state: 'attached' });
    check(!(await code.count()), 'what cannot think has a program');
    await fits('a type that cannot think');

    // --- the only type is removed, for one from Workshop
    await press('looks');
    await press('remove');
    await press('remove/confirm');
    await until(async () => !(await typesOf(key)).length, 'it removed');
    await fits('no type');
    await press('bring/Runner');
    await until(async () => /\/\*.*\*\/|\/\//s.test(
      (await typesOf(key)).map((type) => type.program).join()), 'it as C');
    await reach('code');
    await judged(/ticks straight through/);
    const [brought] = await typesOf(key);
    check(brought.name === 'Runner'
      && await code.inputValue() === brought.program, 'it is not shown');
    await fits('a type from Workshop');
    check(JSON.stringify(await army(page)) === before,
          'the army of Workshop has changed');
    check(await control('tab/add').count() === 0
      && /allows 1 type\./.test(await page.locator('.tabs').textContent()),
          'a second is offered where there is room for one');
    return;
  }

  if (part === 'study') {
    const key = 'hacker-1';
    await openLevel(page, base, key);
    await reach('code');
    await press('fight');
    await skipped(page);
    await press('study');
    await page.locator('.scrubber').waitFor();
    await reach('board');
    for (let back = 0; back < 2; back += 1) {
      if (keys) await page.keyboard.press('ArrowLeft');
      else await press('study/back');
    }
    await page.locator('.board.arriving').waitFor({ state: 'detached' });
    if (!(await page.locator('.ran-listing').count())) {
      // it is chosen on the board, wherever it has got to
      const unit = page.locator('.board .unit.mine').first();
      const [x, y] = await unit.evaluate(
        ({ dataset }) => [Number(dataset.x), Number(dataset.y)]);
      await square(x, y);
    }
    await page.locator('.ran-listing').waitFor({ state: 'attached' });
    const { fight } = await kept(page, `/campaign/steps/${key}/fights/latest`);
    const turn = Number(/Turn (\d+)/.exec(
      await page.locator('.turn-now').textContent())[1]);
    check(fight.turns.includes(turn), `there is no turn ${turn}`);
    const { ran } = (await kept(page,
      `/campaign/steps/${key}/fights/latest/turns/${turn}`)).turn.traces
      .find((trace) => 'ran' in trace);
    const marked = await page.locator('.ran-listing tr.ran .number')
      .allTextContents();
    check(ran.length && marked.join() === ran.join(),
          `the lines ${marked} are marked and ${ran} ran`);
    check((await page.locator('.ran-listing tr.ran .mark-words').first()
      .textContent()).trim() === 'ran', 'it is told by colour alone');
    check((await page.locator('.ran-listing code').allTextContents())
      .join('\n').trim() === (await programOf(key, 'Runner')).trim(),
          'it is not the code as it was written');
    await reach('page').catch(() => {});
    await fits('the code with what ran');
    if (!phone && !keys) {
      // the least room there is for a study's line: an editor beside it, and
      // the small map of a zoomed board
      await press('zoom');
      await page.locator('.board .square[data-x="7"][data-y="12"]').click();
      await page.locator('.small-map').waitFor();
      await fits('a study zoomed in beside the code');
    }
    // every tool there is, before a fight is begun again
    await press('try');
    await reach('board');
    for (const tool of ['hint', 'study', 'clear', 'reset']) {
      await control(tool).waitFor();
    }
    await fits('every tool beside the code');
    return;
  }

  if (part === 'sizes') {
    const small = size ? [40, 95] : [24, 52];
    const less = control('code/less');
    const more = control('code/more');
    /** What of the program is in view, and whether the costs stand by it. */
    const seen = () => page.evaluate(() => {
      const sheet = document.querySelector('.code-sheet');
      const area = sheet.querySelector('.code-text');
      const rows = [...sheet.querySelectorAll('.code-line')];
      const style = getComputedStyle(area);
      const pen = document.createElement('canvas').getContext('2d');
      pen.font = style.font;
      const one = rows[0].getBoundingClientRect().height;
      const total = rows.reduce(
        (all, row) => all + row.getBoundingClientRect().height, 0);
      return { px: parseFloat(style.fontSize), lines: sheet.clientHeight / one,
        across: (area.clientWidth - parseFloat(style.paddingLeft)
          - parseFloat(style.paddingRight)) / pen.measureText('0').width,
        apart: Math.abs(total - area.scrollHeight),
        tall: rows[3].getBoundingClientRect().height / one,
        beside: getComputedStyle(rows[0].querySelector('.code-at')).fontSize,
        // a number stands at the first row of its line
        off: Math.max(...rows.slice(0, 8).map((row) => Math.abs(
          row.querySelector('.code-at').getBoundingClientRect().top
            - row.getBoundingClientRect().top))) };
    });
    const top = () => page.evaluate(() => {
      const from = document.querySelector('.code-sheet').scrollTop;
      return [...document.querySelectorAll('.code-line')].findIndex(
        (row) => row.offsetTop + row.offsetHeight > from + 1);
    });
    const inView = (line) => page.evaluate((at) => {
      const sheet = document.querySelector('.code-sheet').getBoundingClientRect();
      const row = document.querySelectorAll('.code-line')[at]
        .getBoundingClientRect();
      return row.bottom > sheet.top && row.top < sheet.bottom;
    }, line);
    // the server takes its time over everything
    await page.route(/\/(campaign|_\/program)\b/, async (route) => {
      await new Promise((go) => { setTimeout(go, 200); });
      await route.continue().catch(() => {});
    });
    await openLevel(page, base, 'hacker-1');
    await reach('code');
    check((await seen()).px === 14.4, 'it does not begin at the size it was');
    check(await more.getAttribute('aria-disabled') === 'true'
      && await less.getAttribute('aria-disabled') === 'false',
          'the largest does not say that it is');

    // the longest name there may be, beside them
    const name = async (called) => {
      await press('looks');
      await reach('looks/name');
      await control('looks/name').fill(called);
      await press('looks/save');
      await putAway();
      await reach('code');
      await until(async () => (await said(page.locator('.type-name .name')))
        === called, `the name ${called}`);
    };
    await name('W'.repeat(24));
    await fits('the longest name');
    await name('Runner');

    // a wide line, one that is refused, and enough to scroll
    const wide = `    int far = 1${' + 1'.repeat(60)};`;
    const text = ['#include <unit.h>', '', 'int main(void) {', wide, '    nope;',
                  ...Array.from({ length: 120 }, (_, at) => `    int v${at} = 1;`),
                  '}'].join('\n');
    await write(text);
    await judged(/line 5: /);
    // in the middle of it, with something just typed
    const place = text.indexOf('    int v60');
    await page.evaluate((at) => {
      const area = document.querySelector('.code-text');
      area.focus();
      area.setSelectionRange(at, at);
      document.querySelectorAll('.code-line')[60].scrollIntoView();
    }, place);
    await page.keyboard.insertText('/*x*/');
    const typed = text.slice(0, place) + '/*x*/' + text.slice(place);
    const at = await top();
    const px = [];
    for (const wanted of [3, 2, 1]) {
      await press('code/less');
      await until(async () => new RegExp(`Text size ${wanted} of 4`).test(
        await page.locator('#told').textContent()), 'the size told');
      check(await inView(at), `the line at the top is lost at ${wanted}`);
      check(await code.inputValue() === typed, 'what was typed is lost');
      check(await code.evaluate((node) => node.selectionStart)
        === place + 5, 'the caret has moved');
      if (keys) {
        check(await focused(page) === 'code/less', 'the keyboard has gone');
      } else {
        check(await focused(page) === 'code', 'the program was left');
      }
      await fits(`the text at size ${wanted}`);
      const now = await seen();
      px.push(now.px);
      check(now.apart < 2 && now.off < 2 && parseFloat(now.beside) === now.px,
            `the text and its costs part: ${JSON.stringify(now)}`);
    }
    check(px.join() === '12,10,8', `the sizes are ${px}`);
    const tiny = await seen();
    check(tiny.lines >= small[0] && tiny.across >= small[1] && tiny.tall > 1.9,
          `too little is in view: ${JSON.stringify(tiny)}`);
    await judged(/line 5: /);
    check((await beside(5)).startsWith('✖5'), 'the refused line is not marked');
    check(await less.getAttribute('aria-disabled') === 'true',
          'the smallest does not say that it is');
    await press('code/less');
    check((await seen()).px === 8, 'it goes smaller yet');

    // typing goes on from where the caret was
    if (keys) await enter();
    await page.keyboard.insertText('/*y*/');
    if (!keys) {
      check(await code.inputValue()
        === typed.replace('/*x*/', '/*x*//*y*/'), 'it is typed elsewhere');
      // and what was typed before the change can still be undone
      await page.keyboard.press('Control+Z');
      await page.keyboard.press('Control+Z');
      check(await code.inputValue() === text, 'it cannot be undone');
    }

    // --- remembered, on every level, and when what is kept makes no sense
    await page.goto(`${base}/#/campaign`);
    await page.locator('.map').waitFor();
    await page.reload();
    await openLevel(page, base, 'hacker-1');
    await reach('code');
    check((await seen()).px === 8, 'the size is not remembered');
    await press('code/more');
    check((await seen()).px === 10, 'it does not grow');
    for (const odd of ['7', '"length"', '1.5', 'null', '{']) {
      await page.evaluate((kept) => localStorage.setItem(
        'board-game/code-size', kept), odd);
      await page.reload();
      await openLevel(page, base, 'hacker-1');
      await reach('code');
      check((await seen()).px === 14.4, `${odd} is taken for a size`);
    }
    return;
  }

  if (part === 'typing') {
    const key = 'hacker-1';
    // the server takes its time over everything
    await page.route(/\/(campaign|_\/program)\b/, async (route) => {
      await new Promise((go) => { setTimeout(go, 250); });
      await route.continue().catch(() => {});
    });
    await openLevel(page, base, key);
    // a program of 200 lines, with one of them far wider than the editor
    const long = `    int far = 1${' + 1'.repeat(60)};`;
    const text = ['#include <unit.h>', '', 'int main(void) {', long,
                  ...Array.from({ length: 194 }, (_, at) => `    int v${at} = 1;`),
                  '    move(NORTH);', '}'].join('\n');
    const places = () => page.evaluate(() => ['.stage', '.shop', '.fight', '.figures']
      .map((css) => document.querySelector(css).getBoundingClientRect())
      .map(({ x, y, width, height }) => [x, y, width, height].map(Math.round)
        .join()).join(' '));
    await reach('code');
    await judged(/ticks/);
    const was = await places();
    await write(text);
    await judged(/ticks straight through/);
    check(await page.locator('.code-line').count() === 200, 'not 200 lines');
    check(await places() === was, `it moves the level: ${was} ${await places()}`);
    // the text and what is beside it, line against line, where a line wraps
    const wrapped = await page.evaluate(() => {
      const sheet = document.querySelector('.code-sheet');
      const area = sheet.querySelector('.code-text');
      const rows = [...sheet.querySelectorAll('.code-line')];
      const one = rows[0].getBoundingClientRect().height;
      return { tall: rows[3].getBoundingClientRect().height / one,
               total: rows.reduce((all, row) => all
                 + row.getBoundingClientRect().height, 0),
               text: area.scrollHeight, area: area.clientHeight,
               wide: sheet.scrollWidth - sheet.clientWidth,
               scrolls: sheet.scrollHeight > sheet.clientHeight };
    });
    check(wrapped.tall > 1.9, 'the wide line is not carried on');
    check(Math.abs(wrapped.total - wrapped.text) < 2
      && wrapped.area >= wrapped.text - 1,
          `the text and its costs part: ${JSON.stringify(wrapped)}`);
    check(wrapped.wide <= 0 && wrapped.scrolls, 'it scrolls sideways');
    await fits('a long program');
    check(await beside(5) === '51' || /^5\d+$/.test(await beside(5)),
          `line 5 costs "${await beside(5)}"`);

    // --- typed into the middle of, while checks and changes come and go
    const place = text.indexOf('    int v100');
    await page.evaluate((at) => {
      const area = document.querySelector('.code-text');
      area.focus();
      area.setSelectionRange(at, at);
      area.setAttribute('data-same', '');
    }, place);
    const words = '    sleep(1);  /* f x Delete */\n';
    for (const letter of words) {
      if (letter === '\n') await page.keyboard.press('Enter');
      else await page.keyboard.type(letter);
      await page.waitForTimeout(40);
    }
    await judged(/ticks straight through/);
    check(await focused(page) === 'code'
      && await page.locator('.code-text[data-same]').count() === 1,
          'the editor is not the one that was typed in');
    check(await code.evaluate((node) => node.selectionStart)
      === place + words.length, 'the caret has moved');
    const typed = text.slice(0, place) + words + text.slice(place);
    check(await code.inputValue() === typed, 'something typed was lost');
    check(await page.locator('.board .unit.mine').count() === 1,
          'a key typed worked the level');
    await until(async () => await programOf(key, 'Runner') === typed,
                'it kept');
    // the caret's line is in sight
    const sight = () => page.evaluate(() => {
      const sheet = document.querySelector('.code-sheet').getBoundingClientRect();
      const area = document.querySelector('.code-text');
      const line = area.value.slice(0, area.selectionStart).split('\n').length;
      const row = document.querySelectorAll('.code-line')[line - 1]
        .getBoundingClientRect();
      return row.top >= sheet.top - 1 && row.bottom <= sheet.bottom + 1
        && row.top >= 0 && row.bottom <= window.innerHeight;
    });
    check(await sight(), 'the line being typed is out of sight');

    if (phone) {
      // its keyboard takes half of the window, and gives it back
      await page.setViewportSize({ width: 360, height: 340 });
      await turnedIn(page);
      await until(sight, 'the line in sight above the keyboard');
      check(await focused(page) === 'code', 'the keyboard was taken away');
      await page.keyboard.type('hold();');
      await until(sight, 'the line in sight as it is typed');
      if (shots) await page.screenshot({ path: `${shots}/hacker-keyboard.png` });
      await page.setViewportSize({ width: 360, height: 640 });
      await turnedIn(page);
      check(await page.locator('.fight').isVisible(), 'there is no FIGHT');
      await fits('the keyboard gone again');
      for (const _ of 'hold();') await page.keyboard.press('Backspace');
    }

    // --- `Tab` leaves it, and what is typed at the last is kept
    await page.keyboard.type('hold();');
    await page.keyboard.press('Tab');
    await until(async () => await focused(page) === 'code/costs',
                'the keyboard going on to the next control');
    check(await code.inputValue() !== typed, 'the last of it is lost');
    await page.keyboard.press('Shift+Tab');
    check(await focused(page) === 'code', 'there is no way back in');

    // --- half a line written, and the level left and come back to
    await enter();
    await page.keyboard.press('Control+Home');
    await page.keyboard.insertText('int half = ');
    const half = await code.inputValue();
    await page.goto(`${base}/#/campaign`);
    await page.locator('.map').waitFor();
    await openLevel(page, base, key);
    await reach('code');
    check(await code.inputValue() === half, 'what was typed is not there');
    await judged(/line \d+: /);

    // --- typed and fought at once, with nothing waited for
    await enter();
    await page.keyboard.press('Control+A');
    await page.keyboard.insertText('#include <unit.h>\nint main(void) { move(NORTH); }\n');
    await press('fight');
    check(await skipped(page) === 'You win', 'what was typed was not fought');
    return;
  }

  // the last level, with everything typed in
  const key = 'hacker-8';
  await openLevel(page, base, key);
  // what was won before is there: it makes way
  for (const { name } of await typesOf(key)) {
    await until(async () => await control(`tab/${name}`).count()
      || await control('tab').count(), 'the types');
    if (await control(`tab/${name}`).count()) await press(`tab/${name}`);
    await press('looks');
    await press('remove');
    await press('remove/confirm');
    await until(async () => !(await typesOf(key)).some(
      (type) => type.name === name), `${name} removed`);
  }
  for (const [index, type] of solution.types.entries()) {
    if (index) await press('tab/add');
    await press(`sprite/${type.sprite}`);
    const { name } = await until(async () => (await typesOf(key))[index],
                                 'a type made');
    await page.locator('.type-name .name', { hasText: name })
      .waitFor({ state: 'attached' });
    await press('numbers');
    await design(type);
    await putAway();
    await write(type.program);
    await judged(/ticks straight through/);
    await until(async () => await programOf(key, name) === type.program,
                `the code of ${type.name} kept`);
    await fits(`the code of ${type.name}`);
    type.called = name;
  }
  const standing = async () => (await formation(page, key)).units;
  for (const unit of await standing()) {
    await square(unit.x, unit.y);
    await press('unit/back');
    await until(async () => !(await standing()).some(
      (each) => each.name === unit.name), `${unit.name} taken back`);
  }
  for (const unit of solution.units) {
    const { called } = solution.types.find((type) => type.name === unit.type);
    if (!(await page.locator('.type-name .name').allTextContents())
      .includes(called)) {
      await press(await control(`place/${called}`).isVisible()
        ? `place/${called}` : `tab/${called}`);
    }
    await square(unit.x, unit.y);
    await until(async () => (await standing()).some(
      (each) => each.x === unit.x && each.y === unit.y),
                `a ${unit.type} at (${unit.x}, ${unit.y})`);
  }
  const { x, y } = solution.flag;
  await page.locator(`.board .unit.mine[data-x="${x}"][data-y="${y}"]`)
    .waitFor({ state: 'attached' });
  await square(x, y);
  await page.locator('.line.picked').waitFor();
  if (await control('unit/flag').count()) await press('unit/flag');
  await until(async () => (await standing()).some((each) => each.flag
    && each.x === x && each.y === y), 'the flag given');
  await fits('the army');
  await press('fight');
  check(await skipped(page) === 'You win', 'the last of Hacker is not won');
  check(await page.locator('.earned .met').count() === 3,
        `it earns ${await said(page.locator('.earned'))}`);
  await fits('the end of the last');
  await press('onward');
  await page.locator('.map[aria-label="Hacker"]').waitFor();
  await fits('the map after the last');
});
