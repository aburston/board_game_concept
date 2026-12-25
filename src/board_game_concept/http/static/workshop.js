// The workshop: one type of the army at a time, beside a level's board.
//
// A type is its sprite, four statistics and a pile of cards, and every one of
// them is changed by a press and kept at once, through the level's queue.
// What the page refuses by itself is only what it can say before it is tried:
// each statistic's range, and that a type with cards keeps a point of compute
// to think with. Everything else is the server's to refuse, in its own words.

import * as api from './api.js';
import { state, set, say, refuse, tell, element, button } from './app.js';
import { budgetBlocks, statisticRows } from './blocks.js';
import { change, closeOver, dragging, openOver, putAway, renderHint,
         renderNewIcons } from './level.js';
import { pagerOf, renderPages } from './pages.js';
import { renderProgramRun, renderTraceDetail } from './play.js';
import * as rules from './rules.js';
import { SPRITES, STATISTICS, spritePicture, statisticIcon } from './sprites.js';

const ui = { element, button };

const RANGES = { attack: [0, 10], health: [1, 10], energy: [0, 100],
                 compute: [0, 10] };

// what a new type is begun with: lawful, cheap enough for the first level,
// and with no cards, so it stands where it is put
const START = { attack: 1, health: 2, energy: 4, compute: 1 };

const named = (sprite) => sprite[0].toUpperCase() + sprite.slice(1);

const typeOf = (name) => state.campaign.army.types.find(
  (type) => type.name === name);

const deployed = (name) => state.campaign.formation.units.filter(
  (unit) => unit.type === name);

/** Rows and the pages they take, remembered by `key` while the level is
    open. */
function paged(key, rows, foot) {
  const { pages } = state.campaign.level;
  return renderPages(ui, {
    rows: rows.filter(Boolean), foot,
    held: pages[key] || (pages[key] = {}),
    onTurn: (page, count) => tell(`Page ${page} of ${count}`),
  });
}

/**
 * Something in the workshop's place: its `heading` and the button that puts
 * it away, over its rows. `focus` is where the keyboard goes then.
 */
export function renderOver(css, heading, rows, options) {
  const { focus, away, says, foot } = options;
  return [element('div', { class: 'over-head' }, heading,
    button(says || 'CLOSE', () => putAway(focus), {
      class: 'primary put-away', 'data-focus': away || 'close' })),
  element('div', { class: `over ${css}` }, paged('over', rows, foot))];
}

/** What the workshop's place holds, whatever the level is doing. */
export function renderWorkshop() {
  const { level } = state.campaign;
  const shop = element('section', { class: 'shop',
                                    'aria-label': 'the workshop' });
  if (level.phase === 'studying') {
    shop.append(...renderStudied());
    return shop;
  }
  // while a fight is shown nothing of the army can be changed
  if (level.phase !== 'building') shop.inert = true;
  const type = typeOf(level.type);
  const opened = level.over ? renderOpened(type) : null;
  if (opened) shop.append(...opened);
  else {
    // what it was opened of has gone
    if (level.over) closeOver();
    shop.append(renderTabs());
    if (level.reading) shop.append(...renderEnemy(level.reading));
    else if (type) shop.append(...renderType(type));
    else {
      shop.append(element('h2', {}, 'Your first type'), renderSprites());
    }
  }
  shop.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || !level.over) return;
    event.preventDefault();
    shop.querySelector('.put-away').click();
  });
  return shop;
}

/** What has been opened in the workshop's place, or null where what it was
    opened of has gone. */
function renderOpened(type) {
  const { level } = state.campaign;
  switch (level.over) {
    case 'icons': return renderNewIcons();
    case 'hint': return renderHint();
    case 'sprites': return renderOver('new-type',
      element('h2', {}, 'A new type'), [spriteTray(null, addType)],
      { focus: 'tab/add' });
    case 'looks': return type && renderLooks(type);
    case 'stock': return type && renderStock(type);
    case 'card': return type && type.rules[level.open.index]
      ? renderOpenCard(type) : null;
    default: return type && level.listing && renderListing(type);
  }
}

