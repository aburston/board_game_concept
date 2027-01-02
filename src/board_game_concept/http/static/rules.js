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

import { ruleIcon, spritePicture } from './sprites.js';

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

// what a card names instead of a squad when it orders all of them
export const EVERYONE = 'everyone';

/** Words with each `{}` of them filled in turn. */
const filled = (text, given) => given.reduce(
  (said, each) => said.replace('{}', () => String(each)), text);

/** The order of this id an entry may give, or null. */
export const orderOf = (entry, id) => (((entry && entry.asks) || {})
  .choices || []).find((each) => each.id === id) || null;

/** A squad as a sentence names it: `the Lance squad`, or `everyone`. */
const squadSaid = (name) => (name === EVERYONE ? name : `the ${name} squad`);

const placeOf = (part) => (part.place === undefined ? []
  : [].concat(part.place));

/** One side of a rule in words: `my energy is below a step`. */
export function words(vocabulary, side, part) {
  const entry = entryOf(vocabulary, side, part.id);
  if (!entry) return part.id;
  if (entry.squad) {
    const order = orderOf(entry, part.value);
    return filled(entry.words, [squadSaid(part.squad),
      order ? filled(order.words, placeOf(part)) : part.value]);
  }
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
  if (asks.choices && asks.choices.length) {
    return asks.choices[0].id || asks.choices[0];
  }
  if (asks.named && asks.named.length) return asks.named[0].value;
  return asks.low === null || asks.low === undefined ? 1 : asks.low;
}

/** The squad a card names when it is first given one: another's than the
    type's own, and one that stands in the formation, if there is one. */
function defaultSquad(entry, squads) {
  const others = squads.filter((each) => !each.own);
  const [first] = [...others.filter((each) => each.here), ...others,
                   ...(entry.everyone ? [{ name: EVERYONE }] : []), ...squads];
  return first ? first.name : EVERYONE;
}

/** The place an order is given with: `was` as far as it is one, or the
    middle of the board. A row stands alone and a square is a pair. */
export function placeFor(order, was) {
  if (!order || !order.place.length) return undefined;
  const given = [].concat(was === undefined ? [] : was);
  // a row is the last of a square, and the other way about
  const from = given.slice(-order.place.length);
  while (from.length < order.place.length) from.unshift(undefined);
  const place = order.place.map(([low, high], at) => (
    Number.isInteger(from[at]) && from[at] >= low && from[at] <= high
      ? from[at] : Math.floor((low + high) / 2)));
  return place.length === 1 ? place[0] : place;
}

/** A part of a rule naming this entry, keeping what it can of `was`, the part
    whose place it takes. `squads` are the squads there are to be named. */
export function partFor(entry, was = {}, squads = []) {
  const part = { id: entry.id };
  if (entry.squad) {
    part.squad = was.squad && (was.squad !== EVERYONE || entry.everyone)
      ? was.squad : defaultSquad(entry, squads);
  }
  if (!entry.asks) return part;
  part.value = suits(entry, was.value) ? was.value : defaultValue(entry);
  const place = placeFor(orderOf(entry, part.value), was.place);
  if (place !== undefined) part.place = place;
  return part;
}

/** The rules with a squad that was called `old` named `name`. */
export function renamed(all, old, name) {
  const part = (each) => (each.squad === old ? { ...each, squad: name } : each);
  return all.map((rule) => ({ ...rule, when: part(rule.when),
                              do: part(rule.do) }));
}

/** What to say of a squad a card names that has nobody to hear it on this
    level, or null. Nothing is known of it where no squads are. */
export function goneSaid(vocabulary, part) {
  const { squads } = vocabulary || {};
  if (!squads || !part.squad || part.squad === EVERYONE) return null;
  const squad = squads.find((each) => each.name === part.squad);
  if (!squad) return `there is no ${part.squad} in the army`;
  return squad.here ? null : `no ${part.squad} is on the board`;
}

// what the server may say is wrong with a card, as a word on it
const WARNED = { never: 'blocked', late: 'too late', unheard: 'unheard',
                 ignored: 'ignored', unmet: 'unmet' };

/**
 * What is wrong with a card, or null: the `word` it carries, `why` it does
 * not work and what would `mend` it. Which card it is, and that it cannot
 * work, are the server's to say, with the price of the cards.
 */
