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

  // --- creatures

  // eight legs, creeping
  spider: sprite({ a: '#d9743f', b: '#ffef8a', c: '#a86a52' }, [
    '.c........c.',
    'c.c.aaaa.c.c',
    '...caaaac...',
    '.cccbaabccc.',
    'c..caaaac..c',
    '..c.aaaa.c..',
    '.c..aaaa..c.',
    '.c........c.',
  ], { 0: '..c......c..', 1: '.cc.aaaa.cc.', 4: '.c.caaaac.c.', 7: 'c..........c' }),
  // its tail carried over its back
  scorpion: sprite({ a: '#e0a13a', b: '#ff5a36', c: '#ffd98a' }, [
    '.....bbaaa..',
    '.........aa.',
    'cc........a.',
    'c.c......aa.',
    'cc.aaaaaaaa.',
    '..aabaaaaa..',
    '..a.a.a.a...',
    '.a.a.a.a....',
  ], { 0: '....bb.aaa..', 6: '...a.a.a.a..', 7: '..a.a.a.a...' }),
  // risen from its coil, tasting the air
  snake: sprite({ a: '#6fd23c', b: '#e8f77a', c: '#ff4f6e' }, [
    '..aaaa......',
    '.abaaaa.....',
    'cc...aaa....',
    '.....aaa....',
    '...aaaa.....',
    '..aaa....aa.',
    '..aaaaaaaaa.',
    '...bababab..',
  ], { 2: '.c...aaa....', 5: '..aaa.....aa', 6: '..aaaaaaaaaa' }),
  // wings up and wings down
  bat: sprite({ a: '#9a7bd0', b: '#ffe14d', c: '#ffffff' }, [
    'a..........a',
    'aa..a..a..aa',
    'aaa.aaaa.aaa',
    'aaaabaabaaaa',
    'aaaaaaaaaaaa',
    '.a.aaaaaa.a.',
    '...acccca...',
    '....a..a....',
  ], { 0: '............', 1: '....a..a....', 2: '.aa.aaaa.aa.', 5: 'aaaaaaaaaaaa', 6: 'aa.acccca.aa' }),
  // striped, its wings a blur
  bee: sprite({ a: '#ffc928', b: '#7a5410', c: '#dff4ff' }, [
    '.....cc.cc..',
    '....ccccc...',
    '..b..ccc....',
    '.b.aabbaab..',
    '.aaaabbaabbc',
    '.acaabbaabb.',
    '..aaabbaab..',
    '...b..b..b..',
  ], { 0: '............', 1: '...ccc.ccc..', 7: '..b..b..b...' }),
  // its house on its back
  snail: sprite({ a: '#ffe0b0', b: '#c8743c', c: '#b9c77a' }, [
    '....bbbbb...',
    '...bbaaabb..',
    '...babbbab..',
    'c.cbabbabb..',
    '.c.bbaabbb..',
    'ccc.bbbbb...',
    'cbccccccccc.',
    '.ccccccccccc',
  ], { 3: '.ccbabbabb..', 6: 'cbcccccccccc', 7: '..cccccccccc' }),
  // a bell and what trails from it
  jellyfish: sprite({ a: '#ff9ecb', b: '#ffe3f1', c: '#c86bd8' }, [
    '...aaaaaa...',
    '..aabaabaa..',
    '.aabaaaabaa.',
    '.aaaaaaaaaa.',
    '.bbbbbbbbbb.',
    '..c..cc..c..',
    '.c..c..c..c.',
    '..c..cc..c..',
  ], { 5: '.c..c..c..c.', 6: '..c..cc..c..', 7: '.c..c..c..c.' }),
  // upright, its arms folded
  mantis: sprite({ a: '#7ddc5a', b: '#ff7f50', c: '#3f8f3a' }, [
    'bb..........',
    'aaa...a.....',
    'baaa.aa.....',
    '..aaaaa.....',
    '.a..aaaaa...',
    '.aaa.aaaaacc',
    '....a..a.acc',
    '...a...a..a.',
  ], { 4: '.aa.aaaaa...', 5: '..aa.aaaaacc', 7: '....a...a..a' }),
  // a fin above and teeth below
  shark: sprite({ a: '#7f9db8', b: '#101820', c: '#eaf3fa' }, [
    '.....a......',
    '....aaa....a',
    '..aaaaaaa.aa',
    '.abaaaaaaaa.',
    'aaaaaaaaaaa.',
    '.ccccccca.aa',
    '..c.ccaa...a',
    '.....aa.....',
  ], { 1: '....aaa...a.', 5: '.ccccccca.a.', 6: '....ccaa..a.', 7: '....aa......' }),
  // slow, and hard above
  turtle: sprite({ a: '#a8d86a', b: '#4f9a5c', c: '#d8c25a' }, [
    '....bbbb....',
    '..bbcbbcbb..',
    '.bbcbbbbcbb.',
    '.bbbcbbcbbba',
    'bbbbbbbbbbca',
    '.aaaaaaaaaaa',
    '.aa.aaa.aa..',
    '.aa.....aa..',
  ], { 3: '.bbbcbbcbbb.', 4: 'bbbbbbbbbbba', 6: '..aa.aa.aa..', 7: '..aa...aa...' }),
  // all eyes and mouth
  frog: sprite({ a: '#4fc46a', b: '#f3ffd0', c: '#1f5a33' }, [
    '..bb....bb..',
    '.bcba..abcb.',
    '.abaaaaaaba.',
    '.aaaaaaaaaa.',
    '.acccccccca.',
    'a.aaaaaaaa.a',
    'aaaaaaaaaaaa',
    'aa.a....a.aa',
  ], { 5: '.aaaaaaaaaa.', 6: 'a.aaaaaaaa.a', 7: '.aa.a..a.aa.' }),
  // it blinks
  owl: sprite({ a: '#b98a5a', b: '#fff1c9', c: '#5a3512' }, [
    '.a........a.',
    '.aaaaaaaaaa.',
    '.abbabbabba.',
    '.abcabbacba.',
    '.aaaaccaaaa.',
    '.acacaacaca.',
    '..aaaaaaaa..',
    '...cc..cc...',
  ], { 3: '.accabbacca.', 5: 'aacacaacacaa', 6: 'aaaaaaaaaaaa' }),
  // running
  wolf: sprite({ a: '#9fa8b5', b: '#ffd23f', c: '#dfe4ea' }, [
    '.a.a........',
    '.aaaa......a',
    'abaaaa....aa',
    'aaaaaaaaaaa.',
    '..aaaaaaaaa.',
    '...accccaa..',
    '...a.a..a.a.',
    '..a..a..a.a.',
  ], { 1: '.aaaa.....a.', 2: 'abaaaa...aa.', 6: '...aa....aa.', 7: '...a.a..a..a' }),
  // head down, horns out
  bull: sprite({ a: '#a5633a', b: '#f5e6cc', c: '#e0a98a', d: '#2a1206' }, [
    'b..........b',
    'bb..aaaa..bb',
    '.bbaaaaaabb.',
    '..aaaaaaaa..',
    '..aadaadaa..',
    '...aaaaaa...',
    '...cccccc...',
    '....dccd....',
  ], { 0: '............', 1: 'b...aaaa...b', 2: 'bbbaaaaaabbb', 7: '....cccc....' }),
  // its wing up and its wing down
  dragon: sprite({ a: '#e0463c', b: '#ffb347', c: '#fff27a' }, [
    '.aa......b..',
    'aacaa...bbb.',
    'aaaaa..bbbbb',
    '...aaabbbb..',
    '....aaaabb..',
    '....aaaaaa.a',
    '....a..a.aaa',
    '...aa.aa..a.',
  ], { 0: '.aa.........', 1: 'aacaa.......', 2: 'aaaaa.......', 3: '...aaaaaa...', 4: '....abbbbb..', 5: '....abbbbb.a', 6: '....abbb.aaa' }),
  // a heavy beak
  raven: sprite({ a: '#8088b0', b: '#f2b632', c: '#c3c9ea' }, [
    '...aaa......',
    '..acaaa.....',
    'bbaaaaaa....',
    '...aaaaaaa..',
    '...aaaacaaa.',
    '....aaaaacaa',
    '.....aaaa..a',
    '.....b.b....',
  ], { 3: '...aaaaaa...', 4: '...aacaaaaa.', 5: '....aacaaaaa', 7: '....b..b....' }),

  // --- machines

  // standing on its flame
  rocket: sprite({ a: '#e9edf5', b: '#3fa7e0', c: '#d94a4a', d: '#ffc53d' }, [
    '.....aa.....',
    '....aaaa....',
    '....abba....',
    '....abba....',
    '...aaaaaa...',
    '..caaaaaac..',
    '..c.aaaa.c..',
    '....dddd....',
  ], { 6: '..c.dddd.c..', 7: '.....dd.....' }),
  // four blades, turning
  drone: sprite({ a: '#8fa3b8', b: '#ff6a3d', c: '#d5e2ee' }, [
    'ccc......ccc',
    '.a........a.',
    '.aaaaaaaaaa.',
    '...abbbba...',
    '...abbbba...',
    '..aaaaaaaa..',
    '..a......a..',
    '.aa......aa.',
  ], { 0: '.c........c.' }),
  // a gun for each arm
  mech: sprite({ a: '#c9a227', b: '#7ff0ff', c: '#8a8f98' }, [
    '...aaaaaa...',
    '..aabbbbaa..',
    'cc.aaaaaa.cc',
    'ccaaaaaaaacc',
    'c..aaaaaa..c',
    '...a....a...',
    '..aa....aa..',
    '.aaa....aaa.',
  ], { 4: '.c.aaaaaa.c.', 6: '...a....a...', 7: '..aaa..aaa..' }),
  // on a wheel, and its recoil
  cannon: sprite({ a: '#98a2ad', b: '#a8703a', c: '#e2c08a' }, [
    '.........aa.',
    '......aaaaaa',
    '...aaaaaaaa.',
    '.aaaaaaaa...',
    '.aaabbba....',
    '...bbcbb....',
    '...bcccb....',
    '....bbb.....',
  ], { 0: '..........aa', 1: '.......aaaaa', 5: '...bcbcb....', 6: '...bbcbb....' }),
  // an open frame on two wheels
  jeep: sprite({ a: '#8fa04a', b: '#d7dbc0', c: '#4d5250' }, [
    '....bbbb....',
    '....b..bb...',
    '....b...b...',
    'aaaaaaaaaaa.',
    'aabaaaaaabaa',
    'aaaaaaaaaaaa',
    '.ccc...ccc..',
    '.ccc...ccc..',
  ], { 6: '.cbc...cbc..', 7: '..c.....c...' }),
  // a tower, ports and a screw
  submarine: sprite({ a: '#e6b422', b: '#fff6d6', c: '#9b6a10' }, [
    '....b.......',
    '....bbb.....',
    '....aaa.....',
    '...aaaaa....',
    'c.aaaaaaaaa.',
    'caabababaaaa',
    'c.aaaaaaaaa.',
    '....aaaaa...',
  ], { 4: '..aaaaaaaaa.', 5: 'caaababaaaaa', 6: '..aaaaaaaaa.' }),
  // its blades going round
  helicopter: sprite({ a: '#5fae8b', b: '#dfeee6', c: '#a6e2f5' }, [
    '.bbbbbbbbb..',
    '.....b......',
    '...aaaaa...b',
    '..aacccaaaab',
    '..aacccaaa.b',
    '..aaaaaaa...',
    '....b..b....',
    '..bbbbbbbb..',
  ], { 0: '...bbbbb....', 2: '...aaaaa....', 3: '..aacccaaabb', 4: '..aacccaaa..' }),
  // two wings of glass
  satellite: sprite({ a: '#e8e8e8', b: '#4a6fd0', c: '#9cc0ff' }, [
    '............',
    'bbb..aa..bbb',
    'bcb.aaaa.bcb',
    'bbbaaaaaabbb',
    'bcb.aaaa.bcb',
    'bbb..aa..bbb',
    '.....cc.....',
    '....cccc....',
  ], { 0: '.....cc.....', 6: '....c..c....', 7: '...c....c...' }),
  // a hook let down and drawn up
  crane: sprite({ a: '#ffb200', b: '#b9bfc8', c: '#5c6370' }, [
    '.aaaaaaaaaa.',
    '.a...aa...b.',
    'bb...aa...b.',
    'bb...aa...b.',
    '.....aa..bb.',
    '....aaaa....',
    '..aaaaaaaa..',
    '..cc.cc.cc..',
  ], { 3: 'bb...aa..bb.', 4: '.....aa.....', 7: '...cc.cc.cc.' }),
  // its smoke blown back
  train: sprite({ a: '#c4453f', b: '#ffe9b0', c: '#a9a9b4' }, [
    '.aaaa....cc.',
    '.abba....c..',
    '.abba.b..c..',
    '.aaaaaaaaaa.',
    '.aaaaaaaaaaa',
    '.aaaaaaaaaa.',
    '.cc.cc.cc..b',
    '.cc.cc.cc.bb',
  ], { 0: '.aaaa..cc...', 6: '..cc.cc.cc.b' }),
  // seen from above
  bomber: sprite({ a: '#7d8a6a', b: '#cfe3f0', c: '#f0f0e0' }, [
    '.....aa.....',
    '.....aa.....',
    '.c..aaaa..c.',
    'aaaaabbaaaaa',
    'acaaabbaaaca',
    '.....aa.....',
    '....aaaa....',
    '...aaaaaa...',
  ], { 2: 'c...aaaa...c' }),
  // a sail and whoever hangs from it
  glider: sprite({ a: '#ff7ac0', b: '#ffe066', c: '#e6e6f2' }, [
    '.....bb.....',
    '....baab....',
    '...baaaab...',
    '..baaaaaab..',
    '.baacaacaab.',
    'baa.c..c.aab',
    '....cccc....',
    '....c..c....',
  ], { 5: 'bb..c..c..bb', 6: '....c..c....', 7: '...c....c...' }),
  // an arm with a bucket, on tracks
  digger: sprite({ a: '#f2a900', b: '#8d8475', c: '#d8d0c0' }, [
    '......aaaa..',
    '.b....abba..',
    'b.bb..abba..',
    'b...bbaaaa..',
    'cc..aaaaaaa.',
    'cc..aaaaaaa.',
    '...bbbbbbbbb',
    '...bcbcbcbcb',
  ], { 1: '.bb...abba..', 2: 'b..bb.abba..', 4: '.cc.aaaaaaa.', 5: '.c..aaaaaaa.', 7: '...bbcbcbcbb' }),
  // a tube on a leg, and its shell away
  mortar: sprite({ a: '#6f8f7a', b: '#d9c48a', c: '#a0a89c' }, [
    '.......aaa..',
    '......aaa...',
    '.....aaa....',
    '....aaa.b...',
    '...aaa..b...',
    '..aaa...bb..',
    '.ccccc...b..',
    'ccccccc..bb.',
  ], { 0: '.bb....aaa..', 1: '.bb...aaa...' }),
  // a dish, listening
  radar: sprite({ a: '#d0dae6', b: '#ff5c5c', c: '#7c8896' }, [
    '.aa.........',
    '.aaa.....b..',
    '.aaaa..bb...',
    '..aaabb.....',
    '..aaaaa.....',
    '....ccaa....',
    '....cc......',
    '..cccccc....',
  ], { 1: '.aaa........', 2: '.aaaa.bb....', 6: '...cccc.....' }),
  // a square head and an aerial
  robot: sprite({ a: '#a3b3c2', b: '#58f08a', c: '#ff9a3c' }, [
    '.....cc.....',
    '..aaaaaaaa..',
    '..abbaabba..',
    '..aaaaaaaa..',
    'a.aaaaaaaa.a',
    'a.accaacca.a',
    '..aaaaaaaa..',
    '..aa....aa..',
  ], { 4: '..aaaaaaaa..', 5: 'aaaccaaccaaa', 7: '...aa..aa...' }),

  // --- characters

  // plumed, with a sword
  knight: sprite({ a: '#b4bed0', b: '#d8463f', c: '#f7fbff', d: '#38405a' }, [
    '....bbb.....',
    '...aaaaa..c.',
    '...adddd..c.',
    '...aaaaa..c.',
    '.bbaaaaaa.c.',
    '.bbaaaaaabbb',
    '.bb.aaaa..b.',
    '....aa.aa...',
  ], { 0: '...bbb......', 6: '..b.aaaa..b.', 7: '...aa.aa....' }),
  // a bow and an arrow on it
  archer: sprite({ a: '#4e9d57', b: '#d8a25e', c: '#f3cfa5' }, [
    '..aaa...b...',
    '.aaaaa...b..',
    '.acc......b.',
    '..ccaa....b.',
    '.aaaabbbbbbb',
    '..aaa.....b.',
    '..aaa....b..',
    '..c.c...b...',
  ], { 4: '.aaaa..bbbbb', 7: '.c..c...b...' }),
  // a tall hat and a staff that lights
  wizard: sprite({ a: '#5a62e0', b: '#ffe873', c: '#f0e4d8' }, [
    '......a.....',
    '.....aaa....',
    '....aabaa...',
    '..aaaaaaaaa.',
    '....ccc...b.',
    '...accca..b.',
    '..aacccaaab.',
    '..aaaaaaa.b.',
  ], { 2: '....abaaa...', 4: '....ccc..bbb' }),
  // only the eyes showing
  ninja: sprite({ a: '#6c7488', b: '#ff3d5a', c: '#ffe2c6' }, [
    '...aaaa.....',
    '..aaaaaabb..',
    '..accccab.b.',
    '..aaaaaa....',
    '.aaabbaaa...',
    'a.aaaaaa.a..',
    '...aaaa.....',
    '..aa..aa....',
  ], { 1: '..aaaaaab...', 2: '..accccabbb.', 5: '.a.aaaa.a...', 7: '...aa.aa....' }),
  // horns and a beard
  viking: sprite({ a: '#9c8f7f', b: '#fff3d6', c: '#f1c39b', d: '#e8822e' }, [
    'b..........b',
    'bb.aaaaaa.bb',
    '.baaaaaaaab.',
    '..caccccac..',
    '..dddddddd..',
    '.adddddddda.',
    '.aaddddddaa.',
    '..aa.dd.aa..',
  ], { 0: '.b........b.', 5: 'aaddddddddaa', 7: '...aaddaa...' }),
  // a broad hat, a patch and a hook
  pirate: sprite({ a: '#8a5a83', b: '#f4f4f4', c: '#eebf95', d: '#c93a4b' }, [
    '...aaaaaa...',
    '.aaaabbaaaa.',
    'aaaaaaaaaaaa',
    '..cccccaac..',
    '..cccccccc..',
    '...dddddd.b.',
    '..dddddddbb.',
    '...aa..aa.b.',
  ], { 5: '...dddddd..b', 6: '..ddddddbbb.', 7: '..aa...aa...' }),
  // a plain robe
  monk: sprite({ a: '#d98a3d', b: '#f6cfa6', c: '#6b3a10' }, [
    '....bbbb....',
    '...bcbbcb...',
    '...bbbbbb...',
    '..aaaaaaaa..',
    '.aaacaacaaa.',
    '.aaaaaaaaaa.',
    '..aaaaaaaa..',
    '.aaaaaaaaaa.',
  ], { 4: '.aaaccccaaa.', 5: '..aaaaaaaa..', 7: '..aaaaaaaa..' }),
  // more shoulder than head
  giant: sprite({ a: '#8f7bb8', b: '#f0c8a8', c: '#ffd95a' }, [
    '....bbbb....',
    '..aabbbbaa..',
    'aaaaaaaaaaaa',
    'aaaaaaaaaaaa',
    'bb.aaaaaa.bb',
    'bb.cccccc.bb',
    '..aaa..aaa..',
    '..bbb..bbb..',
  ], { 4: '.b.aaaaaa.b.', 7: '.bbb....bbb.' }),
  // tusks, and small eyes
  ogre: sprite({ a: '#8ab34a', b: '#fff04a', c: '#5a1f1f', d: '#fffbe8' }, [
    'a..aaaaaa..a',
    'aaaaaaaaaaaa',
    '.aabaaaabaa.',
    '.aaaaaaaaaa.',
    '.adccccccda.',
    '..cccccccc..',
    '.aaaaaaaaaa.',
    'aa.aa..aa.aa',
  ], { 4: '.acccccccca.', 5: '..dccccccd..', 7: '.aa.aaaa.aa.' }),
  // its wrappings, and its arms out
  mummy: sprite({ a: '#e9dfc0', b: '#b09a68', c: '#46f0d0' }, [
    '...aaaaa....',
    '...bbbbb....',
    '...aacac....',
    '...bbbbb....',
    '..aaaaaaaaa.',
    '..bbbbbbbbb.',
    '...aaaaa....',
    '...bb.bb..a.',
  ], { 4: '..aaaaaaaa..', 5: '..bbbbbbbbbb', 7: '..bb..bb.a..' }),
  // small, with horns and claws
  imp: sprite({ a: '#ff4e88', b: '#ffd0b0', c: '#fff95a' }, [
    '.b........b.',
    '.ba......ab.',
    '..aaaaaaaa..',
    'a.acaaaaca.a',
    'aaaaaaaaaaaa',
    'a..aaaaaa..a',
    '...aaaaaa...',
    '...a....a...',
  ], { 3: '..acaaaaca..', 4: '.aaaaaaaaaa.', 5: 'aa.aaaaaa.aa', 7: '..a......a..' }),
  // stones that walk
  golem: sprite({ a: '#a39a8c', b: '#7d8f6b', c: '#ffb84a' }, [
    '...aaaaaa...',
    '...acaaca...',
    '.bbaaaaaabb.',
    'bbbaabbaabbb',
    'bb.abbbba.bb',
    'aa.aaaaaa.aa',
    'aa.bbbbbb.aa',
    '...bb..bb...',
  ], { 5: 'aa.baaaab.aa', 6: 'a..bbbbbb..a', 7: '..bbb..bbb..' }),
  // a great head and black eyes
  alien: sprite({ a: '#a5f078', b: '#10240a', c: '#d6ffc0' }, [
    '..aaaaaaaa..',
    '.aaaaaaaaaa.',
    '.abbaaaabba.',
    '.aabbaabbaa.',
    '..aaaaaaaa..',
    '...acaaca...',
    '..a.aaaa.a..',
    '.a..a..a..a.',
  ], { 6: '.a..aaaa..a.', 7: '...a....a...' }),
  // a gold visor
  astronaut: sprite({ a: '#f2f2f7', b: '#e8a93a', c: '#6d8fd6' }, [
    '..aaaaaaaa..',
    '..abbbbbba..',
    '..abbbbbba..',
    '..aaaaaaaa..',
    '.aaaaaaaaaa.',
    'aa.acccca.aa',
    'a..aaaaaa..a',
    '...aa..aa...',
  ], { 5: '.aaaccccaaa.', 6: 'aa.aaaaaa.aa', 7: '..aa....aa..' }),
  // a crest and a drawn blade
  samurai: sprite({ a: '#b8433a', b: '#ffcf5e', c: '#e6eef6', d: '#eec39c' }, [
    '.b......b...',
    '..bbbbbb....',
    '.aaaaaaaa..c',
    '...dddd...c.',
    '.aaaaaaaacc.',
    'aaabaabaac..',
    '.a.aaaa.a...',
    '..aa..aa....',
  ], { 0: '..b....b....', 2: '.aaaaaaaa.c.', 7: '...aaaa.....' }),
  // a hat of two colours, with bells
  jester: sprite({ a: '#e84aa8', b: '#35c9b0', c: '#ffe45c', d: '#f7d3b2' }, [
    'c...aa...c..',
    'aa.aabb.bb..',
    '.aaaabbbbb..',
    '...ddddd....',
    '..bbbdaaa...',
    '.bb.bbaa.aa.',
    '....bbaa....',
    '...bb..aa...',
  ], { 0: '.c..aa..c...', 1: '.aaaabbbbb..', 5: '..bbbbaaaa..', 7: '..cb....ac..' }),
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

