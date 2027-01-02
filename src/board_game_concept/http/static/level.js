// One level of the campaign, on one screen: the board, the workshop beside it
// and the button that fights. Where there is no room for both, the screen has
// two sides, `board` and `shop`, and a button at its bottom that flips it. The
// stylesheet knows which windows those are: `level.side` is kept in all.
//
// The screen is in one of four states, and stays where it is through them
// all: `building`, while the army and its formation are being changed;
// `showing`, from the press of Fight to the last turn worth showing;
// `shown`, with the result over the board; and `studying`, going through a
// kept fight turn by turn. The address says which level this is and nothing
// finer.
//
// Two things are held here and nowhere else. Every change goes through one
// queue, in the order it was made, and a fight waits for the end of it. And
// what the server answers of a fight is `withheld` until its last turn is on
// the screen: nothing that draws may look there.

import * as api from './api.js';
import { state, set, refuse, say, tell, lost, element, button, linkButton,
         signOutButton, freshReplay } from './app.js';
import { BEAT, HALF } from './beat.js';
import { isCovered, uncovered } from './covered.js';
import { renderBoard, describeUnit, isLarge, knownAt, partAround, sightOf,
         renderSmallMap, wholeSquares } from './board.js';
import { partWith, zoomGestures } from './zooming.js';
import { unitsOf, flagsOf, healedOn, knownMap, marksFrom, renderFlagSays }
  from './play.js';
import { markPicture, ruleIcon, spritePicture, statisticIcon }
  from './sprites.js';
import { isWriting, readCosts } from './program-editor.js';
import { bubblesOf, placeBubble, renderBubble, sayBubble } from './explain.js';
import { faceOf } from './rules.js';
import { hardcoreTag } from './saves.js';
import { dividePages } from './pages.js';
import { play as playSound } from './sound.js';
import { settingsButton } from './settings.js';
import { forgetTurns, pause, play, showThrough, showTurn, shownAt,
         stepTurn, turnWanted, watchThrough } from './turns.js';
import { choose, namesOffered, numeralOf, readListing, renderOver, renderReady,
         renderWorkshop, typesHere, typesInReach } from './workshop.js';

// how many beats a turn of a fight is, and that as the speed one plays at when
// it is studied
const BEATS = 1;
const SPEED = 1000 / (BEATS * BEAT);

const OURS = 2;
const THEIRS = 1;

const plural = (count, word) => `${count} ${word}${count === 1 ? '' : 's'}`;

/** A level nobody has touched yet. */
export function freshLevel() {
  return {
    key: null,
    phase: 'building',
    side: null,         // which side is up, `board` or `shop`
    drawn: null,        // and which was, when the screen was last drawn
    back: null,         // the side a fight was begun from
    type: null,         // the type in the workshop
    row: null,          // which row of types is shown, once turned to
    reading: null,      // the opposing type being read in its place
    picked: null,       // the unit of the formation that is picked up
    cursor: { x: 7, y: 14 },
    // the part of the board in view, by its top left square and its size, where
    // it is not the whole; and the one a press would bring there, while it is chosen
    zoom: null,
    aim: null,
    // what has the workshop's place, if anything has: `icons`, `hint`,
    // `card`, `looks`, `sprites`, `stock`, `c` or `machine`, and on a level of
    // Hacker `numbers`, `costs` or `words`
    over: null,
    under: null,        // what had it before the hint
    from: null,         // the side it was opened from
    pages: {},          // the page of each thing that has them
    open: null,         // the card in `card`: its `index`, and its `side`
    looks: null,        // a type's name and symbol as they are being typed
    removing: false,    // whether its removal is waiting to be confirmed
    listing: null,      // what is read in `c` and `machine`
    costs: false,       // whether what thinking costs is shown
    record: null,       // the turn being shown for the first time
    withheld: null,     // how the fight being shown ends: not to be drawn
    result: null,       // how the fight just shown ended
    fight: null,        // the kept fight being shown or studied
    explaining: null,   // the attack being explained: its bubbles, and `at`
    studied: null,      // the unit being studied, as `player/name`
    studiedType: null,  // and its type, for when it is gone from the board
    making: false,      // whether a new type has been asked for
    // what was made of versions of a type since the level was opened
    notice: null,       // the version just made: `name`, `family`, `kept_by`
    everywhere: [],     // the types whose edits are for every level
    brought: null,      // the version brought in from another level
  };
}

const here = () => state.campaign.level;

/** Whether a level is one of Hacker, whose types are its own and run C. */
export const isInCode = (key) => String(key).startsWith('hacker-');

/** The types a level is fought with, as an army is read. Those of a level of
    Hacker have no versions, no cards and no level but it that uses them. */
async function readTypes(key) {
  if (!isInCode(key)) return api.readArmy(key);
  const { army } = await api.readOwnTypes(key);
  return { army: { ...army, next_room: null, types: army.types.map((type) => ({
    ...type, family: type.name, version: 1, used_in: [key], removed: false,
    rules: [], price: null })) } };
}

/** The level's screen, if it is the one that is up. */
function isUp(key) {
  return state.route.name === 'campaign' && state.route.view === 'level'
    && state.route.key === key;
}

// --- what the server last said is kept, and what is shown of it
//
// A change is on the screen before it is kept. What is kept is held apart, so
// that a change that is refused, or never answered, can be taken off again.

let kept = { army: null, formation: null };

function hold(army, formation) {
  const held = state.campaign;
  kept = { army, formation };
  held.army = structuredClone(army);
  held.formation = structuredClone(formation);
  const level = here();
  // what is typed and not yet kept is on the screen, and is not taken off it
  const typed = draft && draft.key === level.key && held.army.types.find(
    (type) => type.name === draft.who.name);
  if (typed) typed.program = draft.text;
  const names = namesOffered();
  if (level.type && !names.includes(level.type)) closeOver();
  if (!names.includes(level.type)) {
    const [first] = (formation && formation.units) || [];
    // the level's own version of what was shown, if there is one
    const was = typesHere().find((type) => type.name === level.type);
    const own = was && was.family && army.types.find((type) => type.family === was.family
      && names.includes(type.name));
    level.type = (own && own.name) || (first && first.type) || names[0]
      || null;
  }
  const units = (formation && formation.units) || [];
  if (!units.some((unit) => unit.name === level.picked)) level.picked = null;
}

async function readAgain(at) {
  const { key } = here();
  const [army, formation] = await Promise.all(
    [readTypes(key), api.readFormation(key)]);
  await letGo();
  // something was changed while this was being read: it is read again later
  if (at !== changes || here().key !== key) return;
  hold(army.army, formation.formation);
  await readListing();
}

// while something is being dragged nothing is drawn again under it
let holding = null;

export function dragging(on) {
  if (on) {
    if (holding) return;
    let release;
    const released = new Promise((done) => { release = done; });
    holding = { released, release };
  } else if (holding) {
    holding.release();
    holding = null;
  }
}

