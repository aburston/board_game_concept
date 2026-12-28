// The pictures: every sprite, the digits a unit is numbered with, the icons
// of the four statistics, and the letters headings are drawn in.
//
// Each is rows of characters, a character to a pixel and `.` for none, so a
// picture can be read and changed where it is written. There is no image to
// load and nothing is built: a picture becomes one SVG path for each of its
// colours, with runs of pixels joined, because a rectangle a pixel would be
// thousands of elements and would show hairlines between them when scaled.
//
// The names are the domain's (`domain/sprites.py`), and a test holds the two
// lists to one another. All of it was drawn for this game.

const NS = 'http://www.w3.org/2000/svg';

export const SPRITE_WIDTH = 12;
export const SPRITE_HEIGHT = 8;

/** A sprite: its colours, its first frame, and the rows its second changes. */
function sprite(colours, rows, changes) {
  return {
    colours,
    frames: [rows, rows.map((row, index) => changes[index] || row)],
  };
}

// In a palette, `a` is the body, `b` what is picked out on it, `c` its
// shadow, and `d` a fourth where there is one. No palette uses a player's
// colour: whose a unit is is said by the frame round it and nothing else
export const SPRITES = {
  // bricks, with a light that crosses them
  wall: sprite({ a: '#a9b5cf', b: '#63739a', c: '#dfe6f5' }, [
    'aaabaaaabaaa',
    'aaabaaaabaaa',
    'bbbbbbbbbbbb',
    'abaaaabaaaab',
    'abaaaabaaaab',
    'bbbbbbbbbbbb',
    'aaabaaaabaaa',
    'aaabaaaabaaa',
  ], { 0: 'cccbaaaabaaa', 3: 'abaaaabccccb', 6: 'aaabccccbaaa' }),
  // a probe on three thin legs, its dish turning
  scout: sprite({ a: '#28c4f5', b: '#eefcff', c: '#0b3f6e' }, [
    '.....bb.....',
    '.....aa.....',
    '....aaaa....',
    '..aaaaaaaa..',
    '.aaccaaccaa.',
    '..aaaaaaaa..',
    '...b.bb.b...',
    '..b..bb..b..',
  ], { 0: '....b..b....', 6: '....bbbb....', 7: '...b.bb.b...' }),
  // a helmeted foot soldier, marching
  pawn: sprite({ a: '#ffcf96', b: '#3f82ff', c: '#8a4b20' }, [
    '....bbbb....',
    '...bbbbbb...',
    '...acaaca...',
    '....aaaa....',
    '..bbbbbbbb..',
    '..a.bbbb.a..',
    '....b..b....',
    '...cc..cc...',
  ], { 5: '...abbbba...', 6: '....bbbb....', 7: '....cccc....' }),
  // low and long, a crest streaming behind it
  runner: sprite({ a: '#ff8a2b', b: '#ffd84a', c: '#4a1f05' }, [
    '.........bb.',
    '..aaa..bbb..',
    '.aacaaaabb..',
    'aaaaaaaaaab.',
    '.aaaaaaaaaaa',
    '...aaaaaaa..',
    '..bb....bb..',
    '.bb......bb.',
  ], { 0: '..........bb', 1: '..aaa...bbb.', 6: '...bb..bb...', 7: '....bbbb....' }),
  // a broad soldier behind two shields
  line: sprite({ a: '#4b74f0', b: '#d4deff', c: '#ffb13d' }, [
    '....aaaa....',
    '...acccca...',
    '...aaaaaa...',
    'bb.aaaaaa.bb',
    'bbbbaaaabbbb',
    'bb.aaaaaa.bb',
    'bb.aa..aa.bb',
    '..bbb..bbb..',
  ], { 1: '...aaccaa...', 6: 'bb..aaaa..bb', 7: '...bbbbbb...' }),
  // all point: a rider that is mostly the lance it carries
  lance: sprite({ a: '#a974ff', b: '#ffffff', c: '#ff7043' }, [
    '.....bb.....',
    '.....bb.....',
    '....bbbb....',
    '.....bb.....',
    '.a..aaaa..a.',
    '..aaaccaaa..',
    '....aaaa....',
    '.....cc.....',
  ], { 4: '....aaaa....', 5: '.aaaaccaaaa.', 6: '.a..aaaa..a.', 7: '....cccc....' }),
  // a tower with a gate and lit windows
  keep: sprite({ a: '#c98f34', b: '#ffe08a', c: '#4d2b06' }, [
    'aa.aa..aa.aa',
    'aaaaaaaaaaaa',
    '.aaaaaaaaaa.',
    '.aabbaabbaa.',
    '.aaaaaaaaaa.',
    '.aaaaccaaaa.',
    'aaaaccccaaaa',
    'aaaaccccaaaa',
  ], { 3: '.aaccaaccaa.', 5: '.aaaabbaaaa.', 6: 'aaaabccbaaaa' }),
  // a great domed walker
  heavy: sprite({ a: '#17b3a0', b: '#b5fff1', c: '#0a4f49' }, [
    '...bbbbbb...',
    '.aaaaaaaaaa.',
    'aaccaaaaccaa',
    'aaccaaaaccaa',
    'aaaaaaaaaaaa',
    'aabbaabbaabb',
    '.aaaaaaaaaa.',
    'aaa..aa..aaa',
  ], { 5: 'bbaabbaabbaa', 7: '.aaa.aa.aaa.' }),

  // --- and the ones for the types a player designs

  // a winged ship: the general one
  fighter: sprite({ a: '#ff5252', b: '#f6f0e4', c: '#5b86c4' }, [
    '.....bb.....',
    '....bccb....',
    '....bccb....',
    '.a..bbbb..a.',
    'aa.abbbba.aa',
    'aaaabbbbaaaa',
    'aaa.abba.aaa',
    'a....aa....a',
  ], { 7: 'a...c..c...a' }),
  crab: sprite({ a: '#ff6b4a', b: '#ffc2a1', c: '#ffffff' }, [
    'aa........aa',
    'a.a......a.a',
    '.aa.c..c.aa.',
    '..aaaaaaaa..',
    '.aaabbbbaaa.',
    '..aaaaaaaa..',
    '.a.a.aa.a.a.',
    'a.a......a.a',
  ], { 0: '.aa......aa.', 1: '.a.a....a.a.', 7: '.a.a....a.a.' }),
  squid: sprite({ a: '#c04dff', b: '#f7d9ff', c: '#3e0a57' }, [
    '.....aa.....',
    '....aaaa....',
    '...aaaaaa...',
    '...abaaba...',
    '...acaaca...',
    '...aaaaaa...',
    '..a.a..a.a..',
    '.a.a....a.a.',
  ], { 6: '...aa..aa...', 7: '..a..aa..a..' }),
  saucer: sprite({ a: '#b7c0cc', b: '#5ef0e0', c: '#ffcf33' }, [
    '............',
    '....bbbb....',
    '...bbbbbb...',
    '.aaaaaaaaaa.',
    'aacaacaacaaa',
    '.aaaaaaaaaa.',
    '...aa..aa...',
    '............',
  ], { 4: 'acaacaacaaca', 6: '..aa....aa..' }),
  beetle: sprite({ a: '#9bbf30', b: '#f4ffb8', c: '#5f7d14' }, [
    '..c......c..',
    '...cccccc...',
    'c.aaaccaaa.c',
    '.cabaccabac.',
    '..aaaccaaa..',
    'ccabaccabacc',
    '..aaaccaaa..',
    'c..aaccaa..c',
  ], { 0: '...c....c...', 2: '..aaaccaaa..', 3: 'ccabaccabacc', 5: '.cabaccabac.', 7: '.c.aaccaa.c.' }),
  moth: sprite({ a: '#e8b8ff', b: '#8f6bd6', c: '#fff3c4' }, [
    '...c....c...',
    'aa..c..c..aa',
    'aaaa.bb.aaaa',
    'acaaabbaaaca',
    'aaaaabbaaaaa',
    '..aaabbaaa..',
    '.aca.bb.aca.',
    '.aa..bb..aa.',
  ], { 1: '....c..c....', 2: '.aaa.bb.aaa.', 3: '.acaabbaaca.', 4: '.aaaabbaaaa.', 6: '..ac.bb.ca..', 7: '.....bb.....' }),
  tank: sprite({ a: '#7f9a5a', b: '#d9d2a6', c: '#3a4a26' }, [
    '.....bb.....',
    '.....bb.....',
    'ccc.aaaa.ccc',
    'bbbaaaaaabbb',
    'cccaabbaaccc',
    'bbbaabbaabbb',
    'cccaaaaaaccc',
    'bbb......bbb',
  ], { 2: 'bbb.aaaa.bbb', 3: 'cccaaaaaaccc', 4: 'bbbaabbaabbb', 5: 'cccaabbaaccc', 6: 'bbbaaaaaabbb', 7: 'ccc......ccc' }),
  // a hooded wraith, trailing off to one side and then the other
  ghost: sprite({ a: '#cfd8ff', b: '#7f8cff', c: '#1c2270' }, [
    '.....aaa....',
    '....abbba...',
    '...abcbcba..',
    '...abbbbba..',
    '..aaabbbaaa.',
    '.aa.aaaaa.aa',
    '...aaaaa....',
    '..aaa.......',
  ], { 5: '..aaaaaaaaa.', 6: '....aaaaa...', 7: '.......aaa..' }),
};

