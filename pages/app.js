// One state object, one render, and no code outside `render` touching the DOM.
//
// That rule is the whole of the discipline here, and nothing enforces it, so
// it is written down: a framework's job is to make partial updates safe, and
// without one the cheapest way to stay correct is not to do partial updates
// at all. The board is at most 16x16, so redrawing everything on every change
// costs nothing a person can perceive.
//
// The seat is read from the address every time and never held in `state` as a
// "current seat": one account may hold several seats of one game, so two tabs
// are two seats, and a shared current-seat would make them fight.

import * as api from './api.js';
import { play as playSound } from './sound.js';
import { isCovered } from './covered.js';
import { putSettingsAway } from './settings.js';
import { abandon, redrawBeside } from './level.js';
import { isWriting, readCosts } from './program-editor.js';
import { renderSaves, loadSaves } from './saves.js';
import { SHUFFLE, wantMusic } from './soundtrack.js';
import { buttonIcon, fillHeading } from './sprites.js';
import { renderLobby } from './lobby.js';
import { renderArmoury } from './armoury.js';
import { renderPlay } from './play.js';
import { forgetTurns } from './turns.js';
import { renderCampaign, loadCampaign, freshCampaign, furthest,
         dropIfAnother, leaveCampaign, levelOf } from './campaign.js';

// --- the state
//
// Everything the page draws is in here. Nothing is read back out of the DOM.

export const state = {
  route: { name: 'loading' },
  account: null,
  games: [],
  game: null,          // the seat's own view: board, units, types, state
  previous: null,      // the board as it was last turn, for what changed
  // the names of the units being ordered, held in unit-name order so that
  // what is sent to the server, and the order refusals are reported in, is a
  // function of the game rather than of the order somebody clicked things.
  // Empty is nothing selected; one name is the single unit that used to be
  // held here, which is now simply the case where the set has one member
  selected: [],        // the unit chosen on the board, as `player/name`
  // what is half-typed in the armoury. In `state` rather than in the DOM
  // because `render` replaces the whole screen: a refusal redraws, and a
  // form rebuilt from nothing would throw away the design somebody was in
  // the middle of - which is the moment they are most likely to give up
  design: { name: '', symbol: '', attack: '1', health: '1', energy: '1',
            compute: '0', sprite: '' },
  // the program being written in the armoury: which type's, and the text as
  // it stands. `text: null` is a stored program not yet read into the editor
  program: null,
  costs: null,         // the cost table, read once
  // where the replay is: the turn being shown, whether it is playing and at
  // what speed, whether the board is drawn as an army knew it and whose,
  // the turns the record holds, and the unit whose trace is open
  // the listings are the programs read for it so far, by owner and type
  replay: { turn: null, playing: false, speed: 1, known: false, seat: null,
            turns: [], record: null, trace: null, listings: {} },
  unitName: '',
  deployType: '',      // the type being deployed, kept across placements
  boardSize: { x: '', y: '' },   // a size typed and not yet sent
  seatNumber: '',      // a seat number typed over the one offered
  newGameno: '',       // a game number typed over the one offered
  cursor: { x: 0, y: 0 },
  // which of the play screen's two panes is being shown where they do not
  // fit side by side. Held here rather than measured: the stylesheet is the
  // only thing that knows the width, and this is only what to show if it
  // decides there is room for one of them
  pane: 'board',       // or 'trays'
  waiting: null,       // {met, waiting_on} while a commit is outstanding
  watching: false,     // whether a wait loop is already running
  events: [],          // what the turns did, as this seat was told it
  flagChoice: '',      // the unit being designated in the armoury
  showHistory: false,  // whether the feed is showing turns before the last
  barrier: null,       // {met, waiting_on}: who this turn is still waiting on
  offline: false,      // whether the server has stopped answering
  // the account's campaign as the server last described it, and what is
  // half-done on its screens; `campaign.js` says what each part is
  campaign: freshCampaign(),
  saves: null,         // the account's saves, where one is chosen
  message: null,
  told: '',            // what a reader of the campaign is told
  busy: false,
};

export function set(changes) {
  Object.assign(state, changes);
  render();
}

export function say(message) {
  state.message = message;
  render();
  if (message) {
    window.clearTimeout(say._timer);
    say._timer = window.setTimeout(() => set({ message: null }), 6000);
  }
}