const letGo = () => (holding ? holding.released : Promise.resolve());

// --- the queue

const waiting = [];
let running = null;
let sending = false;
let changes = 0;

/**
 * Change something: `show` puts it on the screen now, and `send` has it kept
 * when its turn comes. A change of the same `key` as the last one waiting
 * takes its place, so that holding a button down asks once. `who` is the type
 * it is about, given to `send`: its `name` is what the type is called by then,
 * which a change before it may have made another version's.
 */
export function change(key, send, show, focus, who = null) {
  // what was typed before it is kept before it
  keepDraft();
  if (show) show();
  changes += 1;
  const last = waiting[waiting.length - 1];
  if (key && last && last.key === key) Object.assign(last, { send, who });
  else waiting.push({ key, send, who });
  if (!running) running = keepAll().finally(() => { running = null; });
  if (focus) state.campaign.focus = focus;
  set({});
}

/** What waits to be asked of one version is asked of another. */
export function askOf(old, name) {
  for (const { who } of waiting) if (who && who.name === old) who.name = name;
}

/** Whether everything that was changed is kept, once it is known. */
export const settled = () => {
  keepDraft();
  return running || Promise.resolve(true);
};

// --- a program being typed
//
// Its text is held here from the first key until the server has it, whatever is
// drawn or read meanwhile, and is sent once typing pauses, or before anything
// else is asked. Where the server does not answer it is held on to, and sent
// with whatever is changed next.

let draft = null;
let resting = null;

/** The text of a type's program as it now stands. */
export function write(name, text) {
  const type = state.campaign.army.types.find((each) => each.name === name);
  if (!type) return;
  type.program = text;
  // what is being read is of before this
  changes += 1;
  draft = { key: here().key, who: { name }, text, sending: false };
  window.clearTimeout(resting);
  resting = window.setTimeout(keepDraft, 500);
}

function keepDraft() {
  window.clearTimeout(resting);
  if (!draft || draft.sending) return;
  const sent = draft;
  sent.sending = true;
  change(null, async (who) => {
    try {
      await api.changeOwnType(sent.key, who.name, { program: sent.text });
    } catch (error) {
      sent.sending = false;
      if (!error.unreachable && draft === sent) draft = null;
      throw error;
    }
    if (draft === sent) draft = null;
  }, null, null, sent.who);
}

/** The keyboard has left a program: it is kept, and the screen drawn again
    whole, as some of it was not while it was being typed. */
export function doneWriting() {
  keepDraft();
  if (!isWriting()) set({});
}

document.addEventListener('visibilitychange', () => {
  if (document.hidden) keepDraft();
});

/** Forget what waits to be kept: it was for a campaign that is not the one
    being played. */
export function abandon() {
  waiting.length = 0;
  changes += 1;
  draft = null;
}

async function keepAll() {
  let all = true;
  do {
    sending = true;
    while (waiting.length) {
      const next = waiting.shift();
      try {
        await next.send(next.who);
        // with nothing after it, what is on the screen is what is kept
        if (!waiting.length) {
          const { army, formation } = state.campaign;
          kept = structuredClone({ army, formation });
        }
      } catch (error) {
        // what was to come after it was built on it
        waiting.length = 0;
        if (error.saveChanged) {
          // there is nothing to go back to: the screen is about to be another
          sending = false;
          return false;
        }
        all = false;
        notKept(error);
      }
    }
    sending = false;
    try {
      await readAgain(changes);
    } catch (error) {
      if (error.saveChanged) return false;
      if (!waiting.length) {
        hold(kept.army, kept.formation);
        // where every change was kept, only the reading of it was not
        if (all && error.unreachable) lost();
        else notKept(error);
        all = false;
      }
    }
    // letting go may itself be a change
    await letGo();
  } while (waiting.length);
  set({});
  return all;
}

function notKept(error) {
  if (error.unreachable) {
    say('That change is not kept: the server did not answer.');
    lost();
  } else {
    refuse(error);
  }
}

window.addEventListener('beforeunload', (event) => {
  if (sending || waiting.length || draft) event.preventDefault();
});

// --- opening a level, and leaving it

const SEEN = 'board-game/icons-seen';

// what has been shown is of one campaign: another, or the same save begun
// again, shows it all as new. A browser that kept it before there were saves
// kept it by the account alone, which was its first
const seenBy = (id) => `${state.account.username}/${id}`;

function seenHere() {
  const held = seen();
  const { id } = state.campaign.overview.save;
  return held[seenBy(id)] || (id === 1 && held[state.account.username]) || [];
}

function seen() {
  try {
    return JSON.parse(window.localStorage.getItem(SEEN)) || {};
  } catch {
    return {};
  }
}

/** Say the icons a level unlocks have been shown in this campaign here. */
function markSeen(key) {
  const held = seen();
  held[seenBy(state.campaign.overview.save.id)] = [
    ...new Set(seenHere().concat([key]))];
  try {
    window.localStorage.setItem(SEEN, JSON.stringify(held));
  } catch {
    // a browser that keeps nothing shows them again
  }
}

export async function loadLevel(key) {
  const held = state.campaign;
  // what was changed on the level before is kept before anything is read
  await settled();
  const was = held.level;
  // the very same level is kept and not a copy of it: it is on the screen
  // already, and what is pressed there while it is read is pressed on this. A
  // fight found going on it was begun since it was opened, as leaving a level
  // ends one, and goes on
  if (was.key !== key) {
    endFight();
    held.level = { ...freshLevel(), key, type: was.type };
  }
  const [{ campaign: overview }, { briefing }] = await Promise.all(
    [api.readCampaign(), api.readBriefing(key)]);
  let read = null;
  if (briefing.state !== 'not yet open') {
    let at;
    do {
      // changed while it was being read: read again, once that is kept
      await settled();
      at = changes;
      read = await Promise.all([readTypes(key), api.readFormation(key),
                                api.readVocabulary(),
                                isInCode(key) ? readCosts() : null]);
      await letGo();
    } while (at !== changes && isUp(key));
  }
  if (!isUp(key)) return;
  // read since a fight was begun, these may say how it ends. They are read
  // again once that is told
  const fighting = ['showing', 'shown'].includes(held.level.phase);
  if (!fighting) {
    held.overview = overview;
    held.briefing = briefing;
  }
  if (!read) {
    held.formation = null;
    return;
  }
  const [army, formation, vocabulary] = read;
  held.vocabulary = vocabulary.vocabulary;
  hold(army.army, formation.formation);
  const { level } = held;
  // there is nothing to do on the board before there is a type
  if (!level.side) level.side = level.type ? 'board' : 'shop';
  if (!fighting && briefing.unlocks.length > 0 && level.over !== 'icons'
      && !seenHere().includes(key)) openOver('icons');
}

// --- what has the workshop's place

/** Give the workshop's place to one thing, and show the side it is on. */
export function openOver(what) {
  const level = here();
  if (what === 'hint') level.under = level.over;
  else level.under = null;
  if (!level.over) level.from = level.side;
  level.over = what;
  level.side = 'shop';
  delete level.pages.over;
}

