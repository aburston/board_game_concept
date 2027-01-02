// Runs the browser walks, each against a server of its own.
//
//     node tests/walks/run.cjs                 every walk
//     node tests/walks/run.cjs hacker zoom     those with a word in their name
//
// It runs as many at a time as WALKS says, or half as many as there are
// processors: a browser wants more than one. With WALK_SHOTS set to a
// directory, the walks that take pictures leave them there.
//
// Needs Playwright where Node can find it, such as through NODE_PATH.

const { spawn } = require('node:child_process');
const os = require('node:os');
const path = require('node:path');

const { LEVELS, OBSERVER_PASSWORD, PASSWORD, serve } = require('../served.cjs');
const { proofs, ways, hacker, programs } = require('./levels.json');

// what fits in Basics' prizes: a runner that walks forward is all a campaign
// needs to have a type
const RUNNER = { name: 'Runner', symbol: 'r', attack: 2, health: 4, energy: 10,
                 compute: 1 };
const ALWAYS = { id: 'always' };
const FORWARD = { when: ALWAYS, do: { id: 'forward' } };
const HOLD = { when: ALWAYS, do: { id: 'hold' } };
const SPRITES = ['crab', 'squid', 'ghost', 'moth', 'saucer', 'beetle', 'tank',
                 'scout'];
const MAP = { basics: LEVELS.basics };
const shots = process.env.WALK_SHOTS || null;

const walks = [];
/** A walk, by the name it is asked for: `make` readies the server it is given
    and answers what the walk is told. */
function one(name, walk, make, flags = []) {
  walks.push({ name, walk, make, flags });
}

// ---------------------------------------------------------- what is readied

/** An account that has won Basics, and so has an army. */
async function begun(s, who, ...rules) {
  await s.havingWon(who, MAP);
  if (rules.length) await s.addType(who, RUNNER, rules);
}

const workshop = (upto) => ({ ...MAP, workshop: upto });
const command = (upto) => ({ ...workshop(LEVELS.workshop), command: upto });
const FINISHED = command(LEVELS.command);

/** A loser: somebody whose army for a level is one runner. */
async function losing(s) {
  await s.havingWon('loser', workshop(1));
  await s.addType('loser', RUNNER, [FORWARD]);
  await s.arrange('loser', '2', [{ type: 'Runner', x: 7, y: 15 }], 'runner1');
}

/** An army with as much in it as there is room for. */
async function fullest(s, finished = false) {
  const who = 'fullest';
  await s.havingWon(who, finished ? { ...FINISHED } : workshop(7));
  const { vocabulary } = await s.done(who, 'GET', '/campaign/vocabulary');
  let { conditions: whens, actions: acts } = vocabulary;
  const part = ({ id, squad, asks }) => {
    const made = { id, ...(squad ? { squad: 'Type1' } : {}) };
    if (!asks) return made;
    if (asks.kind === 'order') return { ...made, value: 'goto', place: [8, 8] };
    return { ...made, value: asks.choices && asks.choices.length
      ? asks.choices[0] : asks.low || 1 };
  };
  if (finished) { whens = whens.toReversed(); acts = acts.toReversed(); }
  const cards = Array.from({ length: vocabulary.most_rules }, (_, index) => ({
    when: part(whens[index % whens.length]), do: part(acts[index % acts.length]) }));
  for (let index = 0; index < 8; index += 1) {
    await s.addType(who, { ...RUNNER, name: `Type${index}`, symbol: String(index),
                           compute: index ? 4 : finished ? 20 : 10 },
                    index ? [FORWARD, FORWARD, FORWARD] : cards);
  }
  await s.arrange(who, '8', [{ type: 'Type0', x: 7, y: 15 },
                             { type: 'Type1', x: 8, y: 15 }], 'type01');
}

/** Somebody about to play the last of Command. */
async function marshal(s) {
  await s.havingWon('marshal', command(7));
  await s.done('marshal', 'POST', '/campaign/steps/command-1/ready');
  await s.addType('marshal', { ...RUNNER, name: 'Moth', symbol: 'm', sprite: 'moth' },
                  [FORWARD]);
  await s.arrange('marshal', 'command-8', [
    { type: 'Post', x: 7, y: 15 }, { type: 'Lance', x: 6, y: 14 },
    { type: 'Lance', x: 8, y: 14 }], 'post1');
}

