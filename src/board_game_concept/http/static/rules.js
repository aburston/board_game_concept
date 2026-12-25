// The rule editor, and what a turn did with each rule.
//
// A campaign type's program is a list of rules, tried from the top each
// turn: "when <condition>, <action>". The first rule whose condition holds
// and whose action can be carried out settles the turn. Nothing is typed as
// code: a rule is a card of two icons, each chosen from a tray, with whatever
// number or signal they ask for, and it reads as a sentence.
//
// What may be chosen is the server's to say - the vocabulary it serves is
// what this campaign has unlocked and nothing else - and so is every price.
// The C the rules become and the machine code that compiles to are read
// only when somebody opens them.
//
// The functions at the top are pure, so that they can be run and checked
// outside a browser; the builders beneath them are handed `ui` - the page's
// `element` and `button` - by whoever draws with them.

import { ruleIcon } from './sprites.js';

// --- a rule as words

/** The side of a rule a vocabulary list belongs to. */
const LISTS = { when: 'conditions', do: 'actions' };

/** The entry a part of a rule names, or null where it is not offered. */
export function entryOf(vocabulary, side, id) {
  const entries = (vocabulary && vocabulary[LISTS[side]]) || [];
  return entries.find((entry) => entry.id === id) || null;
}

/** An argument as the sentence says it, or null for an entry with none. */
export function shown(entry, value) {
  const asks = entry && entry.asks;
  if (!asks) return null;
  const named = (asks.named || []).find((each) => each.value === value);
  if (named) return named.words;
  if (asks.counts) {
    return `${value} ${asks.counts}${Number(value) === 1 ? '' : 's'}`;
  }
  return String(value);
}

/** One side of a rule in words: `my energy is below a step`. */
export function words(vocabulary, side, part) {
  const entry = entryOf(vocabulary, side, part.id);
  if (!entry) return part.id;
  const said = shown(entry, part.value);
  return said === null ? entry.words : entry.words.replace('{}', said);
}

/** A rule as a sentence: `when my energy is below 3, hold`. */
export function sentence(vocabulary, rule) {
  const act = words(vocabulary, 'do', rule.do);
  if (rule.when.id === 'always') return `always, ${act}`;
  return `when ${words(vocabulary, 'when', rule.when)}, ${act}`;
}

// --- a rule being built

/** What an entry's argument starts as when the entry is first chosen. */
export function defaultValue(entry) {
  const asks = entry && entry.asks;
  if (!asks) return undefined;
  if (asks.choices && asks.choices.length) return asks.choices[0];
  if (asks.named && asks.named.length) return asks.named[0].value;
  return asks.low === null || asks.low === undefined ? 1 : asks.low;
}

/** A part of a rule naming this entry, keeping `value` where it suits. */
export function partFor(entry, value) {
  if (!entry.asks) return { id: entry.id };
  return { id: entry.id,
           value: suits(entry, value) ? value : defaultValue(entry) };
}

/** Whether a value is one this entry's argument may hold. */
export function suits(entry, value) {
  const asks = entry && entry.asks;
  if (!asks || value === undefined || value === null) return false;
  if (asks.choices) return asks.choices.includes(value);
  if ((asks.named || []).some((each) => each.value === value)) return true;
  const number = Number(value);
  return Number.isInteger(number) && typeof value !== 'boolean'
    && String(value).trim() !== ''
    && (asks.low === null || asks.low === undefined || number >= asks.low)
    && (asks.high === null || asks.high === undefined || number <= asks.high);
}

/** The rule a new line of the list starts as: the first of each chooser. */
export function firstRule(vocabulary) {
  const when = (vocabulary.conditions || [])[0];
  const act = (vocabulary.actions || [])[0];
  if (!when || !act) return null;
  return { when: partFor(when), do: partFor(act) };
}