// --- the tabs, and a new type

/** Put a type in the workshop, and in hand to be placed. */
export function choose(name) {
  const { level } = state.campaign;
  closeOver();
  Object.assign(level, { type: name, row: null, reading: null, picked: null });
  set({});
}

// the most types there are in a row, and how many beside a button that turns
// to the next row where there are more
const ROW = 8;

/** The types there is a row for, the chosen one among them until another row
    is turned to, and the button that turns to it, if there are others. */
export function typesInReach(where) {
  const { level, army } = state.campaign;
  const { types } = army;
  if (types.length <= ROW) return { types, turner: null };
  const many = ROW - 1;
  const rows = Math.ceil(types.length / many);
  const chosen = Math.max(types.findIndex((type) => type.name === level.type),
                          0);
  const row = level.row === null ? Math.floor(chosen / many)
    : level.row % rows;
  return { types: types.slice(row * many, (row + 1) * many),
           turner: button('›', () => {
             level.row = (row + 1) % rows;
             tell(`Types, row ${level.row + 1} of ${rows}`);
             set({});
           }, { class: 'tab turn-row', 'data-focus': `${where}/more`,
                'aria-label': `types, row ${row + 1} of ${rows}: `
                  + 'show the next' }) };
}

function renderTabs() {
  const { level, army } = state.campaign;
  const row = element('div', { class: 'tabs', role: 'group',
                               'aria-label': 'your types' });
  const { types, turner } = typesInReach('tab');
  for (const type of types) {
    const on = !level.reading && type.name === level.type;
    row.append(button(spritePicture(type.sprite), () => choose(type.name), {
      class: `tab${on ? ' on' : ''}`, 'aria-label': type.name,
      title: type.name, 'aria-pressed': on ? 'true' : 'false',
      'data-focus': on ? 'tab' : `tab/${type.name}` }));
  }
  if (turner) row.append(turner);
  if (army.next_room) {
    row.append(element('span', { class: 'small muted army-full' },
      `Level ${army.next_room} makes room for another type.`));
  } else if (army.types.length) {
    row.append(button('+ TYPE', () => {
      openOver('sprites');
      Object.assign(level, { reading: null, picked: null });
      state.campaign.focus = 'close';
      set({});
    }, { class: 'tab add', 'aria-label': 'add a type',
         'data-focus': 'tab/add', 'aria-expanded': 'false' }));
  }
  return row;
}

/** Every sprite, to begin the first type with. */
function renderSprites() {
  return paged('sprites', [
    element('p', { class: 'small muted' }, 'Choose how it looks.'),
    spriteTray(null, addType)]);
}

function addType(sprite) {
  const { level } = state.campaign;
  if (level.making) return;
  level.making = true;
  change(null, async () => {
    try {
      const made = await api.addCampaignType({ ...START, sprite });
      choose(made.type.name);
    } finally {
      level.making = false;
    }
  }, null, 'tab');
}

function spriteTray(now, onChoose) {
  const tray = element('div', { class: 'sprites', role: 'group',
                                'aria-label': 'sprites' });
  for (const sprite of Object.keys(SPRITES)) {
    tray.append(button(spritePicture(sprite), () => onChoose(sprite), {
      class: 'sprite-choice', 'aria-label': named(sprite), 'data-row': '',
      title: named(sprite), 'data-focus': `sprite/${sprite}`,
      'aria-pressed': now ? String(sprite === now) : null,
      'data-sound': 'choose' }));
  }
  return tray;
}

// --- a type