// what a unit is drawn as if a page older than the server is sent a name it
// has no picture for
const GENERAL = 'fighter';

export const DIGITS = {
  0: ['###', '#.#', '#.#', '#.#', '###'],
  1: ['.#.', '##.', '.#.', '.#.', '###'],
  2: ['##.', '..#', '.#.', '#..', '###'],
  3: ['##.', '..#', '.#.', '..#', '##.'],
  4: ['#.#', '#.#', '###', '..#', '..#'],
  5: ['###', '#..', '##.', '..#', '##.'],
  6: ['.##', '#..', '###', '#.#', '###'],
  7: ['###', '..#', '.#.', '.#.', '.#.'],
  8: ['###', '#.#', '###', '#.#', '###'],
  9: ['###', '#.#', '###', '..#', '##.'],
};

// the four statistics: a sword, a heart, a bolt and a chip. The word each
// stands for goes with it wherever it is drawn
export const STATISTICS = {
  attack: { word: 'Attack', rows: [
    '......##', '.....##.', '....##..', '#..##...',
    '####....', '.##.....', '####....', '#..#....'] },
  health: { word: 'Health', rows: [
    '.##..##.', '########', '########', '########',
    '.######.', '..####..', '...##...', '........'] },
  energy: { word: 'Energy', rows: [
    '....##..', '...##...', '..##....', '.######.',
    '....##..', '...##...', '..##....', '..#.....'] },
  compute: { word: 'Compute', rows: [
    '.#.##.#.', '########', '.#....#.', '##.##.##',
    '##.##.##', '.#....#.', '########', '.#.##.#.'] },
};