/** Give the workshop back to the type, whatever has its place. */
export function closeOver() {
  const level = here();
  if (level.over === 'icons') markSeen(level.key);
  Object.assign(level, { over: null, under: null, open: null, looks: null,
                         removing: false, listing: null });
}

/** Put away what is open, to where it was opened from. */
export function putAway(focus) {
  const level = here();
  if (level.over === 'hint' && level.under) {
    level.over = level.under;
    level.under = null;
  } else {
    closeOver();
    level.side = level.from || level.side;
  }
  state.campaign.focus = focus;
  set({});
}

function flip() {
  const level = here();
  level.side = level.side === 'shop' ? 'board' : 'shop';
  // turned to by hand, a side is where closing something leaves it
  if (level.over) level.from = 'shop';
  tell(level.side === 'shop' ? 'The workshop' : 'The board');
  set({});
}

/** Leave the level: nothing it was showing goes on. */
export function leaveLevel() {
  endFight();
  Object.assign(here(), { phase: 'building', result: null, notice: null,
                          everywhere: [], brought: null });
}

// --- the fight

let visit = 0;       // which fight, or which look at one, is wanted
let showing = null;
let skipping = false; // skip was pressed before there was anything to show
let theirSpeed = null;

/** End whatever is being fought, shown or studied. */
function endFight() {
  visit += 1;
  if (showing) showing.stop();
  stopExplaining();
  showing = null;
  skipping = false;
  forgetTurns();
  watchThrough(null);
  if (theirSpeed !== null) {
    state.replay = freshReplay([], theirSpeed);
    theirSpeed = null;
  }
  const level = here();
  level.record = null;
  level.withheld = null;
  level.fight = null;
  level.studied = null;
}

// --- an attack explained
//
// The turn of it waits until the player has done with the bubbles. Whatever
// ends the fight's showing ends them too, by the same way

let stopExplaining = () => {};

/** Explain a turn that has an account, a beat after it is shown: its units
    have met by then, and its blows been heard. Answers when that is done. */
function explain(record) {
  if (!record.account || skipping) return null;
  const level = here();
  return new Promise((done) => {
    let over = false;
    const wait = window.setTimeout(async () => {
      await uncovered();
      if (over) return;
      level.explaining = { bubbles: bubblesOf(record.account), at: 0 };
      showBubble(0);
    }, Math.max(shownAt() + BEAT - performance.now(), 0));
    stopExplaining = () => {
      stopExplaining = () => {};
      over = true;
      window.clearTimeout(wait);
      level.explaining = null;
      done();
    };
  });
}

function showBubble(at) {
  const { explaining } = here();
  explaining.at = at;
  const { bubbles } = explaining;
  tell(sayBubble(bubbles[at], at, bubbles.length));
  state.campaign.focus = 'explain/next';
  set({});
}

/** The player has done with the bubbles: the fight goes on. */
function goOn() {
  stopExplaining();
  tell('The fight goes on.');
  state.campaign.focus = 'skip';
  set({});
}

function renderExplaining() {
  const { explaining, record } = here();
  if (!explaining) return null;
  const { bubbles, at } = explaining;
  const placed = (wanted) => record.units.find(wanted) || null;
  const { player, unit, beside } = bubbles[at];
  return renderBubble({
    bubbles, at,
    square: placed((each) => each.player === player && each.name === unit),
    // whom it is not to lie over: the one it is told with, or any enemy
    other: placed((each) => (beside ? each.player === beside.player
      && each.name === beside.unit : each.player !== player)),
  }, { onTo: showBubble, onDone: goOn });
}

window.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape' || isCovered() || !here().explaining) return;
  goOn();
  event.preventDefault();
});

/** Back to the workshop, with everything as it was left. */
export function build(focus) {
  endFight();
  const level = here();
  level.phase = 'building';
  level.result = null;
  level.side = level.back || level.side;
  level.back = null;
  tell('');
  state.campaign.focus = focus || 'fight';
  set({});
}

function giveUp(error) {
  build();
  if (error.unreachable) {
    say('The server did not answer.');
    lost();
  } else say(error.message);
}

// a fight's record opens on the empty board, before anybody is on it: what is
// shown and studied begins with both armies in their places
const played = (fought) => fought.turns.filter((turn) => turn > 0);

export async function fight() {
  const held = state.campaign;
  const level = here();
  const { key } = level;
  endFight();
  const mine = visit;
  if (level.phase === 'building') level.back = level.side;
  level.side = 'board';
  level.phase = 'showing';
  level.result = null;
  level.picked = null;
  level.reading = null;
  held.focus = 'skip';
  tell('The fight has begun.');
  set({});
  try {
    const all = await settled();
    if (mine !== visit) return;
    if (!all) {
      build();
      return;
    }
    if (held.formation.refusal) {
      build();
      refuse(`This cannot be fought yet: ${held.formation.refusal}.`);
      return;
    }
    const answer = (await api.fightStep(key)).fight;
    if (mine !== visit) return;
    const fought = (await api.readFight(key, 'latest')).fight;
    if (mine !== visit) return;
    level.withheld = { result: answer, fight: fought };
    showing = showThrough({
      read: (turn) => api.readFightTurn(key, 'latest', turn, false),
      turns: played(fought),
      until: answer.shown_until,
      beats: BEATS,
      show: (record) => {
        level.record = record;
        set({});
        return explain(record);
      },
      done: tellResult,
      failed: giveUp,
    });
    if (skipping) showing.skip();
    set({});
  } catch (error) {
    if (mine === visit) giveUp(error);
  }
}

/** The last turn is on the screen: say how it ended. */
async function tellResult(skipped) {
  const held = state.campaign;
  const level = here();
  level.result = level.withheld.result;
  level.fight = level.withheld.fight;
  level.withheld = null;
  level.phase = 'shown';
  // after the last turn's own fighting, which a skip does not sound
  playSound(tuneOf(level.result), { at: skipped ? undefined
    : shownAt() + 2 * HALF });
  showing = null;
  held.focus = 'onward';
  const { word, why } = verdict(level.result);
  tell(`${word}. ${why}.`);
  set({});
  // the level's stars, and whatever a win opened, now that it is told
  try {
    const { key } = level;
    const [overview, briefing, vocabulary, army, formation] =
      await Promise.all([api.readCampaign(), api.readBriefing(key),
                         api.readVocabulary(), readTypes(key),
                         api.readFormation(key)]);
    // a fight begun since is not to be told by what is read here
    if (!isUp(key) || here().phase === 'showing') return;
    held.overview = overview.campaign;
    held.briefing = briefing.briefing;
    held.vocabulary = vocabulary.vocabulary;
    if (!waiting.length && !sending) hold(army.army, formation.formation);
    set({});
  } catch (error) {
    say(error.message);
  }
}