/** Say that something asked for will not be done, and why. It is heard as well
    unless it is the server that did not answer, which refuses nothing. */
export function refuse(why) {
  if (!why.unreachable) playSound('refused');
  say(why.message || why);
}

/** Tell somebody who is read the page something, and draw nothing of it. A
    campaign's screens are drawn again far too often to be read out whole. */
export function tell(words) {
  state.told = words;
  document.getElementById('told').textContent = words;
}

/** Say the server has stopped answering, and go on asking for it. */
export function lost() {
  state.offline = true;
  retryLoad();
  render();
}

// --- the address is the route
//
// `#/` is nowhere in particular: a player is sent on to `#/saves`, to choose
// which of their campaigns to play, and anybody else to the lobby. `#/lobby` is
// the lobby, `#/setup/<gameno>/<number>` the armoury, and `#/play/<gameno>/<number>` a
// seat at the board. `#/campaign` is the map of the account's campaign and
// `#/campaign/level/<key>` one of its levels. The campaign's pages used to be
// `/step/<key>`, `/step/<key>/fight/<which>` and `/army`: an address of one
// still leads to what took its place.

export function parseRoute(hash) {
  const parts = (hash || '').replace(/^#\/?/, '').split('/').filter(Boolean);
  if (parts.length === 0) return { name: 'home' };
  if (parts[0] === 'setup' && parts.length === 3) {
    return { name: 'setup', gameno: decodeURIComponent(parts[1]),
             number: Number(parts[2]) };
  }
  if (parts[0] === 'play' && parts.length === 3) {
    return { name: 'play', gameno: decodeURIComponent(parts[1]),
             number: Number(parts[2]) };
  }
  if (parts[0] === 'campaign') {
    if (parts[1] === 'army') return { name: 'army' };
    if (['level', 'step'].includes(parts[1]) && parts.length >= 3) {
      return { name: 'campaign', view: 'level',
               key: decodeURIComponent(parts[2]) };
    }
    return { name: 'campaign', view: 'map' };
  }
  if (parts[0] === 'saves') return { name: 'saves' };
  if (parts[0] === 'password') return { name: 'password' };
  return { name: 'lobby' };
}

export function go(hash) {
  if (window.location.hash === hash) {
    load();
  } else {
    window.location.hash = hash;
  }
}

// --- loading what the route needs

// a server that offers no games between players has no such screens, and an
// address of one is nowhere in particular
const offered = (route) => (state.account
  && state.account.multiplayer === false
  && ['lobby', 'setup', 'play'].includes(route.name)
  ? replaceAddress('#/') : route);

/** Put another address in place of this one, with nothing to go back to. */
function replaceAddress(hash) {
  window.history.replaceState(null, '', hash);
  state.route = parseRoute(hash);
  return state.route;
}

export async function load() {
  let route = parseRoute(window.location.hash);
  if (window.location.hash.startsWith('#/campaign/step/')) {
    route = replaceAddress(`#/campaign/level/${encodeURIComponent(route.key)}`);
  }
  route = offered(route);
  state.route = route;
  state.busy = true;
  render();          // draws `loading` until `whoami` says who is asking

  try {
    state.account = await api.whoami();
    state.offline = false;
  } catch (error) {
    if (error.notSignedIn) {
      state.account = null;
      state.route = { name: 'signIn' };
      state.busy = false;
      return render();
    }
    if (error.unreachable) {
      // the page used to throw here and stay on `Loading` for ever, which is
      // what a server restarted under an open tab looked like
      state.offline = true;
      state.busy = false;
      retryLoad();
      return render();
    }
    throw error;
  }

  // an account that must change its password may do nothing else, so there is
  // nowhere else for it to be
  if (state.account.must_change_password && route.name !== 'password') {
    state.route = { name: 'password' };
    state.busy = false;
    return render();
  }

  try {
    route = offered(route);
    if (route.name === 'home') {
      // the observer has no campaign, and the administrator is here for games
      route = replaceAddress(state.account.multiplayer !== false
        && ['admin', 'observer'].includes(state.account.kind)
        ? '#/lobby' : '#/saves');
    }
    if (route.name === 'army') {
      const to = await furthest();
      if (state.route !== route) return undefined;
      route = replaceAddress(to);
    }
    if (route.name === 'saves') {
      await loadSaves();
    } else if (route.name === 'lobby') {
      // the campaign told of here is of whichever save is being played by now
      await dropIfAnother();
      state.games = (await api.listGames()).games;
      state.game = null;
      state.previous = null;
      // how far up the ladder the account has got, for the lobby's entry
      // to the campaign. The observer has none, and is not asked; a lobby
      // that cannot read it still lists its games
      state.campaign.overview = state.account.kind === 'observer' ? null
        : await api.readCampaign().then((answer) => answer.campaign,
                                        () => null);
    } else if (route.name === 'campaign') {
      await loadCampaign(route);
    } else if (route.name === 'setup' || route.name === 'play') {
      await loadSeat(route.gameno, route.number);
    }
  } catch (error) {
    if (error.notSignedIn) {
      state.account = null;
      state.route = { name: 'signIn' };
    } else if (error.unreachable) {
      state.offline = true;
      retryLoad();
    } else {
      state.message = error.message;
    }
  }
  state.busy = false;
  return render();
}

// how long to leave it before asking again, doubling to a cap. A page nobody
// is watching should not sit hammering a server that is down
let waited = 0;

function retryLoad() {
  waited = Math.min(waited ? waited * 2 : 1000, 15000);
  window.clearTimeout(retryLoad._timer);
  retryLoad._timer = window.setTimeout(() => {
    if (!state.offline) return;
    load();
  }, waited);
}

export async function loadSeat(gameno, number) {
  // `board`, `units` and `pending` all need a board, and a game being set up
  // does not have one yet - the server says 404 and means "not yet" rather
  // than "no such thing". `types` and `players` answer either way, which is
  // what the armoury needs before a board exists.
  const absent = (error) => (error.status === 404 ? null : Promise.reject(error));
  await readCosts();
  const [seatState, board, units, types, players, pending, seen, flags,
         placement, events, barrier, turns] = await Promise.all([
    api.readState(gameno, number),
    api.readView(gameno, number, 'board').catch(absent),
    api.readView(gameno, number, 'units').catch(absent),
    api.readView(gameno, number, 'types'),
    api.readView(gameno, number, 'players'),
    // the orders that have been published and not yet resolved. Between
    // committing a setup and the first turn an army is on no board at all,
    // and this is the only place it can be read from
    api.readView(gameno, number, 'pending').catch(absent),
    // what this seat has met, which outlives contact with it. The types
    // view is what is in contact now; this is what is known
    api.readView(gameno, number, 'designs').catch(absent),
    // every flag in the game, whoever it belongs to: the one thing shown
    // without contact, so it does not travel inside this seat's own view
    api.readView(gameno, number, 'flags').catch(absent),
    // where this seat may deploy during setup. Read from the contract rather
    // than worked out here: the rule is the server's, and a board that greyed
    // squares by its own arithmetic could grey ones the server would accept
    api.readView(gameno, number, 'placement').catch(absent),
    // the feed is a history rather than a snapshot, so it is fetched with
    // everything else: a screen that has to ask for it separately is a
    // screen that draws a board and then changes its mind about it
    api.readView(gameno, number, 'events').catch(absent),
    // who has committed, asked with no budget so it answers at once. A
    // player deciding whether to think for another minute wants to know
    // whether everyone else is already waiting on them
    api.waitForCommit(gameno, number, 0).catch(() => null),
    // the turns the record holds, which is every turn once the game is
    // resolved and none before
    api.listTurns(gameno, number).catch(absent),
  ]);
  // another seat may have been gone to while this one was answered, and what
  // that one was told is not to be put aside for it
  const { route } = state;
  if (route.gameno !== undefined
    && (route.gameno !== gameno || route.number !== number)) return;
  const previous = state.game && state.game.gameno === gameno
    && state.game.number === number ? state.game : null;
  state.previous = previous;
  state.events = (events && events.events) || [];
  state.barrier = barrier || null;
  // a replay is of one game as one seat: opening another starts it again,
  // so that a turn or a listing read from the last is never shown as this
  // one's. The speed is the viewer's and is kept
  state.replay = previous
    ? { ...state.replay, turns: (turns && turns.turns) || [] }
    : freshReplay((turns && turns.turns) || [], state.replay.speed);
  state.game = {
    gameno,
    number,
    ...seatState,
    board: board ? board.board : null,
    units: units ? units.units : [],
    types: types.types,
    players: players.players,
    pending: (pending && pending.pending) || [],
    seen: (seen && seen.designs) || [],
    flags: (flags && flags.flags) || [],
    placement: (placement && placement.placement) || null,
  };
}

/** A replay nobody has moved yet, over these turns. */
export function freshReplay(turns, speed) {
  return { turn: null, playing: false, speed: speed || 1, known: false,
           seat: null, turns: turns || [], record: null, trace: null,
           listings: {} };
}

// --- rendering
//
// One function. Every screen returns a node, and the whole main element is
// replaced by it.

const loading = () => element('p', { class: 'waiting' }, 'Loading');

const screens = {
  loading,
  home: loading,
  army: loading,
  signIn: renderSignIn,
  password: renderPassword,
  lobby: renderLobby,
  setup: renderArmoury,
  play: renderPlay,
  campaign: renderCampaign,
  saves: renderSaves,
};

// A button that is replaced between being pressed and being let go is never
// told it was pressed, and a campaign's screens are drawn again whenever a
// change is kept or a turn is shown. So nothing of them is drawn while
// something is held down: what is owed is drawn when it is let go.
let pressed = false;
let owed = false;

function letGo() {
  if (!pressed) return;
  pressed = false;
  if (owed) render();
}

window.addEventListener('pointerdown', (event) => {
  // settings is on no screen, and holding something there holds none of them up
  if (!isCovered()) pressed = true;
}, true);
// a press that has been told is over, and what it did is drawn at once
window.addEventListener('click', letGo);
for (const up of ['pointerup', 'pointercancel']) {
  // and one that comes to nothing, a finger's a little after it is lifted
  window.addEventListener(up, (event) => window.setTimeout(
    letGo, event.pointerType === 'mouse' ? 0 : 60), true);
}
// let go outside the window, where nothing says so
window.addEventListener('pointermove', (event) => {
  if (!event.buttons) letGo();
}, true);
window.addEventListener('blur', letGo);
window.addEventListener('keydown', (event) => {
  if (event.key === ' ' && !isCovered()) pressed = true;
}, true);
window.addEventListener('keyup', () => window.setTimeout(letGo, 0), true);

/**
 * What music a screen has, or null: a level its own, and the map and a game
 * that is replayed whichever comes.
 */
function musicOf(name) {
  if (!state.account) return null;
  if (name === 'campaign') {
    if (state.account.kind === 'observer') return null;
    if (state.route.view !== 'level') return SHUFFLE;
    // which levels there are is known once the campaign has been read
    const { overview } = state.campaign;
    if (!overview) return null;
    const level = levelOf(overview, state.route.key);
    return level ? level.key : SHUFFLE;
  }
  return name === 'play' && state.game && state.game.outcome ? SHUFFLE : null;
}

export function render() {
  owed = pressed && ['campaign', 'saves'].includes(state.route.name);
  if (owed) return;
  const main = document.getElementById('screen');
  const chrome = document.getElementById('chrome');
  const whoami = document.getElementById('whoami');
  const say_ = document.getElementById('say');

  chrome.hidden = !state.account;
  whoami.replaceChildren();
  if (state.account && !state.account.one_player) {
    whoami.append(
      element('span', {}, `${state.account.username} (${state.account.kind})`),
      ' · ',
      signOutButton());
  }
  // a level fills the window and has a heading of its own; the rest are pages
  const level = state.route.name === 'campaign'
    && state.route.view === 'level' && Boolean(state.account)
    && state.account.kind !== 'observer';
  document.body.classList.toggle('playing', level);
  // and so does the map, under the page's own heading
  document.body.classList.toggle('mapping', state.route.name === 'campaign'
    && state.route.view === 'map' && Boolean(state.account)
    && state.account.kind !== 'observer');
  main.setAttribute('aria-live',
                    ['campaign', 'saves'].includes(state.route.name)
                      ? 'off' : 'polite');
  const told = document.getElementById('told');
  if (told.textContent !== state.told) told.textContent = state.told;

  say_.hidden = !state.message;
  say_.textContent = state.message || '';

  // no screen is drawn without an account. Every screen but these two reads
  // `state.account`, and `load()` renders once before it knows who is asking
  // - so the guard belongs here rather than at the top of each screen, where
  // the one that forgot it would be the one that broke the page.
  let name = state.route.name;
  if (!state.account && name !== 'signIn' && name !== 'loading') {
    name = state.busy ? 'loading' : 'signIn';
  }
  const screen = screens[name] || renderLobby;
  // a program is not drawn again under whoever is typing it: the rest of its
  // level is, beside it
  if (!isWriting() || !redrawBeside(main)) main.replaceChildren(screen());
  wantMusic(musicOf(name));
  // drawn here rather than by a screen, because losing the server is not
  // something one screen has and the others do not
  for (const told_ of main.querySelectorAll(':scope > .offline')) told_.remove();
  if (state.offline) main.prepend(renderOffline());
}

/** The way out of an account, for whichever heading is up. Whoever signs in
    next is not left where this one was. */
export function signOutButton() {
  return button('sign-out', 'sign out', async () => {
    await api.signOut();
    api.forgetSave();
    leaving();
    window.history.replaceState(null, '', '#/');
    set({ account: null, route: { name: 'signIn' },
          campaign: freshCampaign(), saves: null });
  }, { class: 'link', 'data-focus': 'sign-out' });
}

/**
 * Said while the server is not answering.
 *
 * A page that has lost the server looks exactly like a page where nothing is
 * happening, so it has to say so - and say that it is still trying, because
 * it is, and that nothing committed is lost, because nothing is.
 */
function renderOffline() {
  return element('div', { class: 'card notice offline' },
    element('strong', {}, 'Not reaching the server. '),
    'Still trying — this picks up where it left off when the server answers '
    + 'again. Nothing you have committed is lost.');
}

// --- the two screens that belong to nobody else

/** Open what the address names, for an account that has just been let in. */
function arrive() {
  if (parseRoute(window.location.hash).name === 'password') {
    window.history.replaceState(null, '', '#/');
  }
  return load();
}

function renderSignIn() {
  const wrap = element('div', { class: 'card' });
  wrap.append(element('h1', {}, 'Sign in'));

  const username = field('Username', 'text', 'username');
  const password = field('Password', 'password', 'current-password');
  const form = element('form', {});
  form.append(username.label, password.label,
              element('p', {},
                      submit('sign-in', 'Sign in', { class: 'primary' }),
                      ' ',
                      button('register', 'Register instead', () =>
                        set({ route: { name: 'signIn', registering: true } }))));
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      await api.signIn(username.input.value, password.input.value);
      await arrive();
    } catch (error) {
      say(error.message);
    }
  });
  wrap.append(form);

  if (state.route.registering) {
    const rName = field('New username', 'text', 'username');
    const rPass = field('New password (8 or more)', 'password',
                        'new-password');
    const rForm = element('form', {});
    rForm.append(element('h2', {}, 'Register'), rName.label, rPass.label,
                 element('p', {},
                         submit('register', 'Register')));
    rForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      try {
        await api.register(rName.input.value, rPass.input.value);
        await api.signIn(rName.input.value, rPass.input.value);
        await arrive();
      } catch (error) {
        say(error.message);
      }
    });
    wrap.append(rForm);
  }

  wrap.append(element('p', { class: 'small muted' },
    'The observer account sees every unit of every player, on every game. ' +
    'Nothing stops somebody who holds a seat from using it, so it is left ' +
    'to the honesty of the people playing.'));
  return wrap;
}