/** The list with the rule at `index` moved `by` places, or as it was. */
export function moved(rules, index, by) {
  const to = index + by;
  if (index < 0 || index >= rules.length || to < 0 || to >= rules.length) {
    return rules.slice();
  }
  const next = rules.slice();
  const [rule] = next.splice(index, 1);
  next.splice(to, 0, rule);
  return next;
}

/** The list without the rule at `index`. */
export function without(rules, index) {
  return rules.filter((_rule, at) => at !== index);
}

/** The list with one side of the rule at `index` replaced. */
export function withPart(rules, index, side, part) {
  return rules.map((rule, at) => (at === index ? { ...rule, [side]: part }
                                                : rule));
}

// --- a rule as pictures

/** The entries of one side that have a picture of their own: every one but
    the moves that are another move's twin. */
export function faces(vocabulary, side) {
  return ((vocabulary && vocabulary[LISTS[side]]) || [])
    .filter((entry) => !entry.twin);
}

/** Which picture an entry is drawn with, and whether with a push. */
export function faceOf(vocabulary, side, id) {
  const entry = entryOf(vocabulary, side, id);
  return entry && entry.twin ? { icon: entry.twin, push: true }
    : { icon: id, push: false };
}

/** The move that is this one pushed, or this one's own unpushed: null where
    it has no twin or its twin is not unlocked. */
export function otherOf(vocabulary, id) {
  const entry = entryOf(vocabulary, 'do', id);
  if (entry && entry.twin) return entryOf(vocabulary, 'do', entry.twin);
  return ((vocabulary && vocabulary.actions) || [])
    .find((each) => each.twin === id) || null;
}

/** An argument as a card has room for it: `3`, `alarm`, `step + strike`. */
export function brief(entry, value) {
  const asks = entry && entry.asks;
  if (!asks) return null;
  const named = (asks.named || []).find((each) => each.value === value);
  if (!named) return String(value);
  return named.words.replace(/\ban? /g, '').replace(' and ', ' + ');
}

/** The value `by` steps from this one, through what is named and then the
    numbers, or null where there is none. */
export function stepped(entry, value, by) {
  const asks = entry && entry.asks;
  if (!asks || asks.choices) return null;
  const named = (asks.named || []).map((each) => each.value);
  const low = asks.low === null || asks.low === undefined ? 1 : asks.low;
  const at = named.indexOf(value);
  const place = at >= 0 ? at : named.length + (Number(value) - low);
  const to = place + by;
  if (to < 0) return null;
  if (to < named.length) return named[to];
  const number = low + (to - named.length);
  return asks.high === null || asks.high === undefined || number <= asks.high
    ? number : null;
}

// --- what a turn did with a rule
//
// Five statuses, each told by a sign and by its words as well as by a
// colour, so that none of them depends on colour to be read.

export const STATUSES = {
  'not reached': { sign: '·', css: 'not-reached' },
  'passed over': { sign: '○', css: 'passed-over' },
  'tried and passed on': { sign: '↷', css: 'passed-on' },
  'acted on': { sign: '▶', css: 'acted-on' },
  'halted here': { sign: '✖', css: 'halted-here' },
};

/** The sign and stylesheet class of a status, whatever it is. */
export function statusMark(status) {
  return STATUSES[status] || { sign: '?', css: 'unknown' };
}

// --- the builders

/**
 * A rule as a card: the icon of its condition and the icon of its action,
 * each with its number or signal. A reader is told its place and its
 * sentence; `parts` is given each half to make it something to press.
 */
export function renderFace(ui, vocabulary, rule, parts) {
  const { element } = ui;
  const half = (side) => {
    const entry = entryOf(vocabulary, side, rule[side].id);
    const { icon, push } = faceOf(vocabulary, side, rule[side].id);
    const value = brief(entry, rule[side].value);
    const held = [ruleIcon(icon),
      value === null ? null
        : element('span', { class: Number.isFinite(Number(value))
          ? 'rule-value' : 'rule-value word' }, value)];
    return parts ? parts(side, held) : element('span', {
      class: `card-half ${side}` }, ...held,
      push ? element('span', { class: 'push on' }, 'PUSH') : null);
  };
  return [half('when'),
    element('span', { class: 'then', 'aria-hidden': 'true' }, '▶'),
    half('do')];
}