/** Make the save an account is playing a hardcore one, as it stands. */
async function hardcore(s, who) {
  const account = await s.account(who);
  await s.done(who, 'POST', '/campaign/saves/2/play', { hardcore: true });
  await s.done(who, 'POST', '/campaign/saves/1/play', {});
  s.inFile(`campaigns/${account}/saves.sqlite3`, (db) => {
    const index = JSON.parse(db.prepare('SELECT document FROM campaign').get().document);
    db.prepare('UPDATE campaign SET document = ?').run(
      JSON.stringify({ playing: 1, next: 2, saves: { 1: 1 }, hardcore: [1],
                       version: index.version }));
  });
}

/** Three that fight, of which the second only looks on. Answers the first
    turn there is a blow in. */
async function three(s) {
  const march = (way) => ['Walker', 'W', 1, 9, 20, 2,
    `#include <unit.h>\nint main(void) { move(${way}); return 0; }\n`];
  const seats = { 1: 'first', 2: 'listener', 3: 'third' };
  await s.aGame('three', seats, { width: 6, height: 6, budget: 200 });
  const setup = async (number, [name, symbol, attack, health, energy, compute = 0,
                                program = null], unit, x, y) =>
    s.change(seats[number], 'three', number, [
      { kind: 'add_type', name, symbol, attack, health, energy, compute, program },
      { kind: 'add_unit', type_name: name, name: unit, x, y },
      { kind: 'set_flag', unit }], true);
  await setup(1, march('EAST'), 'walker1', 0, 0);
  await setup(3, march('WEST'), 'walker3', 4, 0);
  await setup(2, ['Post', 'P', 0, 9, 9], 'post', 5, 5);
  const seat = '/games/three/players/0/turns';
  const { turns } = await s.done('admin', 'GET', seat);
  for (const turn of turns) {
    const shown = await s.done('admin', 'GET', `${seat}/${turn}`);
    if (shown.turn.events.some(({ kind }) => kind === 'attacked')) return turn;
  }
  throw new Error('nobody struck anybody');
}

const phoned = (how) => ({ phone: how === 'finger' ? 'finger' : null });

// ---------------------------------------------------------- the multiplayer page

one('the replay marks what a program ran', 'replay_marks', async (s) => {
  await s.aStockGame('stock', 'walker');
  await s.aStockGame('old', 'walker');
  // a game's record as one kept before lines were recorded
  s.inFile('games/_old/game.sqlite3', (db) => {
    for (const { turn_no: turn, record } of db.prepare('SELECT * FROM turns').all()) {
      const held = JSON.parse(record);
      for (const trace of held.traces || []) delete trace.ran;
      db.prepare('UPDATE turns SET record = ? WHERE turn_no = ?').run(
        JSON.stringify(held), turn);
    }
  });
  return { username: 'walker', seat: 2, unit: 'runner1', enemy: '1/runner1' };
});
one('turns are shown in the order they are asked for', 'turns_in_order', async (s) => {
  await s.aStockGame('stock', 'walker');
  return { username: 'walker', seat: 2 };
});
for (const part of ['fight', 'slides', 'pace', 'speeds', 'known', 'hidden']) {
  one(`units slide and turns keep the beat: ${part}`, 'movement', async (s) => {
    await s.aStockGame('stock', 'walker', 8);
    await begun(s, 'walker', FORWARD);
    return { username: 'walker', seat: 2, part };
  });
}
for (const each of ['press', 'none', 'fighting', 'told', 'result', 'units',
  'armoury', 'unkept', 'control', 'control on a phone', 'finger on a phone']) {
  const [part, phone] = each.split(' on a ');
  one(`what is heard and how it is turned down: ${each}`, 'sounds', async (s) => {
    const who = 'listener';
    await s.token(who);
    let quiet = null;
    if (part === 'told') quiet = await three(s);
    if (['press', 'none', 'fighting', 'control'].includes(part)) {
      await s.aStockGame('stock', who, 8);
    }
    if (part === 'armoury') {
      await s.aGame('open', { 1: 'rival', 2: who });
      const { units } = (await s.done(who, 'GET', '/games/open/players/2/views/units'));
      await s.change(who, 'open', 2, units.filter(({ player }) => player === 2)
        .map(({ name }) => ({ kind: 'remove_unit', name })));
    }
    if (['result', 'units', 'control', 'unkept', 'finger'].includes(part)) {
      await begun(s, who, FORWARD);
      await losing(s);
    }
    return { username: who, loser: 'loser', seat: 2, part, quiet,
             phone: phone && (part === 'finger' ? 'finger' : 'keys') };
  });
}
for (const part of ['fight', 'long', 'speeds', 'brought in', 'stalled', 'screens',
  'themes']) {
  one(`the music and the turns keep together: ${part}`, 'music', async (s) => {
    const who = 'listener';
    await s.aStockGame('stock', who);
    await s.aGame('open', { 1: 'rival', 2: who });
    await begun(s, who, FORWARD);
    if (part === 'themes') await s.havingWon(who, FINISHED);
    return { username: who, seat: 2, part, third: 'doctrine-garrison' };
  });
}
one('a crowd of sounds is not distorted', 'limits', async (s) => {
  await s.token('listener');
  return { username: 'listener' };
});
one('rows are divided into pages by what fits', 'pages', async () => ({}));
one('two fingers zoom the boards of a multiplayer game', 'multiplayer_zoom',
  async (s) => {
    await s.aStockGame('stock', 'pincher');
    for (const [gameno, width, height] of [['open', 16, 16], ['broad', 16, 10],
      ['small', 8, 8]]) {
      await s.aGame(gameno, { 1: 'rival', 2: 'pincher' }, { width, height });
    }
    return { username: 'pincher', seat: 2, phone: 'finger', shots };
  });