/** The tune a fight's end is told with. */
const tuneOf = ({ result }) => (['won', 'lost', 'drawn'].includes(result)
  ? result : 'stalemate');

/** How a fight ended: a word for it, and why in a few more. */
export function verdict(result) {
  const outcome = result.outcome || {};
  const on = `on turn ${outcome.turn}`;
  if (result.result === 'won') {
    return { word: 'You win', why: result.their_flag_fell
      ? `Their flag fell ${on}` : `They could not go on ${on}` };
  }
  if (result.result === 'lost') {
    return { word: 'You lose', why: result.flag_fell
      ? `Your flag fell ${on}` : `Your army could not go on ${on}` };
  }
  if (result.result === 'drawn') {
    return { word: 'Draw', why: `Both were out ${on}` };
  }
  const why = {
    quiet: 'Nothing more was going to happen',
    repeated: 'It was going round and round',
    cap: `Nobody had won by turn ${outcome.turn}`,
  }[outcome.reason] || 'Nobody could go on';
  return { word: 'Stalemate', why };
}

// --- studying a fight

export async function study(which, from) {
  const held = state.campaign;
  const level = here();
  const { key } = level;
  endFight();
  const mine = visit;
  try {
    const fought = (await api.readFight(key, which)).fight;
    if (mine !== visit) return;
    if (level.phase === 'building') level.back = level.side;
    level.phase = 'studying';
    level.result = null;
    level.fight = fought;
    level.picked = null;
    theirSpeed = state.replay.speed;
    state.replay = freshReplay(played(fought), SPEED);
    const game = { number: OURS };
    watchThrough(game, {
      readTurn: async (turn, known) => {
        const answer = await api.readFightTurn(key, which, turn, known);
        if (mine === visit && !level.studied) studyFirst(answer.turn);
        return answer;
      },
      readListing: (type) => api.readFightProgram(key, which, type),
    });
    held.focus = 'study/play';
    await showTurn(game, from === undefined ? played(fought)[0] : from);
  } catch (error) {
    if (mine === visit) giveUp(error);
  }
}

/** Begin with a unit of the type that was in the workshop. */
export function studyFirst(record) {
  const level = here();
  const ours = record.units.filter((unit) => unit.player === OURS);
  const unit = ours.find((each) => each.type === level.type) || ours[0];
  if (unit) level.studied = `${unit.player}/${unit.name}`;
}

const turnBounds = () => {
  const { turns } = state.replay;
  return [turns[0], turns[turns.length - 1]];
};

const study_ = { number: OURS };
export const goTo = (turn) => { pause(); showTurn(study_, turn); };
const step = (by) => { pause(); stepTurn(study_, by); };
const playOrStop = () => (state.replay.playing ? pause() : play(study_));

window.addEventListener('keydown', (event) => {
  if (state.route.name !== 'campaign' || state.route.view !== 'level'
      || isCovered()) return;
  const target = event.target || {};
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(target.tagName)) return;
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  const level = here();
  if (level.phase !== 'studying') return;
  const pressing = ['BUTTON', 'A'].includes(target.tagName);
  if (event.key === 'ArrowLeft') step(-1);
  else if (event.key === 'ArrowRight') step(1);
  else if (event.key === 'Home') goTo(turnBounds()[0]);
  else if (event.key === 'End') goTo(turnBounds()[1]);
  else if (event.key === ' ' && !pressing) playOrStop();
  else return;
  event.preventDefault();
});

// --- the formation, on the board

const changeFormation = (send, show, focus, who) => {
  const { key } = here();
  change(null, (now) => send(key, now), show, focus, who);
};

const unitOf = (name) => state.campaign.formation.units.find(
  (unit) => unit.name === name);

/** Say why nothing is put on the other half of the board. */
const notOurs = (x, y) => {
  const { hardcore, opponent } = state.campaign.briefing;
  const { flag } = opponent;
  refuse(!hardcore ? 'That half of the board is the opponent\'s.'
    : flag && flag.x === x && flag.y === y
      ? 'Their flag stands there. What carries it is not known.'
      : 'That half is the opponent\'s, and nothing is known there.');
};

function moveTo(name, x, y) {
  const { formation } = state.campaign;
  if (!formation.rows.includes(y) || x < 0 || x >= formation.size_x) {
    notOurs(x, y);
    return;
  }
  playSound('drop');
  changeFormation((key) => api.moveUnit(key, name, x, y), () => {
    here().picked = null;
    const unit = unitOf(name);
    // two on one square are the server's to refuse, and are not drawn
    if (formation.units.some((each) => each.x === x && each.y === y)) return;
    unit.x = x;
    unit.y = y;
  });
}

export function giveFlag(name) {
  changeFormation((key) => api.chooseFlag(key, name), () => {
    for (const unit of state.campaign.formation.units) {
      unit.flag = unit.name === name;
    }
    state.campaign.formation.flag = name;
  }, 'board');
}

export function takeBack(name) {
  const { formation } = state.campaign;
  if (formation.exact) {
    refuse('Every unit of this level is fought with.');
    return;
  }
  changeFormation((key) => api.takeBackUnit(key, name), () => {
    const unit = unitOf(name);
    formation.units = formation.units.filter((each) => each !== unit);
    formation.cost -= unit.cost;
    here().picked = null;
  }, 'board');
}

/** Choose a square of the board, however it was chosen. */
function press(x, y) {
  const level = here();
  const { briefing, formation } = state.campaign;
  level.cursor = { x, y };
  const at = (units) => units.find((unit) => unit.x === x && unit.y === y);
  if (level.phase === 'studying') {
    const unit = at(((state.replay.record || {}).units) || []);
    if (unit) {
      playSound('choose');
      level.studied = `${unit.player}/${unit.name}`;
      level.side = 'shop';
    } else {
      // a mark is of an enemy met there, and what was learned of it is kept
      const [, , turn] = (((state.replay.record || {}).map || {}).enemies || [])
        .find(([ex, ey]) => ex === x && ey === y) || [];
      const met = ((level.fight || {}).met || []).find((each) => each.seen.some(
        (seen) => seen.turn === turn && seen.x === x && seen.y === y));
      if (met) {
        playSound('choose');
        level.studied = `${met.player}/${met.name}`;
        level.side = 'shop';
      }
    }
    set({});
    return;
  }
  const own = at(formation.units);
  const enemy = at(briefing.opponent.units || []);
  if (enemy) {
    playSound('choose');
    closeOver();
    level.picked = null;
    level.reading = enemy.type;
    level.side = 'shop';
    set({});
  } else if (own) {
    playSound(level.picked === own.name ? 'drop' : 'lift');
    level.picked = level.picked === own.name ? null : own.name;
    // what is open of this very type may stay so
    if (level.type !== own.type
        || !['card', 'looks', 'c', 'machine', 'numbers', 'costs', 'words']
          .includes(level.over)) closeOver();
    level.type = own.type;
    level.row = null;
    level.reading = null;
    set({});
  } else if (level.picked) {
    moveTo(level.picked, x, y);
  } else if (!formation.rows.includes(y)) {
    notOurs(x, y);
  } else if (level.reading) {
    level.reading = null;
    set({});
  } else if (formation.exact) {
    refuse('Choose a unit first: it can be put on another square.');
  } else if (level.type) {
    playSound('drop');
    changeFormation((key, who) => api.placeUnit(key, who.name, x, y), null,
                    null, { name: level.type });
  } else {
    refuse('Choose a sprite first: that makes your first type.');
  }
}