/** The controls an entry's argument is given with, or null for one that asks
    for nothing: four choices for a signal, and `-` and `+` for a number. */
function renderValue(ui, entry, side, value, onValue) {
  const { element, button } = ui;
  const asks = entry && entry.asks;
  if (!asks) return null;
  const key = `rule/${side}`;
  const row = element('div', { class: 'value-row', role: 'group',
                               'aria-label': entry.words.replace('{}', '…') },
                      ruleIcon(entry.twin || entry.id));
  if (asks.choices) {
    for (const choice of asks.choices) {
      row.append(button(choice, () => onValue(choice, `${key}/${choice}`), {
        class: 'small choice', 'data-focus': `${key}/${choice}`,
        'aria-pressed': choice === value ? 'true' : 'false' }));
    }
    return row;
  }
  const step = (by, sign, word) => {
    const next = stepped(entry, value, by);
    return button(sign, () => {
      if (next !== null) onValue(next, `${key}/${word}`);
    }, { class: 'small step', 'aria-label': `${word}: ${entry.label}`,
         'aria-disabled': next === null ? 'true' : null,
         title: next === null ? 'It goes no further' : null,
         'data-focus': `${key}/${word}` });
  };
  row.append(step(-1, '−', 'less'),
             element('strong', { class: 'value-now' }, shown(entry, value)),
             step(1, '+', 'more'));
  return row;
}

/** What can be done with the card at `index`, as `options` has it done. */
function handOf(options, index) {
  const { vocabulary, rules, open, onChange } = options;
  const other = otherOf(vocabulary, rules[index].do.id);
  return {
    other,
    put: (next, focus) => onChange(
      withPart(rules, index, next.side, next.part), focus,
      { index, side: null }),
    moveTo: (to) => {
      if (to < 0 || to >= rules.length || to === index) return;
      onChange(moved(rules, index, to - index), `card/${to}`,
               open ? { index: to, side: null } : null);
    },
    remove: () => onChange(without(rules, index),
      rules.length > 1 ? `card/${Math.min(index, rules.length - 2)}`
                       : 'card/add', null),
    push: (focus) => onChange(withPart(rules, index, 'do', partFor(other)),
                              focus, open),
  };
}

/** A card itself: what it is dragged by, its two halves, and its push. */
function renderCard(ui, options, index) {
  const { element, button } = ui;
  const { vocabulary, rules, price, costs, open, onOpen } = options;
  const rule = rules[index];
  const number = index + 1;
  const card = `card/${index}`;
  const { other, moveTo, remove, push: doPush } = handOf(options, index);
  const face = element('div', {
    class: `rule-card${open ? ' open' : ''}`, tabindex: '0',
    role: 'group', 'data-focus': card, 'data-card': index,
    'data-sound': 'choose',
    'aria-label': `rule ${number} of ${rules.length}: ${
      sentence(vocabulary, rule)}`,
    'aria-keyshortcuts': 'Enter Alt+ArrowUp Alt+ArrowDown Delete',
  });
  if (!open) {
    const grip = element('span', { class: 'grip', 'aria-hidden': 'true',
                                   title: 'drag to change the order' }, '⋮⋮');
    grip.addEventListener('pointerdown', (event) => drag(
      event, face, index, moveTo, options));
    face.append(grip);
  }
  face.append(...renderFace(ui, vocabulary, rule, (side, held) => {
    const out = Boolean(open) && open.side === side;
    return button(held, () => onOpen({ index, side: out ? null : side }, card),
      { class: `card-half ${side}${out ? ' out' : ''}`, tabindex: '-1',
        'aria-label': `change the ${side === 'when' ? 'condition' : 'action'}`
          + ` of rule ${number}` });
  }));
  if (other) {
    const { push } = faceOf(vocabulary, 'do', rule.do.id);
    face.append(button('PUSH', () => doPush(card), {
      class: `push${push ? ' on' : ''}`, tabindex: '-1',
      'aria-pressed': push ? 'true' : 'false',
      'aria-label': `push: go even onto my own, rule ${number}`,
      title: push ? 'It goes even onto your own'
                  : 'Press to go even onto your own' }));
  }
  const priced = costs && price && price.rules && price.rules[index];
  if (priced) {
    face.append(element('span', { class: 'rule-ticks small muted' },
      `${priced.test} + ${priced.act}`));
  }
  const press = () => onOpen(open ? null : { index, side: null }, card);
  face.addEventListener('click', (event) => {
    if (!event.target.closest('button, .grip')) press();
  });
  face.addEventListener('keydown', (event) => {
    if (event.target !== face) return;
    const by = { ArrowUp: -1, ArrowDown: 1 }[event.key];
    if (event.altKey && by) moveTo(index + by);
    else if (event.key === 'Enter' || event.key === ' ') press();
    else if (event.key === 'Delete') remove();
    else return;
    event.preventDefault();
    event.stopPropagation();
  });
  return face;
}