/** Change some of a type: on the screen now, and kept when its turn comes. */
function changeType(type, changes, focus) {
  const { formation } = state.campaign;
  const [first] = Object.keys(changes);
  const { name } = type;
  change(`${name}/${Object.keys(changes).join()}`,
    () => api.changeCampaignType(name, changes), () => {
      if (first in STATISTICS) {
        const by = changes[first] - type[first];
        type.cost += by;
        for (const unit of deployed(name)) {
          unit.cost += by;
          formation.cost += by;
        }
      }
      if (changes.rules) type.price = null;
      if (changes.name) {
        for (const unit of deployed(name)) unit.type = changes.name;
        formation.types_used = formation.types_used.map(
          (each) => (each === name ? changes.name : each));
        const { level } = state.campaign;
        level.type = changes.name;
        level.pages[`type/${changes.name}`] = level.pages[`type/${name}`];
      }
      Object.assign(type, changes);
    }, focus);
}

/** What the cards of a type are drawn with, all of them or one. */
function cardOptions(type) {
  const { level, vocabulary } = state.campaign;
  return {
    vocabulary, rules: type.rules, price: type.price, costs: level.costs,
    open: level.over === 'card' ? level.open : null, onHold: dragging,
    pagerOf,
    onChange: (next, focus, open) => {
      showCard(open);
      changeType(type, { rules: next }, focus);
    },
    onOpen: (open, focus) => {
      if (!open) {
        putAway(focus);
        return;
      }
      showCard(open);
      state.campaign.focus = focus;
      set({});
    },
  };
}

/** Have this card open, or none. */
function showCard(open) {
  const { level } = state.campaign;
  if (open) {
    if (level.over !== 'card') openOver('card');
    level.open = open;
  } else if (level.over === 'card') closeOver();
}

const opener = (what, focus) => () => {
  openOver(what);
  state.campaign.focus = focus || 'close';
  set({});
};

function renderType(type) {
  const { level, vocabulary } = state.campaign;
  const { name } = type;
  const statistics = element('div', { class: 'stats' });
  for (const statistic of Object.keys(STATISTICS)) {
    statistics.append(renderStatistic(type, statistic));
  }
  const rows = [statistics, renderBudget()];
  const all = (foot) => [renderName(type), paged(`type/${name}`, rows, foot)];
  if (type.compute < 1) {
    rows.push(element('p', { class: 'small muted no-controller' },
      'With no compute it cannot think: it stands where it is and strikes '
      + 'back when struck. Give it a point of compute to give it cards.'));
    return all();
  }
  const tools = element('span', { class: 'card-tools' });
  if ((vocabulary.doctrines || []).length) {
    tools.append(button('Stock', opener('stock'),
      { class: 'small', 'data-focus': 'stock',
        'aria-label': 'start from a stock doctrine' }));
  }
  if (type.rules.length) {
    tools.append(button('Costs', () => {
      level.costs = !level.costs;
      set({});
    }, { class: 'small', 'data-focus': 'costs',
         'aria-label': 'what thinking costs',
         'aria-pressed': level.costs ? 'true' : 'false' }));
  } else {
    rows.push(element('p', { class: 'small no-cards' },
      'It has no cards, so it stands where it is put. Each turn a unit does '
      + 'the first of its cards that it can.'));
  }
  const { cards, saying } = rules.renderCards(ui,
    { ...cardOptions(type), more: tools });
  rows.push(cards);
  if (type.rules.length) {
    rows.push(rules.renderMeter(ui, type.price, level.costs),
      element('p', { class: 'listings' },
        button('The C', () => openListing(name, 'c'),
          { class: 'small', 'data-focus': `${name}/fold/c`,
            'aria-label': `the C ${name}'s rules became` }),
        button('Machine code', () => openListing(name, 'machine'),
          { class: 'small', 'data-focus': `${name}/fold/machine`,
            'aria-label': 'the machine code that C compiled to' })));
  }
  return all(saying);
}

/** One card, with everything that can be changed of it. */
function renderOpenCard(type) {
  const { level } = state.campaign;
  const { head, rows } = rules.renderOpenCard(ui, cardOptions(type));
  return renderOver('changing', head, rows,
                    { focus: `card/${level.open.index}` });
}