export function warningOf(rules, price, index) {
  const warning = ((price && price.warnings) || []).find(
    (each) => each.rule === index);
  const rule = rules[index];
  if (!warning || !rule || !WARNED[warning.kind]) return null;
  const { kind } = warning;
  const word = WARNED[kind];
  if (kind === 'never' || kind === 'late') {
    const above = rules[warning.above];
    if (!above) return null;
    const first = `card ${warning.above + 1}`;
    const always = above.when.id === 'always' ? ' always' : '';
    const mend = `Move this above card ${warning.above + 1}`;
    if (kind === 'late') {
      return { word, mend, why: `a unit in its place stops at ${first}, so `
        + 'headquarters never hears that it is there' };
    }
    return { word, mend, why: above.do.id === 'order'
      ? `${first}${always} orders ${squadSaid(above.do.squad)} first, so `
        + 'this order is never given'
      : `${first}${always} ends the turn first, so this is never reached` };
  }
  if (kind === 'unmet') {
    const has = rule.when.id === 'health_below' ? 'health' : 'energy';
    return { word, why: `this unit never begins a turn with less than `
      + `${warning.least} ${has}, so this is never so`,
      mend: `Ask for below ${warning.least + 1} or more` };
  }
  if (kind === 'unheard') {
    const { squad } = rule.when;
    return { word, why: `no ${squad} reports, so this is never so`,
      mend: `Give the ${squad} "always, report to headquarters" as its `
        + 'first card' };
  }
  const { squad } = rule.do;
  const all = squad === EVERYONE;
  return { word, why: `no ${all ? 'squad' : squad} does as it was told, so `
    + 'nobody carries this out',
    mend: `Give ${all ? 'a squad' : `the ${squad}`} "always, do as I was `
      + 'told"' };
}

const sentenceOf = (said) => `${said[0].toUpperCase()}${said.slice(1)}.`;

/** Whether a value is one this entry's argument may hold. */
export function suits(entry, value) {
  const asks = entry && entry.asks;
  if (!asks || value === undefined || value === null) return false;
  if (asks.choices) {
    return asks.choices.some((each) => (each.id || each) === value);
  }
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
    const part = rule[side];
    const entry = entryOf(vocabulary, side, part.id);
    const { icon, push } = faceOf(vocabulary, side, part.id);
    const order = orderOf(entry, part.value);
    const place = placeOf(part).join(', ');
    // an order is told by its own picture
    const value = order ? place || null : brief(entry, part.value);
    const held = [ruleIcon(icon),
      entry && entry.squad ? squadPicture(ui, vocabulary, part) : null,
      order ? ruleIcon(`order_${order.id}`) : null,
      value === null ? null
        : element('span', { class: Number.isFinite(Number(value))
          || place ? 'rule-value' : 'rule-value word' }, value)];
    return parts ? parts(side, held) : element('span', {
      class: `card-half ${side}` }, ...held,
      push ? element('span', { class: 'push on' }, 'PUSH') : null);
  };
  return [half('when'),
    element('span', { class: 'then', 'aria-hidden': 'true' }, '▶'),
    half('do')];
}

/** The squad a card names, as its sprite. One that is not on the board is
    struck through, with a word beside it. */
function squadPicture(ui, vocabulary, { squad }) {
  const { element } = ui;
  if (squad === EVERYONE) {
    return element('span', { class: 'card-squad' }, ruleIcon(EVERYONE));
  }
  const held = ((vocabulary && vocabulary.squads) || [])
    .find((each) => each.name === squad);
  const gone = goneSaid(vocabulary, { squad });
  return element('span', { class: `card-squad${gone ? ' gone' : ''}` },
    held ? spritePicture(held.sprite) : null,
    gone ? element('span', { class: 'gone-word' }, 'gone') : null);
}

/** The squads a card may name, and everyone for an order. */
function renderSquads(ui, vocabulary, entry, side, part, put) {
  const { element, button } = ui;
  const key = `rule/${side}/squad`;
  const row = element('div', { class: 'value-row squads', role: 'group',
    'aria-label': side === 'do' ? 'who is ordered' : 'which squad' });
  const choice = (name, held, says) => button(null, held, () => put(
    { ...part, squad: name }, `${key}/${name}`), {
    bare: 'choice', class: 'squad-choice', title: name, 'aria-label': says,
    'aria-pressed': name === part.squad ? 'true' : 'false',
    'data-focus': `${key}/${name}` });
  if (entry.everyone) {
    row.append(choice(EVERYONE, [ruleIcon(EVERYONE),
      element('span', { class: 'small' }, EVERYONE)], EVERYONE));
  }
  for (const { name, sprite, here } of vocabulary.squads || []) {
    row.append(choice(name, [spritePicture(sprite),
      element('span', { class: 'small' }, name),
      here ? null : element('span', { class: 'small not-here' }, 'not here')],
    here ? name : `${name}, not on the board`));
  }
  return row;
}

