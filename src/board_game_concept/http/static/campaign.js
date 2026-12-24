// The campaign: an army built a type at a time, up a ladder of fights.
//
// Four screens, all under `#/campaign`: the ladder, the army, a step - its
// briefing, its formation and the button that fights it - and a kept fight,
// watched in the same replay a game is watched in.
//
// Everything a screen shows is what the server said: which steps are open,
// what a rule costs, whether a formation may be fought and why not. Nothing
// here knows a rule of the game or of the campaign. What is half-done on a
// screen - a design being typed, a square being chosen - is held in
// `state.campaign`, because `render` replaces the whole screen.
//
// The keyboard is given back to the control that was used. A redraw builds
// every control again, and a player working from the keyboard would
// otherwise be put back at the top of the page after every change; each
// control that changes something names itself with `data-focus`, and the
// one that was used is focused again once the screen is drawn.

import * as api from './api.js';
import { state, set, say, go, element, button, field, link,
         freshReplay } from './app.js';
import { renderBoard } from './board.js';
import { renderReplay, outcomeText } from './play.js';
import * as rules from './rules.js';

const ui = { element, button };

/** A campaign nobody has opened yet. */
export function freshCampaign() {
  return {
    overview: null,     // the ladder, as the server describes it
    army: null,         // the types, how many may be held, what makes room
    vocabulary: null,   // what a rule may be built from
    briefing: null,     // the step on the screen
    formation: null,    // and its formation
    fight: null,        // the kept fight on the screen
    result: null,       // the answer to the fight just fought
    fighting: false,    // whether a fight is being fought right now
    // a type being designed and not yet added
    draft: { name: '', symbol: '', attack: '1', health: '1', energy: '1',
             compute: '1' },
    typed: {},          // by type: statistics typed over and not yet saved
    folds: {},          // by type: the C and the machine code, where opened
    removing: null,     // the type whose removal is waiting to be confirmed
    place: { type: '', x: '', y: '' },   // where the next unit would go
    chosen: null,       // the unit of the formation that is picked up
    focus: null,        // the control to give the keyboard back to
  };
}

// --- loading what a screen needs

export async function loadCampaign(route) {
  const held = state.campaign;
  held.overview = (await api.readCampaign()).campaign;
  if (route.view === 'army') {
    held.typed = {};
    held.removing = null;
    const [army, vocabulary] = await Promise.all(
      [api.readArmy(), api.readVocabulary()]);
    held.army = army.army;
    held.vocabulary = vocabulary.vocabulary;
  } else if (route.view === 'step') {
    held.briefing = null;
    held.formation = null;
    held.chosen = null;
    held.result = null;
    held.fighting = false;
    const briefing = (await api.readBriefing(route.key)).briefing;
    if (briefing.state !== 'not yet open') {
      const [formation, army] = await Promise.all(
        [api.readFormation(route.key), api.readArmy()]);
      held.formation = formation.formation;
      held.army = army.army;
    }
    held.briefing = briefing;
  } else if (route.view === 'fight') {
    held.fight = null;
    const [briefing, fight] = await Promise.all(
      [api.readBriefing(route.key), api.readFight(route.key, route.which)]);
    held.briefing = briefing.briefing;
    held.fight = fight.fight;
    // a replay is of one fight: opening another starts it again
    state.replay = freshReplay(fight.fight.turns, state.replay.speed);
    state.selected = [];
  }
}

/**
 * Do something, say so if it is refused, and draw the screen again with the
 * keyboard on `focus`.
 */
async function act(focus, work) {
  try {
    await work();
  } catch (error) {
    say(error.message);
  }
  state.campaign.focus = focus || null;
  set({});
}

function restoreFocus() {
  const wanted = state.campaign.focus;
  if (!wanted) return;
  state.campaign.focus = null;
  // once the screen that is being built has been put on the page
  queueMicrotask(() => {
    const node = [...document.querySelectorAll('[data-focus]')]
      .find((each) => each.dataset.focus === wanted && !each.disabled);
    if (node) node.focus();
  });
}

const stepHash = (key) => `#/campaign/step/${encodeURIComponent(key)}`;
const fightHash = (key, which) => `${stepHash(key)}/fight/${which}`;
const plural = (count, word) => `${count} ${word}${count === 1 ? '' : 's'}`;

// --- the screen

export function renderCampaign() {
  const held = state.campaign;
  const route = state.route;
  let screen;
  if (state.account && state.account.kind === 'observer') {
    screen = element('div', { class: 'card' },
      element('h1', {}, 'Campaign'),
      element('p', { class: 'notice' },
        'The observer account is shared between people and has no campaign.'),
      element('p', {}, link('← lobby', '#/')));
  } else if (!held.overview) {
    screen = element('div', {},
      element('p', { class: state.busy ? 'waiting' : 'muted' },
              state.busy ? 'Loading' : 'The campaign could not be read.'),
      element('p', {}, link('← lobby', '#/')));
  } else {
    const draw = { army: renderArmy, step: renderStep,
                   fight: renderFight }[route.view] || renderLadder;
    screen = draw(route);
  }
  restoreFocus();
  return screen;
}

