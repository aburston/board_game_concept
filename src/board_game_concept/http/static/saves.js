// An account's saves: three campaigns, each on its own, and the screen where
// one is chosen. It is where a player arrives, before anything of a campaign
// is read: this screen is drawn from the list of saves alone, so nothing is
// begun until one is chosen, and one that is damaged keeps nobody from the
// others.

import * as api from './api.js';
import { state, set, refuse, tell, lost, element, button, link,
         linkButton, go } from './app.js';
import { dropCampaign, furthest, restoreFocus } from './campaign.js';
import { buttonIcon, markPicture } from './sprites.js';

/** How far a save has got, in words. */
export const reachedBy = ({ reached }) => (reached.level === null
  ? reached.chapter : `${reached.chapter}, level ${reached.level}`);

const starsOf = ({ stars, of }) => `${stars} of ${of} stars`;

/** What a hardcore save is marked with, wherever it is shown. */
export const hardcoreTag = () => element('span', {
  class: 'tag warn hardcore' }, buttonIcon('hardcore'),
  element('span', { class: 'said' }, 'hardcore'),
  element('span', { class: 'hardcore-word', 'aria-hidden': 'true' }, 'HARDCORE'));

/** What a save has, drawn: how far it has got and its stars. */
export function renderProgress(save) {
  if (save.state === 'unreadable') {
    return element('div', { class: 'save-says' }, element('p', {},
      'This save cannot be read.', save.hardcore ? hardcoreTag() : null));
  }
  if (save.state === 'empty') {
    return element('p', { class: 'save-says muted' }, 'Empty');
  }
  return element('div', { class: 'save-says' },
    element('p', {}, element('strong', {}, reachedBy(save)),
      element('span', { class: 'save-stars' }, markPicture('star'),
              element('span', { class: 'said' }, starsOf(save)),
              element('span', { 'aria-hidden': 'true' },
                      `${save.stars}/${save.of}`))),
    // a chapter with no stars to earn is told by what is won of it
    element('p', { class: 'small muted' }, save.hardcore ? hardcoreTag() : null,
      save.chapters
      .filter((chapter) => chapter.won)
      .map((chapter) => `${chapter.name} ${chapter.of
        ? `★ ${chapter.stars}/${chapter.of}`
        : `${chapter.won}/${chapter.levels} won`}`).join(' · ')
      || 'Nothing won yet'));
}

/** The question asked before a save is cleared, and its two answers. */
export function renderQuestion(save, keep, clear) {
  const lose = save.state === 'unreadable' ? 'Whatever is left of it'
    : `${reachedBy(save)} and ${save.stars} ${
      save.stars === 1 ? 'star' : 'stars'}`;
  const words = `Clear save ${save.number}?`;
  return element('div', { class: 'save-question', role: 'group',
                          'aria-label': words },
    element('p', { id: 'save-question' }, element('strong', {}, words),
            ` ${lose} will be lost for good. This cannot be undone.`),
    element('div', { class: 'save-buttons' },
      button('keep', 'KEEP', keep, {
        class: 'primary', 'data-focus': 'save/keep',
        'aria-describedby': 'save-question' }),
      button('clear', 'CLEAR', clear, {
        class: 'danger', 'data-focus': 'save/clear',
        'aria-describedby': 'save-question' })));
}

// --- the screen where one is chosen

let asking = null;     // the save whose clearing is being asked about
let busy = false;      // whether an answer is being waited for

export async function loadSaves() {
  asking = null;
  if (state.account.kind === 'observer') return;
  // what was changed on the level just left is kept in the save it was
  // changed in, before another can be played
  await dropCampaign();
  state.saves = (await api.readSaves()).saves;
  state.campaign.focus = `save/${
    state.saves.find((save) => save.playing).number}`;
}