function onBoardKey(event) {
  const level = here();
  const { briefing, formation } = state.campaign;
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  const studying = level.phase === 'studying';
  const key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
  const by = { w: [0, -1], a: [-1, 0], s: [0, 1], d: [1, 0],
               // the arrows go through the turns of a fight being studied
               ...(studying ? {} : {
                 ArrowUp: [0, -1], ArrowLeft: [-1, 0],
                 ArrowDown: [0, 1], ArrowRight: [1, 0] }) }[key];
  if (by) {
    const { x, y } = level.cursor;
    level.cursor = {
      x: Math.min(Math.max(x + by[0], 0), briefing.size_x - 1),
      y: Math.min(Math.max(y + by[1], 0), briefing.size_y - 1) };
    keepInView(level);
    tell(sayAt(level.cursor));
    set({});
  } else if (key === 'z' && isLarge(briefing)) {
    zoomTo(level.zoom ? null : partAround(briefing, level.cursor.x,
                                          level.cursor.y));
  } else if (key === 'Escape' && level.aim) {
    zoomTo(null);
  } else if (key === 'Enter' && level.aim) {
    zoomTo(partAround(briefing, level.cursor.x, level.cursor.y));
  } else if (key === 'Enter' || (key === ' ' && !studying)) {
    press(level.cursor.x, level.cursor.y);
    tell(sayAt(level.cursor));
  } else if (!studying && level.picked && key === 'f') {
    playSound('choose');
    giveFlag(level.picked);
  } else if (!studying && level.picked && key === 'Delete') {
    playSound('lift');
    takeBack(level.picked);
  } else if (!studying && key === 'Escape' && (level.picked || level.reading)) {
    level.picked = null;
    level.reading = null;
    set({});
  } else return;
  event.preventDefault();
  event.stopPropagation();
}

// --- looking closer

/** Bring a part of the board into view, or the whole of it. */
function zoomTo(part) {
  const level = here();
  level.zoom = part && wholeSquares(state.campaign.briefing, part);
  level.aim = null;
  tell(part ? 'Zoomed in' : 'The whole board');
  set({});
}

/** Move the part in view no more than brings the keyboard's square into it. */
function keepInView(level) {
  const { zoom, cursor, aim } = level;
  const { briefing } = state.campaign;
  if (aim) level.aim = partAround(briefing, cursor.x, cursor.y);
  if (zoom) level.zoom = partWith(briefing, zoom, cursor);
}

/** What a drag and two fingers do to the part in view. */
const gestures = (brief) => zoomGestures(brief, {
  part: () => here() && here().zoom,
  keep: (part) => Object.assign(here(), { zoom: part, aim: null }),
  tell,
});

/** What a level's board is looked at with: a button, and while only a part is
    in view a small map of the whole. */
function zoomTools(brief) {
  const level = here();
  if (!isLarge(brief) || level.phase === 'shown' || level.explaining) return [];
  const [says, act] = level.zoom ? ['Zoom out', () => zoomTo(null)]
    : level.aim ? ['Cancel', () => zoomTo(null)]
      : ['Zoom in', () => {
        level.aim = partAround(brief, level.cursor.x, level.cursor.y);
        set({});
      }];
  const tools = [button(level.zoom || level.aim ? 'zoom-out' : 'zoom-in',
                        says, act, { class: 'small zoom', 'data-focus': 'zoom' })];
  if (level.zoom) {
    tools.push(renderSmallMap(brief, onTheBoard().units, level.zoom, OURS,
                              (x, y) => zoomTo(partAround(
                                brief, x, y, here().zoom.size))));
  }
  return tools;
}

/** What stands on a square, in words. */
function sayAt({ x, y }) {
  const { units, known, flags } = onTheBoard();
  const unit = units.find((each) => each.x === x && each.y === y);
  if (known && !unit) {
    const flag = flags.some((each) => each.x === x && each.y === y)
      ? 'the opponent\'s flag, ' : '';
    const [, , turn] = known.enemies.find(
      ([ex, ey]) => ex === x && ey === y) || [];
    return `(${x}, ${y}): ${flag}${{
      unknown: here().phase === 'building'
        ? 'unknown, the opponent\'s half' : 'unknown',
      enemy: `an enemy was met here on turn ${turn}`,
      empty: 'empty' }[knownAt(known, x, y)]}`;
  }
  const { formation } = state.campaign;
  const half = !unit && here().phase === 'building' && formation
    && !formation.rows.includes(y) ? ', the opponent\'s half' : '';
  return `(${x}, ${y}): ${unit
    ? describeUnit(unit, unit.player === OURS)
      + (unit.flag ? ', carrying the flag' : '')
      + (here().picked === unit.name ? ', picked up' : '')
    : `empty${half}`}`;
}

// --- the screen

/** What must be won to open the level of this key, in words. The chapter is
    said where it is another. */
export function wayTo(opens, key) {
  const levels = state.campaign.overview.chapters.find(
    (chapter) => chapter.name === opens.chapter).levels;
  return `level ${opens.level}${levels.some((level) => level.key === key)
    ? '' : ` of ${opens.chapter}`}`;
}

/** A level's stars, one for each of its targets, whole for each it has. */
export function renderStars(held, of) {
  const box = element('span', { class: 'stars', role: 'img',
                                'aria-label': `${held} of ${of} stars` });
  for (let star = 0; star < of; star += 1) {
    box.append(markPicture(star < held ? 'star' : 'hollowStar'));
  }
  return box;
}

export function renderLevel() {
  const held = state.campaign;
  const level = held.level;
  const brief = held.briefing;
  const { key } = state.route;
  const wrap = element('div', { class: 'level' });
  if (!brief || brief.key !== key) {
    wrap.append(renderTop(null), element('p', {
      class: state.busy ? 'waiting' : 'notice' },
    state.busy ? 'Loading' : 'There is no such level.'));
    return wrap;
  }
  wrap.append(renderTop(brief));
  if (brief.state === 'not yet open') {
    wrap.append(element('p', { class: 'notice not-open' },
      `Level ${brief.level} of ${brief.chapter} is locked: win ${
        wayTo(brief.opened_by, key)} first.`));
    return wrap;
  }
  if (!held.formation || !held.army) {
    wrap.append(element('p', { class: 'waiting' }, 'Loading'));
    return wrap;
  }
  wrap.dataset.phase = level.phase;
  wrap.dataset.side = level.side;
  wrap.dataset.key = key;
  wrap.classList.toggle('in-code', isInCode(key));
  // it is only when it is flipped that a side turns in
  if (level.drawn && level.drawn !== level.side) wrap.classList.add('flipped');
  level.drawn = level.side;
  wrap.append(element('div', { class: 'level-main', 'data-fits': '' },
    renderStage(brief), renderToPlace(), renderBar(brief), renderWorkshop(),
    ...[renderExplaining()].filter(Boolean)));
  // once it is on the page, and before it is painted
  queueMicrotask(dividePages);
  queueMicrotask(placeBubble);
  return wrap;
}