// --- the ladder

function armySummary(overview) {
  if (overview.room === null || overview.room === undefined) {
    return `Your army: ${plural(overview.types, 'type')}`;
  }
  return `Your army: ${overview.types} of ${plural(overview.room, 'type')}`;
}

function bestText(best) {
  if (!best || best.points === undefined) return null;
  return `Best: ${plural(best.points, 'point')} · ${plural(best.turns, 'turn')}`
    + ` · ${plural(best.ticks, 'tick')}`;
}

function renderLadder() {
  const overview = state.campaign.overview;
  const wrap = element('div', { class: 'campaign ladder-screen' });
  wrap.append(element('h1', {}, 'Campaign'));
  wrap.append(element('p', {}, link('← lobby', '#/'), ' · ',
    link(armySummary(overview), '#/campaign/army', { class: 'army-link' })));
  wrap.append(element('p', { class: 'card small' },
    'Build an army a type at a time. Each step is a fight on the full '
    + 'board against an opponent you can read before you meet it. Winning '
    + 'a step once opens the next for good, gives your army room for one '
    + 'more type and unlocks more to build rules from. Any step you have '
    + 'opened can be fought again, with whatever you have changed since.'));

  const list = element('ol', { class: 'ladder' });
  for (const step of overview.steps) list.append(renderRung(step));
  wrap.append(list);

  if (overview.finished) {
    wrap.append(element('h2', {}, 'Doctrines'));
    wrap.append(element('p', { class: 'small muted' },
      'The ladder is won. These are the other armies the game ships, to be '
      + 'fought at the full budget with as many types as you like.'));
    const offered = element('ol', { class: 'ladder doctrines' });
    for (const doctrine of overview.doctrines) {
      offered.append(renderRung({ ...doctrine, step: null,
        state: doctrine.wins ? 'won' : 'open' }));
    }
    wrap.append(offered);
  }
  return wrap;
}

const STATE_TAGS = { won: 'tag good', open: 'tag open', 'not yet open': 'tag' };

function renderRung(step) {
  const item = element('li', {
    class: `card rung ${step.state.replace(/ /g, '-')}`,
  });
  item.dataset.step = step.key;
  item.append(element('h2', {},
    step.step ? `Step ${step.step} — ${step.name}` : step.name, ' ',
    element('span', { class: `${STATE_TAGS[step.state] || 'tag'} rung-state` },
            step.state)));
  if (step.state === 'not yet open') {
    item.append(element('p', { class: 'small muted rung-opens' },
      `Opens when step ${step.step - 1} is won.`));
    return item;
  }
  item.append(element('p', { class: 'small' },
    `${plural(step.budget, 'point')}`
    + (step.types ? ` · ${plural(step.types, 'type')}` : ' · any types')));
  const best = bestText(step.best);
  if (best) item.append(element('p', { class: 'small rung-best' }, best));
  if (step.fought) {
    item.append(element('p', { class: 'small muted rung-counts' },
      `Fought ${plural(step.fought, 'time')}, won ${step.wins}.`));
  }
  item.append(element('p', {},
    link(step.step ? `Open step ${step.step}` : `Open ${step.name}`,
         stepHash(step.key), { class: 'rung-link' })));
  return item;
}

// --- the army

async function reloadArmy() {
  const [army, overview] = await Promise.all(
    [api.readArmy(), api.readCampaign()]);
  state.campaign.army = army.army;
  state.campaign.overview = overview.campaign;
}

const STATS = [
  ['attack', 'Attack (0–10)', { min: 0, max: 10 }],
  ['health', 'Health (1–10)', { min: 1, max: 10 }],
  ['energy', 'Energy (0–100)', { min: 0, max: 100 }],
  ['compute', 'Compute (0–10)', { min: 0, max: 10 }],
];

const costOf = (design) => STATS.reduce(
  (sum, [stat]) => sum + Number(design[stat] || 0), 0);

