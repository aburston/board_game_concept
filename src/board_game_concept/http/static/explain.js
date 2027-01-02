// What a turn did, explained: bubbles over the board, one to a value, each with
// the sum the value comes of. An attack is explained on the first level, what a
// flag heals where there is first something for it to do, and sight where a unit
// first sees further than the rest.
//
// The numbers are the server's, in the `account` of a turn, and only the words
// are written here. `level.js` says which bubble is up and what its buttons do.

import { statisticIcon } from './sprites.js';
import { drawInList } from './blocks.js';
import { element, button } from './app.js';

const gain = (amount) => (amount ? `+${amount}` : '0');
const loss = (amount) => (amount ? `−${amount}` : '0');
const times = (count, word) => `${count} ${word}${count === 1 ? '' : 's'}`;

/** What a step took, and why. */
function stepOf({ step }, mine) {
  if (step.paid) {
    return ['Step', loss(step.fare),
            `a quarter of its health of ${mine.most}, rounded up`];
  }
  return ['Step', '0', step.ordered ? 'it could not make it' : 'it stood still'];
}

/** What a strike took, and why. */
function strikeOf({ strike, left }) {
  return strike.paid
    ? ['Strike', loss(strike.cost), `its attack is ${strike.cost}`]
    : ['Strike', '0', `it needs ${strike.cost} and has ${left}: no strike`];
}

/**
 * The bubbles of an account, in the order the turn was resolved: each the unit
 * it is about, its `lines` - a name, an amount and how that is come to - and a
 * `note` beneath, with the value the board now shows.
 */
export function bubblesOf(account) {
  if (account.healing) return healingBubbles(account);
  return account.sight ? sightBubbles(account) : attackBubbles(account);
}

const squares = (count) => times(count, 'square');

/** What a flag did for a hurt unit, or why it did nothing. */
function healingBubbles({ why, reach, flag, hurt, count, supply, again }) {
  const unit = `Your ${hurt.type}`;
  const healed = why === 'healed';
  const said = {
    healed: `${unit} is ${squares(hurt.away)} from your flag, so it was healed.`,
    far: `${unit} is ${squares(hurt.away)} from your flag, which is too far. `
      + 'Stand units near the flag to have them healed.',
    enemy: 'An enemy is that close now, so nobody is healed this turn.',
    supply: 'More are hurt than it has supply for, so nobody is healed.',
  }[why];
  const was = { ...hurt, statistic: 'health',
    title: healed ? 'Healed' : 'Hurt', value: hurt.after, full: hurt.most,
    beside: flag,
    lines: [
      ['Had', String(hurt.before)],
      ...hurt.blows.map((damage) => ['A strike', loss(damage)]),
      ...(hurt.gained ? [['Your flag', gain(hurt.gained),
                          'one health, every turn']] : []),
      ['Now', `${hurt.after} of ${hurt.most}`]],
    note: healed ? 'A hurt unit beside the flag mends a little every turn '
        + 'until it is whole, so it can fight, step back and fight again.'
      : 'Health does not come back by itself. Only your flag gives it back.' };
  const rules = { ...flag, statistic: 'health', title: 'Your flag heals',
    beside: hurt, facts: true,
    lines: [
      ['Who', '', 'your hurt units, but not the one with the flag'],
      ['Where', squares(reach), 'or nearer, inside the dotted line'],
      ['How much', '+1', 'health each, every turn'],
      ['Not while', '', `an enemy is within ${squares(reach)} of the flag`]],
    note: said };
  const spent = supply.before - supply.after;
  const left = { ...flag, statistic: 'health', title: 'Supply', beside: hurt,
    lines: [
      ['Had', String(supply.before)],
      ['Healed', loss(Math.max(0, spent)), spent > 0
        ? `one for each of ${times(count, 'unit')}` : 'nobody, this turn'],
      ['Now', `${supply.after} of ${supply.most}`]],
    note: `Each health given back takes one from the supply. It refills by 1 `
      + `every ${supply.refill} turns. With more units hurt than it has left, `
      + 'nobody is healed.' };
  return again ? [was, left] : [was, rules, left];
}

