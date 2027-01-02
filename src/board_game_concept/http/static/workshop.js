// The workshop: one type of the army at a time, beside a level's board.
//
// A type is its sprite, four statistics and a pile of cards, and every one of
// them is changed by a press and kept at once, through the level's queue.
// What the page refuses by itself is only what it can say before it is tried:
// each statistic's range, and that a type with cards keeps a point of compute
// to think with. Everything else is the server's to refuse, in its own words.

import * as api from './api.js';
import { state, set, say, refuse, tell, element, button,
         relabel, submit } from './app.js';
import { budgetBlocks, statisticRows } from './blocks.js';
import { askOf, change, closeOver, doneWriting, dragging, goTo, isInCode,
         openOver, putAway, renderHint, renderNewIcons, studyFirst, write } from './level.js';
import { pagerOf, renderPages } from './pages.js';
import { renderProgramRun, renderTraceDetail } from './play.js';
import { checkOf, renderCodeEditor, renderCostRows } from './program-editor.js';
import * as rules from './rules.js';
import { SPRITES, STATISTICS, ruleIcon, spritePicture, statisticIcon }
  from './sprites.js';

const ui = { element, button, relabel };

const RANGES = { attack: [0, 10], health: [1, 10], energy: [0, 100],
                 compute: [0, 20], sight: [1, 6] };

// what a new type is begun with: lawful, cheap enough for the first level,
// and with no cards, so it stands where it is put
const START = { attack: 1, health: 2, energy: 4, compute: 1, sight: 1 };

// what a point of each is charged, where it is not one
const PRICE = { sight: 2 };

/** The statistics that may be set on this level: sight is brought by a later
    one, and until then there is nothing to set. */
const settable = () => Object.keys(STATISTICS).filter((statistic) => (
  statistic !== 'sight' || inCode() || state.campaign.army.most_sight > 1));

// what is studied where it is no unit, but the list of the enemies met
const MET = 'met';

const named = (sprite) => sprite[0].toUpperCase() + sprite.slice(1);

/** The types this level is fought with: those a level of Basics gives, and
    otherwise the army. */
export const typesHere = () => state.campaign.briefing.given
  || state.campaign.army.types;

const typeOf = (name) => typesHere().find(
  (type) => type.name === name);

const inCode = () => isInCode(state.campaign.level.key);

const deployed = (name) => state.campaign.formation.units.filter(
  (unit) => unit.type === name);

// --- the versions of a type
//
// A type that is edited on one level while another uses it is given a version
// of its own by the server: `Runner-II` beside `Runner`. The workshop shows
// those this level uses, and lists the others where the type is named.

/** What a version adds to its type's name: `-II`, or nothing. */
const suffixOf = (type) => type.name.slice(type.family.length);

/** A version's numeral, to tell it by where it is only a picture. */
export const numeralOf = (type) => (type.version > 1
  ? element('span', { class: 'numeral' }, suffixOf(type).slice(1)) : null);

/** Whether this level uses a version: it stands here, or was made here. */
const isUsed = (type) => {
  const { formation, level } = state.campaign;
  return type.used_in.includes(level.key)
    || Boolean(formation && formation.types_used.includes(type.name));
};

/**
 * The versions the workshop offers: of each type those this level uses, or
 * the last that was made where it uses none, and one brought in by hand. One
 * that is kept only for other levels is not offered.
 */
function typesOffered() {
  const { army, briefing, level } = state.campaign;
  // what is given is given whole, and has no versions
  if (briefing.given) return briefing.given;
  const { types } = army;
  return types.filter((type) => {
    if (isUsed(type)) return true;
    if (type.removed) return false;
    if (type.name === level.brought) return true;
    return !types.some((each) => each.family === type.family
      && (isUsed(each) || each.version > type.version));
  });
}

export const namesOffered = () => typesOffered().map((type) => type.name);

/** Levels by their keys, in words: `level 2`, `levels 2, 3 and Heavies`. */
function levelsOf(keys) {
  const { overview } = state.campaign;
  const names = keys.map((key) => {
    for (const chapter of (overview || {}).chapters || []) {
      const level = chapter.levels.find((each) => each.key === key);
      if (level && chapter.key === 'freeplay') return level.name;
      if (level && chapter.key === 'command') {
        return `${level.level} of ${chapter.name}`;
      }
    }
    return key;
  });
  const last = names.pop();
  return `level${names.length ? 's' : ''} ${names.length
    ? `${names.join(', ')} and ${last}` : last}`;
}

const capital = (words) => words[0].toUpperCase() + words.slice(1);