function renderPassword() {
  const wrap = element('div', { class: 'card' });
  wrap.append(element('h1', {}, 'Change your password'));
  wrap.append(element('p', { class: 'notice' },
    `${state.account.username} was created with a password everybody knows. ` +
    'It must be changed before this account can do anything else.'));

  const current = field('Current password', 'password', 'current-password');
  const next = field('New password (8 or more)', 'password', 'new-password');
  const form = element('form', {});
  form.append(current.label, next.label,
              element('p', {},
                      submit('password', 'Change it', { class: 'primary' })));
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      await api.changePassword(current.input.value, next.input.value);
      await arrive();
    } catch (error) {
      say(error.message);
    }
  });
  wrap.append(form);
  return wrap;
}

// --- small builders, so the screens read as what they draw

export function element(tag, attributes, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (name === 'hidden' || name === 'disabled') node[name] = Boolean(value);
    else node.setAttribute(name, value);
  }
  const held = children.flat().filter(
    (child) => child !== null && child !== undefined && child !== false);
  // every heading is made here, so every one is drawn alike
  if (/^h[1-3]$/.test(tag) && held.every((child) => !(child instanceof Node))) {
    fillHeading(node, held.join(''));
    return node;
  }
  node.append(...held);
  return node;
}

/** The icon of a button and its words, or what a bare one holds. */
function dressed(icon, words, bare) {
  // the buttons that may be a picture alone, or hold what they are to choose:
  // something chosen by its picture, a pair that makes something less or more,
  // a pair that moves something up or down, a number or signal to choose, and
  // the settings where there is no room. Listed here since settings asks for
  // its button while this file is read
  const may = ['choice', 'step', 'move', 'value', 'settings'];
  if (bare && !may.includes(bare)) throw new Error(`no such bare: ${bare}`);
  if (!bare && !(icon && words)) {
    throw new Error(`a button needs an icon and words: ${icon || words}`);
  }
  return [icon ? buttonIcon(icon) : null, words].flat();
}

