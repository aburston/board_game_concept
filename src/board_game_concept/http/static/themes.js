// The eight themes of the music: one work of a great composer for each level
// of a chapter, and the same eight again for those past the eighth.
//
// They are written out here as somebody who reads music would check them
// against a score, all set in A minor or C major, as the sounds of `sounds.js`
// are. A theme is sixteen bars of sixteen steps, four to a beat, and its second
// eight are never its first again.
//
// `lead` has a bar to a line: a note begins where it is named, goes on over
// each `-` and is silent at each `.`. `chords` are those under each bar, a
// second one coming in halfway. `pickup` is how many steps of the last bar are
// played before the first, so that a tune with an upbeat begins with it.
//
// `bass`, `hat` and `clap` are the piece's own rhythm in a bar: `x` is a stroke
// and `o` one an octave up. The kick is on every beat whatever the piece, since
// the units move to it. `strays` are the notes outside the key that the piece
// itself has.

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

const WRITTEN = [
  {
    level: 1, composer: 'Vivaldi', work: 'Spring, from The Four Seasons',
    pickup: 4, strays: [],
    lead: [
      'E5 - E5 - E5 - D5 C5 G5 - - - - - G5 F5',
      'E5 - E5 - E5 - D5 C5 G5 - - - - - G5 F5',
      'E5 - F5 G5 F5 - E5 - D5 - - - - - C5 -',
      'E4 - E4 - E4 - D4 C4 G4 - - - - - G4 F4',
      'E4 - E4 - E4 - D4 C4 G4 - - - - - G4 F4',
      'E4 - F4 G4 F4 - E4 - D4 - - - - - C5 -',
      'G5 - F5 E5 F5 - G5 - A5 - G5 - - - C5 -',
      'G5 - F5 E5 F5 - G5 - A5 - G5 - - - C5 -',
      'A5 - G5 - F5 - E5 - D5 - - - C5 - C5 -',
      'G4 - F4 E4 F4 - G4 - A4 - G4 - - - C4 -',
      'G4 - F4 E4 F4 - G4 - A4 - G4 - - - C4 -',
      'A4 - G4 - F4 - E4 - D4 - - - C4 - C5 -',
      'E5 - E5 - E5 - D5 C5 G5 - - - - - G5 F5',
      'E5 - F5 G5 F5 - E5 - D5 - - - - - C5 -',
      'A5 - G5 - F5 - E5 - D5 - - - G4 - - -',
      'C5 - - - - - - - . . . . . . C5 -',
    ],
    chords: ['C', 'C', 'C G', 'C', 'C', 'C G', 'C F', 'C F', 'F G',
             'C F', 'C F', 'F G', 'C', 'C G', 'F G', 'C'],
    bass: '..x...x...x...x.', hat: '..x...x...x...x.', clap: '....x.......x...',
  },
  {
    level: 2, composer: 'Bach', work: 'Toccata and Fugue in D minor',
    pickup: 0, strays: ['G#', 'C#', 'F#'],
    // the flourishes that open the toccata, and then the fugue's subject
    lead: [
      'E5 D5 E5 - - - - - . . D5 C5 B4 A4 G#4 -',
      'A4 - - - - - - - . . . . . . . .',
      'E4 D4 E4 - - - - - . . B3 - C4 - G#3 -',
      'A3 - - - - - - - . . . . . . . .',
      'E4 D4 E4 - - - - - . . D4 C4 B3 A3 G#3 -',
      'A3 - - - - - - - . . . . . . . .',
      'G#3 - B3 - D4 - F4 - G#4 - B4 - D5 - - -',
      'D5 - - - C#5 - - - - - - - . . . .',
      '. E5 D5 E5 C5 E5 B4 E5 A4 E5 G#4 E5 A4 E5 B4 E5',
      'C5 E5 E4 E5 F#4 E5 G#4 E5 A4 E5 G#4 E5 A4 E5 B4 E5',
      'C5 E5 B4 E5 A4 E5 G4 E5 F4 E5 G4 E5 A4 D5 F4 D5',
      'B4 D5 A4 D5 G4 D5 F4 D5 E4 D5 F4 D5 G4 C5 E4 C5',
      'A4 C5 G4 C5 F4 C5 E4 C5 D4 C5 E4 C5 F4 B4 D4 B4',
      'G#4 B4 F4 B4 E4 B4 D4 B4 C4 B4 D4 B4 E4 A4 C4 A4',
      'E5 D5 C5 B4 A4 G4 F4 E4 D4 - F4 - E4 - G#4 -',
      'A4 - - - - - - - - - - - . . . .',
    ],
    chords: ['Am E', 'Am', 'Am E', 'Am', 'Am E', 'Am', 'E', 'A', 'Am', 'Am',
             'Am Dm', 'G C', 'F Dm', 'E Am', 'Am E', 'Am'],
    bass: '..xx..xx..xx..xo', hat: '..x...x...x...xx', clap: '....x.......x...',
  },
  {
    level: 3, composer: 'Tchaikovsky', work: 'Swan Lake',
    pickup: 0, strays: ['G#'],
    lead: [
      'E5 - - - - - - - A4 - B4 - C5 - D5 -',
      'E5 - - - - - C5 - E5 - - - - - C5 -',
      'E5 - - - - - A4 - C5 - A4 - F4 - C5 -',
      'A4 - - - - - - - . . D5 - C5 - B4 -',
      'E5 - - - - - - - A4 - B4 - C5 - D5 -',
      'E5 - - - - - C5 - E5 - - - - - C5 -',
      'E5 - - - - - A4 - C5 - A4 - F4 - C5 -',
      'A4 - - - - - - - - - - - . . . .',
      // the same an octave down, with an answer over its long notes
      'E4 - - - A5 - E5 - A4 - B4 - C5 - D5 -',
      'E4 - - - C5 - C4 - E4 - - - A5 - C4 -',
      'E4 - - - C5 - A3 - C4 - A3 - F4 - C4 -',
      'A3 - - - E5 - C5 - A4 - D4 - C4 - B3 -',
      'E4 - - - A5 - E5 - A4 - B4 - C5 - D5 -',
      'E4 - - - C5 - C4 - E4 - - - A5 - C4 -',
      'F4 - A4 - C5 - F5 - E5 - D5 - B4 - G#4 -',
      'A4 - - - - - - - - - - - . . . .',
    ],
    chords: ['Am', 'Am', 'Am F', 'Dm Am', 'Am', 'Am', 'Am F', 'Am', 'Am',
             'Am', 'Am F', 'Dm Am', 'Am', 'Am', 'F E', 'Am'],
    bass: '.xox.xox.xox.xox', hat: '..x...x...x...x.', clap: '............x...',
  },
  {
    level: 4, composer: 'Brahms', work: 'Hungarian Dance No. 5',
    pickup: 0, strays: ['G#'],
    lead: [
      'E4 - - - - - A4 - C5 - - - - - A4 -',
      'G#4 - - - - - A4 - B4 - - - - - - -',
      'D5 - - E5 D5 - C5 - C5 - - D5 C5 - B4 -',
      'B4 - A4 - G#4 - B4 - A4 - - - . . . .',
      'E4 - - - - - A4 - C5 - - - - - A4 -',
      'G#4 - - - - - A4 - B4 - - - - - - -',
      'D5 - - E5 D5 - C5 - C5 - - D5 C5 - B4 -',
      'E5 - D5 - B4 - G#4 - A4 - . . A4 - . .',
      'E5 - - - - - A5 - C6 - - - - - A5 -',
      'G#5 - - - - - A5 - B5 - - - - - - -',
      'D5 - F5 - A5 - F5 - C5 - E5 - A5 - E5 -',
      'B4 - D5 - G#4 - B4 - A4 - . . A4 - . .',
      'E5 . E5 E5 A5 . A5 A5 C6 . C6 C6 A5 . A5 A5',
      'G#5 . G#5 G#5 A5 . A5 A5 B5 - - - - - - -',
      'D5 - - E5 D5 - C5 - C5 - - D5 C5 - B4 -',
      'B4 - A4 - G#4 - B4 - A4 - . . A3 - . .',
    ],
    chords: ['Am', 'E', 'Dm Am', 'E Am', 'Am', 'E', 'Dm Am', 'E Am', 'Am',
             'E', 'Dm Am', 'E Am', 'Am', 'E', 'Dm Am', 'E Am'],
    bass: '..x...x...x...x.', hat: '..xx..x...xx..x.', clap: '....x.......x.x.',
  },
  {
    level: 5, composer: 'Mozart', work: 'Rondo alla Turca',
    pickup: 4, strays: ['G#', 'D#', 'F#', 'C#'],
    lead: [
      'C5 - . . D5 C5 B4 C5 E5 - . . F5 E5 D#5 E5',
      'B5 A5 G#5 A5 B5 A5 G#5 A5 C6 - - - A5 - C6 -',
      'B5 - A5 - G5 - A5 - B5 - A5 - G5 - A5 -',
      'B5 - A5 - G5 - F#5 - E5 - - - E5 - F5 -',
      'G5 - G5 - A5 G5 F5 E5 D5 - - - E5 - F5 -',
      'G5 - G5 - A5 G5 F5 E5 D5 - - - C5 - D5 -',
      'E5 - E5 - F5 E5 D5 C5 B4 - - - C5 - D5 -',
      'E5 - E5 - F5 E5 D5 C5 B4 - - - B4 A4 G#4 A4',
      'C5 - . . D5 C5 B4 C5 E5 - . . F5 E5 D#5 E5',
      'B5 A5 G#5 A5 B5 A5 G#5 A5 C6 - - - A5 - B5 -',
      'C6 - B5 - A5 - G#5 - A5 - E5 - F5 - D5 -',
      'C5 - - - B4 - - A4 A4 - - - A5 - B5 -',
      // the janissaries' march, in A major
      'C#6 - - - A5 - B5 - C#6 - B5 - A5 - G#5 -',
      'F#5 - G#5 - A5 - B5 - G#5 - E5 - A5 - B5 -',
      'C#6 - - - A5 - B5 - C#6 - B5 - A5 - G#5 -',
      'F#5 - B5 - G#5 - E5 - A5 - - - B4 A4 G#4 A4',
    ],
    chords: ['Am', 'Am', 'Em', 'B Em', 'C G', 'C G', 'Am E', 'Am E', 'Am',
             'Am F', 'Am Dm', 'E Am', 'A', 'D E', 'A', 'E A'],
    bass: '..x...x...x...x.', hat: 'x.xxx.x.x.xxx.x.', clap: '....x.......x...',
  },
  {
    level: 6, composer: 'Grieg', work: 'In the Hall of the Mountain King',
    pickup: 0, strays: ['D#', 'A#', 'F#', 'G#'],
    lead: [
      'A3 - B3 - C4 - D4 - E4 - C4 - E4 - . .',
      'D#4 - B3 - D#4 - . . D4 - Bb3 - D4 - . .',
      'A3 - B3 - C4 - D4 - E4 - C4 - E4 - A4 -',
      'G4 - E4 - C4 - E4 - G4 - - - - - . .',
      'E4 - F#4 - G#4 - A4 - B4 - G#4 - B4 - . .',
      'C5 - G#4 - C5 - . . B4 - G#4 - B4 - . .',
      'E4 - F#4 - G#4 - A4 - B4 - G#4 - B4 - . .',
      'C5 - G#4 - C5 - . . B4 - - - - - . .',
      'A4 - B4 - C5 - D5 - E5 - C5 - E5 - . .',
      'D#5 - B4 - D#5 - . . D5 - Bb4 - D5 - . .',
      'A4 - B4 - C5 - D5 - E5 - C5 - E5 - A5 -',
      'G5 - E5 - C5 - E5 - G5 - - - - - . .',
      'E5 - F#5 - G#5 - A5 - B5 - G#5 - B5 - . .',
      'C6 - G#5 - C6 - . . B5 - G#5 - B5 - . .',
      'E5 - F#5 - G#5 - A5 - B5 - G#5 - B5 - . .',
      'C6 - G#5 - C6 - . . B5 - - - - - . .',
    ],
    chords: ['Am', 'B Bb', 'Am', 'C', 'E', 'E', 'E', 'E', 'Am', 'B Bb', 'Am',
             'C', 'E', 'E', 'E', 'E'],
    bass: 'x...o...x...o...', hat: '......x.......x.', clap: '....x.......x...',
  },
  {
    level: 7, composer: 'Rossini', work: 'William Tell overture, the finale',
    pickup: 4, strays: ['G#'],
    lead: [
      'G4 . G4 G4 G4 . G4 G4 G4 . C5 . D5 . E5 .',
      'G4 . G4 G4 G4 . G4 G4 C5 . E5 E5 D5 . B4 .',
      'G4 . G4 G4 G4 . G4 G4 G4 . C5 . D5 . E5 .',
      'C5 E5 G5 - - F5 E5 D5 C5 . E5 . C5 . G4 G4',
      'G4 . G4 G4 G4 . G4 G4 G4 . C5 . D5 . E5 .',
      'G4 . G4 G4 G4 . G4 G4 C5 . E5 E5 D5 . B4 .',
      'G4 . G4 G4 G4 . G4 G4 G4 . C5 . D5 . E5 .',
      'C5 E5 G5 - - F5 E5 D5 C5 . E5 . C5 . E5 E5',
      // the gallop taken into the minor and home again
      'E5 . E5 E5 E5 . E5 E5 E5 . A4 . B4 . C5 .',
      'E5 . E5 E5 E5 . E5 E5 A4 . C5 C5 B4 . G#4 .',
      'E5 . E5 E5 E5 . E5 E5 E5 . A4 . B4 . C5 .',
      'A4 C5 E5 - - D5 C5 B4 A4 . C5 . A4 . G5 G5',
      'G5 . G5 G5 G5 . G5 G5 G5 . C5 . D5 . E5 .',
      'G5 . G5 G5 G5 . G5 G5 C5 . E5 E5 D5 . B4 .',
      'G4 . G4 G4 G4 . G4 G4 G4 . C5 . D5 . E5 .',
      'C5 E5 G5 - - F5 E5 D5 C5 . C5 . . . G4 G4',
    ],
    chords: ['C', 'C G', 'C', 'G C', 'C', 'C G', 'C', 'G C', 'Am', 'Am E',
             'Am', 'E Am', 'C', 'C G', 'C', 'G C'],
    bass: '..xx..xx..xx..xx', hat: '..xx..xx..xx..xx', clap: '....x.......x...',
  },
  {
    level: 8, composer: 'Beethoven', work: 'Symphony No. 5',
    pickup: 0, strays: ['G#', 'C#', 'A#'],
    // an eighth of the score to a step, or it would be at half its speed
    lead: [
      '. E4 E4 E4 C4 - - - - - - - . D4 D4 D4',
      'B3 - - - - - - - . E4 E4 E4 C4 F4 F4 F4',
      'E4 C5 C5 C5 A4 - - - - - - - . E4 E4 E4',
      'B3 F4 F4 F4 E4 D5 D5 D5 B4 - - - - E5 E5 D5',
      'C5 - - - B4 E5 E5 D5 C5 - - - B4 E5 E5 D5',
      'C5 - . . A4 - . . E5 - - - - - - -',
      '. F4 F4 F4 D4 - - - - - - - . F4 F4 F4',
      'D4 - - - - - - - - - - - C4 E4 A4 A4',
      'A4 - - - G#4 G#4 G#4 B4 B4 - - - A4 A4 A4 C5',
      'C5 B4 B4 D5 D5 C#5 C#5 E5 E5 D5 D5 F5 F5 E5 E5 G5',
      'G5 F5 F5 A5 A5 G#5 G#5 B5 A5 C6 C6 C6 A5 E5 E5 E5',
      'C5 A4 E4 E4 C4 A3 A3 A3 G#3 D6 B5 B5 G#5 E5 D5 D5',
      'B4 G#4 E4 D4 B3 G#3 A3 A3 A3 - - - . . . .',
      // the horns' call, and the second subject that answers it
      '. G4 G4 G4 C5 - - - D5 - - - G4 - - -',
      'G4 - C5 - B4 - C5 - D5 - A4 - A4 - G4 -',
      'G4 - A4 - Bb4 - A4 - G4 - A4 - G4 - F4 -',
    ],
    chords: ['Am', 'E Am', 'Am', 'E', 'Am', 'Am E', 'Dm', 'Dm Am', 'Am E',
             'E Dm', 'Dm Am', 'Am E', 'E Am', 'C G', 'C', 'C F'],
    bass: '.xxx.xxx.xxx.xxx', hat: '..x...x...x...x.', clap: '....x.......x...',
  },
];

/** The themes in the order of the levels, with what begins on each step. */
export const THEMES = WRITTEN.map((theme) => ({
  ...theme,
  begins: read(theme.lead),
  // the chord on each half of each bar
  harmony: theme.chords.flatMap((each) => {
    const [first, second = first] = each.split(' ').map(chordOf);
    return [first, second];
  }),
}));

/** The theme of a level by its number. Past the last they go round again. */
export const themeOf = (level) => THEMES[(level - 1) % THEMES.length];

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
