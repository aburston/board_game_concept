// The workshop: one type of the army at a time, beside a level's board.
//
// A type is its sprite, four statistics and a pile of cards, and every one of
// them is changed by a press and kept at once, through the level's queue.
// What the page refuses by itself is only what it can say before it is tried:
// each statistic's range, and that a type with cards keeps a point of compute
// to think with. Everything else is the server's to refuse, in its own words.

import * as api from './api.js';
import { state, set, say, element, button } from './app.js';
import { budgetBlocks, statisticRows } from './blocks.js';
import { change, dragging, renderHint, renderNewIcons } from './level.js';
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

/** What the workshop's place holds, whatever the level is doing. */
export function renderWorkshop() {
  const { level, army } = state.campaign;
  const shop = element('section', { class: 'shop',
                                    'aria-label': 'the workshop' });
  // drawn again under a finger that is scrolling it, it would stop
  shop.addEventListener('touchstart', () => dragging(true), { passive: true });
  for (const over of ['touchend', 'touchcancel']) {
    shop.addEventListener(over, () => dragging(false));
  }
  if (level.phase === 'studying') {
    shop.append(...renderStudied());
    return shop;
  }
  // while a fight is shown nothing of the army can be changed
  if (level.phase !== 'building') shop.inert = true;
  if (level.fresh) shop.append(renderNewIcons());
  if (level.hint) shop.append(renderHint());
  shop.append(renderTabs());
  const type = typeOf(level.type);
  if (level.reading) shop.append(...renderEnemy(level.reading));
  else if (level.adding || !type) shop.append(renderSprites(type));
  else shop.append(...renderType(type, army));
  return shop;
}

// --- the tabs, and a new type

function choose(name) {
  const { level } = state.campaign;
  Object.assign(level, { type: name, reading: null, adding: false, open: null,
                         looks: null, removing: false, picked: null,
                         stock: false });
  set({});
}

function renderTabs() {
  const { level, army } = state.campaign;
  const row = element('div', { class: 'tabs', role: 'group',
                               'aria-label': 'your types' });
  for (const type of army.types) {
    const on = !level.reading && !level.adding && type.name === level.type;
    row.append(button(spritePicture(type.sprite), () => choose(type.name), {
      class: `tab${on ? ' on' : ''}`, 'aria-label': type.name,
      title: type.name, 'aria-pressed': on ? 'true' : 'false',
      'data-focus': on ? 'tab' : `tab/${type.name}` }));
  }
  if (army.next_room) {
    row.append(element('span', { class: 'small muted army-full' },
      `Level ${army.next_room} makes room for another type.`));
  } else if (army.types.length) {
    row.append(button('+ TYPE', () => {
      Object.assign(level, { adding: !level.adding, reading: null,
                             picked: null });
      set({});
    }, { class: `tab add${level.adding ? ' on' : ''}`,
         'aria-label': 'add a type', 'data-focus': 'tab/add',
         'aria-expanded': level.adding ? 'true' : 'false' }));
  }
  return row;
}

/** Every sprite, to begin a type with. */
function renderSprites(instead) {
  const { level } = state.campaign;
  const box = element('section', { class: 'panel new-type' });
  box.append(element('h2', {}, instead ? 'A new type' : 'Your first type'),
             element('p', { class: 'small muted' }, 'Choose how it looks.'));
  box.append(spriteTray(null, (sprite) => {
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
  }));
  return box;
}

function spriteTray(now, onChoose) {
  const tray = element('div', { class: 'sprites', role: 'group',
                                'aria-label': 'sprites' });
  for (const sprite of Object.keys(SPRITES)) {
    tray.append(button(spritePicture(sprite), () => onChoose(sprite), {
      class: 'sprite-choice', 'aria-label': named(sprite),
      title: named(sprite), 'data-focus': `sprite/${sprite}`,
      'aria-pressed': now ? String(sprite === now) : null }));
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
        state.campaign.level.type = changes.name;
      }
      Object.assign(type, changes);
    }, focus);
}

