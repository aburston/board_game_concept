// The rule editor, and what a turn did with each rule.
//
// A campaign type's program is a list of rules, tried from the top each
// turn: "when <condition>, <action>". The first rule whose condition holds
// and whose action can be carried out settles the turn. Nothing is typed as
// code: a rule is put together from two choosers and whatever number or
// signal they ask for, and reads as a sentence.
//
// What may be chosen is the server's to say - the vocabulary it serves is
// what this campaign has unlocked and nothing else - and so is every price.
// The C the rules become and the machine code that compiles to are read
// only when somebody opens them.
//
// This module imports nothing. The functions at the top are pure, so that
// they can be run and checked outside a browser; the builders beneath them
// are handed `ui` - the page's `element` and `button` - by whoever draws
// with them.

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
 * What a rule program costs, in words: the most a turn can cost against
 * the cap, and the warning when the one is more than the other.
 */
export function renderPrice(ui, price, compute) {
  const { element } = ui;
  const box = element('div', { class: 'rule-price' });
  if (!price) return box;
  box.append(element('p', { class: 'small most-cost' },
    'The most a turn can cost is ',
    element('strong', { class: 'most' }, String(price.most)),
    ' ticks; compute ', String(compute), ' buys ',
    element('strong', { class: 'cap' }, String(price.cap)), ' a turn.'));
  if (price.before) {
    box.append(element('p', { class: 'small muted' },
      `Listening for what was said costs up to ${price.before} ticks `
      + 'before the first rule is tried.'));
  }
  if (!price.fits) {
    box.append(element('p', { class: 'notice can-halt', role: 'alert' },
      element('strong', {}, 'This program can halt. '),
      `A turn that costs more than ${price.cap} ticks stops where it is and `
      + 'gives no order. ',
      price.compute_needed
        ? `Compute ${price.compute_needed} would carry it.`
        : 'No compute a type may have would carry it: it needs fewer rules.'));
  }
  return box;
}

/**
 * The control an entry's argument is given with, or null for an entry that
 * asks for nothing. `onValue` is told the new value once it is one the
 * entry may hold.
 */
function renderArgument(ui, entry, value, label, focus, onValue) {
  const { element } = ui;
  const asks = entry && entry.asks;
  if (!asks) return null;
  const wrap = element('span', { class: 'rule-argument' });
  const named = asks.named || [];
  const isNamed = named.some((each) => each.value === value);

  if (asks.choices || named.length) {
    const chooser = element('select', { 'aria-label': label,
                                        'data-focus': focus });
    for (const choice of asks.choices || []) {
      chooser.append(element('option', { value: choice }, choice));
    }
    for (const each of named) {
      chooser.append(element('option', { value: each.value }, each.words));
    }
    if (named.length) {
      chooser.append(element('option', { value: '#' }, 'a number'));
    }
    chooser.value = asks.choices || isNamed ? String(value) : '#';
    chooser.addEventListener('change', () => {
      onValue(chooser.value === '#'
        ? (asks.low === null || asks.low === undefined ? 1 : asks.low)
        : chooser.value, focus);
    });
    wrap.append(chooser);
    if (asks.choices || isNamed) return wrap;
  }

  const number = element('input', {
    type: 'number', step: 1, class: 'rule-number',
    min: asks.low, max: asks.high, 'aria-label': `${label}, a number`,
    'data-focus': `${focus}/number`,
  });
  number.value = String(value);
  number.addEventListener('change', () => {
    const typed = Number(number.value);
    if (suits(entry, typed)) onValue(typed, `${focus}/number`);
    else number.value = String(value);
  });
  wrap.append(number);
  if (asks.counts) {
    wrap.append(element('span', { class: 'small muted' },
                        ` ${asks.counts}${Number(value) === 1 ? '' : 's'}`));
  }
  return wrap;
}

/**
 * The rule editor for one type.
 *
 * `options` carries the vocabulary the campaign has unlocked, the type's
 * `rules`, the server's `price` of them, and `onChange(rules, focus)`,
 * which is told the whole new list each time it changes and which control
 * to return the keyboard to once the list is redrawn. `name` is the type's,
 * and keeps one type's controls apart from another's.
 */
