// Every call this page makes, in one file, each named for the contract
// endpoint it calls. Nothing else in the page speaks to the server, so what
// the interface depends on can be read here in one sitting - and anything it
// cannot do is a gap in the contract rather than a reason for a private route.
//
// The credential is the session cookie the server set when we signed in. It is
// HttpOnly, so this file never sees a token and never has anywhere to leak one
// from; a command-line role sends the same token as a bearer header instead.

export class ApiError extends Error {
  constructor(status, body) {
    super((body && body.error) || `request failed (${status})`);
    this.status = status;
    this.body = body || {};
  }

  get mustChangePassword() {
    return this.status === 403 && this.body.must_change_password === true;
  }

  get saveChanged() {
    return this.status === 409 && this.body.save_changed === true;
  }

  get notSignedIn() {
    return this.status === 401;
  }
}

/**
 * A request the server never answered: it was restarted, the network went, or
 * the browser gave up on it.
 *
 * Told apart from a refusal on purpose. A refusal is the server saying no and
 * is the caller's to deal with; this is nobody saying anything, and the only
 * sensible answer to it is to ask again in a moment.
 */
export class Unreachable extends Error {
  constructor(cause) {
    super('the server did not answer');
    this.cause = cause;
    this.unreachable = true;
  }
}

// how long to wait for an answer before deciding there is not going to be
// one. The long polls are deliberately longer than this and say so
const PATIENCE = 15000;

// the id of the save whose campaign is on the screen, or null until one has
// been read. It goes with everything that is asked about a campaign, so that
// what is meant for one is never done to another that has been changed to since
let save = null;
let forgotten = 0;
let changed = () => {};

/** Whatever is on the screen is of no save any more: the next campaign read
    is the one being played. */
export function forgetSave() {
  save = null;
  forgotten += 1;
}

/** Have `then` called when the save on the screen turns out not to be the one
    being played. */
export function onSaveChanged(then) { changed = then; }

const SAVES = '/campaign/saves';

const meant = (path) => (save === null || !path.startsWith('/campaign')
  || path.startsWith(SAVES) ? path
  : `${path}${path.includes('?') ? '&' : '?'}save=${save}`);

async function call(method, path, body, patience) {
  const options = { method, headers: {}, credentials: 'same-origin' };
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }
  // a request with nothing behind it hangs until the browser decides, which
  // on a dropped connection is minutes. The screen is left saying nothing at
  // all in the meantime, which is what "it lost the server" looks like
  const limit = patience === undefined ? PATIENCE : patience;
  const giveUp = new AbortController();
  const timer = window.setTimeout(() => giveUp.abort(), limit);
  options.signal = giveUp.signal;

  let response;
  try {
    response = await fetch(meant(path), options);
  } catch (error) {
    throw new Unreachable(error);
  } finally {
    window.clearTimeout(timer);
  }

  const text = await response.text();
  let parsed = null;
  if (text) {
    try { parsed = JSON.parse(text); } catch { parsed = null; }
  }
  if (!response.ok) {
    const error = new ApiError(response.status, parsed);
    // where saves are asked about it is for who asked to deal with
    if (error.saveChanged && !path.startsWith(SAVES)) changed();
    throw error;
  }
  return parsed;
}

const get = (path) => call('GET', path);
const post = (path, body) => call('POST', path, body);
const put = (path, body) => call('PUT', path, body);
const remove = (path) => call('DELETE', path);

// --- accounts

export const register = (username, password) =>
  post('/accounts', { username, password });

export const signIn = (username, password) =>
  post('/sessions', { username, password });

export const signOut = () => remove('/sessions/current');

export const whoami = () => get('/accounts/current');

export const changePassword = (current, next) =>
  post('/accounts/current/password', { current, new: next });

// --- the lobby

export const listGames = () => get('/games');

export const createGame = (gameno) => post('/games', { gameno });

export const claimSeat = (gameno, number) =>
  post(`/games/${encodeURIComponent(gameno)}/seats/${number}`);

export const releaseSeat = (gameno, number) =>
  remove(`/games/${encodeURIComponent(gameno)}/seats/${number}`);

// --- one seat of one game
//
// The number is in the path because one account may hold several seats of one
// game, so the account does not say which seat it is acting as.

const seatPath = (gameno, number) =>
  `/games/${encodeURIComponent(gameno)}/players/${number}`;

export const readState = (gameno, number) =>
  get(`${seatPath(gameno, number)}/state`);

export const readView = (gameno, number, subject) =>
  get(`${seatPath(gameno, number)}/views/${subject}`);