// the five statistics: a sword, a heart, a bolt, a chip and an eye. The word each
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
  sight: { word: 'Sight', rows: [
    '........', '..####..', '.#....#.', '#..##..#',
    '#..##..#', '.#....#.', '..####..', '........'] },
};

// what is drawn on a square that is not a unit: a player's flag, blades where
// units fought and lived, a skull where one fell, and a heart with a cross cut
// in it on one its flag has healed
export const MARKS = {
  healed: ['.##.##.', '###.###', '##...##', '.##.##.', '..###..', '...#...'],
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
  speakerOff: ['....#......', '...##......', '.####.#...#', '#####..#.#.',
               '#####...#..', '#####..#.#.', '.####.#...#', '...##......',
               '....#......'],
  lock: ['...####...', '..#....#..', '..#....#..', '.########.',
         '.########.', '.###..###.', '.###..###.', '.########.',
         '.########.', '..........'],
};

// what stands before the words of a button: one for each action, whatever
// screen the button is on, twelve by twelve in the colour of the words
export const BUTTONS = {
  next: [
    '............', '......#.....', '......##....', '......###...',
    '.########...', '.#########..', '.#########..', '.########...',
    '......###...', '......##....', '......#.....', '............'],
  map: [
    '............', '.###....###.', '.####..####.', '.#.######.#.',
    '.#..#..#..#.', '.#..#..#..#.', '.#..#..#..#.', '.#..#..#..#.',
    '.#..######..', '.####..####.', '.##......##.', '............'],
  lobby: [
    '............', '..##....##..', '.####..####.', '.####..####.',
    '..##....##..', '............', '.####..####.', '############',
    '############', '############', '#####..#####', '............'],
  saves: [
    '............', '.#########..', '.#.####.###.', '.#.##.#.###.',
    '.#.####.###.', '.##########.', '.##########.', '.#........#.',
    '.#.######.#.', '.#........#.', '.##########.', '............'],
  settings: [
    '.....##.....', '..#.####.#..', '.##########.', '..###..###..',
    '..##....##..', '.##......##.', '.##......##.', '..##....##..',
    '..###..###..', '.##########.', '..#.####.#..', '.....##.....'],
  close: [
    '............', '.##......##.', '.###....###.', '..###..###..',
    '...######...', '....####....', '....####....', '...######...',
    '..###..###..', '.###....###.', '.##......##.', '............'],
  confirm: [
    '............', '..........#.', '.........##.', '........###.',
    '.......###..', '.#....###...', '.##..###....', '.######.....',
    '..####......', '...##.......', '............', '............'],
  page: [
    '............', '.#######....', '.#.....#....', '.#.###.####.',
    '.#.....#..#.', '.#.###.#..#.', '.#.....#..#.', '.#.###.#..#.',
    '.#.....#..#.', '.#######..#.', '...########.', '............'],
  fight: [
    '............', '##........##', '###......###', '.###....###.',
    '..###..###..', '...######...', '....####....', '.#..####..#.',
    '..########..', '..###..###..', '.##.#..#.##.', '##........##'],
  play: [
    '............', '..##........', '..####......', '..######....',
    '..########..', '..#########.', '..#########.', '..########..',
    '..######....', '..####......', '..##........', '............'],
  pause: [
    '............', '.####..####.', '.####..####.', '.####..####.',
    '.####..####.', '.####..####.', '.####..####.', '.####..####.',
    '.####..####.', '.####..####.', '.####..####.', '............'],
  'step-back': [
    '............', '.......#.##.', '......##.##.', '.....###.##.',
    '....####.##.', '...#####.##.', '...#####.##.', '....####.##.',
    '.....###.##.', '......##.##.', '.......#.##.', '............'],
  'step-on': [
    '............', '.##.#.......', '.##.##......', '.##.###.....',
    '.##.####....', '.##.#####...', '.##.#####...', '.##.####....',
    '.##.###.....', '.##.##......', '.##.#.......', '............'],
  first: [
    '............', '##...#....#.', '##..##...##.', '##.###..###.',
    '##########..', '##########..', '##########..', '##########..',
    '##.###..###.', '##..##...##.', '##...#....#.', '............'],
  last: [
    '............', '.#....#...##', '.##...##..##', '.###..###.##',
    '..##########', '..##########', '..##########', '..##########',
    '.###..###.##', '.##...##..##', '.#....#...##', '............'],
  skip: [
    '............', '#.....#.....', '##....##....', '###...###...',
    '####..####..', '###########.', '###########.', '####..####..',
    '###...###...', '##....##....', '#.....#.....', '............'],
  again: [
    '............', '...#####..#.', '..#######.#.', '.##....####.',
    '.##.....###.', '.##....####.', '.##.........', '.##.........',
    '.##......##.', '..##....##..', '..########..', '...######...'],
  reset: [
    '............', '.##.##.##.##', '.##.##.##.##', '............',
    '............', '.....##.....', '....####....', '...######...',
    '.....##.....', '.....##.....', '############', '############'],
  study: [
    '............', '...####.....', '..#....#....', '.#..##..#...',
    '.#.#....#...', '.#......#...', '.#......#...', '..#....#....',
    '...#####....', '.......###..', '........###.', '.........##.'],
  'zoom-in': [
    '..#######...', '.#.......#..', '.#...#...#..', '.#...#...#..',
    '.#.#####.#..', '.#...#...#..', '.#...#...#..', '.#.......#..',
    '..#######...', '.......###..', '........###.', '.........##.'],
  'zoom-out': [
    '#####..#####', '##........##', '#.#......#.#', '#..#....#..#',
    '#..........#', '............', '............', '#..........#',
    '#..#....#..#', '#.#......#.#', '##........##', '#####..#####'],
  board: [
    '............', '############', '#..##..##..#', '#..##..##..#',
    '###..##..###', '###..##..###', '#..##..##..#', '#..##..##..#',
    '###..##..###', '###..##..###', '############', '............'],
  workshop: [
    '............', '...######...', '..##########', '..##########',
    '...######...', '.....##.....', '.....##.....', '.....##.....',
    '.....##.....', '.....##.....', '.....##.....', '............'],
  add: [
    '............', '....####....', '....####....', '....####....',
    '.##########.', '.##########.', '.##########.', '.##########.',
    '....####....', '....####....', '....####....', '............'],
  less: [
    '............', '............', '............', '............',
    '.##########.', '.##########.', '.##########.', '.##########.',
    '............', '............', '............', '............'],
  remove: [
    '....####....', '.##########.', '............', '.##########.',
    '..########..', '..#.#..#.#..', '..#.#..#.#..', '..#.#..#.#..',
    '..#.#..#.#..', '..#.#..#.#..', '..########..', '............'],
  clear: [
    '............', '.........##.', '........##..', '.......##...',
    '......##....', '....####....', '...######...', '..########..',
    '.#########..', '.#.#.#.#.#..', '#.#.#.#.#...', '............'],
  hardcore: [
    '............', '..########..', '.##########.', '.##########.',
    '.#...##...#.', '.#...##...#.', '.####..####.', '..########..',
    '...#.##.#...', '...#.##.#...', '............', '............'],
  keep: [
    '............', '.##########.', '.##......##.', '.##.##...##.',
    '.##.##...##.', '.##......##.', '.##......##.', '..##....##..',
    '..##....##..', '...##..##...', '....####....', '.....##.....'],
  edit: [
    '............', '........##..', '.......####.', '......#.###.',
    '.....#...#..', '....#...#...', '...#...#....', '..#...#.....',
    '.##..#......', '.####.......', '.###........', '............'],
  'take-back': [
    '............', '...#........', '..##........', '.#######....',
    '########.#..', '.#######.##.', '..##...####.', '...#....###.',
    '........###.', '.......###..', '..#######...', '..#####.....'],
  flag: [
    '............', '.##.........', '.########...', '.##########.',
    '.##########.', '.##########.', '.########...', '.##.........',
    '.##.........', '.##.........', '.##.........', '............'],
  push: [
    '............', '#....#......', '#....##.....', '#....###..##',
    '#######.#.##', '#########.##', '#########.##', '#######.#.##',
    '#....###..##', '#....##.....', '#....#......', '............'],
  up: [
    '............', '.....##.....', '....####....', '...######...',
    '..########..', '.##########.', '....####....', '....####....',
    '....####....', '....####....', '....####....', '............'],
  down: [
    '............', '....####....', '....####....', '....####....',
    '....####....', '....####....', '.##########.', '..########..',
    '...######...', '....####....', '.....##.....', '............'],
  open: [
    '............', '............', '............', '.##......##.',
    '.###....###.', '..###..###..', '...######...', '....####....',
    '.....##.....', '............', '............', '............'],
  shut: [
    '............', '............', '............', '.....##.....',
    '....####....', '...######...', '..###..###..', '.###....###.',
    '.##......##.', '............', '............', '............'],
  stock: [
    '............', '.####.#####.', '.#..#.#...#.', '.#..#.#...#.',
    '.####.#####.', '############', '............', '.#####.####.',
    '.#...#.#..#.', '.#...#.#..#.', '.#####.####.', '############'],
  bring: [
    '............', '.....##.....', '.....##.....', '.....##.....',
    '..#.####.#..', '..########..', '...######...', '.#...##...#.',
    '.#........#.', '.#........#.', '.##########.', '............'],
  hint: [
    '...######...', '..#......#..', '.#..#..#..#.', '.#..#..#..#.',
    '.#...##...#.', '..#..##..#..', '...#.##.#...', '...######...',
    '............', '...######...', '....####....', '............'],
  costs: [
    '............', '...######...', '..########..', '.###.##.###.',
    '.##......##.', '.###.##.###.', '.###.##.###.', '.##......##.',
    '.###.##.###.', '..########..', '...######...', '............'],
  c: [
    '............', '...######...', '..########..', '.###....##..',
    '.##.........', '.##.........', '.##.........', '.##.........',
    '.###....##..', '..########..', '...######...', '............'],
  'machine-code': [
    '............', '.##...#..##.', '#..#.##.#..#', '#..#..#.#..#',
    '#..#..#.#..#', '.##..###.##.', '............', '..#..##...#.',
    '.##.#..#.##.', '..#.#..#..#.', '..#.#..#..#.', '.###.##..###'],
  traces: [
    '............', '.##.........', '.####.......', '...#........',
    '...####.....', '......#.....', '......#.....', '......#####.',
    '..........#.', '.........###', '.........###', '............'],
  latest: [
    '............', '...######...', '..#......#..', '.#...#....#.',
    '.#...#....#.', '.#...#....#.', '.#...####.#.', '.#........#.',
    '.#........#.', '..#......#..', '...######...', '............'],
  win: [
    '............', '..########..', '###.######.#', '#.#.######.#',
    '#.#.######.#', '.##.######..', '...######...', '....####....',
    '.....##.....', '.....##.....', '...######...', '..########..'],
  'sign-in': [
    '............', '.....######.', '..........#.', '...#......#.',
    '...##.....#.', '#######...#.', '########..#.', '#######...#.',
    '...##.....#.', '...#......#.', '.....######.', '............'],
  'sign-out': [
    '............', '.######.....', '.#..........', '.#.....#....',
    '.#.....##...', '.#..#######.', '.#..########', '.#..#######.',
    '.#.....##...', '.#.....#....', '.######.....', '............'],
  register: [
    '............', '..####......', '.######.....', '.######.....',
    '..####...#..', '.........#..', '.#####.#####', '#######..#..',
    '#######..#..', '#######.....', '#######.....', '............'],
  password: [
    '............', '............', '..####......', '.##..##.....',
    '##....##....', '##....######', '##....######', '##....##.#.#',
    '.##..##..#.#', '..####......', '............', '............'],
  seat: [
    '............', '..##........', '..##........', '..##........',
    '..##........', '..##.####...', '..########..', '..########..',
    '..##....##..', '..##....##..', '..##....##..', '............'],
  commit: [
    '............', '.....##.....', '....####....', '....####....',
    '.....##.....', '.....##.....', '...######...', '.##########.',
    '.##########.', '............', '.##########.', '............'],
  basics: [
    '............', '.....##.....', '....####....', '...######...',
    '..########..', '.##########.', '.##......##.', '.##.##...##.',
    '.##.##.####.', '.##.##.####.', '.##.##.####.', '............'],
  command: [
    '............', '.....##.....', '....####....', '...##..##...',
    '..##.##.##..', '.##.####.##.', '#..##..##..#', '..##.##.##..',
    '.##.####.##.', '.#.##..##.#.', '..##....##..', '............'],
  freeplay: [
    '............', '.##########.', '.#........#.', '.#.##..##.#.',
    '.#.##..##.#.', '.#........#.', '.#...##...#.', '.#........#.',
    '.#.##..##.#.', '.#.##..##.#.', '.#........#.', '.##########.'],
  hacker: [
    '............', '############', '#..........#', '#.#........#',
    '#.##.......#', '#.#...###..#', '#..........#', '############',
    '.....##.....', '.....##.....', '...######...', '............'],
  lock: [
    '............', '...######...', '..##....##..', '..##....##..',
    '..##....##..', '.##########.', '.##########.', '.####..####.',
    '.####..####.', '.##########.', '.##########.', '............'],
  sound: [
    '............', '.....#......', '....##..#...', '...###...#..',
    '######.#..#.', '######..#.#.', '######..#.#.', '######.#..#.',
    '...###...#..', '....##..#...', '.....#......', '............'],
  'sound-off': [
    '............', '.....#......', '....##......', '...###......',
    '######.#...#', '######..#.#.', '######...#..', '######..#.#.',
    '...###.#...#', '....##......', '.....#......', '............'],
  'text-smaller': [
    '............', '............', '............', '..##........',
    '.####.......', '.#..#.......', '##..##.#####', '######.#####',
    '##..##......', '##..##......', '............', '............'],
  'text-larger': [
    '...##.......', '...##.......', '..####......', '..#..#...#..',
    '..#..#...#..', '.##..##.###.', '.##..##..#..', '.######..#..',
    '##....##....', '##....##....', '##....##....', '............'],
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
  flag_not_found: [
    '.eee........', '.e..ee......', '.e....e.....',
    '.e..ee......', '.eee........', '.e.....ooo..',
    '.e....oo.oo.', '.e.......oo.', '.e......oo..',
    '.e......o...', '............', '........o...'],
  supply_below: [
    '.mmm........', '.mmmmm......', '.mmmmmm.....',
    '.mmmmm......', '.mmm........', '.m.......#..',
    '.m.hh.hh.#..', '.m.hhhhh.#..', '.m..hhh#####',
    '.m...h..###.', '.........#..', '............'],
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

/** The icon of a button, by its name in `BUTTONS`. */
export function buttonIcon(name) {
  if (!Object.hasOwn(BUTTONS, name)) throw new Error(`no icon named ${name}`);
  const root = node('svg', {
    class: 'button-icon', viewBox: '0 0 12 12', 'aria-hidden': 'true',
    'data-icon': name,
  });
  root.append(drawPicture(BUTTONS[name], 0, 0, 1, ''));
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