one('the armoury writes in the same editor', 'program_editor', async (s) => {
  await s.aGame('open', { 1: 'rival', 2: 'smith' });
  return { username: 'smith', gameno: 'open', seat: 2, shots };
});
for (const size of [[360, 640], [1280, 720]]) {
  one(`every button has an icon and its words: ${size.join('x')}`, 'buttons',
    async (s) => {
      await s.aStockGame('stock', 'presser');
      await s.aGame('open', { 1: 'rival', 2: 'presser' });
      await s.done('admin', 'POST', '/games', { gameno: 'bare' });
      await begun(s, 'presser', FORWARD);
      s.freshAdmin();
      return { username: 'presser', size, seat: 2, shots };
    });
}

// ---------------------------------------------------------- arriving, and the saves

one('a player arrives where they are wanted', 'campaign_arrival', async (s) => {
  await s.aGame('lobby1', { 1: 'veteran', 2: 'rival' });
  await s.token('observer');
  await begun(s, 'veteran');
  for (const level of ['1', '2']) {
    await s.armed('veteran', proofs[level]);
    await s.done('veteran', 'POST', `/campaign/steps/${level}/fight`);
  }
  // a fight that could be bettered
  await s.inSave('veteran', (held) => { held.steps['1'].best.points += 1; });
  await s.havingWon('master', FINISHED);
  await s.havingWon('finisher', workshop(LEVELS.workshop));
  return { observerPassword: OBSERVER_PASSWORD, gameno: 'lobby1',
           steps: LEVELS.workshop };
});
for (const [part, phone, keys] of [['choosing'], ['choosing', 'finger'],
  ['clearing'], ['clearing', 'finger'], ['clearing', null, true], ['closing'],
  ['waiting'], ['tabs'], ['icons'], ['fits'], ['observer'], ['unreachable']]) {
  one(`a save is chosen and settings opened over anything: ${part}${
    phone ? ' by finger' : ''}${keys ? ' by keyboard' : ''}`, 'campaign_saves',
  async (s) => {
    const username = part === 'observer' ? 'observer' : 'chooser';
    await s.token(username);
    if (!['observer', 'choosing'].includes(part)) await begun(s, username, FORWARD);
    if (part === 'icons') {
      await s.havingWon('chooser', workshop(1));
      await begun(s, 'again');
      await s.done('again', 'DELETE', '/campaign/saves/1');
      await begun(s, 'again');
    }
    if (part === 'closing' || part === 'waiting') await s.aStockGame('stock', 'chooser');
    return { part, username, phone: phone || null, keys: Boolean(keys), seat: 2,
             begunAgain: 'again', shots,
             password: part === 'observer' ? OBSERVER_PASSWORD : PASSWORD };
  });
}
one('a server that offers no multiplayer has no way to it', 'campaign_saves',
  async (s) => {
    await s.havingWon('loner', FINISHED);
    return { username: 'loner', part: 'alone', levels: ['1', 'doctrine-advance'] };
  }, ['--no-multiplayer', '--one-player']);

