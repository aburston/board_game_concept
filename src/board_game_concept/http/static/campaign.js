// The campaign: where it is entered, its map, and what its screens are drawn
// from.
//
// The levels are one map, under `#/campaign`, and each is one screen of its
// own under `#/campaign/level/<key>`, which `level.js` draws. Everything a
// screen shows is what the server said: which levels are open, what a card
// costs, whether a formation may be fought and why not. Nothing here knows a
// rule of the game or of the campaign.
//
// The keyboard is given back to the control that was used. A redraw builds
// every control again, and a player working from the keyboard would otherwise
// be put back at the top of the page after every change; each control names
// itself with `data-focus`, and the one that had the keyboard has it again
// once the screen is drawn, unless something else was asked for.

import * as api from './api.js';
import { state, element, link } from './app.js';
import { freshLevel, leaveLevel, loadLevel, renderLevel, renderStars,
         settled } from './level.js';
import { markPicture, spritePicture } from './sprites.js';

/** A campaign nobody has opened yet. */
export function freshCampaign() {
  return {
    overview: null,     // the levels, as the server describes them
    army: null,         // the types, how many may be held, what makes room
    vocabulary: null,   // what a card may be built from
    briefing: null,     // the level on the screen
    formation: null,    // and its formation
    level: freshLevel(),
    focus: null,        // the control to give the keyboard to
  };
}

export const levelHash = (key) => `#/campaign/level/${encodeURIComponent(key)}`;

/** Where a player is sent who asked for nowhere in particular: the furthest
    level open to them, or the map once all of them are won. */
export async function furthest() {
  const { campaign } = await api.readCampaign();
  return campaign.finished ? '#/campaign' : levelHash(campaign.furthest);
}

export async function loadCampaign(route) {
  if (state.account.kind === 'observer') return;
  if (route.view === 'level') {
    await loadLevel(route.key);
    return;
  }
  // what was changed on the level just left is kept before this is read
  await settled();
  state.campaign.overview = (await api.readCampaign()).campaign;
}

export function leaveCampaign() {
  leaveLevel();
}

// --- the screen

function restoreFocus() {
  const held = state.campaign;
  const now = document.activeElement;
  const asked = held.focus;
  const wanted = asked || (now && now.dataset && now.dataset.focus);
  held.focus = null;
  if (!wanted) return;
  const caret = now && now.tagName === 'INPUT' && now.type === 'text'
    ? now.selectionStart : null;
  // once the screen that is being built has been put on the page
  queueMicrotask(() => {
    const node = [...document.querySelectorAll('[data-focus]')]
      .find((each) => each.dataset.focus === wanted && !each.disabled);
    if (!node) return;
    // what was asked for is brought into sight; what merely had the keyboard
    // is left where the reader scrolled it to
    node.focus({ preventScroll: !asked });
    if (caret !== null && node.setSelectionRange) {
      node.setSelectionRange(caret, caret);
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
      element('p', {}, link('← lobby', '#/lobby')));
  } else if (state.route.view === 'level') {
    screen = renderLevel();
  } else screen = renderMap();
  restoreFocus();
  return screen;
}

// --- the map

function renderMap() {
  const { overview } = state.campaign;
  const wrap = element('div', { class: 'campaign map-screen' });
  wrap.append(element('h1', {}, 'Campaign'));
  if (!overview) {
    wrap.append(element('p', { class: state.busy ? 'waiting' : 'muted' },
      state.busy ? 'Loading' : 'The campaign could not be read.'));
  } else {
    const list = element('ol', { class: 'map' });
    for (const step of overview.steps) list.append(renderPlace(step));
    wrap.append(list);
    if (overview.finished) {
      wrap.append(element('h2', {}, 'Doctrines'),
        element('p', { class: 'small muted' },
          'Every level is won. These are the other armies of the game, '
          + 'fought at the full budget with as many types as you like.'));
      const offered = element('ol', { class: 'map doctrines' });
      for (const doctrine of overview.doctrines) {
        offered.append(renderPlace({ ...doctrine, step: null,
          state: doctrine.wins ? 'won' : 'open' }));
      }
      wrap.append(offered);
    }
  }
  wrap.append(element('p', { class: 'small elsewhere' },
    link('Multiplayer', '#/lobby', { class: 'to-lobby' })));
  return wrap;
}

function renderPlace(level) {
  const place = element('li', { class: `place ${level.state.replace(/ /g, '-')}`,
                                'data-level': level.key });
  const number = level.step
    ? element('strong', { class: 'place-number' },
              element('span', { class: 'said' }, 'Level '), String(level.step))
    : null;
  const name = element('span', { class: 'place-name' }, level.name);
  if (level.state === 'not yet open') {
    place.append(element('div', { class: 'place-card' }, number,
      markPicture('lock'), element('span', { class: 'said' }, 'locked: '),
      name, element('span', { class: 'small' },
                    `Win level ${level.step - 1}`)));
    return place;
  }
  const won = level.state === 'won';
  place.append(element('a', { class: 'place-card', href: levelHash(level.key),
                              'data-focus': `level/${level.key}` },
    number, spritePicture(level.sprite), name,
    won && level.step ? renderStars(level.stars.length)
      : element('span', { class: 'place-says' }, won ? 'WON' : '▶ PLAY')));
  return place;
}
