// What does not fit is on another page.
//
// A box of rows shows as many of them as it has room for, and a button under
// it turns to the rest. Every row is always in the document: the ones on
// other pages are `hidden`, which keeps them from the keyboard and from a
// reader too. A row, marked `data-row`, is never divided; what stand side by
// side, as icons in a tray do, are one row between them.
//
// Nothing here knows how high anything is. It is measured, once the rows are
// on the screen and before they are painted, so a longer word or a larger
// letter moves a row to the next page rather than out of sight. Where even
// one row cannot fit, or the window is smaller than `FLOOR`, `<body>` is
// `loose`: every row is shown and the page scrolls as pages do.

const FLOOR = '(max-width: 359px), (max-width: 899px) and (max-height: 639px),'
  + ' (max-height: 479px)';

const pagers = new WeakMap();

/** What turns the pages this node is on, or null. */
export function pagerOf(node) {
  const paged = node && node.closest('.paged');
  return (paged && pagers.get(paged)) || null;
}

/**
 * A box of rows and the button that turns its pages.
 *
 * `rows` are nodes, each a row or holding rows, `foot` what stands beside the
 * button on every page, and `held` an object the caller keeps, in which the
 * page is remembered from one drawing to the next. `held.find(row)`, if it is
 * there, picks the row to open at the first time. `onTurn(page, count)` is
 * told when the button is pressed.
 */
export function renderPages(ui, { rows, foot, held, onTurn }) {
  const { element, button, relabel } = ui;
  const box = element('div', { class: 'page-box' }, rows);
  for (const row of box.children) {
    if (!row.matches('[data-row]') && !row.querySelector('[data-row]')) {
      row.dataset.row = '';
    }
  }
  const all = [...box.querySelectorAll('[data-row]')];
  const holders = new Set();
  for (const row of all) {
    for (let up = row.parentElement; up !== box; up = up.parentElement) {
      holders.add(up);
    }
  }
  let pages = [all];
  let page = 0;

  const show = (wanted) => {
    page = Math.min(Math.max(wanted, 0), pages.length - 1);
    const shown = new Set(pages[page]);
    for (const row of all) row.hidden = !shown.has(row);
    for (const holder of holders) {
      holder.hidden = !all.some((row) => shown.has(row)
        && holder.contains(row));
    }
    const says = `${page + 1} of ${pages.length}`;
    relabel(turner, 'page', says);
    turner.setAttribute('aria-label', `page ${says}: show the next`);
  };
  const pageOf = (row) => pages.findIndex((each) => each.includes(row));
  const remember = () => {
    held.page = page;
    held.row = all.indexOf(pages[page][0]);
    held.first = held.row;
  };
  const turn = () => {
    show((page + 1) % pages.length);
    remember();
  };
  const turner = button('page', '1 of 1', () => {
    turn();
    if (onTurn) onTurn(page + 1, pages.length);
  }, { class: 'turn-page', 'data-focus': 'page' });
  const paged = element('div', { class: 'paged' }, box,
    element('div', { class: 'page-foot' }, foot || null, turner));

  /** Divide the rows again, and say whether each fits on a page. */
  const divide = (loose) => {
    for (const node of [...all, ...holders]) node.hidden = false;
    turner.hidden = true;
    pages = [all];
    if (loose || !all.length) {
      show(0);
      return true;
    }
    // rows that stand side by side go together
    const lines = [];
    for (const row of all) {
      const { top, bottom } = row.getBoundingClientRect();
      const last = lines[lines.length - 1];
      if (last && top < last.bottom - 1) {
        last.rows.push(row);
        last.bottom = Math.max(last.bottom, bottom);
      } else lines.push({ rows: [row], top, bottom });
    }
    // where something has come to stand under the rows, what is in sight stays
    // where it is and only what no longer fits goes over: the page goes on
    // beginning with the row it began with, until there is more room again
    const { clientWidth: width, clientHeight: height } = box;
    if (held.width !== width || height > held.height) held.begins = null;
    else if (height < held.height) held.begins = held.first;
    const begins = held.begins ? lines.findIndex(
      (line) => line.rows.includes(all[held.begins])) : -1;
    let room = height + 0.5;
    let fits = true;
    if (lines[lines.length - 1].bottom - lines[0].top > room) {
      relabel(turner, 'page', '1 of 1');
      turner.hidden = false;
      room = box.clientHeight + 0.5;
      const divided = [];
      let from = 0;
      lines.forEach((line, at) => {
        if (line.bottom - line.top > room) fits = false;
        if (at === begins && at > from) {
          divided.push(lines.slice(from, at));
          from = at;
          return;
        }
        if (line.bottom - lines[from].top <= room) return;
        // a heading goes over with what it is the heading of
        const heads = at - 1 > from && 'heads' in lines[at - 1].rows[0].dataset;
        const next = heads ? at - 1 : at;
        if (next > from) divided.push(lines.slice(from, next));
        from = next;
      });
      divided.push(lines.slice(from));
      pages = divided.map((each) => each.flatMap((line) => line.rows));
    }
    // the same room as before: the same page. Another: the page of what was
    // being worked on, or else of what was in sight
    const size = `${box.clientWidth}x${Math.round(box.clientHeight)}`;
    const now = document.activeElement;
    const working = box.contains(now) ? now.closest('[data-row]') : null;
    if (held.page === undefined) {
      show(held.find ? pageOf(all.find(held.find)) : 0);
      remember();
    } else if (working) show(pageOf(working));
    else if (held.size === size) show(held.page);
    else show(pageOf(all[Math.min(held.row, all.length - 1)]));
    held.page = page;
    held.first = all.indexOf(pages[page][0]);
    held.size = size;
    held.width = width;
    held.height = height;
    return fits;
  };

  pagers.set(paged, {
    divide, turn, turner, box,
    count: () => pages.length,
    /** Turn to the page a node is on. */
    turnTo(node) {
      const row = node.closest('[data-row]');
      if (!row || !box.contains(row) || pages.length < 2) return;
      const wanted = pageOf(row);
      if (wanted !== page) show(wanted);
      held.page = page;
      held.row = all.indexOf(row);
      held.first = all.indexOf(pages[page][0]);
    },
  });
  return paged;
}