/** Go on with a version under another name, on the screen. */
function goOnAs(level, old, name) {
  if (level !== state.campaign.level) return;
  for (const unit of deployed(old)) unit.type = name;
  const { formation } = state.campaign;
  formation.types_used = [...new Set(formation.types_used.map(
    (each) => (each === old ? name : each)))];
  if (level.type === old) level.type = name;
  if (level.brought === old) level.brought = null;
  if (level.listing && level.listing.name === old) level.listing.name = name;
  level.pages[`type/${name}`] = level.pages[`type/${old}`];
}

/** Send a change of a type, and hear whether it made a version. */
async function sendChange(level, who, changes) {
  if (isInCode(who.step)) {
    await api.changeOwnType(who.step, who.name, changes);
    return;
  }
  const { type: held } = await api.changeCampaignType(
    who.name, changes, who.step, who.exact);
  if (!held.kept_by) return;
  const old = who.name;
  // what was pressed since was pressed on what is now this version
  askOf(old, held.name);
  goOnAs(level, old, held.name);
  if (level !== state.campaign.level || state.campaign.level.key !== who.step
      || state.route.view !== 'level') return;
  const { army } = state.campaign;
  const shown = typeOf(old);
  // unless it was renamed since, and is read again when that is kept
  if (shown) {
    const at = army.types.indexOf(shown);
    army.types.splice(at, 0, { ...shown, used_in: held.kept_by });
    Object.assign(shown, { name: held.name, family: held.family,
                           version: held.version, used_in: [level.key] });
  }
  level.notice = { name: held.name, old: held.made_from,
                   family: held.family, kept_by: held.kept_by };
  tell(`This level now has ${held.name}. ${capital(levelsOf(held.kept_by))} `
    + `${held.kept_by.length > 1 ? 'keep' : 'keeps'} ${held.made_from}.`);
}

/** Mean what was edited here for every level, and what is edited yet. */
function changeEverywhere() {
  const { level } = state.campaign;
  const { name, family } = level.notice;
  level.notice = null;
  level.everywhere.push(family);
  change(null, async (who) => {
    const made = typeOf(who.name);
    const { type: held } = await api.putEverywhere(who.name);
    askOf(who.name, held.name);
    goOnAs(level, who.name, held.name);
    if (level !== state.campaign.level) return;
    if (made) {
      const { types } = state.campaign.army;
      const source = typeOf(held.name);
      if (source) types.splice(types.indexOf(source), 1);
      Object.assign(made, { name: held.name, version: held.version || 1,
        used_in: [...new Set([...made.used_in,
                              ...(source ? source.used_in : [])])] });
    }
    tell(`${held.name} is changed on every level.`);
  }, null, 'tab', { name });
}

/** What was made of the last edit, while the player goes on. */
function renderNotice() {
  const { notice } = state.campaign.level;
  if (!notice) return null;
  const many = notice.kept_by.length > 1;
  return element('div', { class: 'notice new-version' },
    element('p', {}, element('strong', {}, `${notice.name} is this level's.`),
      ` ${capital(levelsOf(notice.kept_by))} ${many ? 'keep' : 'keeps'} ${
        notice.old}.`),
    element('p', { class: 'answers' },
      button('edit', 'Change it everywhere', changeEverywhere,
             { class: 'small', 'data-focus': 'version/everywhere' }),
      button('confirm', 'OK', () => {
        state.campaign.level.notice = null;
        state.campaign.focus = 'tab';
        set({});
      }, { class: 'small', 'data-focus': 'version/away',
           'aria-label': 'put the notice away' })));
}

/** The types the level has ready made, for an army that has nobody to give an
    order yet, or null. */
export function renderReady() {
  const { ready } = state.campaign.briefing;
  if (!ready || !ready.length) return null;
  const { key } = state.campaign.level;
  const names = ready.map((type) => type.name);
  const take = () => {
    closeOver();
    change(null, async () => {
      const { types } = await api.takeReady(key);
      const { briefing, level } = state.campaign;
      if (level.key !== key) return;
      delete briefing.ready;
      level.type = types[0].name;
      level.picked = null;
      tell(`${names.join(' and ')} are in your army.`);
    }, null, 'tab');
  };
  return element('div', { class: 'notice ready' },
    element('p', {}, ...ready.map((type) => spritePicture(type.sprite)),
      element('span', {}, element('strong', {}, names.join(' and ')),
        ': one to give orders and one to follow them, ready made.')),
    element('p', { class: 'answers' },
      button('bring', 'TAKE THEM', take, { class: 'primary small',
                                  'data-focus': 'ready' })));
}