export function renderRuleEditor(ui, options) {
  const { element, button } = ui;
  const { vocabulary, rules, price, name, onChange } = options;
  const most = (vocabulary && vocabulary.most_rules) || 16;
  const wrap = element('div', { class: 'rule-editor' });
  const key = (rest) => `${name}/${rest}`;

  wrap.append(element('p', { class: 'small muted' },
    'Rules are tried from the top, every turn. The first whose condition '
    + 'holds and whose action can be carried out settles the turn; a unit '
    + 'no rule settles gives no order and holds.'));

  if (!rules.length) {
    wrap.append(element('p', { class: 'notice no-rules' },
      `${name} has no rules yet, so its units will stand where they are put.`));
  }

  const list = element('ol', { class: 'rules' });
  rules.forEach((rule, index) => {
    const priced = price && price.rules && price.rules[index];
    const item = element('li', { class: 'rule' });
    item.append(element('p', { class: 'rule-sentence' },
      element('strong', {}, sentence(vocabulary, rule)),
      priced ? element('span', { class: 'small muted rule-ticks' },
        ` — test ${priced.test} tick${priced.test === 1 ? '' : 's'}, `
        + `action up to ${priced.act}`) : null));

    const controls = element('p', { class: 'rule-controls' });
    const number = index + 1;
    for (const side of ['when', 'do']) {
      const entries = vocabulary[LISTS[side]] || [];
      const said = side === 'when' ? 'condition' : 'action';
      const chooser = element('select', {
        'aria-label': `${said} of rule ${number}`,
        'data-focus': key(`rule/${index}/${side}`),
      });
      for (const entry of entries) {
        chooser.append(element('option', { value: entry.id }, entry.label));
      }
      chooser.value = rule[side].id;
      chooser.addEventListener('change', () => {
        const entry = entryOf(vocabulary, side, chooser.value);
        onChange(withPart(rules, index, side,
                          partFor(entry, rule[side].value)),
                 key(`rule/${index}/${side}`));
      });
      controls.append(element('span', { class: 'small muted' },
                              side === 'when' ? 'when ' : ' do '), chooser);
      const argument = renderArgument(
        ui, entryOf(vocabulary, side, rule[side].id), rule[side].value,
        `${said} of rule ${number}: how much`,
        key(`rule/${index}/${side}/value`),
        (value, focus) => onChange(
          withPart(rules, index, side, { id: rule[side].id, value }), focus));
      if (argument) controls.append(' ', argument);
    }
    item.append(controls);

    const after = (to) => (to === 0 ? key(`rule/${to}/down`)
                                    : key(`rule/${to}/up`));
    item.append(element('p', { class: 'rule-buttons' },
      button('move up', () => onChange(moved(rules, index, -1),
                                       after(index - 1)),
             { class: 'small', disabled: index === 0,
               'aria-label': `move rule ${number} up`,
               'data-focus': key(`rule/${index}/up`) }),
      ' ',
      button('move down', () => onChange(
        moved(rules, index, 1),
        index + 1 === rules.length - 1 ? key(`rule/${index + 1}/up`)
                                       : key(`rule/${index + 1}/down`)),
             { class: 'small', disabled: index === rules.length - 1,
               'aria-label': `move rule ${number} down`,
               'data-focus': key(`rule/${index}/down`) }),
      ' ',
      button('remove', () => onChange(without(rules, index), key('add')),
             { class: 'small danger',
               'aria-label': `remove rule ${number}`,
               'data-focus': key(`rule/${index}/remove`) })));
    list.append(item);
  });
  wrap.append(list);

  const fresh = firstRule(vocabulary);
  const row = element('p', { class: 'rule-add' });
  row.append(button('Add a rule', () => onChange(
    rules.concat([fresh]), key(`rule/${rules.length}/when`)),
    { 'data-focus': key('add'),
      disabled: !fresh || rules.length >= most }));
  if (rules.length >= most) {
    row.append(element('span', { class: 'small muted' },
                       ` A program holds at most ${most} rules.`));
  }
  wrap.append(row);

  const doctrines = (vocabulary && vocabulary.doctrines) || [];
  if (doctrines.length) {
    const chooser = element('select', {
      'aria-label': `a doctrine for ${name} to start from`,
      'data-focus': key('doctrine'),
    });
    for (const doctrine of doctrines) {
      chooser.append(element('option', { value: doctrine.name },
                             `${doctrine.name}: ${doctrine.says}`));
    }
    wrap.append(element('p', { class: 'rule-doctrines' },
      element('span', { class: 'small muted' }, 'Or start from a doctrine: '),
      chooser, ' ',
      button('Use its rules', () => {
        const chosen = doctrines.find((each) => each.name === chooser.value);
        if (chosen) onChange(chosen.rules.map((rule) => ({ ...rule })),
                             key('add'));
      }, { class: 'small', 'data-focus': key('doctrine/use') })));
  }

  const priceBox = renderPrice(ui, price, options.compute);
  priceBox.dataset.price = name;
  wrap.append(priceBox);
  return wrap;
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

/**
 * What a turn did with each rule of the program a unit ran: the rules in
 * order, each with a sign and its status in words.
 */
export function renderRuleRun(ui, trace, turn) {
  const { element } = ui;
  const box = element('div', { class: 'rule-run' });
  box.append(element('h3', {},
    `${trace.type || trace.unit}'s rules on turn ${turn}`));
  const rules = trace.rules || [];
  if (trace.slept) {
    box.append(element('p', { class: 'small muted' },
      'It was asleep this turn, so none of its rules was tried.'));
  } else if (!rules.length) {
    box.append(element('p', { class: 'small muted' },
      'It has no rules, so it gave no order.'));
  }
  const list = element('ol', { class: 'rule-statuses' });
  for (const rule of rules) {
    const mark = statusMark(rule.status);
    list.append(element('li', { class: `rule-status ${mark.css}` },
      element('span', { class: 'sign', 'aria-hidden': 'true' }, mark.sign),
      ' ',
      element('span', { class: 'rule-said' }, rule.sentence),
      ' — ',
      element('strong', { class: 'status-words' }, rule.status)));
  }
  box.append(list);
  return box;
}