let watched = null;

/**
 * Divide everything that is on the screen into its pages. To be called once
 * what was drawn is in the document, before anything is painted.
 */
export function dividePages() {
  const { body } = document;
  const shown = () => [...document.querySelectorAll('.paged')]
    .filter((node) => node.getClientRects().length);
  let loose = window.matchMedia(FLOOR).matches;
  body.classList.toggle('loose', loose);
  if (!loose) {
    // what has no pages must have room as well: `data-fits` names it
    const fits = shown().map((node) => pagers.get(node).divide(false))
      .every(Boolean)
      && [...document.querySelectorAll('[data-fits]')].every((node) => (
        !node.getClientRects().length
          || node.scrollHeight <= node.clientHeight + 1));
    loose = !fits;
    body.classList.toggle('loose', loose);
  }
  if (loose) for (const node of shown()) pagers.get(node).divide(true);
  watch(shown());
}

// a window made larger or smaller, or letters made so, divides them again
const sizeOf = (node) => `${node.clientWidth}x${node.clientHeight}`;
let sizes = new Map();

function watch(paged) {
  if (watched) watched.disconnect();
  sizes = new Map(paged.map((node) => [node, sizeOf(node)]));
  watched = new ResizeObserver(() => {
    if ([...sizes].some(([node, size]) => node.isConnected
        && sizeOf(node) !== size)) dividePages();
  });
  for (const node of paged) watched.observe(node);
}

window.addEventListener('resize', () => {
  if (document.querySelector('.paged, [data-fits]')) dividePages();
});