/**
 * The cards of one type's rules, each a row of a page, and `saying`: the
 * sentence of whichever is pointed at, to stand where it is always in sight.
 *
 * `options` carries the `vocabulary` the campaign has unlocked, the type's
 * `rules`, the server's `price` of them and whether to show it (`costs`),
 * and what is `open`: null, or `{index, side}` with the side whose tray of
 * icons is out, if either is. `onOpen(open, focus)` is told what to open, and
 * `onChange(rules, focus, open)` the whole new list each time it changes;
 * `onHold(held)` is told while a card is being dragged, when nothing may be
 * drawn again under it, and `pagerOf(node)` answers what turns its pages.
 */
export function renderCards(ui, options) {
  const { element, button } = ui;
  const { vocabulary, rules, onChange } = options;
  const most = (vocabulary && vocabulary.most_rules) || 16;
  const saying = element('p', { class: 'saying', 'aria-hidden': 'true' });
  const list = element('ol', { class: 'card-list' });
  rules.forEach((rule, index) => {
    const face = renderCard(ui, options, index);
    // which card is pointed at is not worth drawing the page again for, so
    // the sentence is written where it stands. Nothing else here is
    const speak = () => {
      saying.textContent = sentence(vocabulary, rule);
    };
    face.addEventListener('pointerenter', speak);
    face.addEventListener('focus', speak);
    list.append(element('li', { 'data-row': '' }, face));
  });
  const fresh = firstRule(vocabulary);
  const full = rules.length >= most;
  const add = element('p', { class: 'card-add', 'data-row': '' },
    button('+ CARD', () => onChange(
      rules.concat([fresh]), `card/${rules.length}`,
      { index: rules.length, side: 'when', fresh: true }),
      { 'data-focus': 'card/add', disabled: !fresh || full }),
    full ? element('span', { class: 'small muted' },
                   `${most} cards are the most there may be.`) : null,
    options.more || null);
  return { cards: element('div', { class: 'cards' }, list, add), saying };
}

/** The one card that is open: `head`, the card itself, and as `rows` its
    sentence, the tray of whichever half was chosen, its numbers, and what
    else may be done with it. */
