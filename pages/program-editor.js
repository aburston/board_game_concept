// Where a program is written: its text, with what each line costs beside it,
// what the compiler says of it, the table of costs and the machine code. The
// armoury and the levels of Hacker both write in this one.
//
// The text is a plain `textarea`, laid over a copy of itself that cannot be
// seen. The copy has a row to each line, wrapped as the textarea wraps it, and
// it is what gives a line's cost its place and the textarea its height. The two
// scroll as one.
//
// This is the one part of a screen that changes itself while it is there. What
// is typed changes the copy, the costs and the verdict in their places and
// draws nothing else, so that the caret stays where it is, what was typed can
// be undone and a phone's keyboard stays up. Whoever redraws the screen leaves
// it alone while `isWriting()`.

import * as api from './api.js';
import { state, element, button, tell } from './app.js';

// how long after the last key the compiler is asked
const PAUSE = 400;
const AGAIN = 3000;

// what the compiler has said, by the text it was said of: the last few
const said = new Map();
const HELD = 12;

/** What the compiler said of this text, or null where it has not yet. */
export const checkOf = (text) => said.get(text) || null;

async function check(text, compute) {
  if (!said.has(text)) {
    const answer = await api.checkProgram(text, compute);
    said.set(text, answer);
    if (said.size > HELD) said.delete(said.keys().next().value);
  }
  return said.get(text);
}

/** Whether the keyboard is in a program. */
export const isWriting = () => Boolean(document.activeElement
  && document.activeElement.classList.contains('code-text')
  && document.activeElement.isConnected);

// --- how large the text is
//
// It is the browser's to remember and not the save's: what can be read is a
// matter of the screen. No size is under 8 pixels, as an Android WebView, which
// the app is drawn in, draws nothing smaller unless it is told to.

const KEPT = 'board-game/code-size';
// each its text's height and its lines', in the text's own; the first is
// what it is where none was chosen
const SIZES = [['0.9rem', 1.45], ['0.75rem', 1.35], ['0.625rem', 1.3],
               ['0.5rem', 1.2]];

let size = (() => {
  try {
    const kept = JSON.parse(window.localStorage.getItem(KEPT));
    return Number.isInteger(kept) && SIZES[kept] ? kept : 0;
  } catch {
    return 0;
  }
})();

function keepSize(next) {
  size = next;
  try {
    window.localStorage.setItem(KEPT, JSON.stringify(size));
  } catch {
    // a browser that keeps nothing holds it for as long as the page is open
  }
}

function dressSheet(sheet) {
  const [height, line] = SIZES[size];
  sheet.style.setProperty('--code-size', height);
  sheet.style.setProperty('--code-line', line);
}

/** Give a sheet another size, with the line at its top still there. */
function resize(sheet, next) {
  const rows = [...sheet.querySelectorAll('.code-line')];
  const from = sheet.scrollTop;
  const top = rows.find((row) => row.offsetTop + row.offsetHeight > from);
  const into = top && (from - top.offsetTop) / top.offsetHeight;
  keepSize(next);
  dressSheet(sheet);
  if (top) sheet.scrollTop = top.offsetTop + into * top.offsetHeight;
}

/** The buttons that make a sheet's text smaller and larger. */
function sizeButtons(sheet) {
  const by = (step, icon, css, says) => {
    const node = button(icon, null, () => {
      const next = size + step;
      if (!SIZES[next]) return;
      resize(sheet, next);
      dress();
      tell(`Text size ${SIZES.length - size} of ${SIZES.length}`);
    }, { class: `small ${css}`, title: says, 'aria-label': says,
         'data-focus': `code/${css}`, bare: 'step' });
    // the keyboard stays in the program, and a phone's stays up
    node.addEventListener('mousedown', (event) => event.preventDefault());
    return node;
  };
  const less = by(1, 'text-smaller', 'less', 'smaller text');
  const more = by(-1, 'text-larger', 'more', 'larger text');
  const dress = () => {
    less.setAttribute('aria-disabled', String(!SIZES[size + 1]));
    more.setAttribute('aria-disabled', String(!SIZES[size - 1]));
  };
  dress();
  return element('span', { class: 'text-sizes', role: 'group',
                           'aria-label': 'the size of the text' }, less, more);
}

const perCompute = () => (state.costs && state.costs.ticks_per_compute) || 100;

/**
 * The editor: `sheet`, the text with its costs, `verdict`, what the compiler
 * says of the whole, and where it is asked to be `sized`, `sizes`, the buttons
 * that change how large the text is.
 *
 * `held` is an object the caller keeps between one drawing and the next, in
 * which where the sheet is scrolled to and where the caret is are remembered.
 * `onText(text)` is told every change, `onCheck(answer)` what the compiler
 * says of the text as it stands, or null while it has not yet, and
 * `onLeave()` that the keyboard has gone elsewhere.
 */