/**
 * A button: the name of its icon in `BUTTONS`, its words, and what it does.
 * One without either is refused, unless its attribute `bare` says why.
 */
export function button(icon, words, onClick, { bare, ...attributes } = {}) {
  const node = element('button', { type: 'button', 'data-bare': bare,
                                   ...attributes },
                       dressed(icon, words, bare));
  node.addEventListener('click', onClick);
  return node;
}

/** The button that sends a form. */
export function submit(icon, words, attributes) {
  return element('button', { type: 'submit', ...(attributes || {}) },
                 dressed(icon, words));
}

/** Give a button another icon and other words, where either has changed. */
export function relabel(node, icon, words) {
  const now = node.querySelector('.button-icon');
  if (now && now.dataset.icon === icon && node.textContent === words) return;
  node.replaceChildren(...dressed(icon, words));
}

export function field(labelText, type, autocomplete, limits) {
  // `limits` are `{min, max}` for a number, which the browser then refuses
  // to submit outside of. Without them a number field took anything at all,
  // including a negative attack, and the only thing that said no was the
  // server - after the form had been sent and the answer read
  const input = element('input', {
    type,
    autocomplete: autocomplete || 'off',
    ...(limits && limits.min !== undefined ? { min: limits.min } : {}),
    ...(limits && limits.max !== undefined ? { max: limits.max } : {}),
    ...(type === 'number' ? { step: 1 } : {}),
  });
  const label = element('label', {}, labelText, input);
  return { label, input };
}