export function renderOpenCard(ui, options) {
  const { element, button } = ui;
  const { vocabulary, rules, open, onOpen } = options;
  const { index } = open;
  const rule = rules[index];
  const number = index + 1;
  const card = `card/${index}`;
  const hand = handOf(options, index);
  const rows = [element('p', { class: 'card-sentence' },
                        sentence(vocabulary, rule))];
  const halves = element('p', { class: 'card-halves' });
  for (const [side, word] of [['when', 'WHEN'], ['do', 'DO']]) {
    const out = open.side === side;
    halves.append(button(`${word} ${out ? '▴' : '▾'}`, () => onOpen(
      { index, side: out ? null : side }, `rule/${side}`),
      { class: 'small', 'aria-expanded': out ? 'true' : 'false',
        'aria-label': `${side === 'when' ? 'conditions' : 'actions'} for `
          + `rule ${number}`,
        'data-focus': `rule/${side}` }), ' ');
  }
  rows.push(halves);
  if (open.side) {
    const { side } = open;
    const tray = element('div', { class: 'tray', role: 'group',
      'aria-label': side === 'when' ? 'conditions' : 'actions' });
    const now = faceOf(vocabulary, side, rule[side].id).icon;
    for (const entry of faces(vocabulary, side)) {
      const part = partFor(entry, rule[side].value);
      tray.append(button([ruleIcon(entry.id), element('span', {},
        words(vocabulary, side, part))], () => {
        // a card just added goes on from its condition to its action
        if (open.fresh && side === 'when') {
          hand.put({ side, part }, 'rule/do');
          onOpen({ index, side: 'do' },
                 `tray/${faceOf(vocabulary, 'do', rule.do.id).icon}`);
        } else {
          hand.put({ side, part }, part.value === undefined ? card
                                                  : `rule/${side}/more`);
        }
      }, { class: 'tray-icon', 'data-icon': entry.id, 'data-row': '',
           'aria-pressed': entry.id === now ? 'true' : 'false',
           'data-focus': `tray/${entry.id}` }));
    }
    rows.push(tray);
  }
  for (const side of ['when', 'do']) {
    const row = renderValue(ui, entryOf(vocabulary, side, rule[side].id),
      side, rule[side].value, (value, focus) => hand.put(
        { side, part: { id: rule[side].id, value } }, focus));
    if (row) rows.push(row);
  }
  const tools = element('p', { class: 'card-buttons' });
  if (hand.other) {
    const { push } = faceOf(vocabulary, 'do', rule.do.id);
    tools.append(button('PUSH', () => hand.push('rule/push'), {
      class: `small push${push ? ' on' : ''}`, 'data-focus': 'rule/push',
      'aria-pressed': push ? 'true' : 'false',
      'aria-label': 'push: go even onto my own' }), ' ');
  }
  tools.append(
    button('▲', () => hand.moveTo(index - 1), { class: 'small',
      disabled: index === 0, 'aria-label': `move rule ${number} up`,
      'data-focus': 'rule/up' }), ' ',
    button('▼', () => hand.moveTo(index + 1), { class: 'small',
      disabled: index === rules.length - 1,
      'aria-label': `move rule ${number} down`,
      'data-focus': 'rule/down' }), ' ',
    button('TAKE OUT', hand.remove, { class: 'small danger',
      'aria-label': `take out rule ${number}`,
      'data-focus': 'rule/remove' }));
  rows.push(tools);
  return { head: renderCard(ui, options, index), rows };
}

// how long a card is held over the button that turns the page before it does
const DWELL = 400;
// how far outside the cards one may be let go and still be among them
const NEAR = 40;

/**
 * Drag a card to its place by its handle: pointer events, so that a finger
 * does it as a mouse does. A likeness of the card follows the pointer without
 * the page being drawn again, and held over the button that turns the page it
 * turns it. Where it is let go is what is changed; let go anywhere but among
 * the cards, it is where it was.
 */