function renderName(type) {
  const { level } = state.campaign;
  const many = deployed(type.name).length;
  return element('div', { class: 'type-name' }, spritePicture(type.sprite),
    element('strong', { class: 'name' }, type.name),
    element('span', { class: 'small muted' }, `×${many}`),
    button('Edit', () => {
      level.looks = { name: type.name, symbol: type.symbol };
      opener('looks')();
    }, { class: 'small', 'data-focus': 'looks',
         'aria-label': `name, look or remove ${type.name}` }));
}

/** A type's name, symbol and sprite, and removing it. */
function renderLooks(type) {
  const { level, army } = state.campaign;
  const typed = (label, key, most) => {
    const input = element('input', { type: 'text', maxlength: most,
      autocomplete: 'off', 'data-focus': `looks/${key}` });
    input.value = level.looks[key];
    input.addEventListener('input', () => {
      level.looks[key] = input.value;
    });
    return element('label', { class: key }, label, input);
  };
  const form = element('form', {}, typed('Name', 'name', 30),
    typed('Symbol', 'symbol', 1),
    element('button', { type: 'submit', class: 'small',
                        'data-focus': 'looks/save' }, 'Rename'));
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const name = level.looks.name.trim();
    const { symbol } = level.looks;
    const wanted = {};
    if (name !== type.name) wanted.name = name;
    if (symbol !== type.symbol) wanted.symbol = symbol;
    if (!Object.keys(wanted).length) return;
    if (wanted.name && army.types.some((each) => each.name === name)) {
      refuse(`The army already has a type called ${name}.`);
      return;
    }
    changeType(type, wanted, 'looks/save');
  });
  const rows = [form, spriteTray(type.sprite,
    (sprite) => changeType(type, { sprite }, `sprite/${sprite}`))];

  if (level.removing) {
    const levels = type.used_in.map((key) => (
      key.startsWith('doctrine-') ? key.slice('doctrine-'.length) : key));
    rows.push(element('div', { class: 'notice confirm-remove',
                               role: 'alert' },
      element('p', {}, levels.length
        ? `${type.name}'s units will leave the formation of level `
          + `${levels.join(', ')}.` : `Remove ${type.name} and its cards?`),
      element('p', {},
        button(`Remove ${type.name}`, () => {
          change(null, () => api.removeCampaignType(type.name), () => {
            army.types.splice(army.types.indexOf(type), 1);
            closeOver();
            level.type = army.types.length ? army.types[0].name : null;
          }, 'tab');
        }, { class: 'danger', 'data-focus': 'remove/confirm' }), ' ',
        button('Keep it', () => {
          level.removing = false;
          state.campaign.focus = 'remove';
          set({});
        }, { 'data-focus': 'remove/keep' }))));
  } else {
    rows.push(element('p', {}, button('Remove this type', () => {
      level.removing = true;
      state.campaign.focus = 'remove/keep';
      set({});
    }, { class: 'danger small', 'data-focus': 'remove' })));
  }
  return renderOver('looks', element('strong', { class: 'name' }, type.name),
                    rows, { focus: 'looks' });
}

/**
 * One statistic: its icon, its blocks and its figure, with a button either
 * side of what it is. A button that cannot is told apart and says why when it
 * is pressed, rather than being dead to the touch.
 */