// what is drawn on a square that is not a unit: a player's flag, blades where
// units fought and lived, and a skull where one fell
export const MARKS = {
  flag: ['##..', '####', '####', '##..', '#...', '#...'],
  blades: ['#.....#', '##...##', '.##.##.', '..###..',
           '.##.##.', '#.#.#.#', '.#...#.'],
  skull: ['.#####.', '#######', '#..#..#', '#..#..#',
          '###.###', '.#####.', '.#.#.#.'],
  star: ['....##....', '....##....', '...####...', '##########',
         '.########.', '..######..', '..######..', '.###..###.',
         '.##....##.', '..........'],
  hollowStar: ['....##....', '....##....', '...#..#...', '####..####',
               '.#......#.', '..#....#..', '..#....#..', '.#..##..#.',
               '.###..###.', '..........'],
  gear: ['....##....', '.#.####.#.', '.########.', '..##..##..',
         '###....###', '###....###', '..##..##..', '.########.',
         '.#.####.#.', '....##....'],
  speakerOff: ['....#......', '...##......', '.####.#...#', '#####..#.#.',
               '#####...#..', '#####..#.#.', '.####.#...#', '...##......',
               '....#......'],
  lock: ['...####...', '..#....#..', '..#....#..', '.########.',
         '.########.', '.###..###.', '.###..###.', '.########.',
         '.########.', '..........'],
};