export const perform = (gameno, number, command) =>
  post(`${seatPath(gameno, number)}/commands`, command);

export const commit = (gameno, number) =>
  post(`${seatPath(gameno, number)}/commit`);

// --- the record of a resolved game, and a type's program
//
// A game is played to its end the moment the last setup is committed, and
// every turn is written as it goes. The page reads it back a turn at a time;
// `known` asks for the board as this seat's own army knew it after the turn

export const listTurns = (gameno, number) =>
  get(`${seatPath(gameno, number)}/turns`);

export const readTurn = (gameno, number, turn, known, seat) => {
  const query = [];
  if (known) query.push('known=1');
  if (known && seat !== null && seat !== undefined) query.push(`seat=${seat}`);
  return get(`${seatPath(gameno, number)}/turns/${turn}`
             + (query.length ? `?${query.join('&')}` : ''));
};

// `seat` says whose type is meant, for a session that sees every seat's:
// two seats may each hold a type of one name
export const readProgram = (gameno, number, typeName, seat) =>
  get(`${seatPath(gameno, number)}/programs/${encodeURIComponent(typeName)}`
      + (seat !== null && seat !== undefined ? `?seat=${seat}` : ''));

// the cost table, and a check of a program against the one compiler there
// is. Rules rather than game state, so neither names a seat
export const programCosts = () => get('/_/program');

export const checkProgram = (program, compute) =>
  post('/_/program/check', { program, compute });

// the long polls, which are meant to take as long as their budget. They are
// given that budget plus a margin to answer in, rather than the patience an
// ordinary request gets, which they would exceed by design
const waitPatience = (budget) => (Number(budget) + 10) * 1000;

export const waitForTurn = (gameno, number, budget) =>
  call('GET', `${seatPath(gameno, number)}/wait/turn?budget=${budget}`,
       undefined, waitPatience(budget));

export const waitForCommit = (gameno, number, budget) =>
  call('GET', `${seatPath(gameno, number)}/wait/commit?budget=${budget}`,
       undefined, waitPatience(budget));

// --- the campaign
//
// One account's, which the cookie says: no call here names a game or an
// account. A step is named by its key - its number, or `doctrine-<name>` for
// one of the doctrines offered after the ladder.

const typePath = (name) => `/campaign/army/${encodeURIComponent(name)}`;
const stepPath = (key) => `/campaign/steps/${encodeURIComponent(key)}`;
const fightPath = (key, which) =>
  `${stepPath(key)}/fights/${encodeURIComponent(which)}`;

export const readCampaign = async () => {
  const asked = forgotten;
  const answer = await get('/campaign');
  // one that was forgotten while this was read is not taken up again
  if (save === null && asked === forgotten) save = answer.campaign.save.id;
  return answer;
};

// the saves, which are read and changed whichever is being played. A fight that
// is still being fought is waited for, however long that is
export const readSaves = () => get(SAVES);

// `hardcore` is what an empty one is begun as, and is left out of any other
export const playSave = (number, hardcore) =>
  call('POST', `${SAVES}/${number}/play`,
       hardcore === undefined ? undefined : { hardcore }, FIGHT_PATIENCE);

// `id` is the save that was seen under this number: another is not cleared
export const clearSave = (number, id) =>
  call('DELETE', `${SAVES}/${number}?save=${id}`, undefined, FIGHT_PATIENCE);

// what a card costs may depend on who stands in the formation of the level it
// is for, which is `step`
const forStep = (path, step) => get(
  `${path}?step=${encodeURIComponent(step)}`);

export const readArmy = (step) => forStep('/campaign/army', step);

// add the types this level offers ready made, in its formation
export const takeReady = (key) => post(`${stepPath(key)}/ready`);

export const addCampaignType = (design) => post('/campaign/army', design);

// changed or removed on the level `step`, or on every one where it is null.
// `exact` is that the version named is meant, whatever the level has in place
// of it
export const changeCampaignType = (name, changes, step, exact) =>
  put(typePath(name), { ...changes, ...(step === null ? {} : { step }),
                        ...(exact ? { exact } : {}) });

export const putEverywhere = (name) => post(`${typePath(name)}/everywhere`);

export const removeCampaignType = (name, step) =>
  remove(`${typePath(name)}?step=${encodeURIComponent(step)}`);

// the C a type's rules became and the machine code that compiled to, each
// read only when somebody opens it
export const readTypeC = (name, step) => forStep(`${typePath(name)}/c`, step);

export const readTypeMachine = (name, step) =>
  forStep(`${typePath(name)}/machine`, step);