function renderStatistic(type, statistic) {
  const { word } = STATISTICS[statistic];
  const value = type[statistic];
  const [low, high] = RANGES[statistic];
  const thinks = statistic === 'compute' && type.rules.length > 0;
  const wrong = (wanted) => {
    if (wanted > high) return `${high} is the most ${word.toLowerCase()} there is.`;
    if (thinks && wanted < 1) {
      return `${type.name} needs a point of compute to think with: take its `
        + 'cards out first.';
    }
    return wanted < low ? `${low} is the least ${word.toLowerCase()} there is.`
      : null;
  };
  const turn = (wanted, focus) => {
    const why = wrong(wanted);
    if (why) refuse(why);
    else if (wanted !== value) changeType(type, { [statistic]: wanted }, focus);
  };
  const by = (step, sign, verb) => {
    const why = wrong(value + step);
    return button(sign, () => turn(value + step, `${statistic}/${verb}`), {
      class: 'step', 'aria-label': `${verb} ${word.toLowerCase()}`,
      'aria-disabled': why ? 'true' : null, title: why,
      'data-focus': `${statistic}/${verb}` });
  };
  // the blocks are for the pointer, and the buttons do all that they do
  const pips = element('span', { class: 'pips', 'aria-hidden': 'true' });
  if (statistic === 'energy') {
    for (let ten = 0; ten < Math.floor(value / 10); ten += 1) {
      pips.append(element('i', { class: 'pip ten on' }));
    }
    for (let one = 0; one < value % 10; one += 1) {
      pips.append(element('i', { class: 'pip on' }));
    }
  } else {
    for (let point = 1; point <= high; point += 1) {
      const pip = element('i', { class: `pip${point <= value ? ' on' : ''}`,
                                 'data-point': point });
      pip.addEventListener('click', () => turn(point, `${statistic}/raise`));
      pips.append(pip);
    }
  }
  const row = element('div', { class: `stat ${statistic}`, role: 'group',
                               title: word, 'aria-label': `${word} ${value}` });
  row.append(statisticIcon(statistic), pips,
             element('strong', { class: 'figure' }, String(value)),
             by(-1, '−', 'lower'), by(1, '+', 'raise'));
  return row;
}

function renderBudget() {
  const { formation } = state.campaign;
  const left = formation.budget - formation.cost;
  const used = formation.types_used.length;
  return element('div', { class: `budget${left < 0 ? ' over' : ''}` },
    budgetBlocks(formation.budget, left),
    element('p', { class: 'small' },
      left < 0 ? element('strong', {}, `${-left} over`)
        : element('strong', {}, `${left} left`),
      ` of ${formation.budget} points`,
      formation.types_allowed && formation.types_allowed > 1
        ? ` · ${used} of ${formation.types_allowed} types` : ''));
}

function renderStock(type) {
  const { vocabulary } = state.campaign;
  const { onChange } = cardOptions(type);
  const rows = [element('p', { class: 'small' }, type.rules.length
    ? 'These would take the place of its cards.' : 'Start from one of these.')];
  for (const doctrine of vocabulary.doctrines) {
    rows.push(button([element('strong', {}, doctrine.name),
                      element('span', { class: 'small' }, doctrine.says)],
      () => {
        closeOver();
        onChange(structuredClone(doctrine.rules), 'card/0');
      }, { class: 'doctrine', 'data-focus': `stock/${doctrine.name}` }));
  }
  return renderOver('stock', element('h2', {}, 'Stock doctrines'), rows,
                    { focus: 'stock' });
}

// --- the C and the machine code, read when they are asked for

/** Read again what is open of the type in the workshop, if anything is. */
export async function readListing() {
  const { listing } = state.campaign.level;
  if (!listing) return;
  try {
    listing.read = listing.which === 'c'
      ? (await api.readTypeC(listing.name)).program
      : (await api.readTypeMachine(listing.name)).machine;
  } catch (error) {
    // a type that has lost its cards has neither any more
    if (state.campaign.level.listing !== listing) return;
    say(error.message);
    putAway(null);
  }
}

async function openListing(name, which) {
  state.campaign.level.listing = { name, which, read: null };
  opener(which)();
  await readListing();
  set({});
}

function renderListing(type) {
  const { which, read } = state.campaign.level.listing;
  const title = which === 'c' ? `${type.name}: the C`
    : `${type.name}: machine code`;
  return renderOver('listed', element('strong', { class: 'name' }, title),
    read === null ? [element('p', { class: 'small muted' }, 'Reading it')]
      : which === 'c' ? rules.renderC(ui, read) : rules.renderMachine(ui, read),
    { focus: `${type.name}/fold/${which}` });
}