// ---------------------------------------------------------- Basics

for (const how of ['mouse', 'finger', 'keys']) {
  one(`Basics is played from registering and on into Workshop: ${how}`,
    'campaign_basics', async () => ({ username: 'voyager', how, ...phoned(how),
      levels: ways, first: proofs['1'] }));
}

/** The lines each bubble of the first attack has: what the meter held, the
    energy thinking, stepping and striking took, and the health left over. */
function linesOf([before, ticks, after], charged, step, strike, theirs) {
  const left = 2 - charged - step - strike;
  return [
    [`Meter before | ${before}`, `Thinking | the ticks it thought for | +${ticks}`,
     ...(charged ? ['Full | emptied, for 1 energy | −300'] : []),
     `Meter now | ${after} of 300`],
    ['Held | 2',
     charged ? 'Thinking | the meter filled | −1'
       : 'Thinking | the meter did not fill | 0',
     step ? 'Step | a quarter of its health of 4, rounded up | −1'
       : 'Step | it stood still | 0',
     strike ? 'Strike | its attack is 1 | −1'
       : 'Strike | it needs 1 and has 0: no strike | 0', `Left | ${left}`],
    [`Left | ${left}`, `End of turn | up to 2, every turn | +${2 - left}`,
     'Now | 2 of 2'],
    ['Had | 4', "The Stray's strike | its attack is 1 | −1", 'Now | 3 of 4'],
    ['Had | 2', strike ? "Your Pawn's strike | its attack is 1 | −1"
      : "Your Pawn's strike | it had no energy for it | 0", `Now | ${theirs} of 2`]];
}
// a square for each way the sums can go
const WAYS = [
  { square: [7, 15], bubbles: linesOf([84, 96, 180], 0, 1, 1, 1) },
  { square: [6, 14], bubbles: linesOf([156, 99, 255], 0, 0, 1, 1) },
  { square: [5, 15], bubbles: linesOf([252, 99, 51], 1, 0, 1, 1) },
  { square: [7, 14], bubbles: linesOf([288, 96, 84], 1, 1, 0, 2) }];
for (const [part, how, squares] of [
  ['sums', 'mouse', WAYS.slice(0, 2)], ['sums', 'mouse', WAYS.slice(2)],
  ['fits', 'mouse', [[7, 15], [6, 14]]], ['fits', 'mouse', [[0, 14], [15, 14]]],
  ['fits', 'mouse', [[0, 13], [15, 12]]], ['goes', 'mouse'], ['goes', 'finger'],
  ['goes', 'keys'], ['ends', 'mouse']]) {
  one(`the first attack is explained: ${part} by ${how}${squares
    ? `, ${squares.map((each) => (each.square || each).join('-')).join(' and ')}` : ''}`,
  'campaign_explain', async (s) => {
    await s.havingWon('newcomer', { basics: 1 });
    return { username: 'newcomer', part, how, squares, ...phoned(how) };
  });
}

// ---------------------------------------------------------- the workshop

one('a type is made in the workshop', 'campaign_workshop', async (s) => {
  await begun(s, 'designer');
  await begun(s, 'veteran');
  for (const level of ['1', '2']) {
    await s.armed('veteran', proofs[level]);
    await s.done('veteran', 'POST', `/campaign/steps/${level}/fight`);
  }
  return { username: 'designer', veteran: 'veteran' };
});
one('cards are put in order by mouse, by finger and by keyboard', 'campaign_order',
  async (s) => {
    await s.havingWon('sorter', workshop(1));
    await s.addType('sorter', { ...RUNNER, compute: 3 },
                    [FORWARD, { when: ALWAYS, do: { id: 'sleep', value: 1 } }, HOLD]);
    await fullest(s);
    return { username: 'sorter', many: 'fullest' };
  });