function drag(event, face, index, moveTo, { onHold, pagerOf }) {
  if (event.button) return;
  event.preventDefault();
  const list = face.closest('.card-list');
  const pager = pagerOf ? pagerOf(face) : null;
  const start = face.getBoundingClientRect();
  const held = face.cloneNode(true);
  held.classList.add('held');
  for (const name of ['data-focus', 'data-card', 'tabindex', 'role']) {
    held.removeAttribute(name);
  }
  held.setAttribute('aria-hidden', 'true');
  Object.assign(held.style, { left: `${start.left}px`, top: `${start.top}px`,
                              width: `${start.width}px` });
  document.body.append(held);
  face.classList.add('lifted');
  if (onHold) onHold(true);

  // the other cards of the page that is shown, and where they are
  let cards = [];
  const measure = () => {
    cards = [...list.querySelectorAll('.rule-card')]
      .map((card, at) => ({ card, at, box: card.getBoundingClientRect() }))
      .filter(({ at, box }) => box.height && at !== index);
  };
  measure();

  let to = index;
  let turning = null;
  const over = (moving) => {
    if (!pager || pager.count() < 2) return false;
    const box = pager.turner.getBoundingClientRect();
    return moving.clientX >= box.left && moving.clientX <= box.right
      && moving.clientY >= box.top && moving.clientY <= box.bottom;
  };
  const among = ({ clientX, clientY }) => {
    const all = cards.map(({ box }) => box);
    // its own place counts, while it is on the page that is shown
    const own = face.getBoundingClientRect();
    if (own.height) all.push(own);
    return all.length > 0
      && clientX >= Math.min(...all.map((box) => box.left)) - NEAR
      && clientX <= Math.max(...all.map((box) => box.right)) + NEAR
      && clientY >= Math.min(...all.map((box) => box.top)) - NEAR
      && clientY <= Math.max(...all.map((box) => box.bottom)) + NEAR;
  };
  const stopTurning = () => {
    window.clearInterval(turning);
    turning = null;
  };
  const mark = (moving) => {
    to = index;
    for (const { card } of cards) card.classList.remove('before', 'after');
    if (over(moving) || !among(moving)) return;
    const middle = start.top + start.height / 2 + moving.clientY
      - event.clientY;
    const passed = cards.filter(({ box }) => (
      box.top + box.height / 2 < middle));
    const [next] = cards.slice(passed.length);
    const last = passed[passed.length - 1];
    if (last) to = last.at < index ? last.at + 1 : last.at;
    else if (next) to = next.at < index ? next.at : next.at - 1;
    if (to === index) return;
    if (last) last.card.classList.add('after');
    else next.card.classList.add('before');
  };
  const follow = (moving) => {
    if (moving.pointerId !== event.pointerId) return;
    held.style.transform = `translate(${moving.clientX - event.clientX}px, ${
      moving.clientY - event.clientY}px)`;
    if (!over(moving)) stopTurning();
    else if (!turning) {
      turning = window.setInterval(() => {
        pager.turn();
        measure();
      }, DWELL);
    }
    mark(moving);
  };
  const end = (last) => {
    if (last.pointerId !== event.pointerId) return;
    window.removeEventListener('pointermove', follow);
    window.removeEventListener('pointerup', end);
    window.removeEventListener('pointercancel', end);
    stopTurning();
    if (last.type === 'pointerup') mark(last);
    else to = index;
    held.remove();
    face.classList.remove('lifted');
    for (const { card } of cards) card.classList.remove('before', 'after');
    if (to === index && pager) pager.turnTo(face);
    if (onHold) onHold(false);
    moveTo(to);
  };
  window.addEventListener('pointermove', follow);
  window.addEventListener('pointerup', end);
  window.addEventListener('pointercancel', end);
}

// how many parts the meter is in
const PARTS = 20;

/**
 * The one meter: the most the rules can use of what the compute buys, and in
 * words whether it fits. The ticks themselves are said only with `costs`.
 */
export function renderMeter(ui, price, costs) {
  const { element } = ui;
  const box = element('div', { class: 'thinking' });
  if (!price) return box;
  const lit = Math.min(PARTS, Math.ceil((price.most / price.cap) * PARTS));
  const meter = element('span', { class: `meter${price.fits ? '' : ' over'}`,
                                  'aria-hidden': 'true' });
  for (let part = 0; part < PARTS; part += 1) {
    meter.append(element('i', { class: part < lit ? 'on' : null }));
  }
  box.append(element('p', { class: 'meter-row' }, meter,
    element('span', { class: 'small meter-says' },
            price.fits ? 'thinking fits' : 'too much thinking')));
  if (!price.fits) {
    box.append(element('p', { class: 'notice can-halt small' },
      'A turn can stop half way, with no order given. ',
      price.compute_needed
        ? `Compute ${price.compute_needed} would carry these cards.`
        : 'No compute would carry these cards: take some out.'));
  }
  if (costs) {
    box.append(element('p', { class: 'small muted most-cost' },
      `${price.most} of ${price.cap} ticks at most`
      + (price.before ? `, ${price.before} of them to listen first` : '')
      + '. On each card: its test + its action.'));
  }
  return box;
}