/** How far a unit sees, and whom it has found by it. */
function sightBubbles({ sight, away, usual, seer, seen }) {
  return [
    { ...seer, statistic: 'sight', title: 'Sight', beside: seen, facts: true,
      value: sight, full: sight,
      lines: [
        ['Most units', squares(usual), 'only what is right beside them'],
        [`Your ${seer.type}`, squares(sight), 'every way, inside the dashed line']],
      note: 'A unit sees every square that close to it, whoever stands between. '
        + 'The eye beside a type says how far it sees.' },
    { ...seen, statistic: 'sight', title: 'Found', beside: seer, facts: true,
      lines: [
        [`Their ${seen.type}`, squares(away), `away from your ${seer.type}`],
        ['Who knows', 'all of yours', 'at once']],
      note: 'What one of your units sees, your whole army knows. Units that go '
        + 'for the nearest enemy can set off before it is beside them.' },
  ];
}

/** An attack, in the order its turn was resolved. */
function attackBubbles({ compute, energy, health }) {
  const [mine, theirs] = health;
  const struck = energy.strike.paid;
  const about = (unit) => ({ player: unit.player, unit: unit.unit });
  const hurt = (unit, whose, none) => [
    ['Had', String(unit.before)],
    ...(unit.blows.length ? unit.blows.map(({ type, damage }) => [
      `${whose} ${type}'s strike`, loss(damage), `its attack is ${damage}`])
      : [none]),
    ['Now', `${unit.after} of ${unit.most}`]];
  return [
    { ...about(mine), statistic: 'compute', title: 'Compute',
      lines: [
        ['Meter before', String(compute.before)],
        ['Thinking', gain(compute.ticks), 'the ticks it thought for'],
        ...(compute.charged ? [['Full', loss(compute.cap * compute.charged),
          `emptied, for ${compute.charged} energy`]] : []),
        ['Meter now', `${compute.after} of ${compute.cap}`]],
      note: `Your ${mine.type} reads its cards every turn, and that takes `
        + `ticks. Compute ${compute.compute} makes a meter of ${
          compute.compute} × ${compute.cap / compute.compute} = ${
          compute.cap}. Each time it fills, thinking costs 1 energy.` },
    { ...about(mine), statistic: 'energy', title: 'Energy spent',
      lines: [
        ['Held', String(energy.before)],
        ['Thinking', loss(energy.thinking), energy.thinking
          ? 'the meter filled' : 'the meter did not fill'],
        stepOf(energy, mine), strikeOf(energy),
        ['Left', String(energy.left)]],
      note: 'A unit that cannot pay for a step or a strike does not make it.' },
    { ...about(mine), statistic: 'energy', title: 'Energy back',
      value: energy.after,
      lines: [
        ['Left', String(energy.left)],
        ['End of turn', gain(energy.rest), `up to ${energy.rest_most}, every turn`],
        ['Now', `${energy.after} of ${energy.most}`]],
      note: `Every unit gets up to ${energy.rest_most} back at the end of `
        + 'every turn, and never holds more than it was built with.' },
    { ...about(mine), statistic: 'health', title: 'Your health',
      value: mine.after, full: mine.most,
      lines: hurt(mine, 'The'),
      note: 'A strike takes its attack off the health of what it hits. '
        + 'Only your flag gives health back, to units near it.' },
    { ...about(theirs), statistic: 'health', title: 'Their health',
      value: theirs.after, full: theirs.most,
      lines: hurt(theirs, 'Your', [`Your ${mine.type}'s strike`, '0',
                                   'it had no energy for it']),
      note: `${struck ? 'Both strike at the same moment. ' : ''}At 0 a unit `
        + 'is destroyed, and a flag it carries falls.' },
  ];
}

/** A bubble as a reader is told it. */
export function sayBubble({ title, lines, note }, at, of) {
  return `${title}, ${at + 1} of ${of}. ${lines.map(
    ([name, amount, why]) => `${name}: ${
      [amount, why].filter(Boolean).join(', ')}`)
    .join('. ')}. ${note}`;
}

/** Draw the bubble that is up. `onTo(at)` shows another, and `onDone` goes on
    with the fight. It is not seen until `placeBubble` has put it somewhere. */