// the rules' pictures: one for every condition and every action, but for the
// moves that go even onto a unit's own, which are drawn as the move they are
// the twin of with a mark beside it. Each character names a colour: `#` ink,
// `m` a player's own, `e` the enemy's, `h` health, `y` energy and `o` the
// accent. A flag of one's own is solid and an enemy's hollow, and no two are
// the same shape, so none is told from another by colour alone
const INKS = { '#': 'ink', m: 'own', e: 'enemy', h: 'health', y: 'energy',
               o: 'accent' };

export const ICONS = {
  always: [
    '............', '............', '............',
    '.###....###.', '#...#..#...#', '#....##....#',
    '#....##....#', '#...#..#...#', '.###....###.',
    '............', '............', '............'],
  energy_below: [
    '.....yy.....', '....yy......', '...yy.......',
    '..yyyyy.....', '....yy......', '...yy....#..',
    '..yy.....#..', '..y......#..', '.......#####',
    '........###.', '.........#..', '............'],
  health_below: [
    '.hh..hh.....', 'hhhhhhhh....', 'hhhhhhhh....',
    'hhhhhhhh....', '.hhhhhh.....', '..hhhh...#..',
    '...hh....#..', '.........#..', '.......#####',
    '........###.', '.........#..', '............'],
  carry_flag: [
    '.......mm...', '.......mmmm.', '.......mmmm.',
    '.##....mm...', '####...m....', '####...m....',
    '.##....m....', '########....', '####...m....',
    '####........', '#..#........', '#..#........'],
  fought: [
    '##........##', '###......###', '.###....###.',
    '..###..###..', '...######...', '....####....',
    '....####....', '.#.######.#.', '..###..###..',
    '..###..###..', '.##.#..#.##.', '##........##'],
  friend_ahead: [
    '.....mm.....', '....mmmm....', '.....mm.....',
    '...mmmmmm...', '....mmmm....', '....m..m....',
    '............', '.....##.....', '....####....',
    '.....##.....', '...######...', '....#..#....'],
  number_of_type: [
    '............', '...##..##...', '...##..##...',
    '.##########.', '.##########.', '..##..##....',
    '..##..##....', '##########..', '##########..',
    '.##..##.....', '.##..##.....', '............'],
  no_enemy_flag: [
    '.eee........', '.e..ee......', '.e....e.....',
    '.e..ee......', '.eee........', '.e.....#...#',
    '.e.....##.##', '.e......###.', '.e.......#..',
    '.e......###.', '.......##.##', '.......#...#'],
  nothing_unknown: [
    '.oooo.......', 'oo..oo......', '....oo......',
    '...oo.......', '..oo........', '.......#...#',
    '..oo...##.##', '..oo....###.', '.........#..',
    '........###.', '.......##.##', '.......#...#'],
  enemy_within: [
    '###......###', '#..........#', '#..........#',
    '....e..e....', '...eeeeee...', '..ee.ee.ee..',
    '..eeeeeeee..', '...e.ee.e...', '....e..e....',
    '#..........#', '#..........#', '###......###'],
  flag_within: [
    '###......###', '#..........#', '#...eee....#',
    '....e..ee...', '....e....e..', '....e..ee...',
    '....eee.....', '....e.......', '....e.......',
    '#...e......#', '#..........#', '###......###'],
  heard: [
    '...#####....', '..#.....#...', '.#..###..#..',
    '.#.#...#.#..', '.#.#...#.#..', '.......#.#..',
    '.....##..#..', '.....#..#...', '......#.#...',
    '.#....#.#...', '..#..##.#...', '...###.#....'],
  forward: [
    '.....##.....', '....####....', '...######...',
    '..########..', '.####..####.', '.....##.....',
    '.....##.....', '.....##.....', '.....##.....',
    '.....##.....', '.....##.....', '............'],
  back: [
    '............', '.....##.....', '.....##.....',
    '.....##.....', '.....##.....', '.....##.....',
    '.....##.....', '.####..####.', '..########..',
    '...######...', '....####....', '.....##.....'],
  left: [
    '............', '....#.......', '...##.......',
    '..###.......', '.####.......', '###########.',
    '###########.', '.####.......', '..###.......',
    '...##.......', '....#.......', '............'],
  right: [
    '............', '.......#....', '.......##...',
    '.......###..', '.......####.', '.###########',
    '.###########', '.......####.', '.......###..',
    '.......##...', '.......#....', '............'],
  hold: [
    '............', '.##########.', '.#........#.',
    '.#.##..##.#.', '.#.##..##.#.', '.#.##..##.#.',
    '.#.##..##.#.', '.#.##..##.#.', '.#.##..##.#.',
    '.#........#.', '.##########.', '............'],
  sleep: [
    '............', '............', '..########..',
    '..########..', '.......##...', '......##....',
    '.....##.....', '....##......', '...##.......',
    '..########..', '..########..', '............'],
  sleep_long: [
    '...###......', '.###........', '.##....####.',
    '###......#..', '###.....#...', '###....####.',
    '###.........', '####.......#', '.####....##.',
    '.##########.', '...######...', '............'],
  to_enemy_flag: [
    '....eee.....', '....e..ee...', '....e....e..',
    '....e..ee...', '....eee.....', '....e.......',
    '....e..##...', '....e.####..', '.....######.',
    '.......##...', '.......##...', '.......##...'],
  to_my_flag: [
    '....mmm.....', '....mmmmm...', '....mmmmmm..',
    '....mmmmm...', '....mmm.....', '....m.......',
    '....m..##...', '....m.####..', '.....######.',
    '.......##...', '.......##...', '.......##...'],
  explore: [
    '...oooo.....', '..oo..oo....', '......oo....',
    '.....oo.....', '....oo......', '............',
    '....oo.##...', '....oo####..', '.....######.',
    '.......##...', '.......##...', '.......##...'],
  to_enemy: [
    '.....e..e...', '....eeeeee..', '...ee.ee.ee.',
    '...eeeeeeee.', '....e.ee.e..', '............',
    '.....##.....', '....####....', '...######...',
    '.....##.....', '.....##.....', '.....##.....'],
  from_enemy: [
    '.....e..e...', '....eeeeee..', '...ee.ee.ee.',
    '...eeeeeeee.', '....e.ee.e..', '............',
    '.....##.....', '.....##.....', '.....##.....',
    '...######...', '....####....', '.....##.....'],
  tell: [
    '......#.....', '.....##..#..', '....###...#.',
    '#######.#..#', '#######..#.#', '#######..#.#',
    '#######..#.#', '#######.#..#', '.##.###...#.',
    '.##..##..#..', '.##...#.....', '............'],
  // command: its cards, everyone where a card names a squad, and the orders a
  // squad is given, each `order_` and its name
  order: [
    '.....oo.....', '...oooooo...', '....oooo....',
    '....o..o....', '............', '.....##.....',
    '..########..', '..#..##..#..', '............',
    '.mm..mm..mm.', 'mmmm.mm.mmmm', 'mm.mm..mm.mm'],
  obey: [
    '....oo......', '.oooooo.....', '..oooo......',
    '..o..o......', '............', '....##......',
    '...####.....', '..######....', '....##...m..',
    '....##..mmm.', '....##..m.m.', '.......mm.mm'],
  turn: [
    '...######...', '..#......#..', '.#...##...#.',
    '#....##....#', '#....##....#', '#....####..#',
    '#....####..#', '#..........#', '#..........#',
    '.#........#.', '..#......#..', '...######...'],
  report: [
    '.....oo.....', '..oooooooo..', '....oooo....',
    '...oo..oo...', '............', '.....##.....',
    '....####....', '...##..##...', '............',
    '....mmmm....', '...mmmmmm...', '...mm..mm...'],
  formed_up: [
    '.........#..', '........##..', '.#.....##...',
    '.##...##....', '..##.##.....', '...###......',
    '....#.......', '............', '.mm..mm..mm.',
    '.mm..mm..mm.', 'mmmmmmmmmmmm', '############'],
  fewer_left: [
    '.mm...#...#.', 'mmmm...#.#..', 'mmmm....#...',
    '.mm....#.#..', 'm..m..#...#.', '............',
    '......##....', '......##....', '......##....',
    '...########.', '....######..', '......##....'],
  flag_threatened: [
    'mmm.........', 'mmmmm.......', 'mmm.........',
    'm...........', 'm....e..e...', 'm...eeeeee..',
    'm..ee.ee.ee.', 'm..eeeeeeee.', 'm...e.ee.e..',
    'm....e..e...', '............', 'mmmmmmmmmmmm'],
  silence: [
    '.##########.', '#..........#', '#..........#',
    '#.##.##.##.#', '#.##.##.##.#', '#..........#',
    '#..........#', '.###.######.', '...#.#......',
    '...##.......', '...#........', '............'],
  no_orders: [
    '....oo......', '.oooooo.....', '..oooo......',
    '..o..o......', '............', '......##..##',
    '.......####.', '........##..', '.......####.',
    '......##..##', '............', '............'],
  everyone: [
    '.....mm.....', '....mmmm....', '.mm..mm..mm.',
    'mmmm.mm.mmmm', '.mm.mmmm.mm.', '.mmmmmmmmmm.',
    'mmmm.mm.mmmm', 'mmmm.mm.mmmm', '.mm.m..m.mm.',
    'm..mm..mm..m', 'm..m....m..m', '............'],
  order_flag: [
    '..eeee......', '..e...eee...', '..e......ee.',
    '..e......ee.', '..e...eee...', '..eeee......',
    '..e.........', '..e.........', '..e.........',
    '..e.........', '.eee........', 'eeeee.......'],
  order_hold: [
    '...######...', '..########..', '.##########.',
    '############', '##........##', '##........##',
    '##........##', '############', '############',
    '.##########.', '..########..', '...######...'],
  order_guard: [
    '############', '#mmmm......#', '#mmmm......#',
    '#mmmm......#', '#mmmm......#', '#mmmm......#',
    '.#mmm.....#.', '.#mmm.....#.', '..#mm....#..',
    '...#m...#...', '....#..#....', '.....##.....'],
  order_line: [
    '............', '.....##.....', '....####....',
    '...######...', '.....##.....', '............',
    'mm.mm..mm.mm', 'mm.mm..mm.mm', '............',
    'oooooooooooo', 'oooooooooooo', '............'],
  order_back: [
    '.....####...', '....######..', '........###.',
    '.........##.', '.........##.', '...#.....##.',
    '..##....###.', '.#########..', '.########...',
    '..##........', '...#........', '............'],
  order_goto: [
    '.....oo.....', '.....oo.....', '..########..',
    '..#......#..', '..#..oo..#..', 'ooo.oooo.ooo',
    'ooo.oooo.ooo', '..#..oo..#..', '..#......#..',
    '..########..', '.....oo.....', '.....oo.....'],
  order_meet: [
    '............', '............', '...#...e..e.',
    '...##.eeeeee', '#####.e.ee.e', '######eeeeee',
    '######eeeeee', '#####.e.ee.e', '...##..e..e.',
    '...#........', '............', '............'],
};