function renderArmy() {
  const held = state.campaign;
  const army = held.army;
  const wrap = element('div', { class: 'campaign army-screen' });
  wrap.append(element('h1', {}, 'Your army'));
  wrap.append(element('p', {}, link('← the ladder', '#/campaign')));
  if (!army || !held.vocabulary) {
    wrap.append(element('p', { class: 'waiting' }, 'Loading'));
    return wrap;
  }

  // how many types the army may hold is said before one is attempted
  const count = army.types.length;
  const room = element('p', { class: 'card army-room' });
  if (army.room === null || army.room === undefined) {
    room.append(`The army holds ${plural(count, 'type')} and may hold as `
      + 'many as you like.');
  } else {
    room.append(`The army holds ${count} of the ${plural(army.room, 'type')} `
      + 'it may hold. ');
    if (army.next_room) {
      room.append(element('strong', { class: 'army-full' },
        `Step ${army.next_room} makes room for another, and winning step `
        + `${army.next_room - 1} opens it.`));
    }
  }
  wrap.append(room);

  for (const type of army.types) wrap.append(renderType(type));
  if (!army.next_room) wrap.append(renderAddType());
  return wrap;
}

/** A type's statistics as they are typed, begun from what is kept. */
function typedOf(type) {
  const held = state.campaign;
  if (!held.typed[type.name]) {
    held.typed[type.name] = { symbol: type.symbol };
    for (const [stat] of STATS) {
      held.typed[type.name][stat] = String(type[stat]);
    }
  }
  return held.typed[type.name];
}

function renderType(type) {
  const held = state.campaign;
  const name = type.name;
  const typed = typedOf(type);
  const card = element('div', { class: 'card army-type' });
  card.dataset.type = name;
  card.append(element('h2', {}, name, ' ',
                      element('span', { class: 'tag' }, type.symbol)));

  // the design, with its cost moving as it is chosen
  const cost = element('strong', { class: 'type-cost' },
                       String(costOf(typed)));
  const form = element('form', { class: 'type-design' });
  const row = element('div', { class: 'row' });
  const symbol = field('Symbol', 'text');
  symbol.input.value = typed.symbol;
  symbol.input.setAttribute('maxlength', '1');
  symbol.input.addEventListener('input', () => {
    typed.symbol = symbol.input.value;
  });
  row.append(element('div', { class: 'grow' }, symbol.label));
  let checks = 0;
  const recost = () => {
    cost.textContent = String(costOf(typed));
    // what the rules would cost a type of these numbers, before they are
    // saved: lowering the compute is how a program comes not to fit
    const box = card.querySelector('.rule-price');
    if (!box || !type.rules.length || !(Number(typed.compute) > 0)) return;
    const asked = ++checks;
    const design = {};
    for (const [stat] of STATS) design[stat] = Number(typed[stat] || 0);
    api.checkRules(design, type.rules).then((answer) => {
      const now = card.querySelector('.rule-price');
      if (asked !== checks || !now) return;
      now.replaceWith(rules.renderPrice(ui, answer.price, design.compute));
    }, () => {});
  };
  for (const [stat, label, limits] of STATS) {
    const made = field(label, 'number', undefined, limits);
    made.input.value = typed[stat];
    made.input.dataset.stat = stat;
    made.input.addEventListener('input', () => {
      typed[stat] = made.input.value;
      recost();
    });
    row.append(element('div', { class: 'grow' }, made.label));
  }
  form.append(row);
  form.append(element('p', { class: 'small' }, 'Costs ', cost,
    ' points — ',
    element('span', { class: 'muted' }, 'attack + health + energy + compute')));
  form.append(element('p', {},
    element('button', { type: 'submit', 'data-focus': `${name}/save` },
            `Save ${name}`)));
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    act(`${name}/save`, async () => {
      const changes = { symbol: typed.symbol };
      for (const [stat] of STATS) changes[stat] = Number(typed[stat]);
      await api.changeCampaignType(name, changes);
      delete held.typed[name];
      await reloadArmy();
      await refreshFolds(name);
      say(`${name} saved.`);
    });
  });
  card.append(form);

  // its program
  if (type.compute > 0) {
    card.append(element('h3', {}, `${name}'s rules`));
    card.append(rules.renderRuleEditor(ui, {
      vocabulary: held.vocabulary,
      rules: type.rules,
      price: type.price,
      compute: type.compute,
      name,
      onChange: (next, focus) => act(focus, async () => {
        await api.changeCampaignType(name, { rules: next });
        await reloadArmy();
        await refreshFolds(name);
      }),
    }));
    card.append(rules.renderFolds(ui, name, held.folds[name] || {},
                                  (which) => toggleFold(name, which)));
  } else {
    card.append(element('p', { class: 'small muted no-controller' },
      'With compute 0 it has no controller: it runs no rules, holds its '
      + 'square and strikes back when struck.'));
  }

  // removing it, confirmed where formations would lose units by it
  if (held.removing === name) {
    const steps = type.used_in.map((key) => `step ${key}`).join(', ');
    card.append(element('div', { class: 'notice confirm-remove',
                                 role: 'alert' },
      element('p', {},
        `${name}'s units stand in the formation of ${steps}. Removing the `
        + 'type takes them out, and a formation that loses its flag carrier '
        + 'by it cannot be fought until another is chosen.'),
      element('p', {},
        button(`Remove ${name} and its units`, () => removeType(name),
               { class: 'danger',
                 'data-focus': `${name}/remove/confirm` }),
        ' ',
        button(`Keep ${name}`, () => {
          held.removing = null;
          held.focus = `${name}/remove`;
          set({});
        }, { 'data-focus': `${name}/remove/keep` }))));
  } else {
    card.append(element('p', {},
      button(`Remove ${name}`, () => {
        if (type.used_in.length) {
          held.removing = name;
          held.focus = `${name}/remove/confirm`;
          set({});
        } else {
          removeType(name);
        }
      }, { class: 'danger small', 'data-focus': `${name}/remove` })));
  }
  return card;
}