export function renderCodeEditor({ text, compute, label, most, held, attributes, sized,
                                   onText, onCheck, onLeave }) {
  const cap = Number(compute) * perCompute();
  const area = element('textarea', { class: 'code-text', spellcheck: 'false',
    autocapitalize: 'off', autocomplete: 'off', autocorrect: 'off',
    wrap: 'soft', maxlength: most, 'aria-label': label,
    ...(attributes || {}) });
  area.value = text;
  const copy = element('div', { class: 'code-copy', 'aria-hidden': 'true' });
  const sheet = element('div', { class: 'code-sheet' },
                        element('div', { class: 'code-page' }, copy, area));
  if (sized) dressSheet(sheet);
  const verdict = element('p', { class: 'code-verdict small' });
  let last = null;      // the last answer, shown until there is another
  let timer = null;

  const rowOf = () => {
    const row = element('div', { class: 'code-line' },
      element('span', { class: 'code-costs' },
        element('span', { class: 'code-at' }),
        element('span', { class: 'code-ticks' }),
        element('span', { class: 'code-whole' })),
      element('span', { class: 'code-row' }));
    return row;
  };
  const write = (node, words) => {
    if (node.textContent !== words) node.textContent = words;
  };

  const draw = () => {
    const now = checkOf(area.value);
    if (now) last = now;
    const lines = area.value.split('\n');
    while (copy.children.length > lines.length) copy.lastChild.remove();
    while (copy.children.length < lines.length) copy.append(rowOf());
    const costs = (last && last.lines) || [];
    lines.forEach((line, index) => {
      const row = copy.children[index];
      const [beside, words] = row.children;
      const [at, ticks, whole] = beside.children;
      const cost = costs[index] || {};
      const wrong = now && cost.error;
      // a line is as high as one with something on it
      write(words, line || '\u200b');
      write(at, wrong ? `✖${index + 1}` : String(index + 1));
      write(ticks, cost.ticks === null || cost.ticks === undefined ? ''
        : String(cost.ticks));
      write(whole, cost.function ? `ƒ${cost.function.ticks}` : '');
      whole.title = cost.function ? `${cost.function.name}() costs ${
        cost.function.ticks} as a whole, each time it is called` : '';
      row.classList.toggle('bad', Boolean(wrong));
    });
    copy.classList.toggle('stale', !now);
    verdict.classList.toggle('refused', Boolean(now && !now.ok));
    verdict.classList.toggle('stale', !now);
    verdict.replaceChildren(...saysOf(now || last, cap));
    if (now && !now.ok) area.setAttribute('aria-invalid', 'true');
    else area.removeAttribute('aria-invalid');
    if (onCheck) onCheck(now);
  };

  const ask = async () => {
    const asked = area.value;
    try {
      await check(asked, compute);
    } catch {
      // one that could not be made is not a refusal: it is asked for again,
      // while the text is still here to be asked about
      if (area.isConnected && area.value === asked) later(AGAIN);
      return;
    }
    if (area.value === asked) draw();
  };
  const later = (wait) => {
    window.clearTimeout(timer);
    timer = window.setTimeout(ask, wait);
  };

  const remember = () => {
    held.top = sheet.scrollTop;
    held.caret = [area.selectionStart, area.selectionEnd];
  };
  area.addEventListener('input', () => {
    onText(area.value);
    draw();
    if (!checkOf(area.value)) later(PAUSE);
  });
  // `Tab` and all the rest are the browser's: nothing on the screen but the
  // text hears what is typed here
  area.addEventListener('keydown', (event) => event.stopPropagation());
  area.addEventListener('blur', () => {
    remember();
    // once the keyboard has got to where it is going
    if (onLeave) window.setTimeout(onLeave, 0);
  });
  sheet.addEventListener('scroll', () => { held.top = sheet.scrollTop; });

  draw();
  if (!checkOf(area.value)) ask();
  // once it is on the page
  queueMicrotask(() => {
    if (held.caret) area.setSelectionRange(...held.caret);
    if (held.top) sheet.scrollTop = held.top;
  });
  return { sheet, verdict, sizes: sized ? sizeButtons(sheet) : null };
}

/** What there is to say of a whole program. */
function saysOf(answer, cap) {
  if (!answer) return ['Checking the program'];
  if (!answer.ok) {
    return [element('strong', {}, `✖ line ${answer.line}`),
            `: ${answer.message}`];
  }
  return [element('strong', {}, `${answer.total} ticks`),
          ` straight through, of at most ${cap} a turn `,
          answer.total > cap
            ? element('span', { class: 'tag warn' }, 'over the cap') : ''];
}