// --- an opposing type, and a unit being studied

function renderEnemy(name) {
  const type = state.campaign.briefing.opponent.types.find(
    (each) => each.name === name);
  return [element('section', { class: 'enemy over' },
    element('div', { class: 'type-name' }, spritePicture(type.sprite),
      element('strong', { class: 'name' }, type.name),
      element('span', { class: 'tag' }, 'theirs')), paged(`enemy/${name}`, [
    statisticRows({ attack: type.attack, health: type.health,
                    energy: type.energy }),
    element('p', { class: 'small muted not-shown' },
      'How it thinks is not shown.')]))];
}

function renderStudied() {
  const { level, vocabulary } = state.campaign;
  const { record } = state.replay;
  if (!record || !level.studied) {
    return [element('p', { class: record ? 'muted' : 'waiting' },
                    record ? 'Choose a unit on the board.' : 'Loading')];
  }
  const [player, ...rest] = level.studied.split('/');
  const name = rest.join('/');
  const ours = Number(player) === 2;
  const unit = record.units.find((each) => each.name === name
    && each.player === Number(player));
  const trace = (record.traces || []).find((each) => each.unit === name
    && each.player === Number(player));
  const typeName = (unit && unit.type) || (trace && trace.type)
    || level.studiedType;
  level.studiedType = typeName;
  const fought = ours && level.fight.types.find(
    (type) => type.name === typeName);
  const number = unit && unit.number ? ` ${unit.number}` : '';
  const head = element('div', { class: 'type-name' },
    spritePicture((unit || fought || {}).sprite),
    element('strong', { class: 'name' }, `${typeName || name}${number}`),
    ours ? null : element('span', { class: 'tag' }, 'theirs'),
    unit ? element('span', { class: 'small muted' },
      `at (${unit.x}, ${unit.y})${unit.flag ? ', with the flag' : ''}`)
      : null);
  if (state.replay.showC && ours && trace) {
    return [element('div', { class: 'over-head' },
      element('strong', { class: 'name' }, `${typeName}${number}: the C`),
      button('CLOSE', () => {
        state.campaign.focus = 'study/c';
        set({ replay: { ...state.replay, showC: false } });
      }, { class: 'primary put-away', 'data-focus': 'close' })),
    element('div', { class: 'over listed' }, paged(`ran/${level.studied}`,
      [renderProgramRun(record, trace)]))];
  }
  const made = [];
  const all = () => [head, paged(`study/${level.studied}`, made)];
  if (unit) {
    made.push(statisticRows({ attack: unit.attack, health: unit.health,
                              energy: unit.energy },
    { health: unit.type_health, energy: unit.type_energy }));
  } else {
    made.push(element('p', { class: 'notice small' },
                      'It is not on the board: it has been destroyed.'));
  }
  if (!ours) {
    made.push(element('p', { class: 'small muted not-shown' },
                      'Its cards and how it thinks are not shown.'));
    return all();
  }
  const cards = (fought && fought.rules) || [];
  if (trace && trace.slept) {
    made.push(element('p', { class: 'notice small asleep' },
      `It was asleep on turn ${record.turn}, so no card was tried.`));
  } else if (!trace && unit) {
    made.push(element('p', { class: 'small muted' }, record.turn === 1
      ? 'It is put in its place, and thinks from the next turn on.'
      : 'It did not think this turn.'));
  }
  if (cards.length) {
    made.push(rules.renderCardsRun(ui, vocabulary, cards, trace || null));
  } else made.push(element('p', { class: 'small muted' }, 'It had no cards.'));
  if (trace) {
    made.push(renderTraceDetail(trace));
    made.push(element('p', {}, button('The C, with what ran', () => {
      state.campaign.focus = 'close';
      set({ replay: { ...state.replay, showC: true } });
    }, { class: 'small', 'data-focus': 'study/c' })));
  }
  return all();
}