function removeType(name) {
  const held = state.campaign;
  return act('draft/name', async () => {
    await api.removeCampaignType(name);
    held.removing = null;
    delete held.typed[name];
    delete held.folds[name];
    await reloadArmy();
    say(`${name} removed.`);
  });
}

/** Open or shut a type's C or machine code, reading it when it is opened. */
function toggleFold(name, which) {
  const held = state.campaign;
  const folds = held.folds[name] || (held.folds[name] = {});
  const focus = `${name}/fold/${which}`;
  if (folds[which] !== undefined) {
    delete folds[which];
    held.focus = focus;
    set({});
    return;
  }
  folds[which] = null;
  held.focus = focus;
  set({});
  act(focus, async () => {
    try {
      await readFold(name, which);
    } catch (error) {
      delete folds[which];
      throw error;
    }
  });
}

async function readFold(name, which) {
  const folds = state.campaign.folds[name];
  if (!folds) return;
  folds[which] = which === 'c'
    ? (await api.readTypeC(name)).program
    : (await api.readTypeMachine(name)).machine;
}

/** Read again whatever of a type's C and machine code is open. */
async function refreshFolds(name) {
  const folds = state.campaign.folds[name] || {};
  for (const which of Object.keys(folds)) {
    try {
      await readFold(name, which);
    } catch {
      // a type that has lost its controller has neither any more
      delete folds[which];
    }
  }
}

function renderAddType() {
  const held = state.campaign;
  const draft = held.draft;
  const card = element('div', { class: 'card add-type' });
  card.append(element('h2', {}, 'Design a type'));
  const cost = element('strong', { class: 'type-cost' },
                       String(costOf(draft)));
  const bind = (label, type, key, limits) => {
    const made = field(label, type, undefined, limits);
    made.input.value = draft[key];
    made.input.dataset.focus = `draft/${key}`;
    made.input.addEventListener('input', () => {
      draft[key] = made.input.value;
      cost.textContent = String(costOf(draft));
    });
    return made;
  };
  const form = element('form', {});
  form.append(element('div', { class: 'row' },
    element('div', { class: 'grow' }, bind('Name', 'text', 'name').label),
    element('div', { class: 'grow' },
            bind('Symbol (one character)', 'text', 'symbol').label)));
  const numbers = element('div', { class: 'row' });
  for (const [stat, label, limits] of STATS) {
    numbers.append(element('div', { class: 'grow' },
                           bind(label, 'number', stat, limits).label));
  }
  form.append(numbers);
  form.append(element('p', { class: 'small' }, 'Costs ', cost, ' points — ',
    element('span', { class: 'muted' }, 'attack + health + energy + compute')));
  form.append(element('p', { class: 'small muted' },
    'Attack is what it strikes with and what a strike costs it in energy. '
    + 'Health is what it can take, and a quarter of it, rounded up, is what '
    + 'a step costs. Energy pays for every step and strike and comes back '
    + 'two a turn. Compute is what lets it think: with none it has no rules.'));
  form.append(element('p', {},
    element('button', { class: 'primary', type: 'submit',
                        'data-focus': 'draft/add' }, 'Add type')));
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const name = draft.name.trim();
    act(`${name}/add`, async () => {
      const design = { name, symbol: draft.symbol, rules: [] };
      for (const [stat] of STATS) design[stat] = Number(draft[stat]);
      try {
        await api.addCampaignType(design);
      } catch (error) {
        held.focus = 'draft/name';
        throw error;
      }
      held.draft = freshCampaign().draft;
      await reloadArmy();
      say(`${name} added.`);
    });
  });
  card.append(form);
  return card;
}

// --- a step: its briefing, its formation, and fighting it