/** The versions of a type that other levels use and this does not. */
function renderVersions(type) {
  const { army, level } = state.campaign;
  const offered = namesOffered();
  const others = army.types.filter((each) => each.family === type.family
    && !each.removed && !offered.includes(each.name));
  return others.map((each) => element('p', { class: 'version' },
    spritePicture(each.sprite),
    element('span', {}, element('strong', {}, each.name),
      element('span', { class: 'small muted' }, each.used_in.length
        ? ` · ${levelsOf(each.used_in)}` : ' · no level')),
    button('bring', 'Use here', () => {
      choose(each.name);
      level.brought = each.name;
      state.campaign.focus = 'tab';
      set({});
    }, { class: 'small', 'data-focus': `version/${each.name}`,
         'aria-label': `use ${each.name} on this level` })));
}

/** Rows and the pages they take, remembered by `key` while the level is
    open. */
function paged(key, rows, { foot, find } = {}) {
  const { pages } = state.campaign.level;
  const held = pages[key] || (pages[key] = {});
  if (find) held.find = find;
  return renderPages(ui, {
    rows: rows.filter(Boolean), foot, held,
    onTurn: (page, count) => tell(`Page ${page} of ${count}`),
  });
}

/**
 * Something in the workshop's place: its `heading` and the button that puts
 * it away, over its rows. `focus` is where the keyboard goes then, and `find`
 * picks the row whose page it is opened at, if that is not the first.
 */
export function renderOver(css, heading, rows, options) {
  const { focus, away, says, foot, find } = options;
  return [element('div', { class: 'over-head' }, heading,
    button(says ? 'confirm' : 'close', says || 'CLOSE', () => putAway(focus), {
      class: 'primary put-away', 'data-focus': away || 'close' })),
  element('div', { class: `over ${css}` }, paged('over', rows, { foot, find }))];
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
    else if (type && state.campaign.briefing.given) {
      shop.append(...renderGiven(type));
    } else if (type) shop.append(...renderType(type));
    else {
      shop.append(element('h2', {}, 'Your first type'), renderSprites());
    }
  }
  const notice = renderNotice();
  const foot = shop.querySelector('.page-foot');
  // it comes when the server has answered, whatever is about to be pressed by
  // then: over the foot, so that neither that nor what is above it moves
  if (notice && foot) foot.before(notice);
  else if (notice) shop.append(notice);
  else if (level.phase === 'building' && !opened) {
    shop.append(renderReady() || '');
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
      element('h2', {}, 'A new type'), [renderToBringIn(),
                                        spriteTray(null, addType)],
      { focus: 'tab/add' });
    case 'numbers': return type && renderNumbers(type);
    case 'costs': return renderOver('costs-read',
      element('h2', {}, 'What code costs'), renderCostRows(state.costs),
      { focus: 'code/costs' });
    case 'words': return type && renderWords(type);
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
  const { level } = state.campaign;
  const types = typesOffered();
  if (types.length <= ROW) return { types, turner: null };
  const many = ROW - 1;
  const rows = Math.ceil(types.length / many);
  const chosen = Math.max(types.findIndex((type) => type.name === level.type),
                          0);
  const row = level.row === null ? Math.floor(chosen / many)
    : level.row % rows;
  return { types: types.slice(row * many, (row + 1) * many),
           turner: button('page', `${row + 1}/${rows}`, () => {
             level.row = (row + 1) % rows;
             tell(`Types, row ${level.row + 1} of ${rows}`);
             set({});
           }, { class: 'tab turn-row', 'data-focus': `${where}/more`,
                'aria-label': `types, row ${row + 1} of ${rows}: `
                  + 'show the next' }) };
}