one('a level is one screen whose board does not move', 'campaign_screen', async (s) => {
  await begun(s, 'few', FORWARD);
  await s.havingWon('many', workshop(7));
  for (let index = 0; index < 8; index += 1) {
    await s.addType('many', { ...RUNNER, name: `Type${index}`, symbol: String(index),
                              compute: 4 }, [FORWARD, FORWARD, FORWARD]);
  }
  return { few: 'few', many: 'many' };
});
for (const size of [[360, 640], [360, 740], [768, 1024], [1280, 720], [1280, 800],
  [1366, 600]]) {
  one(`nothing in the campaign scrolls and nothing is lost: ${size.join('x')}`,
    'campaign_fits', async (s) => {
      await fullest(s);
      return { username: 'fullest', sizes: [size] };
    });
}
for (const size of [[360, 640], [1280, 720]]) {
  one(`an army of any size and the whole map fit: ${size.join('x')}`, 'campaign_fits',
    async (s) => {
      await fullest(s, true);
      for (let index = 8; index < 20; index += 1) {
        await s.addType('fullest', { ...RUNNER, name: `Type${index}`,
                                     symbol: String.fromCharCode(57 + index) }, [FORWARD]);
      }
      return { username: 'fullest', sizes: [size], short: true };
    });
}
one('a window too small or a letter too large scrolls', 'campaign_enlarged',
  async (s) => { await fullest(s); return { username: 'fullest' }; });
one('a narrow level has two sides', 'campaign_sides',
  async (s) => { await fullest(s); return { username: 'fullest' }; });
one('what is changed is kept and a fight waits for it', 'campaign_kept', async (s) => {
  await begun(s, 'hasty', FORWARD);
  return { username: 'hasty' };
});
one('a type edited on one level is left alone on the others', 'campaign_versions',
  async (s) => {
    await s.havingWon('refiner', workshop(4));
    await s.addType('refiner', RUNNER, [FORWARD]);
    for (const level of ['2', '3', '4']) {
      await s.arrange('refiner', level, [{ type: 'Runner', x: 7, y: 15 }], 'runner1');
    }
    return { username: 'refiner' };
  });
one('a formation is arranged on the level\'s board', 'campaign_formation', async (s) => {
  await begun(s, 'arranger', FORWARD);
  return { username: 'arranger', enemies: [{ type: 'Post', name: 'post1', x: 7, y: 0 }] };
});
one('a fight is shown and its end told only at its end', 'campaign_showing', async (s) => {
  await begun(s, 'fighter', FORWARD);
  await losing(s);
  return { username: 'fighter', loser: 'loser' };
});
one('a fight is studied with what each card did', 'campaign_study', async (s) => {
  await begun(s, 'student', FORWARD);
  await begun(s, 'sleeper', { when: ALWAYS, do: { id: 'sleep', value: 5 } }, FORWARD);
  await begun(s, 'halter');
  await s.addType('halter', { name: 'Mite', symbol: 'm', attack: 1, health: 1, energy: 6,
                              compute: 1 }, [FORWARD, FORWARD]);
  await s.arrange('halter', '1', [{ type: 'Mite', x: 7, y: 15 },
                                  { type: 'Mite', x: 7, y: 14 }], 'mite1');
  return { username: 'student', sleeper: 'sleeper', halter: 'halter' };
});
one('a large board is worked with a finger', 'campaign_finger', async (s) => {
  await s.havingWon('thumb', workshop(1));
  await s.addType('thumb', RUNNER, [FORWARD]);
  return { username: 'thumb', phone: 'finger' };
});
for (const how of ['mouse', 'finger', 'keys']) {
  one(`a large board is zoomed in on: ${how}`, 'campaign_zoom', async (s) => {
    await s.havingWon('near', workshop(1));
    await s.addType('near', RUNNER, [FORWARD]);
    return { username: 'near', how, ...phoned(how), shots };
  });
  one(`a hardcore save shows what its army knows: ${how}`, 'campaign_hardcore',
    async (s) => {
      await s.token('blind');
      await begun(s, 'veteran');
      await hardcore(s, 'veteran');
      return { username: 'blind', how, keys: how === 'keys', veteran: 'veteran',
               other: 'basics-8', ...phoned(how), shots };
    });
}