/** The orders a card may give, each its picture and its words. */
function renderOrders(ui, entry, side, part, put) {
  const { element, button } = ui;
  const tray = element('div', { class: 'tray orders', role: 'group',
                                'aria-label': 'the order' });
  for (const order of entry.asks.choices) {
    const focus = `rule/${side}/order/${order.id}`;
    const { place: was, ...rest } = part;
    const place = placeFor(order, was);
    tray.append(button(null, [ruleIcon(`order_${order.id}`),
      element('span', {}, order.label)], () => put(
      { ...rest, value: order.id, ...(place === undefined ? {} : { place }) },
      focus), { bare: 'choice', class: 'tray-icon', 'data-row': '',
                'data-order': order.id,
                'aria-pressed': order.id === part.value ? 'true' : 'false',
                'data-focus': focus }));
  }
  return tray;
}

/** Where an order sends: `-` and `+` for the row, and for the column where it
    is to a square, over a small board to press the place on. A row is counted
    from the army's own edge, which is the bottom of the board. */
function renderPlace(ui, vocabulary, order, side, part, put) {
  const { element, button } = ui;
  const place = placeOf(part);
  const names = place.length === 1 ? ['row'] : ['column', 'row'];
  const put_ = (next, focus) => put({ ...part,
    place: next.length === 1 ? next[0] : next }, focus);
  const controls = element('div', { class: 'place-numbers' });
  names.forEach((name, at) => {
    const [low, high] = order.place[at];
    const step = (by, icon, word) => {
      const next = place[at] + by;
      const can = next >= low && next <= high;
      const focus = `rule/${side}/${name}/${word}`;
      return button(icon, null, () => {
        if (can) put_(place.map((each, i) => (i === at ? next : each)), focus);
      }, { bare: 'step', class: 'small step', 'aria-label': `${name}: ${word}`,
           'aria-disabled': can ? null : 'true',
           title: can ? null : 'It goes no further', 'data-focus': focus });
    };
    controls.append(element('div', { class: 'value-row', role: 'group',
                                     'aria-label': `${name} ${place[at]}` },
      element('span', { class: 'small place-name' }, name),
      step(-1, 'less', 'less'),
      element('strong', { class: 'value-now' }, String(place[at])),
      step(1, 'add', 'more')));
  });
  // the board is for the pointer, and the buttons do all that it does
  const [[, high]] = order.place;
  const units = vocabulary.standing || [];
  const board = element('div', { class: 'place-board', 'aria-hidden': 'true',
                                 title: 'press a square' });
  board.style.setProperty('--squares', high);
  for (let row = high; row >= 1; row -= 1) {
    for (let column = 1; column <= high; column += 1) {
      const on = row === place[place.length - 1]
        && (place.length === 1 || column === place[0]);
      const unit = units.find((each) => each.x === column - 1
        && each.y === high - row);
      const square = element('i', { class: `place-square${on ? ' on' : ''}`,
                                    'data-place': `${column},${row}` },
        unit ? element('b', { class: unit.own ? 'own' : 'theirs' }) : null);
      square.addEventListener('click', () => put_(
        names.length === 1 ? [row] : [column, row], `rule/${side}/row/more`));
      board.append(square);
    }
  }
  return element('div', { class: 'place-choice' }, controls, board);
}

/** The controls an entry's argument is given with, or null for one that asks
    for nothing: four choices for a signal, and `-` and `+` for a number. */
function renderValue(ui, entry, side, value, onValue) {
  const { element, button } = ui;
  const asks = entry && entry.asks;
  if (!asks) return null;
  const key = `rule/${side}`;
  const row = element('div', { class: 'value-row', role: 'group',
                               'aria-label': entry.squad ? entry.label
                                 : entry.words.replace('{}', '…') },
                      ruleIcon(entry.twin || entry.id));
  if (asks.choices) {
    for (const choice of asks.choices) {
      row.append(button(null, choice, () => onValue(choice, `${key}/${choice}`), {
        bare: 'value', class: 'small choice', 'data-focus': `${key}/${choice}`,
        'aria-pressed': choice === value ? 'true' : 'false' }));
    }
    return row;
  }
  const step = (by, icon, word) => {
    const next = stepped(entry, value, by);
    return button(icon, null, () => {
      if (next !== null) onValue(next, `${key}/${word}`);
    }, { bare: 'step', class: 'small step', 'aria-label': `${word}: ${entry.label}`,
         'aria-disabled': next === null ? 'true' : null,
         title: next === null ? 'It goes no further' : null,
         'data-focus': `${key}/${word}` });
  };
  row.append(step(-1, 'less', 'less'),
             element('strong', { class: 'value-now' }, shown(entry, value)),
             step(1, 'add', 'more'));
  return row;
}