function renderTabs() {
  const { level, army, briefing } = state.campaign;
  const row = element('div', { class: 'tabs', role: 'group',
                               'aria-label': 'your types' });
  const { types, turner } = typesInReach('tab');
  for (const type of types) {
    const on = !level.reading && type.name === level.type;
    row.append(button(null, [spritePicture(type.sprite), numeralOf(type)],
                      () => choose(type.name), {
      bare: 'choice',
      class: `tab${on ? ' on' : ''}`, 'aria-label': type.name,
      title: type.name, 'aria-pressed': on ? 'true' : 'false',
      'data-focus': on ? 'tab' : `tab/${type.name}` }));
  }
  if (turner) row.append(turner);
  if (briefing.given) return row;
  if (army.next_room) {
    row.append(element('span', { class: 'small muted army-full' },
      `Level ${army.next_room} makes room for another type.`));
  } else if (inCode() && army.types.length >= army.room) {
    row.append(element('span', { class: 'small muted army-full' },
      `This level allows ${army.room} type${army.room === 1 ? '' : 's'}.`));
  } else if (army.types.length) {
    row.append(button('add', 'TYPE', () => {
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
    renderToBringIn(),
    element('p', { class: 'small muted' }, 'Choose how it looks.'),
    spriteTray(null, addType)]);
}

/** The types of the army that a level of Hacker can be given a copy of. */
function renderToBringIn() {
  const { army, level } = state.campaign;
  if (!inCode() || !army.workshop.length) return null;
  return element('div', { class: 'bring-in' },
    element('p', { class: 'small muted', 'data-row': '', 'data-heads': '' },
            'Bring one in from Workshop, with its cards as C, or begin another.'),
    ...army.workshop.map(({ name, sprite, cost }) => button(
      null,
      [spritePicture(sprite), element('span', {}, name),
       element('span', { class: 'small muted' }, `${cost} points`)],
      () => makeType(() => api.bringIn(level.key, name)),
      { bare: 'choice', class: 'bring', 'data-row': '', 'data-focus': `bring/${name}`,
        'aria-label': `bring in ${name}` })));
}

const addType = (sprite) => {
  const { key } = state.campaign.level;
  const design = { ...START, sprite };
  makeType(() => (inCode() ? api.addOwnType(key, design)
    : api.addCampaignType(design)));
};

/** Have a type made, and put it in the workshop. */
function makeType(send) {
  const { level } = state.campaign;
  if (level.making) return;
  level.making = true;
  change(null, async () => {
    try {
      const made = await send();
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
    tray.append(button(null, spritePicture(sprite), () => onChoose(sprite), {
      bare: 'choice', class: 'sprite-choice', 'aria-label': named(sprite), 'data-row': '',
      title: named(sprite), 'data-focus': `sprite/${sprite}`,
      'aria-pressed': now ? String(sprite === now) : null,
      'data-sound': 'choose' }));
  }
  return tray;
}

// --- a type

/** Change some of a type: on the screen now, and kept when its turn comes.
    What was pressed may have been drawn of an army read before this one, as
    nothing is drawn while it is held down: it is the type there is now that is
    changed. */
function changeType(drawn, changes, focus) {
  const type = typeOf(drawn.name) || drawn;
  const { formation, level, army } = state.campaign;
  const [first] = Object.keys(changes);
  const { name, family } = type;
  const who = { name, step: level.everywhere.includes(family) ? null
    : level.key, exact: level.brought === name };
  change(`${name}/${Object.keys(changes).join()}`,
    (now) => sendChange(level, now, changes), () => {
      if (first in STATISTICS) {
        const by = (changes[first] - type[first]) * (PRICE[first] || 1);
        type.cost += by;
        for (const unit of deployed(name)) {
          unit.cost += by;
          formation.cost += by;
        }
      }
      if (changes.rules) {
        type.price = null;
        // what was wrong with another's may be mended by it
        for (const { price } of army.types) if (price) price.warnings = [];
      }
      const { name: called, ...rest } = changes;
      Object.assign(type, rest);
      // a name, a symbol and a sprite are every version's
      for (const each of army.types.filter((one) => one.family === family)) {
        for (const look of ['symbol', 'sprite']) {
          if (look in changes) each[look] = changes[look];
        }
        if (called) {
          const { notice } = level;
          const next = called + suffixOf(each);
          goOnAs(level, each.name, next);
          if (notice && notice.name === each.name) notice.name = next;
          if (notice && notice.old === each.name) notice.old = next;
          Object.assign(each, { name: next, family: called });
        }
      }
      if (called) {
        // what orders it by its name goes on ordering it
        for (const each of army.types) {
          each.rules = rules.renamed(each.rules, family, called);
        }
        if (level.notice && level.notice.family === family) {
          level.notice.family = called;
        }
        level.everywhere = level.everywhere.map(
          (each) => (each === family ? called : each));
      }
    }, focus, who);
}

/** The squads a card of this type may name, and where everybody stands: a
    squad is a type, whichever version of it this level uses. */
function squadsFor(type) {
  const { army, briefing, formation } = state.campaign;
  const familyOf = (name) => (typeOf(name) || {}).family;
  const here = new Set(formation.units.map((unit) => familyOf(unit.type)));
  const squads = new Map();
  for (const { family, sprite } of [...typesOffered(), ...army.types.filter(
    (each) => here.has(each.family))]) {
    if (family) {
      squads.set(family, { name: family, sprite, here: here.has(family),
                           own: family === type.family });
    }
  }
  const at = (own) => ({ x, y }) => ({ x, y, own });
  return { squads: [...squads.values()],
           standing: [...formation.units.map(at(true)),
                      // a hardcore save is told of the flag alone
                      ...(briefing.opponent.units
                        || [briefing.opponent.flag].filter(Boolean))
                        .map(at(false))] };
}

/** What the cards of a type are drawn with, all of them or one. */
function cardOptions(type) {
  const { level } = state.campaign;
  const vocabulary = { ...state.campaign.vocabulary, ...squadsFor(type) };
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

function renderStatistics(type) {
  const statistics = element('div', { class: 'stats' });
  for (const statistic of settable()) {
    statistics.append(renderStatistic(type, statistic));
  }
  return statistics;
}

/**
 * A type of a level of Hacker: its figures, which open to be changed, and the
 * rest of the workshop for its program.
 */
function renderCoded(type) {
  const { formation, level, army } = state.campaign;
  const { name } = type;
  const left = formation.budget - formation.cost;
  const figures = button(null, settable().map((statistic) => (
    element('span', { class: `figure-of ${statistic}` },
            statisticIcon(statistic), String(type[statistic])))).concat(
    element('span', { class: left < 0 ? 'left over' : 'left' },
            left < 0 ? `${-left} over` : `${left} left`)),
  opener('numbers'), { bare: 'choice', class: 'figures', 'data-focus': 'numbers',
    title: 'Change these', 'aria-label': `change the numbers: ${
      settable().map((key) => (
        `${STATISTICS[key].word.toLowerCase()} ${type[key]}`)).join(', ')}; ${
      left < 0 ? `${-left} points over` : `${left} points left`}` });
  if (type.compute < 1) {
    return [renderName(type), figures,
      element('p', { class: 'small muted no-controller' },
        'With no compute it cannot think: it stands where it is and strikes '
        + 'back when struck. Give it a point of compute to give it a program.')];
  }
  const { pages } = level;
  const { sheet, verdict, sizes } = renderCodeEditor({
    sized: true,
    text: type.program, compute: type.compute, most: army.most,
    label: `the program of ${name}`,
    held: pages[`code/${name}`] || (pages[`code/${name}`] = {}),
    attributes: { 'data-focus': 'code', 'data-type': name },
    onText: (text) => write(name, text), onLeave: doneWriting,
  });
  return [renderName(type, sizes), figures, sheet,
    element('div', { class: 'code-foot' }, verdict,
      element('span', { class: 'code-tools' },
        button('costs', 'Costs', opener('costs'), { class: 'small',
          'data-focus': 'code/costs',
          'aria-label': 'what everything in the language costs' }),
        button('machine-code', 'Machine code', opener('words'), { class: 'small',
          'data-focus': 'code/words',
          'aria-label': `the machine code ${name}'s program compiled to` })))];
}

/** The figures of a type of a level of Hacker, to be changed. */
const renderNumbers = (type) => renderOver('numbers',
  element('strong', { class: 'name' }, type.name),
  [renderStatistics(type), renderBudget()], { focus: 'numbers' });

/** The machine code a program compiled to, or why there is none. */
function renderWords(type) {
  const check = checkOf(type.program);
  return renderOver('listed',
    element('strong', { class: 'name' }, `${type.name}: machine code`),
    check && check.ok ? rules.renderMachine(ui, check.machine || '')
      : [element('p', { class: 'small muted' }, check
        ? `There is none until line ${check.line} is mended: ${check.message}.`
        : 'It is being compiled. Close this and look again.')],
    { focus: 'code/words' });
}

function renderType(type) {
  if (inCode()) return renderCoded(type);
  const { level, vocabulary } = state.campaign;
  const { name } = type;
  const rows = [renderStatistics(type), renderBudget()];
  const all = (foot) => [renderName(type),
                         paged(`type/${name}`, rows, { foot })];
  if (type.compute < 1) {
    rows.push(element('p', { class: 'small muted no-controller' },
      'With no compute it cannot think: it stands where it is and strikes '
      + 'back when struck. Give it a point of compute to give it cards.'));
    return all();
  }
  const tools = element('span', { class: 'card-tools' });
  if ((vocabulary.doctrines || []).length) {
    tools.append(button('stock', 'Stock', opener('stock'),
      { class: 'small', 'data-focus': 'stock',
        'aria-label': 'start from a stock doctrine' }));
  }
  if (type.rules.length) {
    tools.append(button('costs', 'Costs', () => {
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
        button('c', 'The C', () => openListing(name, 'c'),
          { class: 'small', 'data-focus': `${name}/fold/c`,
            'aria-label': `the C ${name}'s rules became` }),
        button('machine-code', 'Machine code', () => openListing(name, 'machine'),
          { class: 'small', 'data-focus': `${name}/fold/machine`,
            'aria-label': 'the machine code that C compiled to' })));
  }
  return all(saying);
}

/** One card, with everything that can be changed of it. */
function renderOpenCard(type) {
  const { level } = state.campaign;
  const { head, rows, foot } = rules.renderOpenCard(ui, cardOptions(type));
  return renderOver('changing', head, rows,
                    { foot, says: 'DONE',
                      focus: `card/${level.open.index}` });
}

function renderName(type, sizes) {
  const { level } = state.campaign;
  const many = deployed(type.name).length;
  return element('div', { class: 'type-name' }, spritePicture(type.sprite),
    element('strong', { class: 'name' }, type.name),
    element('span', { class: 'small muted' }, `×${many}`), sizes || null,
    button('edit', 'Edit', () => {
      level.looks = { name: type.family, symbol: type.symbol };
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
    submit('confirm', 'Rename', { class: 'small',
                                  'data-focus': 'looks/save' }));
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const name = level.looks.name.trim();
    const { symbol } = level.looks;
    const wanted = {};
    if (name !== type.family) wanted.name = name;
    if (symbol !== type.symbol) wanted.symbol = symbol;
    if (!Object.keys(wanted).length) return;
    if (wanted.name && army.types.some((each) => (
      [each.name, each.family].includes(name)))) {
      refuse(`The army already has a type called ${name}.`);
      return;
    }
    changeType(type, wanted, 'looks/save');
  });
  const rows = [form, ...renderVersions(type), spriteTray(type.sprite,
    (sprite) => changeType(type, { sprite }, `sprite/${sprite}`))];

  if (level.removing) {
    const { family } = type;
    const keep = [...new Set(army.types.filter((each) => each.family === family)
      .flatMap((each) => each.used_in))].filter((key) => key !== level.key)
      .sort();
    rows.push(element('div', { class: 'notice confirm-remove',
                               role: 'alert' },
      element('p', {}, keep.length
        ? `${family}'s units will leave this level. ${capital(levelsOf(keep))} ${
          keep.length > 1 ? 'keep' : 'keeps'} them.`
        : `Remove ${family} and its ${inCode() ? 'code' : 'cards'}?`),
      element('p', {},
        button('remove', `Remove ${family}`, () => {
          change(null, (who) => (isInCode(who.step)
            ? api.removeOwnType(who.step, who.name)
            : api.removeCampaignType(who.name, who.step)),
            () => {
              army.types = army.types.filter((each) => each.family !== family);
              closeOver();
              level.notice = null;
              [level.type = null] = namesOffered();
            }, 'tab', { name: type.name, step: level.key });
        }, { class: 'danger', 'data-focus': 'remove/confirm' }), ' ',
        button('keep', 'Keep it', () => {
          level.removing = false;
          state.campaign.focus = 'remove';
          set({});
        }, { 'data-focus': 'remove/keep' }))));
  } else {
    rows.push(element('p', {}, button('remove', 'Remove this type', () => {
      level.removing = true;
      state.campaign.focus = 'remove/keep';
      set({});
    }, { class: 'danger small', 'data-focus': 'remove' })));
  }
  return renderOver('looks', element('strong', { class: 'name' }, type.name),
                    rows, { focus: 'looks',
                            // the sprite it has is in sight
                            find: (row) => row.dataset.focus
                              === `sprite/${type.sprite}` });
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
  const by = (step, icon, verb) => {
    const why = wrong(value + step);
    return button(icon, null, () => turn(value + step, `${statistic}/${verb}`), {
      bare: 'step', class: 'step', 'aria-label': `${verb} ${word.toLowerCase()}`,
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
  const price = PRICE[statistic];
  const row = element('div', { class: `stat ${statistic}`, role: 'group',
                               title: price ? `${word}: ${price} points for `
                                 + 'each square past the first' : word, 'aria-label': `${word} ${value}` });
  row.append(statisticIcon(statistic), pips,
             element('strong', { class: 'figure' }, String(value)),
             by(-1, 'less', 'lower'), by(1, 'add', 'raise'));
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
      // how many of those that are given are used is nothing to keep to
      !state.campaign.briefing.given && formation.types_allowed > 1
        ? ` · ${used} of ${formation.types_allowed} types` : ''));
}

function renderStock(type) {
  const { vocabulary } = state.campaign;
  const { onChange } = cardOptions(type);
  const rows = [element('p', { class: 'small' }, type.rules.length
    ? 'These would take the place of its cards.' : 'Start from one of these.')];
  for (const doctrine of vocabulary.doctrines) {
    rows.push(button('stock', [element('strong', {}, doctrine.name),
                      element('span', { class: 'small' }, doctrine.says)],
      () => {
        closeOver();
        onChange(structuredClone(doctrine.rules), 'card/0');
      }, { class: 'doctrine', 'data-focus': `stock/${doctrine.name}` }));
  }
  return renderOver('stock', element('h2', {}, 'Stock doctrines'), rows,
                    { focus: 'stock' });
}

/** A type the level gives: what it is and its cards, to be read. */
function renderGiven(type) {
  const { briefing, formation } = state.campaign;
  const many = deployed(type.name).length;
  const rows = [statisticRows(type)];
  // the sentence of whichever card is pointed at, as an army's type has
  const saying = type.rules.length
    ? element('p', { class: 'saying', 'aria-hidden': 'true' }) : null;
  if (!formation.exact) rows.push(renderBudget());
  if (type.rules.length) {
    rows.push(rules.renderCardsRun(ui, briefing.vocabulary, type.rules, null,
      (sentence) => { saying.textContent = sentence; }));
  } else {
    rows.push(element('p', { class: 'small muted no-controller' },
      'It cannot think: it stands where it is put.'));
  }
  return [element('div', { class: 'type-name' }, spritePicture(type.sprite),
    element('strong', { class: 'name' }, type.name),
    element('span', { class: 'small muted' }, `×${many}`)),
  paged(`type/${type.name}`, rows, { foot: saying })];
}

// --- the C and the machine code, read when they are asked for

/** Read again what is open of the type in the workshop, if anything is. */
export async function readListing() {
  const { listing, key } = state.campaign.level;
  if (!listing) return;
  try {
    listing.read = listing.which === 'c'
      ? (await api.readTypeC(listing.name, key)).program
      : (await api.readTypeMachine(listing.name, key)).machine;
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
                    energy: type.energy, sight: type.sight }),
    element('p', { class: 'small muted not-shown' },
      'How it thinks is not shown.')]))];
}

/** The order that stands for a unit, who gave it and when, and what it told
    others on this turn. */
function renderTold(record, { told, sent }) {
  const box = element('div', { class: 'told' });
  if (told) {
    const by = record.units.find((unit) => unit.name === told.by
      && Number(unit.player) === 2);
    box.append(element('p', {}, ruleIcon(`order_${told.id}`),
      element('span', {}, element('strong', {}, `Ordered to ${told.order}`),
        element('span', { class: 'small muted' }, ` on turn ${told.given} by ${
          by ? `${by.type} ${by.number}` : told.by}`))));
  } else {
    box.append(element('p', { class: 'small muted' }, 'It has no orders.'));
  }
  for (const words of sent || []) {
    box.append(element('p', { class: 'small sent' }, `This turn it ${words}.`));
  }
  return box;
}

// what a hardcore player learns of the enemy is what meeting them discloses.
// It is kept for the whole of a fight being studied, whatever turn is shown

/** An enemy as it was on a turn it was met, in words. */
const asMet = (seen) => (seen.fell ? 'destroyed'
  : `health ${seen.health}, energy ${seen.energy}`);

/** Study an enemy that was met, and go to a turn if one is meant. */
function studyMet(unit, turn) {
  const { level } = state.campaign;
  level.studied = `${unit.player}/${unit.name}`;
  if (turn === undefined) set({});
  else goTo(turn);
}

/** The button that lists the enemies met, over the unit being studied. */
function metButton() {
  const { level } = state.campaign;
  const { met } = level.fight || {};
  if (!met) return null;
  return button('hardcore', `Enemies met: ${met.length}`, () => {
    level.studied = MET;
    state.campaign.focus = 'close';
    set({});
  }, { class: 'small enemies-met', 'data-focus': 'study/met' });
}

/** Every enemy met in the fight, under the type it is of. */
function renderMet() {
  const { level } = state.campaign;
  const { met } = level.fight;
  const types = new Map();
  for (const unit of met) {
    if (!types.has(unit.type)) types.set(unit.type, []);
    types.get(unit.type).push(unit);
  }
  const rows = [...types].flatMap(([type, units]) => [
    element('div', { class: 'type-name', 'data-row': '' },
      spritePicture(units[0].sprite),
      element('strong', { class: 'name' }, type),
      element('span', { class: 'small muted' }, `×${units.length} met`)),
    statisticRows({ attack: units[0].attack, health: units[0].health,
                    energy: units[0].energy, sight: units[0].sight }),
    ...units.map((unit) => {
      const last = unit.seen[unit.seen.length - 1];
      const on = unit.seen.map((seen) => seen.turn).join(', ');
      return element('p', {}, button('traces',
        `Turn ${on}${last.fell ? ' · destroyed' : ''}`,
        () => studyMet(unit, unit.seen[0].turn),
        { class: 'small', 'data-focus': `met/${unit.name}`,
          'aria-label': `study the ${type} met on turn ${on}` }));
    })]);
  if (!rows.length) {
    rows.push(element('p', { class: 'muted' },
      'Your army met no enemy in this fight, so nothing was learned.'));
  }
  return [element('div', { class: 'over-head' },
    element('h2', {}, 'Enemies met'), button('close', 'CLOSE', () => {
      level.studied = null;
      studyFirst(state.replay.record);
      state.campaign.focus = 'study/met';
      set({});
    }, { class: 'primary put-away', 'data-focus': 'close' })),
  element('div', { class: 'over met' }, paged('met', rows))];
}

/** One enemy that was met: its design, how it was when it was last seen, and
    every turn it was met on, to go to. */
function renderEnemyMet(unit, record) {
  const now = unit.seen.find((seen) => seen.turn === record.turn);
  const before = unit.seen.filter((seen) => seen.turn < record.turn);
  const seen = now || before[before.length - 1] || unit.seen[0];
  const rows = [
    statisticRows({ attack: unit.attack, health: seen.health,
                    energy: seen.energy, sight: unit.sight },
    { health: unit.health, energy: unit.energy }),
    now ? null : element('p', { class: 'notice small' },
      `Not seen on this turn. This is how it was on turn ${seen.turn}.`),
    element('p', { class: 'small' },
      `Built with attack ${unit.attack}, health ${unit.health}, energy ${
        unit.energy} and sight ${unit.sight}.`),
    ...unit.seen.map((each) => element('p', {}, button('traces',
      `Turn ${each.turn} at (${each.x}, ${each.y}): ${asMet(each)}`,
      () => studyMet(unit, each.turn),
      { class: `small${each === now ? ' on' : ''}`,
        'data-focus': `seen/${each.turn}` }))),
    element('p', { class: 'small muted not-shown' },
      'How it thinks is not shown.')];
  return [element('div', { class: 'type-name' }, spritePicture(unit.sprite),
    element('strong', { class: 'name' }, unit.type),
    element('span', { class: 'tag' }, 'theirs'),
    element('span', { class: 'small muted' }, `${seen.fell ? 'fell at '
      : 'at '}(${seen.x}, ${seen.y})${seen.flag ? ', with the flag' : ''}`),
    metButton()),
  paged(`study/${unit.player}/${unit.name}`, rows)];
}

function renderStudied() {
  const { briefing, level } = state.campaign;
  const vocabulary = { ...(briefing.vocabulary || state.campaign.vocabulary),
    // as it was fought with, whatever has become of the army since
    squads: ((level.fight || {}).types || []).map(({ family, name, sprite }) => (
      { name: family || name, sprite, here: true })) };
  const { record } = state.replay;
  if (!record || !level.studied) {
    return [element('p', { class: record ? 'muted' : 'waiting' },
                    record ? 'Choose a unit on the board.' : 'Loading')];
  }
  const { met } = level.fight || {};
  if (met && level.studied === MET) return renderMet();
  const enemy = (met || []).find(
    (each) => level.studied === `${each.player}/${each.name}`);
  if (enemy) return renderEnemyMet(enemy, record);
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
      : null, metButton());
  if (state.replay.showC && ours && trace) {
    return [element('div', { class: 'over-head' },
      element('strong', { class: 'name' }, `${typeName}${number}: the C`),
      button('close', 'CLOSE', () => {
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
                              energy: unit.energy, sight: unit.type_sight },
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
  if (trace && trace.told !== undefined) made.push(renderTold(record, trace));
  const cards = (fought && fought.rules) || [];
  const coded = Boolean(fought && 'program' in fought);
  if (trace && trace.slept) {
    made.push(element('p', { class: 'notice small asleep' },
      `It was asleep on turn ${record.turn}, so ${coded
        ? 'none of its code ran' : 'no card was tried'}.`));
  } else if (!trace && unit) {
    made.push(element('p', { class: 'small muted' }, record.turn === 1
      ? 'It is put in its place, and thinks from the next turn on.'
      : 'It did not think this turn.'));
  }
  if (coded) {
    // what it ran is its code, and is shown as cards are
    if (trace) {
      made.push(renderProgramRun(record, trace), renderTraceDetail(trace));
    }
    return all();
  }
  if (cards.length) {
    made.push(rules.renderCardsRun(ui, vocabulary, cards, trace || null));
  } else made.push(element('p', { class: 'small muted' }, 'It had no cards.'));
  if (trace) {
    made.push(renderTraceDetail(trace));
    made.push(element('p', {}, button('c', 'The C, with what ran', () => {
      state.campaign.focus = 'close';
      set({ replay: { ...state.replay, showC: true } });
    }, { class: 'small', 'data-focus': 'study/c' })));
  }
  return all();
}