// ---------------------------------------------------------- whole chapters

const proven = (...keys) => ({ sprites: SPRITES, levels: keys.map((key) => proofs[key]) });
const first = (chapter, from, to) => Array.from({ length: to - from + 1 },
  (_, index) => `${chapter}${from + index}`);

one('Workshop is played from its first level to its last', 'campaign_levels', async (s) => {
  await begun(s, 'voyager');
  return { username: 'voyager', keys: false, ...proven(...first('', 1, LEVELS.workshop)) };
});
for (const [from, to] of [[1, 3], [4, 5], [6, 7], [8, 8]]) {
  one(`Command is played from its first level to its last: ${from} to ${to}`,
    'campaign_levels', async (s) => {
      await s.havingWon('voyager', command(from - 1));
      return { username: 'voyager', keys: false, on: to < LEVELS.command, shots,
               ...proven(...first('command-', from, to)) };
    });
}
for (let number = 9; number <= 16; number += 1) {
  one(`the harder half of Freeplay is won by building an army: ${number}`,
    'campaign_levels', async (s) => {
      await s.havingWon('voyager', FINISHED);
      return { username: 'voyager', keys: false, freeplay: true, shots,
               ...proven(`freeplay-${number}`) };
    });
}
for (const [what, phone, keys] of [['a whole level is played on a phone: finger', 'finger', false],
  ['a whole level is played on a phone: keys', 'keys', true],
  ['a whole level is played from the keyboard alone', null, true]]) {
  one(what, 'campaign_levels', async (s) => {
    await s.havingWon('commuter', workshop(1));
    return { username: 'commuter', phone, keys, ...proven('2') };
  });
}
one('a level of Freeplay leads back to the map', 'campaign_freeplay', async (s) => {
  await s.havingWon('master', workshop(LEVELS.workshop));
  await s.armed('master', proofs['6']);
  await s.arrange('master', 'doctrine-advance',
    proofs['6'].units.map(({ type, x, y }) => ({ type, x, y })), proofs['6'].flag.name);
  return { username: 'master',
           level: { key: 'doctrine-advance', number: 1, name: 'Advance' } };
});

// ---------------------------------------------------------- Command

const HANDS = [['mouse', null, false, null], ['finger', 'finger', false, null],
  ['keys', 'keys', true, null], ['1280x720', null, false, [1280, 720]]];

one('Command is begun with a finger from the last of Workshop', 'campaign_command',
  async (s) => {
    await s.havingWon('beginner', workshop(LEVELS.workshop - 1));
    await s.armed('beginner', proofs[LEVELS.workshop]);
    return { username: 'beginner', part: 'on', phone: 'finger', shots,
             second: { rules: [{ when: ALWAYS, do: { id: 'order', squad: 'Lance2',
                                                     value: 'guard' } }, HOLD] } };
  });
for (const [hand, phone, keys, size] of HANDS) {
  one(`an order is built from who, what and where: ${hand}`, 'campaign_command',
    async (s) => {
      await marshal(s);
      return { username: 'marshal', part: 'card', phone, keys, size, hardcore: false, shots };
    });
  one(`a card that cannot work says so: ${hand}`, 'campaign_command', async (s) => {
    await s.havingWon('marshal', command(7));
    const lances = { id: 'order', squad: 'Lance' };
    await s.addType('marshal', { name: 'Post', symbol: 'P', attack: 1, health: 5, energy: 5,
                                 compute: 10, sprite: 'crab' },
      [{ when: ALWAYS, do: { ...lances, value: 'line', place: 16 } },
       { when: { id: 'formed_up', squad: 'Lance' }, do: { ...lances, value: 'flag' } }, HOLD]);
    await s.addType('marshal', { name: 'Lance', symbol: 'L', attack: 5, health: 8, energy: 14,
                                 compute: 8, sprite: 'tank' },
      [{ when: ALWAYS, do: { id: 'obey' } }, { when: ALWAYS, do: { id: 'report' } }, HOLD]);
    await s.arrange('marshal', 'command-6', [{ type: 'Post', x: 7, y: 15 },
      ...[4, 5, 10, 11].map((x) => ({ type: 'Lance', x, y: 12 }))], 'post1');
    return { username: 'marshal', part: 'warned', phone, keys, size, shots };
  });
}
one('an order is built where only their flag is known', 'campaign_command', async (s) => {
  await marshal(s);
  await hardcore(s, 'marshal');
  return { username: 'marshal', part: 'card', phone: null, keys: false, size: null,
           hardcore: true, shots };
});
for (const phone of [null, 'finger']) {
  one(`a unit studied says what it was told and by whom${phone ? ': finger' : ''}`,
    'campaign_command', async (s) => {
      await marshal(s);
      return { username: 'marshal', part: 'study', phone, shots };
    });
}

