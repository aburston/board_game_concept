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

/**
 * The cards of one type's rules, and the tray beneath the one that is open.
 *
 * `options` carries the `vocabulary` the campaign has unlocked, the type's
 * `rules`, the server's `price` of them and whether to show it (`costs`),
 * and what is `open`: null, or `{index, side}` with the side whose tray of
 * icons is out, if either is. `onOpen(open, focus)` is told what to open, and
 * `onChange(rules, focus, open)` the whole new list each time it changes;
 * `onHold(held)` is told while a card is being dragged, when nothing may be
 * drawn again under it.
 */
export function renderCards(ui, options) {
  const { element, button } = ui;
  const { vocabulary, rules, price, costs, open, onOpen, onChange } = options;
  const most = (vocabulary && vocabulary.most_rules) || 16;
  const wrap = element('div', { class: 'cards' });
  const saying = element('p', { class: 'saying', 'aria-hidden': 'true' });
  // which card is pointed at is not worth drawing the page again for, so the
  // sentence is written where it stands. Nothing else here is
  const speak = (text) => {
    saying.textContent = text;
  };

  const list = element('ol', { class: 'card-list' });
  rules.forEach((rule, index) => {
    const number = index + 1;
    const text = sentence(vocabulary, rule);
    const isOpen = Boolean(open) && open.index === index;
    const card = `card/${index}`;
    const put = (next, focus, side) => onChange(
      withPart(rules, index, side, next), focus, { index, side: null });
    const move = (by) => {
      const to = index + by;
      if (to < 0 || to >= rules.length) return;
      onChange(moved(rules, index, by), `card/${to}`,
               isOpen ? { index: to, side: null } : null);
    };
    const remove = () => onChange(
      without(rules, index),
      rules.length > 1 ? `card/${Math.min(index, rules.length - 2)}`
                       : 'card/add', null);

    const item = element('li', {});
    const face = element('div', {
      class: `rule-card${isOpen ? ' open' : ''}`, tabindex: '0',
      role: 'group', 'data-focus': card, 'data-card': index,
      'aria-label': `rule ${number} of ${rules.length}: ${text}`,
      'aria-keyshortcuts': 'Enter Alt+ArrowUp Alt+ArrowDown Delete',
    });
    const grip = element('span', { class: 'grip', 'aria-hidden': 'true',
                                   title: 'drag to change the order' }, '⋮⋮');
    grip.addEventListener('pointerdown', (event) => drag(
      event, face, index, (by) => move(by), options.onHold));
    face.append(grip, ...renderFace(ui, vocabulary, rule, (side, held) => {
      const out = isOpen && open.side === side;
      return button(held, () => onOpen(
        out ? { index, side: null } : { index, side }, card), {
        class: `card-half ${side}${out ? ' out' : ''}`, tabindex: '-1',
        'aria-label': `change the ${side === 'when' ? 'condition' : 'action'}`
          + ` of rule ${number}` });
    }));
    const other = otherOf(vocabulary, rule.do.id);
    if (other) {
      const { push } = faceOf(vocabulary, 'do', rule.do.id);
      face.append(button('PUSH', () => onChange(
        withPart(rules, index, 'do', partFor(other)), card, open), {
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
    face.addEventListener('click', (event) => {
      if (event.target.closest('button') || event.target.closest('.grip')) {
        return;
      }
      onOpen(isOpen ? null : { index, side: null }, card);
    });
    face.addEventListener('keydown', (event) => {
      if (event.target !== face) return;
      const by = { ArrowUp: -1, ArrowDown: 1 }[event.key];
      if (event.altKey && by) move(by);
      else if (event.key === 'Enter' || event.key === ' ') {
        onOpen(isOpen ? null : { index, side: null }, card);
      } else if (event.key === 'Delete') remove();
      else return;
      event.preventDefault();
      event.stopPropagation();
    });
    // an open card has its sentence beneath it already
    const said = isOpen ? '' : text;
    face.addEventListener('pointerenter', () => speak(said));
    face.addEventListener('focus', () => speak(said));
    item.append(face);
    if (isOpen) {
      item.append(renderOpen(ui, { vocabulary, rule, number, open, text,
        rules, put, move, remove, onOpen, card, other,
        onPush: () => onChange(withPart(rules, index, 'do', partFor(other)),
                               'rule/push', open) }));
    }
    list.append(item);
  });
  wrap.append(list);

  const fresh = firstRule(vocabulary);
  const full = rules.length >= most;
  wrap.append(element('p', { class: 'card-add' },
    button('+ CARD', () => onChange(
      rules.concat([fresh]), `card/${rules.length}`,
      { index: rules.length, side: 'when', fresh: true }),
      { 'data-focus': 'card/add', disabled: !fresh || full }),
    full ? element('span', { class: 'small muted' },
                   ` ${most} cards are the most there may be.`) : null,
    options.more || null));
  wrap.append(saying);
  return wrap;
}

/** What is beneath an open card: its sentence, the tray of whichever half
    was chosen, its numbers, and what else may be done with it. */
function renderOpen(ui, held) {
  const { element, button } = ui;
  const { vocabulary, rule, number, rules, open, put, onOpen, card } = held;
  const box = element('div', { class: 'card-open' });
  box.append(element('p', { class: 'card-sentence' }, held.text));
  const halves = element('p', { class: 'card-halves' });
  for (const [side, word] of [['when', 'WHEN'], ['do', 'DO']]) {
    const out = open.side === side;
    halves.append(button(`${word} ${out ? '▴' : '▾'}`, () => onOpen(
      { index: open.index, side: out ? null : side }, `rule/${side}`),
      { class: 'small', 'aria-expanded': out ? 'true' : 'false',
        'aria-label': `${side === 'when' ? 'conditions' : 'actions'} for `
          + `rule ${number}`,
        'data-focus': `rule/${side}` }), ' ');
  }
  box.append(halves);

  if (open.side) {
    const { side } = open;
    const tray = element('div', { class: 'tray', role: 'group',
      'aria-label': side === 'when' ? 'conditions' : 'actions' });
    const now = faceOf(vocabulary, side, rule[side].id).icon;
    for (const entry of faces(vocabulary, side)) {
      const next = partFor(entry, rule[side].value);
      tray.append(button([ruleIcon(entry.id), element('span', {},
        words(vocabulary, side, next))], () => {
        // a card just added goes on from its condition to its action
        if (open.fresh && side === 'when') {
          held.put(next, 'rule/do', side);
          onOpen({ index: open.index, side: 'do' },
                 `tray/${faceOf(vocabulary, 'do', rule.do.id).icon}`);
        } else put(next, next.value === undefined ? card
                                                  : `rule/${side}/more`, side);
      }, { class: 'tray-icon', 'data-icon': entry.id,
           'aria-pressed': entry.id === now ? 'true' : 'false',
           'data-focus': `tray/${entry.id}` }));
    }
    box.append(tray);
  }

  for (const side of ['when', 'do']) {
    const row = renderValue(ui, entryOf(vocabulary, side, rule[side].id),
      side, rule[side].value,
      (value, focus) => put({ id: rule[side].id, value }, focus, side));
    if (row) box.append(row);
  }

  const last = rules.length - 1;
  const row = element('p', { class: 'card-buttons' });
  if (held.other) {
    const { push } = faceOf(vocabulary, 'do', rule.do.id);
    row.append(button('PUSH', held.onPush, {
      class: `small push${push ? ' on' : ''}`, 'data-focus': 'rule/push',
      'aria-pressed': push ? 'true' : 'false',
      'aria-label': 'push: go even onto my own' }), ' ');
  }
  row.append(
    button('▲', () => held.move(-1), { class: 'small',
      disabled: open.index === 0, 'aria-label': `move rule ${number} up`,
      'data-focus': 'rule/up' }), ' ',
    button('▼', () => held.move(1), { class: 'small',
      disabled: open.index === last, 'aria-label': `move rule ${number} down`,
      'data-focus': 'rule/down' }), ' ',
    button('TAKE OUT', held.remove, { class: 'small danger',
      'aria-label': `take out rule ${number}`,
      'data-focus': 'rule/remove' }));
  box.append(row);
  return box;
}

// how near its edge a list begins to scroll under a card being dragged
const EDGE = 28;

/**
 * Drag a card to its place by its handle: pointer events, so that a finger
 * does it as a mouse does. The card follows the pointer without the page
 * being drawn again; where it is let go is what is changed.
 */
function drag(event, face, index, onMove, onHold) {
  if (event.button) return;
  event.preventDefault();
  const item = face.parentNode;
  const cards = [...item.parentNode.querySelectorAll('.rule-card')];
  const middles = cards.map((card) => {
    const box = card.getBoundingClientRect();
    return box.top + box.height / 2;
  });
  const scroller = item.closest('.shop');
  const from = { y: event.clientY,
                 scroll: scroller ? scroller.scrollTop : 0 };
  let to = index;
  if (onHold) onHold(true);
  face.classList.add('dragging');
  const follow = (moving) => {
    if (moving.pointerId !== event.pointerId) return;
    if (scroller) {
      const box = scroller.getBoundingClientRect();
      if (moving.clientY < box.top + EDGE) scroller.scrollTop -= EDGE / 3;
      if (moving.clientY > box.bottom - EDGE) scroller.scrollTop += EDGE / 3;
    }
    const gone = moving.clientY - from.y
      + (scroller ? scroller.scrollTop - from.scroll : 0);
    face.style.transform = `translateY(${gone}px)`;
    const here = middles[index] + gone;
    to = middles.filter((middle, at) => (at === index ? false
                                                      : middle < here)).length;
    cards.forEach((card, at) => {
      card.classList.toggle('before', to < index && at === to);
      card.classList.toggle('after', to > index && at === to);
    });
  };
  const end = (over) => {
    if (over.pointerId !== event.pointerId) return;
    window.removeEventListener('pointermove', follow);
    window.removeEventListener('pointerup', end);
    window.removeEventListener('pointercancel', end);
    face.classList.remove('dragging');
    face.style.transform = '';
    for (const card of cards) card.classList.remove('before', 'after');
    if (onHold) onHold(false);
    if (over.type === 'pointerup' && to !== index) onMove(to - index);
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

/**
 * The C a type's rules became and the machine code that compiled to, each
 * folded shut until it is asked for. `folds` says what is open: for each of
 * `c` and `machine`, `undefined` is shut, `null` is being read, and
 * anything else is what the server answered. `onToggle(which)` opens or
 * shuts one. Neither can be edited here.
 */
export function renderFolds(ui, name, folds, onToggle) {
  const { element, button } = ui;
  const wrap = element('div', { class: 'rule-folds' });
  const fold = (which, title, body) => {
    const held = folds[which];
    const open = held !== undefined;
    const box = element('div', { class: `fold fold-${which}` });
    box.append(element('p', {}, button(
      `${open ? '▾' : '▸'} ${title}`, () => onToggle(which),
      { class: 'link fold-toggle', 'aria-expanded': open ? 'true' : 'false',
        'data-focus': `${name}/fold/${which}` })));
    if (open) {
      box.append(held === null
        ? element('p', { class: 'small muted' }, 'Reading it')
        : body(held));
    }
    return box;
  };

  wrap.append(fold('c', `The C ${name}'s rules became`, (program) => {
    const table = element('table', { class: 'listing rule-c' });
    table.append(element('thead', {}, element('tr', {},
      element('th', { class: 'number' }, 'Line'),
      element('th', { class: 'number' }, 'Ticks'),
      element('th', {}, 'C'))));
    const body = element('tbody', {});
    for (const line of program.lines || []) {
      body.append(element('tr', {},
        element('td', { class: 'number' }, String(line.line)),
        element('td', { class: 'number' },
                line.ticks === null || line.ticks === undefined
                  ? '' : String(line.ticks)),
        element('td', {}, element('code', {}, line.text))));
    }
    table.append(body);
    return element('div', {},
      element('p', { class: 'small muted' },
        'This is what the units run, written for you from the rules above. '
        + 'It is shown to be read: change the rules and it changes.'),
      table);
  }));
  wrap.append(fold('machine', 'The machine code that C compiled to',
    (machine) => element('pre', { class: 'machine small' }, machine)));
  return wrap;
}

// what a status is called on a card, where it is not its own words
const DID = { 'acted on': 'did this', 'tried and passed on': 'tried',
              'halted here': 'stopped here' };

/**
 * The cards a unit fought with and what a turn did with each. `rules` are the
 * rules it was fought with and `trace` what the turn recorded of the unit,
 * or null where it did not think. Nothing here can be changed.
 */
export function renderCardsRun(ui, vocabulary, rules, trace) {
  const { element } = ui;
  const box = element('div', { class: 'cards run' });
  const list = element('ol', { class: 'card-list' });
  rules.forEach((rule, index) => {
    const ran = trace && !trace.slept && trace.rules && trace.rules[index];
    const mark = ran ? statusMark(ran.status) : null;
    const text = (trace && trace.rules && trace.rules[index]
      && trace.rules[index].sentence) || sentence(vocabulary, rule);
    const said = ran ? DID[ran.status] || ran.status : '';
    list.append(element('li', {}, element('div', {
      class: `rule-card${mark ? ` ${mark.css}` : ''}`, title: text },
      element('span', { class: 'said' },
              `rule ${index + 1} of ${rules.length}: ${text}`),
      ...renderFace(ui, vocabulary, rule),
      ran ? element('span', { class: 'did small' },
        element('span', { class: 'sign', 'aria-hidden': 'true' }, mark.sign),
        ` ${said}`) : null)));
  });
  box.append(list);
  return box;
}
