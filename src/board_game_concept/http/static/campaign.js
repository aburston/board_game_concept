// The campaign: where it is entered, its map, and what its screens are drawn
// from.
//
// The levels are one map, a chapter to a page, under `#/campaign`, and each is
// one screen of its own under `#/campaign/level/<key>`, which `level.js` draws.
// Everything a screen shows is what the server said: which levels are open, what a card
// costs, whether a formation may be fought and why not. Nothing here knows a
// rule of the game or of the campaign.
//
// The keyboard is given back to the control that was used. A redraw builds
// every control again, and a player working from the keyboard would otherwise
// be put back at the top of the page after every change; each control names
// itself with `data-focus`, and the one that had the keyboard has it again
// once the screen is drawn, unless something else was asked for.

import * as api from './api.js';
import { state, set, tell, element, button, link,
         linkButton, relabel } from './app.js';
import { isCovered } from './covered.js';
import { freshLevel, leaveLevel, loadLevel, renderLevel, renderStars,
         settled, wayTo } from './level.js';
import { dividePages, pagerOf, renderPages } from './pages.js';
import { buttonIcon, markPicture, spritePicture } from './sprites.js';

/** A campaign nobody has opened yet. */
export function freshCampaign() {
  return {
    overview: null,     // the levels, as the server describes them
    army: null,         // the types, how many may be held, what makes room
    vocabulary: null,   // what a card may be built from
    briefing: null,     // the level on the screen
    formation: null,    // and its formation
    level: freshLevel(),
    // which chapter of the map is shown, and its page, or the `next` to show
    map: {},
    focus: null,        // the control to give the keyboard to
  };
}

export const levelHash = (key) => `#/campaign/level/${encodeURIComponent(key)}`;

/** Where a player is sent who has chosen a save: the level the server says it
    has got to, or the map once there is none. */
export async function furthest() {
  const { campaign } = await api.readCampaign();
  return campaign.arrive ? levelHash(campaign.arrive) : '#/campaign';
}

/** Be of no save, once what was changed in the one on the screen is kept. */
export async function dropCampaign() {
  await settled();
  api.forgetSave();
  state.campaign = freshCampaign();
}

/** Be of no save if another is being played by now than the one held here. The
    level of one that still is stays held, to be drawn at once when it is gone
    back to. */
export async function dropIfAnother() {
  const { overview } = state.campaign;
  if (!overview) return;
  const { saves } = await api.readSaves();
  if (!saves.some(({ playing, id }) => playing && id === overview.save.id)) {
    await dropCampaign();
  }
}

/** A level as the map has it, or null. */
export const levelOf = (overview, key) => overview.chapters
  .flatMap((chapter) => chapter.levels).find((level) => level.key === key)
  || null;

/** The chapter a player has got to: that of the level they are sent to, and
    once there is none Freeplay. */
export const chapterReached = ({ chapters, arrive }) => chapters.find(
  (chapter) => chapter.levels.some((level) => level.key === arrive))
  || chapters.find((chapter) => chapter.key === 'freeplay');

export async function loadCampaign(route) {
  if (state.account.kind === 'observer') return;
  if (route.view === 'level') {
    await loadLevel(route.key);
    return;
  }
  // what was changed on the level just left is kept before this is read
  await settled();
  state.campaign.overview = (await api.readCampaign()).campaign;
  // it may be drawn already, from what was known: a chapter that was turned to
  // since is the one that is wanted
  if (!state.campaign.map.chapter) state.campaign.map = {};
}

export function leaveCampaign() {
  leaveLevel();
  // the map opens again where the player has got to, unless it is said where
  const { next } = state.campaign.map;
  state.campaign.map = next ? { chapter: next } : {};
}

// --- the screen

export function restoreFocus() {
  const held = state.campaign;
  const now = document.activeElement;
  const asked = held.focus;
  const wanted = asked || (now && now.dataset && now.dataset.focus);
  held.focus = null;
  // settings keeps the keyboard whatever is drawn beneath it
  if (!wanted || isCovered()) return;
  const caret = now && ((now.tagName === 'INPUT' && now.type === 'text')
      || now.tagName === 'TEXTAREA')
    ? [now.selectionStart, now.selectionEnd] : null;
  // once the screen that is being built has been put on the page
  queueMicrotask(() => {
    const node = [...document.querySelectorAll('[data-focus]')]
      .find((each) => each.dataset.focus === wanted && !each.disabled);
    if (!node) return;
    const pager = pagerOf(node);
    if (pager) pager.turnTo(node);
    if (!node.getClientRects().length) {
      // it is on the side that is not shown: the way to it has the keyboard
      const flip = document.querySelector('[data-focus="flip"]');
      if (flip) flip.focus();
      return;
    }
    // what was asked for is brought into sight; what merely had the keyboard
    // is left where the reader scrolled it to
    node.focus({ preventScroll: !asked });
    if (caret !== null && node.setSelectionRange) {
      node.setSelectionRange(...caret);
    }
  });
}