/** Ask one thing about a save, and nothing else until it is answered. */
async function ask(what) {
  if (busy) return;
  busy = true;
  try {
    await what();
  } catch (error) {
    if (error.unreachable) lost();
    refuse(error);
    if (error.saveChanged) {
      // it is not what is on the screen: what it is is shown
      asking = null;
      await loadSaves().catch(() => {});
      set({});
    }
  } finally {
    busy = false;
  }
}

const choose = (save, hardcore) => ask(async () => {
  await api.playSave(save.number, hardcore);
  api.forgetSave();
  go(await furthest());
});

function wonder(save) {
  asking = save && save.number;
  state.campaign.focus = 'save/keep';
  set({});
}

function keep(save) {
  asking = null;
  state.campaign.focus = `save/${save.number}/clear`;
  tell(`Save ${save.number} is kept.`);
  set({});
}

const clear = (save) => ask(async () => {
  const { saves } = await api.clearSave(save.number, save.id);
  asking = null;
  state.campaign.focus = `save/${save.number}`;
  tell(`Save ${save.number} is cleared.`);
  set({ saves });
});

function renderSave(save) {
  const row = element('li', { class: `save ${save.state}${
    save.playing ? ' last' : ''}`,
                              'data-save': String(save.number) });
  if (asking === save.number) {
    row.append(renderQuestion(save, () => keep(save), () => clear(save)));
    return row;
  }
  const empty = save.state === 'empty';
  const says = empty ? 'empty' : save.state === 'unreadable'
    ? 'cannot be read' : `${save.hardcore ? 'hardcore, ' : ''}${
      reachedBy(save)}, ${starsOf(save)}`;
  const buttons = element('div', { class: 'save-buttons' });
  if (save.state !== 'unreadable') {
    buttons.append(button(empty ? 'add' : 'play',
      empty ? 'NEW GAME' : 'PLAY',
      () => choose(save, empty ? false : undefined), {
      class: save.playing ? 'primary' : '', 'data-focus': `save/${save.number}`,
      'aria-label': `${empty ? 'New game in' : 'Play'} save ${save.number}: ${
        says}${save.playing && !empty ? ', last played' : ''}` }));
  }
  if (empty) {
    buttons.append(button('hardcore', 'HARDCORE', () => choose(save, true), {
      'data-focus': `save/${save.number}/hardcore`,
      'aria-label': `New hardcore game in save ${save.number}`,
      'aria-describedby': 'about-hardcore' }));
  }
  if (!empty) {
    buttons.append(button('clear', 'CLEAR', () => wonder(save), {
      class: 'save-clear', 'data-focus': `save/${save.number}/clear`,
      'aria-label': `Clear save ${save.number}` }));
  }
  row.append(element('h2', {}, `Save ${save.number}`),
    save.playing && !empty
      ? element('span', { class: 'save-last small' }, 'LAST PLAYED') : '',
    renderProgress(save), buttons);
  return row;
}

export function renderSaves() {
  const wrap = element('div', { class: 'saves-screen' });
  if (state.account.kind === 'observer') {
    wrap.append(element('p', { class: 'notice' },
      'The observer account is shared between people and has no campaign.'));
    return wrap;
  }
  wrap.append(element('h1', {}, 'Choose a save'),
    element('p', { class: 'muted' },
      'Each is a campaign of its own, and keeps itself as you play.'));
  if (!state.saves) {
    wrap.append(element('p', { class: state.busy ? 'waiting' : 'muted' },
      state.busy ? 'Loading' : 'The saves could not be read.'));
  } else {
    wrap.append(element('ol', { class: 'saves' },
                        ...state.saves.map(renderSave)));
    if (state.saves.some((save) => save.state === 'empty')) {
      wrap.append(element('p', { class: 'muted small', id: 'about-hardcore' },
        element('strong', {}, 'HARDCORE'), ': you see only what your '
          + 'units see, for the life of the save.'));
    }
  }
  if (state.account.multiplayer !== false) {
    wrap.append(element('p', { class: 'small elsewhere' },
      linkButton('lobby', 'Multiplayer', '#/lobby', { class: 'to-lobby' })));
  }
  restoreFocus();
  return wrap;
}