function renderStep(route) {
  const held = state.campaign;
  const brief = held.briefing;
  const wrap = element('div', { class: 'campaign step-screen' });
  if (!brief || brief.key !== route.key) {
    wrap.append(element('p', { class: state.busy ? 'waiting' : 'muted' },
      state.busy ? 'Loading' : 'There is no such step.'));
    wrap.append(element('p', {}, link('← the ladder', '#/campaign')));
    return wrap;
  }
  wrap.append(element('h1', {},
    brief.step ? `Step ${brief.step} — ${brief.name}` : brief.name));
  wrap.append(element('p', {}, link('← the ladder', '#/campaign'), ' · ',
                      link('your army', '#/campaign/army')));

  if (brief.state === 'not yet open') {
    // which step opens it, and nothing to do
    wrap.append(element('p', { class: 'card notice not-open' },
      brief.step
        ? `Step ${brief.step} is not open: step ${brief.step - 1} must be `
          + 'won first.'
        : `${brief.name} is offered once the last step is won.`));
    return wrap;
  }

  wrap.append(renderBriefing(brief));
  if (held.formation && held.formation.key === brief.key) {
    wrap.append(renderFormation(brief, held.formation));
    wrap.append(renderFighting(brief, held.formation));
  }
  wrap.append(renderKept(brief));
  return wrap;
}

function renderBriefing(brief) {
  const held = state.campaign;
  const card = element('div', { class: 'card briefing' });
  card.append(element('h2', {}, 'Briefing'));
  card.append(element('p', { class: 'lesson' }, brief.lesson));
  card.append(element('p', { class: 'limits' },
    element('strong', {}, `${plural(brief.budget, 'point')}`), ' to spend',
    brief.types
      ? [' on at most ', element('strong', {}, plural(brief.types, 'type')),
         '.']
      : ' on as many types as you like.'));
  if ((brief.unlocks || []).length) {
    const list = element('ul', { class: 'unlocks' });
    for (const entry of brief.unlocks) {
      list.append(element('li', {},
        element('strong', {}, entry.words),
        element('span', { class: 'small muted' }, ` — a new ${entry.kind}`)));
    }
    card.append(element('p', {}, 'This step unlocks, for every rule you '
      + 'write from here on:'), list);
  }

  // the opponent's types beside the player's own, to be compared
  card.append(element('h3', {}, `The opponent: ${brief.opponent.name}`));
  const table = element('table', { class: 'roster compare' });
  table.append(element('thead', {}, element('tr', {},
    element('th', {}, 'Whose'),
    element('th', {}, 'Type'),
    element('th', {}, 'Symbol'),
    element('th', { class: 'number' }, 'Attack'),
    element('th', { class: 'number' }, 'Health'),
    element('th', { class: 'number' }, 'Energy'),
    element('th', { class: 'number' }, 'Fielded'))));
  const body = element('tbody', {});
  const fielded = (units, name) =>
    units.filter((unit) => unit.type === name).length;
  for (const type of brief.opponent.types) {
    body.append(element('tr', { class: 'theirs' },
      element('td', {}, 'theirs'),
      element('td', {}, type.name),
      element('td', {}, type.symbol),
      element('td', { class: 'number' }, String(type.attack)),
      element('td', { class: 'number' }, String(type.health)),
      element('td', { class: 'number' }, String(type.energy)),
      element('td', { class: 'number' },
              String(fielded(brief.opponent.units, type.name)))));
  }
  const mine = (held.formation && held.formation.units) || [];
  for (const type of (held.army && held.army.types) || []) {
    body.append(element('tr', { class: 'mine' },
      element('td', {}, 'yours'),
      element('td', {}, type.name),
      element('td', {}, type.symbol),
      element('td', { class: 'number' }, String(type.attack)),
      element('td', { class: 'number' }, String(type.health)),
      element('td', { class: 'number' }, String(type.energy)),
      element('td', { class: 'number' }, String(fielded(mine, type.name)))));
  }
  table.append(body);
  card.append(table);
  card.append(element('p', { class: 'small muted' },
    'Its units are drawn on the board below where they will stand, with '
    + 'its flag. How its types think is not shown, as it is not shown of '
    + 'any opponent.'));
  return card;
}

/** The units of both sides as the board draws them. */
function unitsOnBoard(brief, formation) {
  const held = state.campaign;
  const theirs = {};
  for (const type of brief.opponent.types) theirs[type.name] = type;
  const ours = {};
  for (const type of (held.army && held.army.types) || []) {
    ours[type.name] = type;
  }
  const drawn = (unit, player, type) => ({
    player, name: unit.name, type: unit.type, x: unit.x, y: unit.y,
    symbol: (type && type.symbol) || unit.symbol || '?',
    sprite: (type && type.sprite) || unit.sprite, number: unit.number,
    attack: type ? type.attack : '?', health: type ? type.health : '?',
    energy: type ? type.energy : '?', flag: Boolean(unit.flag),
  });
  return brief.opponent.units.map(
    (unit) => drawn(unit, 1, theirs[unit.type]))
    .concat(formation.units.map(
      (unit) => drawn(unit, 2, ours[unit.type])));
}