/** What can be done with the card at `index`, as `options` has it done. */
function handOf(options, index) {
  const { vocabulary, rules, open, onChange } = options;
  const other = otherOf(vocabulary, rules[index].do.id);
  const { squads } = vocabulary;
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
    push: (focus) => onChange(
      withPart(rules, index, 'do', partFor(other, {}, squads)),
                              focus, open),
  };
}

/** The arrows that move the card at `index` of `many` one place. One that
    cannot is told apart, and is there all the same. */
function renderMoves({ element, button }, index, many, moveTo) {
  return element('span', { class: 'card-moves' },
    ...[['up', index - 1], ['down', index + 1]].map(([way, to]) => {
      const can = to >= 0 && to < many;
      return button(way, null, () => moveTo(to), {
        bare: 'move', class: `card-move ${way}`, tabindex: '-1',
        'aria-disabled': can ? null : 'true',
        title: can ? `move it ${way}` : 'It goes no further',
        'aria-label': `move rule ${index + 1} ${way}` });
    }));
}

/** A card itself: its handle, its two halves, its push, what it costs or what
    is wrong with it, and the arrows that move it. */
function renderCard(ui, options, index) {
  const { element, button } = ui;
  const { vocabulary, rules, price, costs, open, onOpen } = options;
  const rule = rules[index];
  const number = index + 1;
  const card = `card/${index}`;
  const { other, moveTo, remove, push: doPush } = handOf(options, index);
  const wrong = warningOf(rules, price, index);
  const face = element('div', {
    class: `rule-card${open ? ' open' : ''}`, tabindex: '0',
    role: 'group', 'data-focus': card, 'data-card': index,
    'data-sound': 'choose',
    'aria-label': `rule ${number} of ${rules.length}: ${
      sentence(vocabulary, rule)}${['when', 'do'].map((side) => {
      const gone = goneSaid(vocabulary, rule[side]);
      return gone ? `; ${gone}` : '';
    }).join('')}${wrong ? `; ${wrong.word}: ${wrong.why}. ${wrong.mend}` : ''}`,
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
    return button(null, held,
      () => onOpen({ index, side: out ? null : side }, card),
      { bare: 'choice', class: `card-half ${side}${out ? ' out' : ''}`,
        tabindex: '-1',
        'aria-label': `change the ${side === 'when' ? 'condition' : 'action'}`
          + ` of rule ${number}` });
  }));
  if (other) {
    const { push } = faceOf(vocabulary, 'do', rule.do.id);
    face.append(button('push', 'PUSH', () => doPush(card), {
      class: `push${push ? ' on' : ''}`, tabindex: '-1',
      'aria-pressed': push ? 'true' : 'false',
      'aria-label': `push: go even onto my own, rule ${number}`,
      title: push ? 'It goes even onto your own'
                  : 'Press to go even onto your own' }));
  }
  const priced = costs && price && price.rules && price.rules[index];
  // an open card says it whole, beneath, and has the less room for a word
  const word = !open && wrong ? wrong.word : null;
  if (priced || word) {
    face.append(element('span', { class: 'card-end' },
      priced ? element('span', { class: 'rule-ticks small muted' },
        `${priced.test} + ${priced.act}`) : null,
      word ? element('span', { class: 'warn-word' }, word) : null));
  }
  // last, at the edge a thumb is nearest, and away from the handle
  if (!open) face.append(renderMoves(ui, index, rules.length, moveTo));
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
  const long = rules.some(({ when, do: act }) => when.squad || act.squad);
  const saying = element('p', { class: long ? 'saying long' : 'saying',
                                'aria-hidden': 'true' });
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
    button('add', 'CARD', () => onChange(
      rules.concat([fresh]), `card/${rules.length}`,
      { index: rules.length, side: 'when', fresh: true }),
      { 'data-focus': 'card/add', disabled: !fresh || full }),
    full ? element('span', { class: 'small muted' },
                   `${most} cards are the most there may be.`) : null,
    options.more || null);
  return { cards: element('div', { class: 'cards' }, list, add), saying };
}

/** The control that goes on with an entry just chosen: its squads, its
    choices or its number. */