function renderType(type, army) {
  const { level, vocabulary } = state.campaign;
  const { name } = type;
  const made = [renderName(type)];
  if (level.looks) made.push(renderLooks(type, army));
  const statistics = element('div', { class: 'stats' });
  for (const statistic of Object.keys(STATISTICS)) {
    statistics.append(renderStatistic(type, statistic));
  }
  made.push(statistics, renderBudget());

  if (type.compute < 1) {
    made.push(element('p', { class: 'small muted no-controller' },
      'With no compute it cannot think: it stands where it is and strikes '
      + 'back when struck. Give it a point of compute to give it cards.'));
    return made;
  }
  const changeRules = (next, focus, open) => {
    level.open = open || null;
    changeType(type, { rules: next }, focus);
  };
  const tools = element('span', { class: 'card-tools' });
  if ((vocabulary.doctrines || []).length) {
    tools.append(button('Stock', () => {
      level.stock = !level.stock;
      set({});
    }, { class: 'small', 'data-focus': 'stock',
         'aria-label': 'start from a stock doctrine',
         'aria-expanded': level.stock ? 'true' : 'false' }));
  }
  if (type.rules.length) {
    tools.append(button('Costs', () => {
      level.costs = !level.costs;
      set({});
    }, { class: 'small', 'data-focus': 'costs',
         'aria-label': 'what thinking costs',
         'aria-pressed': level.costs ? 'true' : 'false' }));
  }
  if (!type.rules.length) {
    made.push(element('p', { class: 'small no-cards' },
      'It has no cards, so it stands where it is put. Each turn a unit does '
      + 'the first of its cards that it can.'));
  }
  made.push(rules.renderCards(ui, {
    vocabulary, rules: type.rules, price: type.price, costs: level.costs,
    open: level.open, onChange: changeRules, onHold: dragging, more: tools,
    onOpen: (open, focus) => {
      level.open = open;
      state.campaign.focus = focus;
      set({});
    },
  }));
  if (level.stock) made.push(renderStock(type, changeRules));
  if (type.rules.length) {
    made.push(rules.renderMeter(ui, type.price, level.costs));
    made.push(rules.renderFolds(ui, name, level.folds[name] || {},
                                (which) => toggleFold(name, which)));
  }
  return made;
}

function renderName(type) {
  const { level } = state.campaign;
  const many = deployed(type.name).length;
  return element('div', { class: 'type-name' }, spritePicture(type.sprite),
    element('strong', { class: 'name' }, type.name),
    element('span', { class: 'small muted' }, `×${many}`),
    button('Edit', () => {
      level.looks = level.looks ? null : { name: type.name,
                                           symbol: type.symbol };
      level.removing = false;
      set({});
    }, { class: 'small', 'data-focus': 'looks',
         'aria-label': `name, look or remove ${type.name}`,
         'aria-expanded': level.looks ? 'true' : 'false' }));
}

/** A type's name, symbol and sprite, and removing it. */
function renderLooks(type, army) {
  const { level } = state.campaign;
  const box = element('section', { class: 'panel looks' });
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
      say(`The army already has a type called ${name}.`);
      return;
    }
    changeType(type, wanted, 'looks/save');
  });
  box.append(form, spriteTray(type.sprite,
    (sprite) => changeType(type, { sprite }, `sprite/${sprite}`)));

  if (level.removing) {
    const levels = type.used_in.map((key) => (
      key.startsWith('doctrine-') ? key.slice('doctrine-'.length) : key));
    box.append(element('div', { class: 'notice confirm-remove',
                                role: 'alert' },
      element('p', {}, levels.length
        ? `${type.name}'s units will leave the formation of level `
          + `${levels.join(', ')}.` : `Remove ${type.name} and its cards?`),
      element('p', {},
        button(`Remove ${type.name}`, () => {
          change(null, () => api.removeCampaignType(type.name), () => {
            army.types.splice(army.types.indexOf(type), 1);
            Object.assign(level, { looks: null, removing: false, open: null,
              type: army.types.length ? army.types[0].name : null });
          }, 'tab');
        }, { class: 'danger', 'data-focus': 'remove/confirm' }), ' ',
        button('Keep it', () => {
          level.removing = false;
          state.campaign.focus = 'remove';
          set({});
        }, { 'data-focus': 'remove/keep' }))));
  } else {
    box.append(element('p', {}, button('Remove this type', () => {
      level.removing = true;
      state.campaign.focus = 'remove/keep';
      set({});
    }, { class: 'danger small', 'data-focus': 'remove' })));
  }
  return box;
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
    if (why) say(why);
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