function renderFormation(brief, formation) {
  const held = state.campaign;
  const key = brief.key;
  const card = element('div', { class: 'card formation' });
  card.append(element('h2', {}, 'Your formation'));
  if (!formation.arranged) {
    card.append(element('p', { class: 'small muted proposed' },
      'Filled in for you from your army. Change anything: it is kept as '
      + 'you leave it, for this step.'));
  }

  const over = formation.cost > formation.budget;
  card.append(element('p', { class: 'formation-cost' },
    'Costs ',
    element('strong', { class: over ? 'over' : '' }, String(formation.cost)),
    ` of ${plural(formation.budget, 'point')}`,
    formation.types_allowed
      ? ` · uses ${formation.types_used.length} of `
        + `${plural(formation.types_allowed, 'type')}`
      : ` · uses ${plural(formation.types_used.length, 'type')}`));

  const units = unitsOnBoard(brief, formation);
  const board = {
    size_x: formation.size_x, size_y: formation.size_y, empty: '.',
    rows: Array.from({ length: formation.size_y },
                     () => Array(formation.size_x).fill('.')),
  };
  const apply = (focus, work) => act(focus, async () => {
    held.formation = (await work()).formation;
  });
  const types = ((held.army && held.army.types) || []).map(
    (type) => type.name);
  if (!types.includes(held.place.type)) held.place.type = types[0] || '';

  card.append(renderBoard(board, units, {
    mine: 2,
    placeable: formation.rows,
    selected: held.chosen ? [`2/${held.chosen}`] : [],
    flags: units.filter((unit) => unit.flag).map((unit) => (
      { player: unit.player, x: unit.x, y: unit.y, standing: true })),
    // a click picks a unit up; the next click on a square puts it down
    onUnit: (unit) => {
      held.chosen = held.chosen === unit.name ? null : unit.name;
      set({});
    },
    onDrop: (unit, x, y) => apply(null,
      () => api.moveUnit(key, unit.name, x, y)),
    onSquare: (x, y) => {
      if (held.chosen) {
        const moving = held.chosen;
        held.chosen = null;
        return apply(null, () => api.moveUnit(key, moving, x, y));
      }
      if (!held.place.type) {
        return say('Design a type in your army before placing a unit.');
      }
      return apply(null, () => api.placeUnit(key, held.place.type, x, y));
    },
  }));
  card.append(element('p', { class: 'small muted' },
    held.chosen
      ? `${held.chosen} is picked up: choose a square of your half to put it `
        + 'down on, or choose it again to leave it.'
      : 'Drag a unit to move it, or choose it and then a square. Choosing '
        + 'an empty square of your half places a unit of the type chosen '
        + 'below. The greyed half is the opponent\'s.'));

  // the same, by choosing: every unit with where it may go
  const columns = Array.from({ length: formation.size_x }, (_each, x) => x);
  const chooser = (label, values, value, focus) => {
    const made = element('select', { 'aria-label': label,
                                     'data-focus': focus });
    for (const each of values) {
      made.append(element('option', { value: each }, String(each)));
    }
    made.value = String(value);
    return made;
  };
  if (formation.units.length) {
    const table = element('table', { class: 'roster formation-units' });
    table.append(element('thead', {}, element('tr', {},
      element('th', {}, 'Unit'),
      element('th', {}, 'Type'),
      element('th', { class: 'number' }, 'Cost'),
      element('th', {}, 'Square'),
      element('th', {}, 'Move to'),
      element('th', {}, 'Flag'),
      element('th', {}, ''))));
    const body = element('tbody', {});
    for (const unit of formation.units) {
      const column = chooser(`column for ${unit.name}`, columns, unit.x,
                             `${unit.name}/x`);
      const rank = chooser(`row for ${unit.name}`, formation.rows, unit.y,
                           `${unit.name}/y`);
      const row = element('tr', {});
      row.dataset.unit = unit.name;
      row.append(
        element('td', {}, unit.name,
                unit.flag ? element('span', { class: 'flag-key' }, ' ⚑')
                          : null),
        element('td', {}, unit.type),
        element('td', { class: 'number' }, String(unit.cost)),
        element('td', { class: 'unit-square' }, `(${unit.x}, ${unit.y})`),
        element('td', {}, 'column ', column, ' row ', rank, ' ',
          button('Move', () => apply(`${unit.name}/move`,
            () => api.moveUnit(key, unit.name, Number(column.value),
                               Number(rank.value))),
            { class: 'small', 'aria-label': `move ${unit.name}`,
              'data-focus': `${unit.name}/move` })),
        element('td', {}, unit.flag
          ? element('span', { class: 'carries' }, 'carries the flag')
          : button('Carry the flag', () => apply(`${unit.name}/move`,
              () => api.chooseFlag(key, unit.name)),
              { class: 'small',
                'aria-label': `${unit.name} carries the flag`,
                'data-focus': `${unit.name}/flag` })),
        element('td', {},
          button('Take back', () => apply('place/add',
            () => api.takeBackUnit(key, unit.name)),
            { class: 'small danger', 'aria-label': `take back ${unit.name}`,
              'data-focus': `${unit.name}/back` })));
      body.append(row);
    }
    table.append(body);
    card.append(table);
  } else {
    card.append(element('p', { class: 'muted no-units' },
      types.length ? 'No unit is placed yet.'
                   : 'Your army has no type yet: design one, and this '
                     + 'formation is filled in from it.'));
  }

  if (types.length) {
    const type = chooser('type to place', types, held.place.type,
                         'place/type');
    type.addEventListener('change', () => { held.place.type = type.value; });
    const free = firstFree(formation);
    const column = chooser('column to place on', columns,
                           held.place.x === '' ? free.x : held.place.x,
                           'place/x');
    column.addEventListener('change', () => { held.place.x = column.value; });
    const rank = chooser('row to place on', formation.rows,
                         held.place.y === '' ? free.y : held.place.y,
                         'place/y');
    rank.addEventListener('change', () => { held.place.y = rank.value; });
    card.append(element('p', { class: 'place-unit' },
      'Place a ', type, ' on column ', column, ' row ', rank, ' ',
      button('Place', () => {
        const x = Number(column.value);
        const y = Number(rank.value);
        held.place.x = '';
        held.place.y = '';
        return apply('place/add', () => api.placeUnit(key, type.value, x, y));
      }, { 'data-focus': 'place/add' })));
  } else {
    card.append(element('p', {},
      link('Design a type in your army', '#/campaign/army')));
  }

  if (formation.arranged) {
    card.append(element('p', {},
      button('Use the proposed formation instead', () => apply(
        'place/add', () => api.proposeFormation(key)),
        { class: 'small', 'data-focus': 'propose' })));
  }
  return card;
}