// ---------------------------------------------------------- Hacker

for (const [hand, phone, keys, size] of [['mouse', null, false, [1280, 720]],
  ['finger', 'finger', false, null], ['keys', 'keys', true, null]]) {
  for (const part of ['first', 'types', 'study', 'sizes']) {
    one(part === 'sizes' ? `the text of a program is made smaller: ${hand}`
      : `Hacker is played in code: ${part} by ${hand}`, 'campaign_hacker', async (s) => {
      if (part === 'types') await begun(s, 'hacker', FORWARD);
      else await s.token('hacker');
      return { username: 'hacker', part, phone, keys, size, shots,
               programs: part === 'sizes' ? {} : programs };
    });
  }
}
for (const [phone, size] of [[null, [1280, 720]], ['finger', null]]) {
  one(`a program is typed without being disturbed${phone ? ': finger' : ''}`,
    'campaign_hacker', async (s) => {
      await s.token('typist');
      return { username: 'typist', part: 'typing', phone, size, programs: {}, shots };
    });
  one(`the last of Hacker is won in code${phone ? ': finger' : ''}`, 'campaign_hacker',
    async (s) => {
      await s.havingWon('hacker', { ...MAP, hacker: 7 });
      return { username: 'hacker', part: 'last', phone, solution: hacker, shots };
    });
}

// ---------------------------------------------------------- running them

async function run({ walk, make, flags }) {
  const s = await serve({ flags });
  try {
    const args = { base: s.base, password: PASSWORD, ...await make(s) };
    await new Promise((resolve, reject) => {
      let said = '';
      const walking = spawn(process.execPath, [path.join(__dirname, `${walk}.cjs`),
                                               JSON.stringify(args)],
                            { cwd: __dirname, timeout: 180000 });
      for (const out of [walking.stdout, walking.stderr]) {
        out.on('data', (words) => { said += words; });
      }
      walking.on('exit', (code) => (code === 0 ? resolve()
        : reject(new Error(said.trim() || `it ended with ${code}`))));
    });
  } finally {
    await s.stop();
  }
}

async function main(words) {
  const asked = walks.filter(({ name }) => !words.length
    || words.some((word) => name.toLowerCase().includes(word.toLowerCase())));
  // `PART=2/4` is the second of four parts of them, for four machines
  const [part, parts] = (process.env.PART || '1/1').split('/').map(Number);
  const mine = asked.filter((_, at) => at % parts === part - 1);
  const waiting = [...mine];
  const failed = [];
  const worker = async () => {
    for (let each = waiting.shift(); each; each = waiting.shift()) {
      const began = Date.now();
      let why = null;
      try { await run(each); } catch (error) { why = error.message; }
      if (why) failed.push(each.name);
      console.log(`${why ? 'FAILED' : 'ok'}  ${each.name}  (${
        ((Date.now() - began) / 1000).toFixed(1)}s)${why ? `\n${why}` : ''}`);
    }
  };
  const many = Number(process.env.WALKS) || Math.max(1, Math.floor(os.availableParallelism() / 2));
  await Promise.all(Array.from({ length: many }, worker));
  console.log(`\n${mine.length - failed.length} of ${mine.length} walks passed`);
  for (const name of failed) console.log(`  failed: ${name}`);
  process.exit(failed.length || !mine.length ? 1 : 0);
}

main(process.argv.slice(2));