export function renderCampaign() {
  let screen;
  if (state.account && state.account.kind === 'observer') {
    screen = element('div', { class: 'card' },
      element('h1', {}, 'Campaign'),
      element('p', { class: 'notice' },
        'The observer account is shared between people and has no campaign.'),
      state.account.multiplayer === false ? ''
        : element('p', {}, link('← lobby', '#/lobby')));
  } else if (state.route.view === 'level') {
    screen = renderLevel();
  } else screen = renderMap();
  restoreFocus();
  return screen;
}

// --- the map

function renderMap() {
  const { overview, map } = state.campaign;
  const wrap = element('div', { class: 'campaign map-screen', 'data-fits': '' });
  wrap.append(element('div', { class: 'map-head' },
    element('h1', {}, 'Campaign'),
    linkButton('saves',
      `SAVES${overview ? ` · THIS IS SAVE ${overview.save.number}` : ''}`,
      '#/saves', { class: 'to-saves', 'data-focus': 'saves' })));
  const elsewhere = element('p', { class: 'small elsewhere' },
    state.account.multiplayer === false ? null
      : linkButton('lobby', 'Multiplayer', '#/lobby', { class: 'to-lobby' }));
  if (!overview) {
    wrap.append(element('p', { class: state.busy ? 'waiting' : 'muted' },
      state.busy ? 'Loading' : 'The campaign could not be read.'), elsewhere);
    return wrap;
  }
  // it opens where the player has got to
  const chapter = overview.chapters.find((each) => each.key === map.chapter)
    || chapterReached(overview);
  const ways = element('div', { class: 'chapters', role: 'group',
                                'aria-label': 'chapters' });
  for (const each of overview.chapters) {
    ways.append(button(each.open ? each.key : 'lock', each.name,
      () => {
        map.chapter = each.key;
        state.campaign.focus = `chapter/${each.key}`;
        tell(`${each.name}. ${saysOf(each)}`);
        set({});
      }, { class: `chapter${each === chapter ? ' on' : ''}`,
           'aria-pressed': String(each === chapter),
           'data-focus': `chapter/${each.key}` }));
  }
  const list = element('ol', { class: 'map', 'aria-label': chapter.name });
  for (const level of chapter.levels) list.append(renderPlace(level));
  const pages = map.pages || (map.pages = {});
  const held = pages[chapter.key] || (pages[chapter.key] = {});
  held.find = (row) => row.dataset.level === overview.arrive;
  wrap.append(ways,
    element('div', { class: 'chapter-head' }, element('h2', {}, chapter.name),
            element('p', { class: 'small muted' }, saysOf(chapter))),
    renderPages({ element, button, relabel }, {
      rows: [list], foot: elsewhere, held,
      onTurn: (page, count) => tell(`Page ${page} of ${count}`) }));
  queueMicrotask(dividePages);
  return wrap;
}

const SAYS = {
  basics: 'Learn the board with units you are given.',
  workshop: 'Design an army of your own.',
  command: 'Have one unit give the others their orders.',
  freeplay: 'Beat them in any order. The last eight want a commander.',
  hacker: 'The levels of Workshop again, in C you write yourself.',
};

/** What a chapter is, or what opens it. */
const saysOf = (chapter) => (chapter.open ? SAYS[chapter.key]
  : `Win level ${chapter.opened_by.level} of ${
    chapter.opened_by.chapter} to open it.`);

function renderPlace(level) {
  const place = element('li', { class: `place ${level.state.replace(/ /g, '-')}`,
                                'data-level': level.key, 'data-row': '' });
  const number = element('strong', { class: 'place-number' },
    element('span', { class: 'said' }, 'Level '), String(level.level));
  const name = element('span', { class: 'place-name' }, level.name);
  if (level.state === 'not yet open') {
    place.append(element('div', { class: 'place-card' }, number,
      markPicture('lock'), element('span', { class: 'said' }, 'locked: '),
      name, element('span', { class: 'small' },
                    `Win ${wayTo(level.opened_by, level.key)}`)));
    return place;
  }
  const won = level.state === 'won';
  place.append(element('a', { class: 'place-card', href: levelHash(level.key),
                              'data-focus': `level/${level.key}` },
    number, level.sprite ? spritePicture(level.sprite)
      // a hardcore save is not told whom it is fought against
      : element('span', { class: 'place-unknown', 'aria-hidden': 'true' }, '?'),
    name,
    won && level.measures.length
      ? renderStars(level.stars.length, level.measures.length)
      : element('span', { class: 'place-says' },
                won ? null : buttonIcon('play'), won ? 'WON' : 'PLAY')));
  return place;
}