/** The first square of the half that no unit of the formation stands on. */
function firstFree(formation) {
  const taken = new Set(formation.units.map((unit) => `${unit.x},${unit.y}`));
  for (const y of formation.rows.slice().reverse()) {
    for (let x = 0; x < formation.size_x; x += 1) {
      if (!taken.has(`${x},${y}`)) return { x, y };
    }
  }
  return { x: 0, y: formation.rows[0] };
}

function renderFighting(brief, formation) {
  const held = state.campaign;
  const card = element('div', { class: 'card fighting' });
  card.append(element('h2', {}, 'Fight'));
  if (formation.refusal) {
    // over a limit, or with no flag carrier: said, and no fight offered
    card.append(element('p', { class: 'notice refusal', role: 'alert' },
      `This formation cannot be fought yet: ${formation.refusal}.`));
    return card;
  }
  if (held.fighting) {
    card.append(element('p', { class: 'waiting being-fought',
                               role: 'status' },
      'The fight is being fought'));
    card.append(element('p', { class: 'small muted' },
      'Every turn of it is being played now, by the two armies\' own '
      + 'programs. The replay opens here when it is over.'));
    return card;
  }
  card.append(element('p', { class: 'small muted' },
    'The fight is played to its end at once, by your rules and the '
    + 'opponent\'s programs, and then shown to you turn by turn.'));
  card.append(element('p', {},
    button(brief.step ? `Fight step ${brief.step}` : `Fight ${brief.name}`,
           () => fight(brief.key),
           { class: 'primary fight-button', 'data-focus': 'fight' })));
  return card;
}

async function fight(key) {
  const held = state.campaign;
  held.fighting = true;
  held.focus = null;
  set({});
  try {
    const answer = await api.fightStep(key);
    // kept until the step is opened again, so the replay can say what the
    // fight opened as well as how it ended
    held.result = answer.fight;
    // still said to be fought until the replay's screen takes over, so that
    // a screen drawn before the address changes shows the notice and not a
    // second fight to start; opening any step again clears it
    go(fightHash(key, 'latest'));
  } catch (error) {
    held.fighting = false;
    say(error.message);
  }
}

const KEPT_WORDS = {
  first_win: 'the fight that first won it',
  latest: 'the latest fight',
};