function renderStock(type, changeRules) {
  const { level, vocabulary } = state.campaign;
  const box = element('section', { class: 'panel stock',
                                   'aria-label': 'stock doctrines' });
  box.append(element('p', { class: 'small' }, type.rules.length
    ? 'These would take the place of its cards.' : 'Start from one of these.'));
  for (const doctrine of vocabulary.doctrines) {
    box.append(button([element('strong', {}, doctrine.name),
                       element('span', { class: 'small' }, doctrine.says)],
      () => {
        level.stock = false;
        changeRules(structuredClone(doctrine.rules), 'card/0');
      }, { class: 'doctrine', 'data-focus': `stock/${doctrine.name}` }));
  }
  return box;
}

// --- the C and the machine code, folded until they are asked for

async function readFold(name, which) {
  const { folds } = state.campaign.level;
  const read = which === 'c' ? (await api.readTypeC(name)).program
    : (await api.readTypeMachine(name)).machine;
  if (folds[name] && folds[name][which] !== undefined) folds[name][which] = read;
}

/** Read again whatever is open of the type in the workshop. */
export async function readFolds() {
  const { level } = state.campaign;
  const open = level.folds[level.type] || {};
  await Promise.all(Object.keys(open).map(async (which) => {
    try {
      await readFold(level.type, which);
    } catch {
      // a type that has lost its cards has neither any more
      delete open[which];
    }
  }));
}

async function toggleFold(name, which) {
  const { folds } = state.campaign.level;
  const open = folds[name] || (folds[name] = {});
  if (open[which] !== undefined) {
    delete open[which];
    set({});
    return;
  }
  open[which] = null;
  set({});
  try {
    await readFold(name, which);
  } catch (error) {
    delete open[which];
    say(error.message);
  }
  set({});
}

// --- an opposing type, and a unit being studied

function renderEnemy(name) {
  const type = state.campaign.briefing.opponent.types.find(
    (each) => each.name === name);
  return [element('section', { class: 'enemy' },
    element('div', { class: 'type-name' }, spritePicture(type.sprite),
      element('strong', { class: 'name' }, type.name),
      element('span', { class: 'tag' }, 'theirs')),
    statisticRows({ attack: type.attack, health: type.health,
                    energy: type.energy }),
    element('p', { class: 'small muted not-shown' },
      'How it thinks is not shown.'))];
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
  const made = [element('div', { class: 'type-name' },
    spritePicture((unit || fought || {}).sprite),
    element('strong', { class: 'name' }, `${typeName || name}${number}`),
    ours ? null : element('span', { class: 'tag' }, 'theirs'),
    unit ? element('span', { class: 'small muted' },
      `at (${unit.x}, ${unit.y})${unit.flag ? ', with the flag' : ''}`)
      : null)];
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
    return made;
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
    const open = Boolean(state.replay.showC);
    made.push(element('p', {}, button(
      `${open ? '▾' : '▸'} The C these cards became, with what ran`,
      () => set({ replay: { ...state.replay, showC: !open } }),
      { class: 'link fold-toggle', 'data-focus': 'study/c',
        'aria-expanded': open ? 'true' : 'false' })));
    if (open) made.push(renderProgramRun(record, trace));
  }
  return made;
}