/**
 * Draw a level again but for its workshop, where a program is being typed, and
 * say whether that could be done. It cannot where it is another level by now,
 * or the workshop is to hold something else.
 */
export function redrawBeside(main) {
  const held = state.campaign;
  const level = held.level;
  const now = main.querySelector('.level');
  const area = now && now.querySelector('.code-text');
  if (!area || state.route.name !== 'campaign' || state.route.view !== 'level'
      || now.dataset.key !== state.route.key || level.phase !== 'building'
      || level.over || level.reading || held.focus
      || area.dataset.type !== level.type) return false;
  const next = renderLevel();
  if (!next.dataset.phase) return false;
  for (const part of ['.level-top', '.stage', '.to-place', '.line',
                      '.board-tools', '.bar-buttons']) {
    now.querySelector(part).replaceWith(next.querySelector(part));
  }
  return true;
}

function renderTop(brief) {
  const top = element('div', { class: 'level-top' });
  top.append(linkButton('map', 'MAP', '#/campaign', { class: 'to-map',
                                           'data-focus': 'map' }));
  if (brief) {
    top.append(element('span', { class: 'level-chapter small muted' },
                       brief.chapter),
               element('h1', {}, `Level ${brief.level}`));
    if (brief.targets) {
      top.append(renderStars(brief.stars.length,
                             Object.keys(brief.targets).length));
    }
    top.append(element('span', { class: 'level-name muted' }, brief.name));
    if (brief.hardcore) top.append(hardcoreTag());
    if (brief.flags_hidden) {
      top.append(element('span', { class: 'tag flag-hidden',
        title: 'Their flag has to be found: a unit has to see it' },
      'flag hidden'));
    }
  }
  const who = [];
  if (state.account.multiplayer !== false) {
    who.push(linkButton('lobby', 'Multiplayer', '#/lobby',
                        { class: 'to-lobby' }));
  }
  // where there is only ever one player there is nobody to name
  if (!state.account.one_player) {
    who.push(...(who.length ? [' · '] : []),
             state.account.username, ' · ', signOutButton());
  }
  top.append(element('span', { class: 'level-who small' }, ...who),
             settingsButton());
  return top;
}

/** What is on the board, whatever the level is doing. */
function onTheBoard() {
  const level = here();
  const { briefing, formation } = state.campaign;
  const record = level.phase === 'studying' ? state.replay.record
    : level.record;
  if (record) {
    const units = unitsOf(record);
    const ours = new Set(units.filter((unit) => unit.player === OURS)
      .map((unit) => unit.name));
    return { units, turn: record.turn, flags: flagsOf(record),
             healed: healedOn(record),
             marks: marksFrom(record.events, (name) => ours.has(name)),
             known: record.hardcore ? knownMap(record) : null };
  }
  const drawn = (types, player) => (unit) => {
    const type = types.find((each) => each.name === unit.type) || {};
    return { ...unit, player, sprite: type.sprite || unit.sprite,
             attack: type.attack, health: type.health, energy: type.energy,
             sight: type.sight };
  };
  const units = (briefing.opponent.units || [])
    .map(drawn(briefing.opponent.types, THEIRS))
    .concat(formation.units.map(drawn(typesHere(), OURS)));
  // before a hardcore fight a player knows their own half, and the flag
  // where the level shows it
  const known = briefing.hardcore ? { enemies: [], visited:
    formation.rows.flatMap((y) => Array.from(
      { length: briefing.size_x }, (_, x) => [x, y])) } : null;
  const flags = units.filter((unit) => unit.flag).map((unit) => (
    { player: unit.player, x: unit.x, y: unit.y, standing: true }));
  const { flag } = briefing.opponent;
  if (flag) flags.push({ ...flag, player: THEIRS, standing: true });
  return { units, turn: 0, marks: new Map(), flags, known };
}

/** Names the square a finger is on in the line under the board, counted as
    the orders count them, and puts back what was said when it is lifted. */
function nameSquare(brief) {
  let was = null;
  return (square) => {
    const line = document.querySelector('.level-bar .line');
    if (!line) return;
    if (!square) {
      if (was) line.replaceChildren(...was);
      was = null;
      return;
    }
    was = was || [...line.childNodes];
    line.replaceChildren(
      `Column ${square.x + 1}, row ${brief.size_y - square.y}`);
  };
}

function renderStage(brief) {
  const level = here();
  const { formation } = state.campaign;
  const building = level.phase === 'building';
  const studying = level.phase === 'studying';
  const { units, turn, flags, marks, known, healed } = onTheBoard();
  const { explaining } = level;
  const about = explaining && explaining.bubbles[explaining.at];
  const chosen = about ? `${about.player}/${about.unit}`
    : studying ? level.studied : building && level.picked && `${OURS}/${level.picked}`;
  // a unit that is found is shown with what the one that found it sees
  const from = about && about.statistic === 'sight' && about.player !== OURS
    ? `${OURS}/${about.beside.unit}` : chosen;
  const looking = units.find((unit) => unit.player === OURS
    && `${unit.player}/${unit.name}` === from);
  // the bubbles of an attack are beside the units they are about, wherever
  // those are
  const zoom = explaining ? null : level.zoom;
  const aim = explaining || level.phase === 'shown' ? null : level.aim;
  const drawn = renderBoard({
    size_x: brief.size_x, size_y: brief.size_y, empty: '.',
    rows: Array.from({ length: brief.size_y },
                     () => Array(brief.size_x).fill('.')),
  }, units, {
    mine: OURS, turn, flags, marks, known, healed,
    sees: looking && { ...looking, sight: sightOf(looking) },
    // a square nothing is known of is pressed to be told so
    everySquare: building && Boolean(known),
    // a fight being shown or studied, whose units come into each turn
    record: building ? null : level.fight || (level.withheld || {}).fight,
    began: shownAt(),
    selected: chosen ? [chosen] : [],
    placeable: building ? formation.rows : undefined,
    anyUnit: true,
    cursor: building || studying ? level.cursor : null,
    onUnit: building || studying ? (unit) => press(unit.x, unit.y) : null,
    // and one with a mark on it, to read what was learned there
    onSquare: building || (studying && known) ? press : null,
    onDrop: building ? (unit, x, y) => moveTo(unit.name, x, y) : null,
    // where part of it is in view a square is as wide as a finger, and what
    // slides is the board
    onFinger: building && !zoom && !aim ? nameSquare(brief) : null,
    zoom, aim,
    ...(isLarge(brief) && !explaining && level.phase !== 'shown'
      ? gestures(brief) : {}),
    onAim: (part, chosen) => {
      if (chosen) zoomTo(part);
      else level.aim = part;
    },
  });
  const stage = element('div', { class: 'stage' });
  const field = element('div', {
    class: 'field', 'data-focus': 'board',
    tabindex: building || studying ? '0' : null,
    role: 'application',
    'aria-label': building
      ? 'The board. Arrow keys move about it, Enter picks a unit up, puts it '
        + (formation.exact ? 'down, and F gives it the flag'
          : 'down or places one, F gives it the flag and Delete takes it back')
      : studying ? 'The board. W A S D move about it and Enter chooses a '
        + 'unit; the arrow keys go through the turns' : 'The board' }, drawn);
  if (building || studying) field.addEventListener('keydown', onBoardKey);
  // a unit picked up with the pointer is still being drawn from here. Heard
  // on the way down, since the board lets no press on a unit come back up
  if (building) {
    field.addEventListener('pointerdown', () => {
      dragging(true);
      const up = () => {
        window.removeEventListener('pointerup', up);
        window.removeEventListener('pointercancel', up);
        dragging(false);
      };
      window.addEventListener('pointerup', up);
      window.addEventListener('pointercancel', up);
    }, { capture: true });
  }
  stage.append(field);
  if (level.phase === 'shown') stage.append(renderResult(brief));
  return stage;
}