const LETTERS = {
  A: ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  B: ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
  C: ['.####', '#....', '#....', '#....', '#....', '#....', '.####'],
  D: ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
  E: ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
  F: ['#####', '#....', '#....', '####.', '#....', '#....', '#....'],
  G: ['.####', '#....', '#....', '#.###', '#...#', '#...#', '.####'],
  H: ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  I: ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'],
  J: ['..###', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..'],
  K: ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
  L: ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
  M: ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
  N: ['#...#', '##..#', '##..#', '#.#.#', '#..##', '#..##', '#...#'],
  O: ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
  P: ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
  Q: ['.###.', '#...#', '#...#', '#...#', '#.#.#', '#..#.', '.##.#'],
  R: ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
  S: ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
  T: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
  U: ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
  V: ['#...#', '#...#', '#...#', '#...#', '#...#', '.#.#.', '..#..'],
  W: ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'],
  X: ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
  Y: ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
  Z: ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
  0: ['.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.'],
  1: ['..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'],
  2: ['.###.', '#...#', '....#', '..##.', '.#...', '#....', '#####'],
  3: ['####.', '....#', '....#', '.###.', '....#', '....#', '####.'],
  4: ['#..#.', '#..#.', '#..#.', '#####', '...#.', '...#.', '...#.'],
  5: ['#####', '#....', '####.', '....#', '....#', '#...#', '.###.'],
  6: ['.###.', '#....', '#....', '####.', '#...#', '#...#', '.###.'],
  7: ['#####', '....#', '...#.', '..#..', '..#..', '..#..', '..#..'],
  8: ['.###.', '#...#', '#...#', '.###.', '#...#', '#...#', '.###.'],
  9: ['.###.', '#...#', '#...#', '.####', '....#', '....#', '.###.'],
  '-': ['....', '....', '....', '####', '....', '....', '....'],
  '—': ['.....', '.....', '.....', '#####', '.....', '.....', '.....'],
  '_': ['.....', '.....', '.....', '.....', '.....', '.....', '#####'],
  '.': ['.', '.', '.', '.', '.', '.', '#'],
  ',': ['..', '..', '..', '..', '..', '.#', '#.'],
  ':': ['.', '.', '#', '.', '.', '#', '.'],
  '!': ['#', '#', '#', '#', '#', '.', '#'],
  '?': ['.###.', '#...#', '....#', '..##.', '..#..', '.....', '..#..'],
  "'": ['#', '#', '.', '.', '.', '.', '.'],
  '’': ['#', '#', '.', '.', '.', '.', '.'],
  '(': ['.#', '#.', '#.', '#.', '#.', '#.', '.#'],
  ')': ['#.', '.#', '.#', '.#', '.#', '.#', '#.'],
  '/': ['....#', '....#', '...#.', '..#..', '.#...', '#....', '#....'],
};

/**
 * A picture as path data, by the character each pixel was written with.
 *
 * Runs along a row are joined, so what is drawn is a handful of shapes. `x`
 * and `y` are where its corner goes and `size` how big a pixel is.
 */
export function paths(rows, x = 0, y = 0, size = 1) {
  const made = {};
  const at = (value) => Number(value.toFixed(3));
  rows.forEach((row, down) => {
    let start = 0;
    while (start < row.length) {
      const key = row[start];
      let end = start + 1;
      while (end < row.length && row[end] === key) end += 1;
      if (key !== '.') {
        const wide = at((end - start) * size);
        made[key] = `${made[key] || ''}M${at(x + start * size)} `
          + `${at(y + down * size)}h${wide}v${at(size)}h${-wide}z`;
      }
      start = end;
    }
  });
  return made;
}

function node(tag, attributes) {
  const made = document.createElementNS(NS, tag);
  for (const [name, value] of Object.entries(attributes || {})) {
    made.setAttribute(name, String(value));
  }
  return made;
}

/** One picture in a single colour, which the stylesheet gives it. */
export function drawPicture(rows, x, y, size, name) {
  const d = Object.values(paths(rows, x, y, size)).join('');
  return node('path', { class: name, d, 'shape-rendering': 'crispEdges' });
}

/** A sprite in its own colours, as a group for the board or a page. */
export function drawSprite(name, frame, x, y, size) {
  const picture = SPRITES[name] || SPRITES[GENERAL];
  const group = node('g', {
    class: 'sprite', 'shape-rendering': 'crispEdges',
  });
  const shapes = paths(picture.frames[frame ? 1 : 0], x, y, size);
  for (const [key, d] of Object.entries(shapes)) {
    group.append(node('path', { d, fill: picture.colours[key] }));
  }
  return group;
}

/** A number in pixel digits, and how wide it came out. */
export function drawNumber(value, x, y, size, name) {
  const group = node('g', { class: name });
  const text = String(value);
  [...text].forEach((digit, index) => {
    if (!DIGITS[digit]) return;
    group.append(drawPicture(DIGITS[digit], x + index * 4 * size, y, size, ''));
  });
  return { group, width: (text.length * 4 - 1) * size };
}

/** A sprite on its own, for a list, a button or anywhere outside a board. */
export function spritePicture(name) {
  const root = node('svg', {
    class: 'sprite-picture',
    viewBox: `0 0 ${SPRITE_WIDTH} ${SPRITE_HEIGHT}`,
    'aria-hidden': 'true',
  });
  root.append(drawSprite(name, 0, 0, 0, 1));
  return root;
}

/** The icon of a statistic. The word goes beside it, or on what holds it. */
export function statisticIcon(statistic) {
  const root = node('svg', {
    class: `icon ${statistic}`, viewBox: '0 0 8 8', 'aria-hidden': 'true',
  });
  root.append(drawPicture(STATISTICS[statistic].rows, 0, 0, 1, ''));
  return root;
}

/** The picture of a rule's condition or action, by the entry it is of. */
export function ruleIcon(id) {
  const root = node('svg', {
    class: 'rule-icon', viewBox: '0 0 12 12', 'aria-hidden': 'true',
  });
  for (const [key, d] of Object.entries(paths(ICONS[id] || []))) {
    root.append(node('path', { class: INKS[key], d,
                               'shape-rendering': 'crispEdges' }));
  }
  return root;
}

/** One of the marks on its own, outside a board. */
export function markPicture(name) {
  const rows = MARKS[name];
  const root = node('svg', {
    class: `mark-picture ${name}`, 'aria-hidden': 'true',
    viewBox: `0 0 ${rows[0].length} ${rows.length}`,
  });
  root.append(drawPicture(rows, 0, 0, 1, ''));
  return root;
}

/**
 * The words of a heading as pictures of themselves, or null.
 *
 * Null when any character of it has no letter here: a heading holding a name
 * in another script is drawn plainly whole, rather than with gaps in it.
 */
export function pixelWords(text) {
  const words = String(text).toUpperCase().split(/\s+/).filter(Boolean);
  if (!words.length) return null;
  if (!words.every((word) => [...word].every((letter) => LETTERS[letter]))) {
    return null;
  }
  return words.map((word) => {
    let wide = 0;
    let d = '';
    for (const letter of word) {
      const rows = LETTERS[letter];
      d += paths(rows, wide, 0, 1)['#'] || '';
      wide += rows[0].length + 1;
    }
    return { width: wide - 1, height: 7, d };
  });
}

/**
 * Give a heading its words: as text for whoever reads or searches the page,
 * and as pictures for whoever looks at it. A picture is a word, so a long
 * heading wraps where its text would.
 */
export function fillHeading(heading, text) {
  const words = pixelWords(text);
  if (!words) {
    heading.append(text);
    return;
  }
  heading.classList.add('pixel');
  const said = document.createElement('span');
  said.className = 'said';
  said.textContent = text;
  heading.append(said);
  for (const word of words) {
    const root = node('svg', {
      viewBox: `0 0 ${word.width} ${word.height}`, 'aria-hidden': 'true',
    });
    root.style.setProperty('--letters', word.width);
    root.append(node('path', { d: word.d, 'shape-rendering': 'crispEdges' }));
    heading.append(root);
  }
}