// a level of Hacker keeps types of its own, each with the program its player
// wrote, and offers those of the army to be brought in
const ownPath = (key, name) => `${stepPath(key)}/types${
  name === undefined ? '' : `/${encodeURIComponent(name)}`}`;

export const readOwnTypes = (key) => get(ownPath(key));

export const addOwnType = (key, design) => post(ownPath(key), design);

export const bringIn = (key, name) =>
  post(`${ownPath(key)}/from/${encodeURIComponent(name)}`);

export const changeOwnType = (key, name, changes) =>
  put(ownPath(key, name), changes);

export const removeOwnType = (key, name) => remove(ownPath(key, name));

export const readVocabulary = () => get('/campaign/vocabulary');

export const readBriefing = (key) => get(stepPath(key));

export const readFormation = (key) => get(`${stepPath(key)}/formation`);

export const proposeFormation = (key) => remove(`${stepPath(key)}/formation`);

export const clearFormation = (key) =>
  put(`${stepPath(key)}/formation`, { units: [], flag: null });

export const placeUnit = (key, type, x, y) =>
  post(`${stepPath(key)}/formation/units`, { type, x, y });

export const moveUnit = (key, unit, x, y) =>
  put(`${stepPath(key)}/formation/units/${encodeURIComponent(unit)}`,
      { x, y });

export const takeBackUnit = (key, unit) =>
  remove(`${stepPath(key)}/formation/units/${encodeURIComponent(unit)}`);

export const chooseFlag = (key, unit) =>
  put(`${stepPath(key)}/formation/flag`, { unit });

// a fight is answered when it is over, and a whole game is played before it
// is: it is given minutes rather than the patience an ordinary request gets
const FIGHT_PATIENCE = 300000;

export const fightStep = (key) =>
  call('POST', `${stepPath(key)}/fight`, undefined, FIGHT_PATIENCE);

// a kept fight, read as a game's record is read
export const readFight = (key, which) => get(fightPath(key, which));

export const readFightTurn = (key, which, turn, known) =>
  get(`${fightPath(key, which)}/turns/${turn}${known ? '?known=1' : ''}`);

export const readFightProgram = (key, which, typeName) =>
  get(`${fightPath(key, which)}/programs/${encodeURIComponent(typeName)}`);

// --- the commands, as the records `service/commands.py` reads back
//
// Built here rather than at each call site, so the wire shape of a command is
// stated once and matches `as_record` exactly.

export const setBoard = (sizeX, sizeY) =>
  ({ kind: 'set_board', size_x: sizeX, size_y: sizeY });

// a budget of `undefined` is a budget the administrator did not choose, and
// is left out so the server applies its own default. The page used to send a
// number of its own when the field was blank, which is a second copy of a
// rule the domain already states - and it went stale the moment the default
// changed, registering everybody on the old one
export const addPlayer = (number, budget) => (
  budget === undefined
    ? { kind: 'add_player', number }
    : { kind: 'add_player', number, budget });

export const removePlayer = (number) =>
  ({ kind: 'remove_player', number });

export const addType = (name, symbol, attack, health, energy, compute,
                        sprite) =>
  ({ kind: 'add_type', name, symbol, attack, health, energy,
     compute: compute === undefined ? 0 : compute,
     // left out when none was picked, and the server gives the type one
     ...(sprite ? { sprite } : {}) });

export const setProgram = (typeName, program) =>
  ({ kind: 'set_program', type_name: typeName, program });

export const addUnit = (typeName, name, x, y) =>
  ({ kind: 'add_unit', type_name: typeName, name, x, y });

export const removeUnit = (name) => ({ kind: 'remove_unit', name });

export const setFlag = (unit) => ({ kind: 'set_flag', unit });

// what the engine calls each direction, and what a person calls it. No order
// is built from these any more - a player gives none - but a controller's
// order in a trace is numbered the engine's way and read back here
export const DIRECTIONS = [
  { key: 'north', word: 'north', value: 1, dx: 0, dy: -1, arrow: '↑' },
  { key: 'east', word: 'east', value: 2, dx: 1, dy: 0, arrow: '→' },
  { key: 'south', word: 'south', value: 3, dx: 0, dy: 1, arrow: '↓' },
  { key: 'west', word: 'west', value: 4, dx: -1, dy: 0, arrow: '←' },
];

export const directionByWord = (word) =>
  DIRECTIONS.find((direction) => direction.word === word) || null;

export const directionByValue = (value) =>
  DIRECTIONS.find((direction) => direction.value === Number(value)) || null;
