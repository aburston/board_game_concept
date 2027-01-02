// Rows divided into pages by what fits, on a page made for it.
//
// Rows of uneven heights, some side by side, are each on one page and in
// order, and no page has more than fits. The button turns to the next and
// round to the first, says which it is, and is not there for one page. A row
// that is asked for is turned to; one being worked on is in sight when the
// window changes. Where a row cannot fit, or the window is too small, all are
// shown and the page scrolls.

const fs = require('fs');
const path = require('path');
const { walk, check, focused } = require('./walk.cjs');

walk(async (page, { base }) => {
  await page.route(`${base}/pages.html`, (route) => route.fulfill({
    contentType: 'text/html',
    body: fs.readFileSync(path.join(__dirname, 'pages.html'), 'utf8') }));
  const size = async (width, height) => {
    await page.setViewportSize({ width, height });
    await page.evaluate(() => new Promise((done) => {
      requestAnimationFrame(() => requestAnimationFrame(done));
    }));
  };
  const turner = page.locator('.turn-page');
  const shown = () => page.locator('[data-number]').evaluateAll((rows) => rows
    .filter((row) => row.getClientRects().length)
    .map((row) => Number(row.dataset.number)));
  const over = () => page.evaluate(() => {
    const box = document.querySelector('.page-box');
    return Math.max(box.scrollHeight - box.clientHeight,
                    document.scrollingElement.scrollHeight
                      - window.innerHeight);
  });
  const all = Array.from({ length: 27 }, (_each, number) => number);
  const round = async (where) => {
    const seen = [];
    const [, count] = /1 of (\d+)/.exec(await turner.innerText());
    for (let at = 1; at <= Number(count); at += 1) {
      check((await turner.innerText()).startsWith(`${at} of ${count}`),
            `${where}: page ${at} says ${await turner.innerText()}`);
      check(await over() <= 0, `${where}: page ${at} has more than fits`);
      seen.push(...await shown());
      await turner.click();
    }
    check(seen.join() === all.join(), `${where}: the rows seen are ${seen}`);
    check((await turner.innerText()).startsWith('1 of'),
          `${where}: the last page does not turn to the first`);
    return Number(count);
  };

  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto(`${base}/pages.html`);
  await turner.waitFor();
  const small = await round('at 360 by 640');
  await size(1280, 800);
  check(await round('at 1280 by 800') < small, 'more room has no fewer pages');

  // --- a page holds as much as fits
  const spare = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('[data-number]')];
    const seen = rows.filter((row) => row.getClientRects().length);
    const next = rows[seen.length];
    next.hidden = false;
    const { height } = next.getBoundingClientRect();
    next.hidden = true;
    const box = document.querySelector('.page-box').getBoundingClientRect();
    return box.bottom - seen[seen.length - 1].getBoundingClientRect().bottom
      - height;
  });
  check(spare < 0, `the next row would have fitted, with ${spare} to spare`);

  // --- side by side, never apart
  for (let height = 640; height < 800; height += 20) {
    await size(1280, height);
    await page.evaluate(() => window.reach('row/20'));
    const seen = await shown();
    check([20, 21, 22].every((number) => seen.includes(number)),
          `three side by side are divided at ${height}: ${seen}`);
  }

  // --- asked for, and in sight through a change of the window
  await size(1280, 800);
  await page.evaluate(() => window.reach('row/14'));
  for (const [width, height] of [[360, 640], [1280, 700], [360, 900],
                                 [800, 660]]) {
    await size(width, height);
    check((await shown()).includes(14) && await focused(page) === 'row/14',
          `row 14 is out of sight at ${width} by ${height}`);
  }
  // drawn again, the page is the same
  const before = (await shown()).join();
  await page.evaluate(() => window.draw(20));
  check((await shown()).join() === before, 'drawing again turned the page');

  // --- the keyboard stays on the button, and a reader is told
  await turner.focus();
  await page.keyboard.press('Enter');
  check(await focused(page) === 'page', 'the keyboard left the button');
  check((await turner.innerText()).startsWith(
    await page.locator('#told').innerText())
    && /^page \d+ of \d+: /.test(await turner.getAttribute('aria-label')),
        'a reader is not told the page');

  // --- one page
  await page.evaluate(() => window.draw(3));
  check(!(await turner.isVisible()) && (await shown()).length === 3,
        'one page has a button to turn it');

  // --- too small, or too large a letter: everything, and the page scrolls
  await page.evaluate(() => window.draw(20));
  const whole = async (where) => {
    check((await shown()).join() === all.join() && !(await turner.isVisible()),
          `${where}: not every row is shown`);
    check(await over() > 0, `${where}: the page does not scroll`);
    check(await page.locator('[data-number="26"]').evaluate((row) => {
      window.scrollTo(0, document.scrollingElement.scrollHeight);
      return row.getBoundingClientRect().bottom <= window.innerHeight + 1;
    }),
          `${where}: the last row cannot be reached`);
  };
  await size(640, 360);
  await whole('at 640 by 360');
  await size(1280, 800);
  check(await turner.isVisible(), 'the pages do not come back');
  await page.evaluate(() => {
    document.documentElement.style.fontSize = '200px';
  });
  await size(1280, 801);
  await whole('with letters too large');
});
