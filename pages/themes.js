// The themes of the music: the works of `works.js` as they are played, and
// which of them each level has. Every level has its own, and the works that are
// no level's are heard with the rest where there is none, in the shuffle.

import { WORKS } from './works.js';

export const STEPS = 16;
export const BARS = 16;

const NAMES = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const SIGNS = { '#': 1, b: -1, '': 0 };

/** A note's number from its name, 69 being A4. */
export function numberOf(name) {
  const [, letter, sign, octave] = /^([A-G])([#b]?)(\d)$/.exec(name);
  return NAMES[letter] + SIGNS[sign] + 12 * (Number(octave) + 1);
}

/** A chord's lowest note and its three, as places in an octave. */
export function chordOf(name) {
  const [, letter, sign, minor] = /^([A-G])([#b]?)(m?)$/.exec(name);
  const root = (NAMES[letter] + SIGNS[sign] + 12) % 12;
  return { root, tones: [root, (root + (minor ? 3 : 4)) % 12,
                         (root + 7) % 12] };
}

/** The lines of a lead as what begins on each step: `{note, length}` or null. */
export function read(lead) {
  const steps = [];
  let held = null;
  for (const mark of lead.join(' ').trim().split(/\s+/)) {
    if (mark === '-') {
      if (held) held.length += 1;
      steps.push(null);
    } else {
      held = mark === '.' ? null : { note: numberOf(mark), length: 1 };
      steps.push(held);
    }
  }
  return steps;
}

export const THEMES = WORKS.map((theme) => ({
  ...theme,
  begins: read(theme.lead),
  // the chord on each half of each bar
  harmony: theme.chords.flatMap((each) => {
    const [first, second = first] = each.split(' ').map(chordOf);
    return [first, second];
  }),
}));

const BY_KEY = new Map(THEMES.map((theme) => [theme.key, theme]));

/** Which theme each level has, by the key the campaign gives the level. */
export const LEVELS = {
  // Basics
  'basics-1': 'ode-to-joy',
  'basics-2': 'eine-kleine-nachtmusik',
  'basics-3': 'canon-in-d',
  'basics-4': 'surprise-symphony',
  'basics-5': 'carmen',
  'basics-6': 'can-can',
  'basics-7': 'new-world-largo',
  'basics-8': 'hallelujah-chorus',
  // Workshop
  1: 'spring',
  2: 'toccata-and-fugue',
  3: 'swan-lake',
  4: 'hungarian-dance-no-5',
  5: 'rondo-alla-turca',
  6: 'hall-of-the-mountain-king',
  7: 'william-tell',
  8: 'symphony-no-5',
  // Command
  'command-1': 'stars-and-stripes',
  'command-2': 'soldiers-march',
  'command-3': 'dies-irae',
  'command-4': 'bridal-chorus',
  'command-5': 'wedding-march',
  'command-6': 'funeral-march',
  'command-7': 'marche-militaire',
  'command-8': 'new-world-finale',
  // Freeplay
  'doctrine-advance': 'violin-concerto-in-a-minor',
  'doctrine-bulwark': 'winter',
  'doctrine-garrison': 'les-sauvages',
  'doctrine-runners': 'pathetique-rondo',
  'doctrine-heavies': 'symphony-no-40',
  'doctrine-fugitive': 'march-of-the-trolls',
  'doctrine-lancers': 'la-rejouissance',
  'doctrine-executioner': 'cold-song',
  'freeplay-9': 'happy-farmer',
  'freeplay-10': 'great-gate-of-kiev',
  'freeplay-11': 'pavane',
  'freeplay-12': 'american-quartet',
  'freeplay-13': 'revolutionary-etude',
  'freeplay-14': 'flight-of-the-bumblebee',
  'freeplay-15': 'thunder-and-lightning',
  'freeplay-16': 'prelude-in-c-sharp-minor',
  // Hacker
  'hacker-1': 'prelude-in-c',
  'hacker-2': 'clementi-sonatina',
  'hacker-3': 'facile-sonata',
  'hacker-4': 'moment-musical',
  'hacker-5': 'kuhlau-sonatina',
  'hacker-6': 'arabesque',
  'hacker-7': 'gnossienne',
  'hacker-8': 'caprice-no-24',
};

/** The theme of a level, or the one with a key itself; null for neither. */
export const themeOf = (key) => BY_KEY.get(
  Object.hasOwn(LEVELS, key) ? LEVELS[key] : key) || null;

/**
 * The themes in an order left to chance: answers a function that deals one.
 *
 * All of them are dealt before any is again. `heard` is the one that was
 * playing, whoever chose it, and is never dealt to follow itself.
 */
export function shuffle(random = Math.random) {
  let bag = [];
  const fill = () => {
    bag = THEMES.slice();
    for (let at = bag.length - 1; at > 0; at -= 1) {
      const other = Math.floor(random() * (at + 1));
      [bag[at], bag[other]] = [bag[other], bag[at]];
    }
  };
  return (heard = null) => {
    // the last of them was heard just now, on a level: that was its turn
    if (!bag.length || (bag.length === 1 && bag[0] === heard)) fill();
    if (bag[0] === heard) bag.push(bag.shift());
    return bag.shift();
  };
}