export function renderBubble({ bubbles, at, square, other }, { onTo, onDone }) {
  const bubble = bubbles[at];
  const { statistic, title, lines, note, value, full, facts } = bubble;
  const last = at === bubbles.length - 1;
  const list = element('dl', { class: 'sum' });
  lines.forEach(([name, amount, why], index) => {
    list.append(element('div', {
      // what is no sum has no line it comes to
      class: index === lines.length - 1 && !facts ? 'comes-to' : null },
    element('dt', {}, name), element('dd', { class: 'why small' }, why || ''),
    element('dd', { class: 'amount' }, amount)));
  });
  const blocks = value === undefined ? null
    : drawInList(statistic, value, full);
  const made = element('div', { class: `speech-bubble explains ${statistic}`,
    role: 'group', 'aria-label': `${title}: ${times(bubbles.length, 'bubble')
    }, this is ${at + 1}` },
  element('div', { class: 'bubble-tail', 'aria-hidden': 'true' }),
  element('div', { class: 'bubble-body' },
    element('div', { class: 'bubble-head' }, statisticIcon(statistic),
      element('h2', {}, title), blocks,
      button('close', 'close', onDone, { class: 'bubble-close', 'data-focus': 'explain/away',
                            'aria-label': 'close, and go on with the fight' })),
    list, element('p', { class: 'note' }, note),
    element('p', { class: 'bubble-ways' },
      element('span', { class: 'muted' }, `${at + 1} of ${bubbles.length}`),
      at ? button('step-back', 'BACK', () => onTo(at - 1),
                  { 'data-focus': 'explain/back' }) : null,
      button(last ? 'play' : 'step-on', last ? 'GO ON' : 'NEXT', () => (last ? onDone()
        : onTo(at + 1)), { class: 'primary', 'data-focus': 'explain/next' }))));
  for (const [name, at_] of [['at', square], ['other', other]]) {
    if (at_) made.dataset[name] = `${at_.x},${at_.y}`;
  }
  return made;
}

const GAP = 12;

/**
 * Put the bubble beside the unit it is about: on whichever side there is room
 * and the other unit is not, and where there is none, on one that covers the
 * other. It may lie over whatever is between the board and the line beneath.
 */
export function placeBubble() {
  const bubble = document.querySelector('.speech-bubble.explains');
  if (!bubble) return;
  const main = bubble.parentElement;
  const all = main.getBoundingClientRect();
  const stage = main.querySelector('.stage').getBoundingClientRect();
  const floor = main.querySelector('.level-bar .line').getBoundingClientRect();
  const area = { left: stage.left, right: stage.right, top: stage.top,
                 bottom: Math.max(floor.top - 2, stage.bottom) };
  const find = (said) => {
    const [x, y] = (said || '').split(',');
    const node = said && main.querySelector(
      `.board .square[data-x="${x}"][data-y="${y}"]`);
    return node ? node.getBoundingClientRect() : null;
  };
  const unit = find(bubble.dataset.at);
  const other = find(bubble.dataset.other);
  const width = bubble.offsetWidth;
  const height = bubble.offsetHeight;
  const within = (value, low, high) => Math.max(low, Math.min(value, high));
  bubble.classList.remove('above', 'below', 'before', 'after', 'adrift');
  let side = 'adrift';
  let left = (area.left + area.right - width) / 2;
  let top = area.top;
  if (unit) {
    const across = within(unit.left + unit.width / 2 - width / 2,
                          area.left, area.right - width);
    const down = within(unit.top + unit.height / 2 - height / 2,
                        area.top, area.bottom - height);
    const places = [
      { side: 'above', left: across, top: unit.top - GAP - height },
      { side: 'below', left: across, top: unit.bottom + GAP },
      { side: 'after', left: unit.right + GAP, top: down },
      { side: 'before', left: unit.left - GAP - width, top: down }];
    const fits = places.filter((place) => place.left >= area.left - 1
      && place.top >= area.top - 1 && place.left + width <= area.right + 1
      && place.top + height <= area.bottom + 1);
    const covers = (place) => other && place.left < other.right
      && place.left + width > other.left && place.top < other.bottom
      && place.top + height > other.top;
    // with room nowhere it is on the side with more, and as far as it can be
    const roomier = unit.top - area.top > area.bottom - unit.bottom ? 0 : 1;
    const chosen = fits.find((place) => !covers(place)) || fits[0]
      || { ...places[roomier], top: within(places[roomier].top, area.top,
                                           area.bottom - height) };
    ({ side, left, top } = chosen);
    bubble.style.setProperty('--tail', side === 'above' || side === 'below'
      ? `${unit.left + unit.width / 2 - left}px`
      : `${unit.top + unit.height / 2 - top}px`);
  }
  bubble.style.left = `${left - all.left}px`;
  bubble.style.top = `${top - all.top}px`;
  bubble.classList.add(side, 'placed');
}

// after the window's own change has been laid out
window.addEventListener('resize', () => {
  window.requestAnimationFrame(() => window.requestAnimationFrame(placeBubble));
});