const MEASURES = [['points', 'points'], ['turns', 'turns'],
                  ['ticks', 'thinking']];

/** The measures a level has a target for, and so a star. */
const measuresOf = ({ targets }) => MEASURES.filter(
  ([measure]) => measure in targets);

function renderResult(brief) {
  const level = here();
  const { result } = level;
  const won = result.result === 'won';
  const { word, why } = verdict(result);
  const box = element('div', { class: `result ${result.result}`,
                               'data-fits': '' });
  box.append(element('h2', { class: 'verdict' }, word),
             element('p', { class: 'why' }, why));
  if (won && brief.targets) {
    const row = element('ul', { class: 'earned' });
    for (const [measure, name] of measuresOf(brief)) {
      const met = result.met.includes(measure);
      row.append(element('li', { class: met ? 'met' : null },
        markPicture(met ? 'star' : 'hollowStar'),
        element('span', { class: 'said' }, met ? 'star for ' : 'no star for '),
        element('span', {}, `${result.score[measure]} ${name}`),
        result.new_stars.includes(measure)
          ? element('span', { class: 'tag good' }, 'NEW') : null));
    }
    box.append(row);
  } else if (won) {
    box.append(element('p', { class: 'small' }, MEASURES.map(
      ([measure, name]) => `${result.score[measure]} ${name}`).join(' · ')));
  }
  const row = element('p', { class: 'after' });
  if (result.next) {
    row.append(linkButton('next', 'NEXT LEVEL',
                    `#/campaign/level/${encodeURIComponent(result.next)}`,
                    { class: 'onward', 'data-focus': 'onward' }));
  } else if (won) {
    const onward = linkButton('map', 'TO THE MAP', '#/campaign',
                        { class: 'onward', 'data-focus': 'onward' });
    // to the rest of Freeplay, or to Hacker, wherever else the player has
    // got to
    onward.addEventListener('click', () => {
      const chapter = state.campaign.overview.chapters.find(
        (each) => ['freeplay', 'hacker'].includes(each.key)
          && each.levels.some((level) => level.key === brief.key));
      if (chapter) state.campaign.map.next = chapter.key;
    });
    row.append(onward);
  } else {
    row.append(button('workshop', 'TRY AGAIN', () => build(),
                      { class: 'primary onward', 'data-focus': 'onward' }));
  }
  row.append(button('again', 'Fight again', fight, { 'data-focus': 'again' }),
    button('study', 'Study it', () => study('latest', level.record.turn),
           { 'data-focus': 'study' }));
  if (won) {
    row.append(button('workshop', 'Workshop', () => build(),
                      { 'data-focus': 'workshop' }));
  }
  box.append(row);
  return box;
}

/** The types beneath the board, to choose which is placed, where the
    workshop's own are on the other side. */
function renderToPlace() {
  const { level } = state.campaign;
  const row = element('div', { class: 'to-place', role: 'group',
                               'aria-label': 'the type to place' });
  // where every unit is there already, there is none to place
  const { formation } = state.campaign;
  if (level.phase !== 'building' || formation.exact) return row;
  const { types, turner } = typesInReach('place');
  for (const type of types) {
    const on = !level.reading && type.name === level.type;
    row.append(button(null, [spritePicture(type.sprite), numeralOf(type)], () => {
      state.campaign.focus = `place/${type.name}`;
      choose(type.name);
    }, { class: `tab${on ? ' on' : ''}`, title: type.name, bare: 'choice',
         'aria-label': `place ${type.name}`, 'aria-pressed': String(on),
         'data-focus': `place/${type.name}` }));
  }
  if (turner) row.append(turner);
  return row;
}

/** The bottom of the screen: what there is to say, what may be asked for on
    the board's side, and the buttons that are there on both. Always the same
    height, so that nothing in it moves the board. */
function renderBar(brief) {
  const level = here();
  const { phase } = level;
  const draw = { building: renderBuilding, showing: renderShowing,
                 studying: renderStudying }[phase];
  const { line, tools, go } = draw ? draw(brief) : {};
  const there = level.side === 'shop' ? 'BOARD' : 'UNITS';
  return element('div', { class: `level-bar ${phase}` },
    level.aim ? element('p', { class: 'line' },
                        'Press the part of the board to zoom in on.')
      : line || element('p', { class: 'line' }),
    element('p', { class: 'board-tools' }, ...(tools || []),
            ...zoomTools(brief)),
    element('p', { class: 'bar-buttons' },
      ['building', 'studying'].includes(phase)
        ? button(there === 'BOARD' ? 'board' : 'workshop', there, flip, { class: 'flip', 'data-focus': 'flip',
          'aria-label': there === 'BOARD' ? 'show the board'
                                          : 'show the workshop' }) : null,
      go || null));
}

/** Why the formation cannot be fought and how to mend it, or null. */
export function trouble(formation) {
  const over = formation.cost - formation.budget;
  if (over > 0) {
    return `${plural(over, 'point')} over this level's ${formation.budget}: `
      + (state.campaign.briefing.given ? 'take a unit back.'
        : 'lower a statistic, or take a unit back.');
  }
  if (formation.types_allowed
      && formation.types_used.length > formation.types_allowed) {
    return `${plural(formation.types_used.length, 'type')} where this level `
      + `allows ${formation.types_allowed}: take back every unit of one.`;
  }
  if (!formation.units.length) {
    return namesOffered().length
      ? 'No unit is on the board: choose a square of your half to place one.'
      : 'Choose a sprite to make your first type.';
  }
  if (!formation.units.some((unit) => unit.flag)) {
    return 'Nobody carries your flag: choose a unit and give it the flag.';
  }
  return null;
}