export function link(text, hash, attributes) {
  return element('a', { href: hash, ...(attributes || {}) }, text);
}

/** A link that is drawn as a button is, or stands where one would. */
export function linkButton(icon, words, hash, attributes) {
  return link(dressed(icon, words), hash, attributes);
}

// --- start

// A new address is a new screen: it opens at its top, and a replay it shows
// opens at its final turn. The page used to keep where it was scrolled to,
// and a game's replay the turn last looked at, so a fight opened again from
// elsewhere came up partway down, at an old turn, its way back out of sight
export function leaving() {
  putSettingsAway();
  forgetTurns();
  state.replay = freshReplay([], state.replay.speed);
  state.selected = [];
  state.told = '';
  state.saves = null;
  leaveCampaign();
  window.scrollTo(0, 0);
}

// The save on the screen is not the one being played: it was changed or cleared
// in another tab. Nothing of it can be changed any more, so what is being
// played is shown in its place, once whoever asked has been told
let changing = false;
api.onSaveChanged(() => {
  if (changing) return;
  changing = true;
  window.setTimeout(async () => {
    abandon();
    api.forgetSave();
    state.campaign = freshCampaign();
    // what a level or the map asked may be refused after it was left, and
    // whoever left it stays where they went. Only the lobby and the saves tell
    // of a campaign, and are read again
    const { name } = state.route;
    const here = name === 'campaign';
    if (here) {
      leaving();
      replaceAddress(await furthest().catch(() => '#/saves'));
    }
    changing = false;
    if (here || name === 'lobby' || name === 'saves') await load();
    say(`Another save is being played now.${here ? ' This is that one.' : ''}`);
  }, 0);
});

window.addEventListener('hashchange', () => { leaving(); load(); });
// Once and not twice: this is run before the page is said to be ready, and a
// second load drew the form again under whoever was signing in, and took whoever
// had chosen a save by then back to the saves
if (document.readyState !== 'loading') load();
else window.addEventListener('DOMContentLoaded', () => { load(); });