function renderKept(brief) {
  const card = element('div', { class: 'card kept-fights' });
  card.append(element('h2', {}, 'Fights kept'));
  const kept = brief.kept || [];
  if (!kept.length) {
    card.append(element('p', { class: 'muted small' },
      'None yet. The fight that first wins a step and the latest fight of '
      + 'it are kept, to be watched again.'));
    return card;
  }
  const best = bestText(brief.best);
  card.append(element('p', { class: 'small' },
    `Fought ${plural(brief.fought, 'time')}, won ${brief.wins}.`,
    best ? ` ${best}.` : ''));
  const list = element('ul', {});
  for (const which of kept) {
    list.append(element('li', {},
      link(`Watch ${KEPT_WORDS[which] || which}`, fightHash(brief.key, which),
           { class: `watch-${which}` })));
  }
  card.append(list);
  return card;
}

// --- a kept fight, watched

/** The reader the replay viewer reads a kept fight through. */
export function fightReader(key, which) {
  return {
    listTurns: () => api.listFightTurns(key, which),
    readTurn: (turn, known) => api.readFightTurn(key, which, turn, known),
    readListing: (typeName) => api.readFightProgram(key, which, typeName),
  };
}

/** How a fight ended, in the words a player would use. */
export function resultText(fight) {
  const outcome = fight.outcome || {};
  const turn = outcome.turn;
  if (fight.result === 'won') {
    return `You won, in ${plural(turn, 'turn')}.`;
  }
  if (fight.result === 'lost') {
    return fight.flag_fell
      ? `You lost: your flag fell on turn ${turn}.`
      : `You lost on turn ${turn}: your army could not go on.`;
  }
  if (fight.result === 'drawn') {
    return `A draw: nobody is left standing on turn ${turn}.`;
  }
  return outcomeText({ ...outcome, decided: false }, 2)
    .replace('The game', 'The fight');
}

function renderFight(route) {
  const held = state.campaign;
  const brief = held.briefing;
  const fought = held.fight;
  const wrap = element('div', { class: 'campaign fight-screen' });
  if (!brief || brief.key !== route.key || !fought
      || fought.key !== route.key || fought.fight !== route.which) {
    // the fight just fought, while its replay is read: how it ended is
    // known already, and said, so that nothing is left on the screen
    // between the fight being fought and the replay
    const just = state.busy && route.which === 'latest' && held.result
      && held.result.key === route.key;
    wrap.append(just
      ? element('p', { class: `waiting fight-ended ${held.result.result}`,
                       role: 'status' },
                `${resultText(held.result)} Opening the replay.`)
      : element('p', { class: state.busy ? 'waiting' : 'muted' },
                state.busy ? 'Loading' : 'No such fight is kept.'));
    wrap.append(element('p', {},
      link('← the step', stepHash(route.key)), ' · ',
      link('the ladder', '#/campaign')));
    return wrap;
  }
  const title = brief.step ? `Step ${brief.step} — ${brief.name}` : brief.name;
  wrap.append(element('h1', {}, `${title}: `,
                      KEPT_WORDS[route.which] || route.which));
  const ways = () => [
    link('← the step', stepHash(route.key), { class: 'back-to-step' }),
    ' · ', link('the ladder', '#/campaign'), ' · ',
    link('your army', '#/campaign/army')];
  wrap.append(element('p', {}, ...ways()));

  // how it ended, and what it opened where this is the fight just fought
  const just = route.which === 'latest' && held.result
    && held.result.key === route.key ? held.result : null;
  const card = element('div', { class: `card fight-result ${fought.result}` });
  card.append(element('h2', { class: 'result-words' }, resultText(fought)));
  if (fought.score) {
    card.append(element('p', { class: 'score' },
      `Scored ${plural(fought.score.points, 'point')}, `
      + `${plural(fought.score.turns, 'turn')} and `
      + `${plural(fought.score.ticks, 'tick')} of thinking: fewer of each `
      + 'is better.'));
  }
  if (just && just.opened) {
    card.append(element('p', { class: 'notice opened' },
      element('strong', {}, `Step ${just.opened} is now open, `),
      'and your army has room for another type. ',
      link(`Open step ${just.opened}`, stepHash(just.opened),
           { class: 'open-next' })));
  } else if (just && just.finished && just.result === 'won'
             && just.wins === 1 && just.step) {
    card.append(element('p', { class: 'notice opened' },
      element('strong', {}, 'The ladder is won. '),
      'Your army may hold as many types as you like, and the other '
      + 'doctrines are open to be fought. ',
      link('Back to the ladder', '#/campaign')));
  }
  if (fought.result !== 'won') {
    card.append(element('p', { class: 'small muted' },
      'Nothing is lost by it: the step stays open. Watch what your units '
      + 'did below, change your army or your formation, and fight again.'));
  }
  wrap.append(card);

  const game = {
    gameno: title,
    number: fought.player,
    outcome: fought.outcome || { decided: false },
    board: { size_x: brief.size_x || 8, size_y: brief.size_y || 8 },
  };
  wrap.append(renderReplay(game, fightReader(route.key, route.which), ways));
  return wrap;
}