function focusOf(entry, side, part) {
  if (entry.squad) return `rule/${side}/squad/${part.squad}`;
  if (part.value === undefined) return null;
  return `rule/${side}/${entry.asks.choices ? part.value : 'more'}`;
}

/** The one card that is open: `head`, the card itself, and as `rows` its
    sentence, the tray of whichever half was chosen, its numbers, and what
    else may be done with it; and as `foot` what is wrong with it. */
export function renderOpenCard(ui, options) {
  const { element, button } = ui;
  const { vocabulary, rules, price, open, onOpen } = options;
  const { index } = open;
  const rule = rules[index];
  const number = index + 1;
  const card = `card/${index}`;
  const hand = handOf(options, index);
  const rows = [element('p', { class: 'card-sentence' },
                        sentence(vocabulary, rule))];
  for (const side of ['when', 'do']) {
    const gone = goneSaid(vocabulary, rule[side]);
    if (gone) {
      rows.push(element('p', { class: 'notice small squad-gone' },
        `${gone[0].toUpperCase()}${gone.slice(1)}, so ${side === 'do'
          ? 'this orders nobody.' : 'this is never so.'}`));
    }
  }
  const wrong = warningOf(rules, price, index);
  // it comes with the price, after a card is changed, so it stands beneath the
  // rows in room that is always kept for it: nothing about to be pressed moves
  const foot = element('p', { class: 'card-why small' }, wrong
    ? element('span', { class: 'card-warning' },
      element('span', { class: 'warn-word' }, wrong.word),
      ` ${sentenceOf(wrong.why)} ${wrong.mend}.`) : null);
  const halves = element('p', { class: 'card-halves' });
  for (const [side, word] of [['when', 'WHEN'], ['do', 'DO']]) {
    const out = open.side === side;
    halves.append(button(out ? 'shut' : 'open', word, () => onOpen(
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
      const part = partFor(entry, rule[side], vocabulary.squads);
      tray.append(button(null, [ruleIcon(entry.id), element('span', {},
        entry.squad ? entry.label : words(vocabulary, side, part))], () => {
        // a card just added goes on from its condition to its action
        if (open.fresh && side === 'when') {
          hand.put({ side, part }, 'rule/do');
          onOpen({ index, side: 'do' },
                 `tray/${faceOf(vocabulary, 'do', rule.do.id).icon}`);
        } else {
          hand.put({ side, part }, focusOf(entry, side, part) || card);
        }
      }, { bare: 'choice', class: 'tray-icon', 'data-icon': entry.id, 'data-row': '',
           'aria-pressed': entry.id === now ? 'true' : 'false',
           'data-focus': `tray/${entry.id}` }));
    }
    rows.push(tray);
  }
  for (const side of ['when', 'do']) {
    const part = rule[side];
    const entry = entryOf(vocabulary, side, part.id);
    const put = (next, focus) => hand.put({ side, part: next }, focus);
    if (entry && entry.squad) {
      rows.push(renderSquads(ui, vocabulary, entry, side, part, put));
    }
    const order = orderOf(entry, part.value);
    const row = order ? renderOrders(ui, entry, side, part, put)
      : renderValue(ui, entry, side, part.value, (value, focus) => put(
        { ...part, value }, focus));
    if (row) rows.push(row);
    if (order && order.place.length) {
      rows.push(renderPlace(ui, vocabulary, order, side, part, put));
    }
  }
  const tools = element('p', { class: 'card-buttons' });
  if (hand.other) {
    const { push } = faceOf(vocabulary, 'do', rule.do.id);
    tools.append(button('push', 'PUSH', () => hand.push('rule/push'), {
      class: `small push${push ? ' on' : ''}`, 'data-focus': 'rule/push',
      'aria-pressed': push ? 'true' : 'false',
      'aria-label': 'push: go even onto my own' }), ' ');
  }
  tools.append(
    button('up', 'UP', () => hand.moveTo(index - 1), { class: 'small',
      disabled: index === 0, 'aria-label': `move rule ${number} up`,
      'data-focus': 'rule/up' }), ' ',
    button('down', 'DOWN', () => hand.moveTo(index + 1), { class: 'small',
      disabled: index === rules.length - 1,
      'aria-label': `move rule ${number} down`,
      'data-focus': 'rule/down' }), ' ',
    button('remove', 'TAKE OUT', hand.remove, { class: 'small danger',
      'aria-label': `take out rule ${number}`,
      'data-focus': 'rule/remove' }));
  rows.push(tools);
  return { head: renderCard(ui, options, index), rows, foot };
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