// a phone's keyboard comes up over what is being written, or takes the room of
// it: the line the caret is on is brought back into sight
const intoSight = () => {
  if (!isWriting()) return;
  const area = document.activeElement;
  const line = area.value.slice(0, area.selectionStart).split('\n').length - 1;
  const row = area.parentElement.querySelector('.code-copy').children[line];
  if (row) row.scrollIntoView({ block: 'nearest' });
};
for (const view of [window, window.visualViewport]) {
  if (view) view.addEventListener('resize', () => {
    window.requestAnimationFrame(intoSight);
  });
}

/** The table of costs, read once, for whichever screen writes programs. */
export async function readCosts() {
  if (!state.costs) state.costs = await api.programCosts().catch(() => null);
}

/** What the machine allows, in words. */
const limitsOf = (costs) => (
  `A point of compute buys ${costs.ticks_per_compute} ticks a turn, and `
  + `${costs.ticks_per_compute} ticks cost one energy. Every int, bool, `
  + `struct field and array element is one ${costs.cell_bits}-bit cell `
  + `that wraps; a program may use ${costs.memory_cells} cells, which keep `
  + 'their values between turns. An expression may hold '
  + `${costs.data_depth} values at once and calls may nest `
  + `${costs.call_depth} deep. sleep takes 1 to ${costs.max_sleep} turns.`);

/**
 * The cost table, folded beneath the editor: what each operation of the
 * language and each function of unit.h costs, each shown on a line of C
 * with what that whole line costs, then the ticks a point of compute buys
 * and the machine's limits. Nothing here is typed in by hand: the server
 * builds it by compiling each row's line, so the two cannot disagree.
 */
export function renderCostTable(costs) {
  if (!costs || !costs.operations) return null;
  const panel = element('details', { class: 'cost-table' },
    element('summary', {}, 'What each operation and function costs'));
  const operations = element('table', { class: 'costs' });
  operations.append(element('thead', {}, element('tr', {},
    element('th', {}, 'Operation'),
    element('th', { class: 'number' }, 'Ticks'),
    element('th', {}, 'For example'),
    element('th', { class: 'number' }, 'The line'))));
  let body = element('tbody', {});
  for (const row of costs.operations) {
    body.append(element('tr', {},
      element('td', {}, row.what),
      element('td', { class: 'number' }, String(row.ticks)),
      element('td', {}, element('code', {}, row.example),
              element('div', { class: 'small muted' }, row.note)),
      element('td', { class: 'number' }, String(row.line_ticks))));
  }
  operations.append(body);
  panel.append(operations);
  const functions = element('table', { class: 'costs' });
  functions.append(element('thead', {}, element('tr', {},
    element('th', {}, 'Function of unit.h'),
    element('th', { class: 'number' }, 'Ticks'),
    element('th', {}, 'What it does'),
    element('th', { class: 'number' }, 'A call'))));
  body = element('tbody', {});
  for (const row of costs.builtins) {
    body.append(element('tr', {},
      element('td', {}, element('code', {}, row.prototype)),
      element('td', { class: 'number' }, String(row.ticks)),
      element('td', {}, row.note,
              element('div', { class: 'small muted' },
                      element('code', {}, row.example))),
      element('td', { class: 'number' }, String(row.line_ticks))));
  }
  functions.append(body);
  panel.append(functions);
  panel.append(element('p', { class: 'small' }, limitsOf(costs)));
  return panel;
}

/**
 * The machine code the program compiled to, folded beneath the editor:
 * what the units run, with each line of C as a comment above the words it
 * became. Shown only to whoever opens it.
 */
export function renderMachineCode(machine) {
  const panel = element('details', { class: 'machine-code' },
    element('summary', {}, 'The machine code'));
  panel.append(machine
    ? element('pre', { class: 'machine' }, machine)
    : element('p', { class: 'small muted' },
              'The machine code appears once the program compiles.'));
  return panel;
}

/**
 * The same as rows, for where there is not the width of a table: each of the
 * language's operations and of the functions of unit.h, what it costs, and a
 * line of C with it in.
 */
export function renderCostRows(costs) {
  if (!costs || !costs.operations) {
    return [element('p', { class: 'small muted' },
                    'The costs could not be read.')];
  }
  const row = (what, { ticks, note, example, line_ticks: whole }) => (
    element('div', { class: 'cost-row', 'data-row': '' },
      element('span', {}, what),
      element('strong', {}, String(ticks)),
      element('span', { class: 'small muted' }, note,
        element('br', {}), element('code', {}, example), ` costs ${whole}`)));
  const head = (words) => element('h3', { 'data-row': '', 'data-heads': '' },
                                  words);
  return [head('Functions of unit.h'),
          ...costs.builtins.map((each) => row(
            element('code', {}, each.prototype), each)),
          head('Operations'),
          ...costs.operations.map((each) => row(each.what, each)),
          element('p', { class: 'small', 'data-row': '' }, limitsOf(costs))];
}
