// Settings: the button that opens it, on every screen, and what is on it.
//
// It is in the page and not on a screen, as every screen is replaced whenever
// anything changes and a slider replaced under the hand moving it would be let
// go of. So is the button in the page's heading. A level hides that heading and
// draws a button of its own, which is why there may be two.
//
// It is a dialog opened over everything, which is the browser's word for the
// rest of the page answering to nothing until it is closed. Opening it goes one
// step on in the browser's history, at the same address, so that going back is
// a way to close it - on a phone, the way.

import * as api from './api.js';
import { state, element, button, leaving, load, tell } from './app.js';
import { dropCampaign, furthest } from './campaign.js';
import { cover, isCovered } from './covered.js';
import { settled } from './level.js';
import { renderProgress, renderQuestion } from './saves.js';
import { onSound, soundControls, soundIs, soundOff } from './sound-control.js';
import { buttonIcon, markPicture } from './sprites.js';

const dialog = () => document.getElementById('settings');
const buttons = () => document.querySelectorAll('.settings-button');

function dress(node) {
  node.replaceChildren(buttonIcon('settings'),
                       element('span', { class: 'settings-word' }, 'Settings'));
  if (soundOff()) node.append(markPicture('speakerOff'));
  node.setAttribute('aria-label', `settings, sound is ${soundIs()}`);
  node.title = `Settings - sound is ${soundIs()}`;
}

/** The button that opens settings, for a heading. */
export function settingsButton() {
  const node = button('settings', null, open, {
    bare: 'settings', class: 'settings-button', 'data-focus': 'settings',
    'aria-haspopup': 'dialog' });
  dress(node);
  return node;
}

// --- opening and closing it

function open() {
  if (dialog().open) return;
  window.history.pushState({ settings: true }, '', window.location.href);
  dialog().showModal();
  cover(true);
  dialog().querySelector('.settings-close').focus();
  showSave();
}

/** Put it away, whatever becomes of the screen beneath. */
export function putSettingsAway() {
  if (dialog().open) dialog().close();
}

/** Go somewhere else in place of coming back to the screen beneath. */
async function leaveFor(hash) {
  window.history.replaceState(null, '', hash);
  leaving();
  await load();
}

function closed() {
  cover(false);
  says('');
  // however it was closed, the step on that opening it was is taken back
  if (window.history.state && window.history.state.settings) {
    window.history.back();
  }
  // the button may have been drawn again since
  const node = [...buttons()].find((each) => each.getClientRects().length);
  if (node && [null, document.body].includes(document.activeElement)) {
    node.focus();
  }
}

// --- the save being played

let reading = 0;

const says = (words) => {
  dialog().querySelector('.settings-says').textContent = words;
};

function putSave(...nodes) {
  dialog().querySelector('.settings-save').replaceChildren(...nodes);
}

/** Show which save is being played, once it is known. */
async function showSave() {
  reading += 1;
  const mine = reading;
  putSave();
  // where a save is being chosen it is not yet known which this is
  if (state.account.kind === 'observer' || state.route.name === 'saves') return;
  putSave(element('p', { class: 'waiting' }, 'Loading'));
  let save;
  try {
    // what was changed a moment ago is part of it
    await settled();
    save = (await api.readSaves()).saves.find((each) => each.playing);
  } catch {
    if (mine === reading) {
      putSave(element('p', { class: 'muted' }, 'The save cannot be read now.'));
    }
    return;
  }
  if (mine === reading) drawSave(save);
}

function drawSave(save, focus) {
  const clearing = button('clear', 'CLEAR THIS SAVE', () => wonder(save), {
    class: 'save-clear', 'data-focus': 'settings/clear',
    'aria-label': `Clear save ${save.number}`,
    disabled: save.state === 'empty' });
  putSave(element('h2', {}, `Save ${save.number}`), renderProgress(save),
    element('div', { class: 'save-buttons' },
      button('saves', 'CHANGE SAVE', () => leaveFor('#/saves'),
             { 'data-focus': 'settings/saves' }), clearing));
  if (focus) clearing.focus();
}

function wonder(save) {
  says('');
  putSave(renderQuestion(save, () => drawSave(save, true), () => clear(save)));
  dialog().querySelector('[data-focus="save/keep"]').focus();
}

let clearing = false;

async function clear(save) {
  if (clearing) return;
  clearing = true;
  try {
    // so that nothing changed before this is kept after it
    await settled();
    await api.clearSave(save.number, save.id);
    await dropCampaign();
    await leaveFor(await furthest());
    tell(`Save ${save.number} is cleared. This is its first level.`);
  } catch (error) {
    if (dialog().open) {
      says(error.message);
      await showSave();
    } else await load();
  } finally {
    clearing = false;
  }
}

// --- what is there from the beginning

function build() {
  const box = dialog();
  box.append(
    element('div', { class: 'settings-head' },
      element('h1', { id: 'settings-title' }, 'Settings'),
      button('close', 'CLOSE', putSettingsAway, { class: 'settings-close' })),
    element('section', { 'aria-label': 'Sound' },
            element('h2', {}, 'Sound'), soundControls()),
    element('section', { class: 'settings-save', 'aria-label': 'Save' }),
    element('p', { class: 'settings-says', role: 'status' }));
  box.addEventListener('close', closed);
  // a press beside it, where there is anything beside it, closes it
  box.addEventListener('click', (event) => {
    if (event.target === box && event.detail) putSettingsAway();
  });
}

window.addEventListener('popstate', () => {
  if (isCovered()) putSettingsAway();
});

build();
document.getElementById('settings-way').append(settingsButton());
onSound(() => buttons().forEach(dress));