function renderBuilding(brief) {
  const level = here();
  const { formation } = state.campaign;
  const unit = level.picked && unitOf(level.picked);
  const wrong = trouble(formation);
  // what the server says of it, while nothing is on its way to change that
  const refused = !sending && !waiting.length && formation.refusal;
  let line;
  if (unit) {
    line = element('p', { class: 'line picked' },
      element('span', {}, `${unit.type} ${unit.number}${
        unit.flag ? ' has the flag' : ''}: choose a square${
        unit.flag && formation.exact ? '.' : ', or '}`),
      unit.flag ? null
        : button('flag', 'flag', () => giveFlag(unit.name),
                 { class: 'small', 'data-focus': 'unit/flag',
                   'aria-label': `give ${unit.type} ${unit.number} the flag` }),
      formation.exact ? null : button('take-back', 'take back',
        () => takeBack(unit.name), { class: 'small', 'data-focus': 'unit/back',
               'aria-label': `take back ${unit.type} ${unit.number}` }));
  } else if (wrong || refused) {
    line = element('p', { class: 'line refusal' },
                   wrong || `This cannot be fought yet: ${refused}.`);
  } else line = element('p', { class: 'line asks' }, brief.asks);
  const tools = [button('hint', 'Hint', () => {
    if (level.over === 'hint') {
      putAway('hint');
      return;
    }
    openOver('hint');
    state.campaign.focus = 'hint/away';
    set({});
  }, { class: 'small', 'data-focus': 'hint',
       'aria-expanded': level.over === 'hint' ? 'true' : 'false' })];
  if (brief.kept.length) {
    tools.push(button('study', 'Study', () => study('latest'),
      { class: 'small', 'data-focus': 'study',
        'aria-label': 'study the latest fight' }));
  }
  if (formation.arranged) {
    tools.push(button('reset', 'Reset', () => changeFormation(
      (key) => api.proposeFormation(key), () => { level.picked = null; }),
    { class: 'small', 'data-focus': 'reset',
      ...(brief.given ? { title: 'Put the units back as the level began',
                          'aria-label': 'put the units back as the level began' }
        : { title: 'Fill the formation in again from your army',
            'aria-label': 'fill the formation in again from your army' }) }));
  }
  return { line, tools, go: button('fight', 'FIGHT', fight, {
    class: 'primary fight', 'data-focus': 'fight',
    disabled: Boolean(wrong || refused) }) };
}

function renderShowing() {
  const { record } = here();
  return {
    line: element('p', { class: 'line' },
      element('strong', { class: 'turn-now' },
              record ? `Turn ${record.turn}` : 'Get ready'),
      record && renderFlagSays(record, OURS)),
    go: button('skip', 'SKIP', () => {
      skipping = true;
      if (showing) showing.skip();
      stopExplaining();
      state.campaign.focus = 'skip';
      set({});
    }, { 'data-focus': 'skip', class: 'skip' }) };
}

const WHICH = { latest: 'Latest', first_win: 'First win' };

function renderStudying(brief) {
  const level = here();
  const { replay } = state;
  const [first, last] = turnBounds();
  // before any turn has come, the one that is on its way
  const now = replay.turn === null ? turnWanted() || first : replay.turn;
  const range = element('input', {
    type: 'range', min: first, max: last, step: 1, value: now,
    class: 'scrubber', 'aria-label': 'turn', 'data-focus': 'study/turn',
    'aria-valuetext': `turn ${now} of ${last}` });
  range.addEventListener('input', () => goTo(Number(range.value)));
  const line = element('p', { class: 'line' },
    element('strong', { class: 'turn-now' }, `Turn ${now}`),
    element('span', { class: 'muted' }, `of ${last}`),
    replay.record && renderFlagSays(replay.record, OURS), range);
  if (brief.kept.length > 1) {
    for (const which of brief.kept.slice().reverse()) {
      line.append(button(which === 'latest' ? 'latest' : 'win',
        WHICH[which] || which, () => study(which), {
        class: 'small', 'data-focus': `study/${which}`,
        'aria-pressed': level.fight.fight === which ? 'true' : 'false' }));
    }
  }
  return { line, go: [
    button('step-back', 'BACK', () => step(-1), { 'aria-label': 'previous turn',
      'data-focus': 'study/back', disabled: now <= first }),
    button(replay.playing ? 'pause' : 'play',
      replay.playing ? 'STOP' : 'PLAY', playOrStop, {
      'aria-label': replay.playing ? 'stop' : 'play',
      'data-focus': 'study/play' }),
    button('step-on', 'NEXT', () => step(1), { 'aria-label': 'next turn',
      'data-focus': 'study/next', disabled: now >= last }),
    button('workshop', 'TRY AGAIN', () => build(), { class: 'primary',
                                         'data-focus': 'try' })] };
}

// --- what the workshop's place holds before and beside a type

/** The level's hint: what it teaches, and what its stars are for. */
export function renderHint() {
  const { briefing } = state.campaign;
  const rows = [element('p', { class: 'lesson' }, briefing.lesson)];
  if (briefing.targets) {
    const list = element('ul', { class: 'targets' });
    for (const [measure, name] of measuresOf(briefing)) {
      const met = briefing.stars.includes(measure);
      const best = briefing.best[measure];
      list.append(element('li', { 'data-row': '' },
        markPicture(met ? 'star' : 'hollowStar'),
        element('span', {},
          `win with ${briefing.targets[measure]} ${name} or fewer`,
          best === undefined ? null
            : element('span', { class: 'small muted' }, ` · best ${best}`))));
    }
    rows.push(list);
  }
  return renderOver('hint', element('h2', {}, 'Hint'), rows,
                    { focus: 'hint', away: 'hint/away' });
}

/** The icons a level unlocks, the first time it is opened. */
export function renderNewIcons() {
  const { briefing, vocabulary } = state.campaign;
  const list = element('ul', {});
  for (const entry of briefing.unlocks) {
    if (entry.kind === 'statistic') {
      list.append(element('li', { 'data-row': '' }, statisticIcon(entry.id),
        element('span', { class: 'small' },
          `${entry.words}: a type may see further than a square`)));
      continue;
    }
    const side = entry.kind === 'action' ? 'do' : 'when';
    const { icon, push } = entry.kind === 'order'
      ? { icon: `order_${entry.id}`, push: false }
      : faceOf(vocabulary, side, entry.id);
    list.append(element('li', { 'data-row': '' }, ruleIcon(icon),
      push ? element('span', { class: 'push on' }, 'PUSH') : null,
      element('span', { class: 'small' }, entry.kind === 'order'
        ? `the order: ${entry.words}` : entry.words)));
  }
  return renderOver('new-icons', element('h2', {}, 'New'),
                    [list, renderReady()].filter(Boolean),
                    { focus: 'tab', away: 'icons/away', says: 'GOT IT' });
}