/** The C a type's rules became, a row to a line. It is there to be read, and
    cannot be edited here. */
export function renderC(ui, program) {
  const { element } = ui;
  const table = element('table', { class: 'listing rule-c' });
  table.append(element('thead', {}, element('tr', { 'data-row': '' },
    element('th', { class: 'number' }, 'Line'),
    element('th', { class: 'number' }, 'Ticks'),
    element('th', {}, 'C'))));
  const body = element('tbody', {});
  for (const line of program.lines || []) {
    body.append(element('tr', { 'data-row': '' },
      element('td', { class: 'number' }, String(line.line)),
      element('td', { class: 'number' },
              line.ticks === null || line.ticks === undefined
                ? '' : String(line.ticks)),
      // the notes beside it stand in a column of their own where there is the
      // width for one, which here there is not
      element('td', {}, element('code', {},
        line.text.replace(/ {3,}(?=\/\*)/, '  ')))));
  }
  table.append(body);
  return [element('p', { class: 'small muted' },
    'This is what the units run, written for you from the rules above. '
    + 'It is shown to be read: change the rules and it changes.'), table];
}

/** The machine code that C compiled to, a row to a line. */
export function renderMachine(ui, machine) {
  const { element } = ui;
  return [element('pre', { class: 'machine small' }, machine.split('\n').map(
    (line) => element('span', { 'data-row': '' }, `${line}\n`)))];
}

// what a status is called on a card, where it is not its own words
const DID = { 'acted on': 'did this', 'tried and passed on': 'tried',
              'halted here': 'stopped here' };

/**
 * The cards a unit fought with and what a turn did with each. `rules` are the
 * rules it was fought with and `trace` what the turn recorded of the unit,
 * or null where it did not think. Nothing here can be changed. Where there is
 * an `onPoint` it is told the sentence of whichever card is pointed at, by a
 * pointer, a finger or the keyboard.
 */
export function renderCardsRun(ui, vocabulary, rules, trace, onPoint) {
  const { element } = ui;
  const box = element('div', { class: 'cards run' });
  const list = element('ol', { class: 'card-list' });
  rules.forEach((rule, index) => {
    const ran = trace && !trace.slept && trace.rules && trace.rules[index];
    const mark = ran ? statusMark(ran.status) : null;
    const text = (trace && trace.rules && trace.rules[index]
      && trace.rules[index].sentence) || sentence(vocabulary, rule);
    const said = ran ? DID[ran.status] || ran.status : '';
    const words_ = `rule ${index + 1} of ${rules.length}: ${text}`;
    const face = element('div', {
      class: `rule-card${mark ? ` ${mark.css}` : ''}`,
      ...(onPoint ? { tabindex: '0', 'data-focus': `card/${index}`,
                      role: 'group', 'aria-label': words_ }
        : { title: text }) },
      onPoint ? null : element('span', { class: 'said' }, words_),
      ...renderFace(ui, vocabulary, rule),
      ran ? element('span', { class: 'did small' },
        element('span', { class: 'sign', 'aria-hidden': 'true' }, mark.sign),
        ` ${said}`) : null);
    for (const pointed of onPoint ? ['pointerenter', 'click', 'focus'] : []) {
      face.addEventListener(pointed, () => onPoint(text));
    }
    list.append(element('li', { 'data-row': '' }, face));
  });
  box.append(list);
  return box;
}
