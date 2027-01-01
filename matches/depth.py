#!/usr/bin/env python3
"""How deep is the game? A league of armies, bred at equal points and fought.

    python matches/depth.py                     a usual reading
    python matches/depth.py --seeds 5 6 7 8     the same from other seeds
    python matches/depth.py --size small        seconds, to see one
    python matches/depth.py --enter mine.yaml   with an army of your own
    python matches/depth.py --help              everything it takes

A game a player can stay with has a ladder: a better army beats a worse one,
and a better one still beats that. Whether this game has one cannot be seen
by playing it, so it is measured, the same way every time.

**The league.** Armies are bred in runs that never meet. A run begins with
one fresh army. In each generation new armies - changed copies of the run's
newest champions, and fresh ones - fight every army of the bench and then
the champions of their own run, the newest and some spread over the older,
each pairing once from either seat. The one that wins most and loses least
over all of them becomes the next champion. When every run is bred,
champions of every run fight a round robin, and the figures of a reading
are drawn from that alone.

**The bench and the armies held back.** Two lists of armies written by hand
fight the round robin beside the champions. The bench is the files under
`matches/bench/`, each one plain idea made of cards. Every new army of a
run fights it, so that a champion is an army that has been held to plain
play, and no run begins from it: the new armies of a first generation are
all fresh. The armies held back are the doctrines the game ships that have
units of their own, and no run meets one. An army of either is in no band
and counts toward no tier, and one the game refuses at the budget of a
reading takes no part.

Four ways of breeding against the bench were judged on eight readings of
the game, and this is the one kept. `matches/RESULTS-BENCH.md` is the
judging.

**The figures.** `Fair` is how many pairings changed their winner with the
seat, and `Decided` how many fights had one. `Tiers` is the ladder: champions
are sorted into bands by how long their run had been bred - generation 1, 2
to 3, 4 to 7, each twice as long - and a tier is a band that beats the tier
below twice as often as it loses, against runs it never met. `Counters` is
the width: of the threes in which every pairing has a winner, how many beat
each other in a circle. The best all-rounder is the army with the best
record, and the mix the shares of armies that no army beats. `Bench` is how
the champions of the last band stand against plain play: the pairings they
won and lost with the bench, and with the armies held back. Where they lost
more than they won against either, the reading says at its head that its
champions are short of plain play.

**What a reading is, and is not.** A fight is the game's: it is resolved by
`Campaign.duel`, with the calls a campaign fight is resolved with, and
nothing here decides a result. The seed chooses which armies are tried and
nothing within a fight, so the same seeds give the same reading on any
number of cores. Breeding is a weak player, so a reading is the least depth
the game has and never the most; what it is good for is setting two sets of
rules side by side under the same breeding.

**Sight.** Where the game has it, the armies bred may see: a fresh army
may begin with a scout that sees, a watch post or a sentry, and a change
may give any type a step more or less of sight. A reading then has a
seventh figure, `Sight`: how many of its champions field a unit that sees,
what they spent on it, and the share of the mix that is armies that see. In
a game with no sight the league breeds as it did and says nothing of it.

The league knows three things of a game - a fresh army, a changed copy of
one, and the result of a fight - and the tests measure it on made-up games
whose depth is known before they trust it with this one.
"""

import argparse
import collections
import copy
import csv
import itertools
import json
import multiprocessing
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
from board_game_concept import campaign as content  # noqa: E402
from board_game_concept.domain import Player, placement, rule_program  # noqa: E402
from board_game_concept.service import campaign  # noqa: E402
from board_game_concept.service.errors import GameError  # noqa: E402
from board_game_concept.storage.campaign_store import (  # noqa: E402
    make_campaign_store)

# the breeding a reading was taken with, by number. Anything that changes
# which armies are tried from the same seeds - what a fresh army begins as,
# what a change may do, who a new army fights, how a champion is chosen - is
# another breeding, and a reading taken with one is not to be set beside a
# reading taken with another.
#
# What each number was. The last three were judged against the first and
# each other in `matches/RESULTS-BENCH.md`, at a commit that had all four,
# and 4 is the one kept:
#   1  a new army fought champions of its own run and nothing else. The
#      first readings of the game were taken with it, before there was a
#      bench
#   2  it fought every army of the bench as well, and the whole bench stood
#      among the new armies of a run's first generation
#   3  as 2, with one army of the bench standing there, chosen by the run's
#      seed, where 2 had the whole of it
#   4  it fights every army of the bench as well, and the new armies of a
#      first generation are all fresh
BREEDING = 4

# how much is bred: so many runs, of so many generations, of so many new
# armies each
Size = collections.namedtuple('Size', 'runs generations new')
SIZES = {'small': Size(2, 3, 6),
         'usual': Size(4, 63, 16),
         'long': Size(4, 255, 16)}

# of a generation's new armies, the parts in four that are changed copies of
# champions. The rest are fresh
CHANGED_IN_FOUR = 3
# the newest champions a changed army may be a copy of
PARENTS = 4
# who a new army fights: the newest champions of its run, and so many
# spread evenly over the older ones
NEWEST = 3
OLDER = 5
# how many champions of each band of each run fight the round robin
TAKEN = 6
# a tier beats the tier below this many times as often as it loses, and a
# comparison of fewer pairings with a winner than this is too small to say
TIMES = 2
ENOUGH = 20
# the mix is played out for this many best replies, and a share of it is
# worth counting from this many parts in a hundred
ROUNDS = 20000
PARTS = 2

# who won a fight, of the two armies as they were given
FIRST, SECOND = campaign.FIRST, campaign.SECOND


class Draw:
    """What a seed decides: which armies are tried.

    Everything is drawn from the standard generator's `random()`, which is
    the one thing it promises to keep the same from one version of Python
    to the next, so that a seed means the same reading wherever it is taken.
    """

    def __init__(self, seed):
        self._next = random.Random(int(seed)).random

    def below(self, many):
        """A whole number from 0 up to, and not, `many`."""
        return int(self._next() * many)

    def between(self, low, high):
        """A whole number from `low` to `high`, either included."""
        return low + self.below(high - low + 1)

    def pick(self, things):
        return things[self.below(len(things))]

    def chance(self, share):
        """True this share of the time."""
        return self._next() < share


# ----------------------------------------------------------------- fights

_PLAYED = None


def _begin(game):
    """Give a worker process the game it fights."""
    global _PLAYED                      # pylint: disable=global-statement
    _PLAYED = game


def _fight(pair):
    return _PLAYED.fight(*pair)


class Fights:
    """The fights of a reading, fought on so many worker processes.

    Called with pairs of armies, it answers the result of each in the order
    they were given, whichever finished first, and counts them. One worker
    is this process itself.
    """

    def __init__(self, game, workers=1):
        self.game = game
        self.workers = max(1, int(workers))
        self.fought = 0
        self._pool = None

    def __enter__(self):
        if self.workers > 1:
            # begun afresh and not forked, as whoever asks may have threads
            self._pool = ProcessPoolExecutor(
                self.workers, multiprocessing.get_context('spawn'),
                initializer=_begin, initargs=(self.game,))
        return self

    def __exit__(self, *_error):
        if self._pool is not None:
            self._pool.shutdown()
            self._pool = None

    def __call__(self, pairs):
        pairs = list(pairs)
        self.fought += len(pairs)
        if self._pool is None:
            return [self.game.fight(first, second) for first, second in pairs]
        share = max(1, len(pairs) // (self.workers * 8))
        return list(self._pool.map(_fight, pairs, chunksize=share))


def winner_of(result):
    """Who won a fight, from what a game answers of it: the winner alone,
    or the winner and then whatever else the game says."""
    return result[0] if isinstance(result, (tuple, list)) else result


def paired(there, back):
    """A pairing of two armies from its two fights: `there` with the first
    army in the first seat, and `back` with the second. Who won it and
    whether the fights agreed, as the game's own rule has it."""
    return campaign.pairing_won(
        winner_of(there),
        {FIRST: SECOND, SECOND: FIRST}.get(winner_of(back)))


# --------------------------------------------------------------- breeding

def spread(things, many):
    """Up to so many of these, spread evenly from the first to the last."""
    things = list(things)
    if len(things) <= many:
        return things
    last, steps = len(things) - 1, many - 1
    return [things[(2 * index * last + steps) // (2 * steps)]
            for index in range(many)]


def opponents(champions):
    """Who a new army of a run fights: the newest champions, and some spread
    over the older ones."""
    champions = list(champions)
    return spread(champions[:-NEWEST], OLDER) + champions[-NEWEST:]


def score(results):
    """What a new army's fights come to: those it won less those it lost.
    `results` is its pairings in turn, each the fight it fought from the
    first seat and then the one from the second."""
    total = 0
    for there, back in results:
        total += {FIRST: 1, SECOND: -1}.get(winner_of(there), 0)
        total += {SECOND: 1, FIRST: -1}.get(winner_of(back), 0)
    return total


def best_of(results):
    """Which new army of a generation becomes the champion, by its number.
    `results` is each one's pairings, against the same opponents in the same
    order, the newest last. The best is the one that won most and lost
    least; of equals, the one that did better against the newest; and of
    those, the first made."""
    return max(range(len(results)), key=lambda made: (
        score(results[made]), score(results[made][-1:]), -made))


def breed(game, seed, size, fights, told=None, *, bench=()):
    """One run: its champions, one for each generation, in order.

    The run begins with one fresh army, which the first generation fights
    and which is no champion. Each generation has new armies - changed
    copies of the newest champions, and fresh ones - fight every army of
    `bench` and then champions old and new, every pairing from both seats,
    and the one that does best over all of them is the next champion. No
    army of the bench is a new army: those of a first generation are all
    fresh. Nothing but `seed`, the bench and the game decides who the
    champions are.
    """
    draw = Draw(seed)
    first = game.fresh(draw)
    bench = list(bench)
    champions = []
    for generation in range(1, size.generations + 1):
        parents = champions[-PARENTS:]
        new = [game.changed(draw.pick(parents), draw)
               for _ in range(size.new * CHANGED_IN_FOUR // 4 if parents
                              else 0)]
        new += [game.fresh(draw) for _ in range(size.new - len(new))]
        # the bench first, and the newest champion still last: it is the
        # one that decides between two new armies that are level
        met = bench + (opponents(champions) or [first])
        fought = iter(fights(
            pair for army in new for other in met
            for pair in ((army, other), (other, army))))
        results = [[(next(fought), next(fought)) for _ in met] for _ in new]
        champions.append(new[best_of(results)])
        if told is not None:
            told(generation, size.generations)
    return champions


# ------------------------------------------------------------ round robin

# one army of the round robin. A champion has the run it was bred in, from
# 1, its generation and its band, from 0. Any other army has none of the
# three, and says what it is there as: of the bench, held back or, where it
# says nothing, entered
Entry = collections.namedtuple('Entry', 'name army run generation band kind',
                               defaults=(None, None, None, None))
CHAMPION, BENCH, HELD_BACK, ENTERED = (
    'champion', 'bench', 'held back', 'entered')


def there_as(entry):
    """What an army of the round robin is there as: a champion, an army of
    the bench, an army held back or an army entered."""
    if entry.run is not None:
        return CHAMPION
    return entry.kind or ENTERED


# the name a champion goes by, which no other army of a round robin may
CHAMPIONS = r'r\d+g\d+'


def bands(generations):
    """The bands of so many generations, each as its first and its last:
    generation 1, then 2 to 3, 4 to 7 and so on, each twice as long as the
    one before, and the last cut short where the generations end."""
    found, first = [], 1
    while first <= generations:
        found.append((first, min(2 * first - 1, generations)))
        first *= 2
    return found


def taken(runs):
    """The champions that fight the round robin: of each run, up to so many
    of each band, spread evenly. `runs` is each run's champions in order."""
    entries = []
    for run, champions in enumerate(runs, 1):
        width = len(str(len(champions)))
        for band, (first, last) in enumerate(bands(len(champions))):
            for generation in spread(range(first, last + 1), TAKEN):
                entries.append(Entry(
                    f'r{run}g{generation:0{width}}',
                    champions[generation - 1], run, generation, band))
    return entries


def round_robin(entries, fights):
    """Every army against every other, from both seats: the two results of
    each pairing by the places of its armies, lower first, with the first
    result the one the lower fought from the first seat."""
    pairs = list(itertools.combinations(range(len(entries)), 2))
    fought = iter(fights(
        pair for one, other in pairs
        for pair in ((entries[one].army, entries[other].army),
                     (entries[other].army, entries[one].army))))
    return {pair: (next(fought), next(fought)) for pair in pairs}


def beaten(results, many):
    """Who beat whom, as a square of numbers: 1 where the army of the row
    won its pairing with the army of the column, -1 where it lost, and 0
    where nobody won or there was no pairing."""
    beat = [[0] * many for _ in range(many)]
    for (one, other), (there, back) in results.items():
        winner, _agreed = paired(there, back)
        if winner is not None:
            won, lost = (one, other) if winner == FIRST else (other, one)
            beat[won][lost], beat[lost][won] = 1, -1
    return beat


# ---------------------------------------------------------------- figures

def fair(results):
    """How many pairings changed with the seat, and of how many."""
    return (sum(not paired(there, back)[1]
                for there, back in results.values()), len(results))


def decided(results):
    """How many fights had a winner, and of how many."""
    fights = [fight for pairing in results.values() for fight in pairing]
    return (sum(winner_of(fight) is not None for fight in fights),
            len(fights))


def compared(entries, beat, later, earlier):
    """A band against an earlier one, in pairings between armies of
    different runs: how many its armies won, lost, and neither."""
    tally = collections.Counter()
    for one, mine in enumerate(entries):
        for other, theirs in enumerate(entries):
            if (mine.band == later and theirs.band == earlier
                    and mine.run != theirs.run):
                tally[beat[one][other]] += 1
    return tally[1], tally[-1], tally[0]


def tiers(entries, beat):
    """The ladder. Counting from the first band, the next tier is the first
    later band that beats the tier below `TIMES` as often as it loses, in
    pairings between different runs, of which `ENOUGH` have a winner.

    Answers the bands that are tiers, the first among them; the most tiers
    there could be above the first; every band against every earlier one as
    `compared` counts them; and the comparisons with the tier below that
    were too small to say.
    """
    many = 1 + max((entry.band for entry in entries
                    if entry.band is not None), default=0)
    table = {(later, earlier): compared(entries, beat, later, earlier)
             for later in range(many) for earlier in range(later)}
    found, too_few = [0], []
    for band in range(1, many):
        won, lost, _neither = table[band, found[-1]]
        if won + lost < ENOUGH:
            too_few.append((band, found[-1]))
        elif won >= TIMES * lost:
            found.append(band)
    return {'tiers': found, 'found': len(found) - 1, 'most': many - 1,
            'table': table, 'too_few': too_few}


def counters(members, beat):
    """The width: of the threes of these armies in which every pairing has
    a winner, how many beat each other in a circle. Answers the circular
    ones and then all of them."""
    circular = threes = 0
    for one, two, three in itertools.combinations(members, 3):
        first, second, third = (beat[one][two], beat[two][three],
                                beat[three][one])
        if first and second and third:
            threes += 1
            circular += first == second == third
    return circular, threes


def records(members, beat):
    """The pairings each of these armies won and lost against the others,
    by its place."""
    return {one: (sum(beat[one][other] == 1 for other in members),
                  sum(beat[one][other] == -1 for other in members))
            for one in members}


def all_rounder(members, beat):
    """The army with the best record: the most pairings won less lost, then
    the fewest lost, then the earliest. Its place, and its record."""
    record = records(members, beat)
    best = min(members, key=lambda one: (
        record[one][1] - record[one][0], record[one][1], one))
    return best, record[best]


def mix(members, beat, start):
    """The shares of a mix of these armies that no one of them beats.

    Found by playing it out: from `start`, the army that does best against
    all those chosen so far is chosen next, `ROUNDS` times over, the
    earliest of equals. The share of an army is how often it was chosen.
    Answers the shares by place, and the most any army gains against the
    mix, in pairings won less lost to the pairing, which is nothing for a
    mix that is exact.
    """
    members = list(members)
    gains = dict.fromkeys(members, 0)
    chosen = collections.Counter()
    pick = start
    for _ in range(ROUNDS):
        chosen[pick] += 1
        row = beat[pick]
        for other in members:
            gains[other] -= row[other]
        pick = max(members, key=gains.__getitem__)
    shares = {one: chosen[one] / ROUNDS for one in members if chosen[one]}
    return shares, max(gains.values()) / ROUNDS


def plain_play(entries, beat, last, listed):
    """The Bench figure: how the champions of the last band stand against
    the armies of the bench, and against the armies held back.

    For each such army, the pairings the last band won and lost with it
    beside its own record and place, as `listed` gives them; the two sums,
    each as won, lost and of how many pairings; how many champions the last
    band is; and whether they are short of plain play, which they are where
    either sum has more lost than won.
    """
    each, sums = [], {}
    for kind in (BENCH, HELD_BACK):
        members = [one for one, entry in enumerate(entries)
                   if there_as(entry) == kind]
        won = lost = 0
        for one in members:
            theirs = (sum(beat[champion][one] == 1 for champion in last),
                      sum(beat[champion][one] == -1 for champion in last))
            each.append(dict(listed(one), kind=kind, last=theirs))
            won, lost = won + theirs[0], lost + theirs[1]
        sums[kind] = (won, lost, len(members) * len(last))
    return {'each': each, 'against': sums, 'last': len(last),
            'short': any(lost > won for won, lost, _of in sums.values())}


# -------------------------------------------------------------- a reading

def figures(entries, results):
    """The figures of a round robin, each with the counts it comes from.

    Fair, Decided, the best all-rounder and the mix are of every army that
    fought it. Tiers and Counters are of the champions: an army of the
    bench, one held back and one that was entered are in no band, and each
    is listed with its record and its place. Bench is how the champions of
    the last band stand against the first two.
    """
    everyone = list(range(len(entries)))
    champions = [place for place in everyone
                 if entries[place].run is not None]
    beat = beaten(results, len(entries))
    ladder = tiers(entries, beat)
    last = [place for place in champions
            if entries[place].band == ladder['most']]
    best, (won, lost) = all_rounder(everyone, beat)
    shares, gain = mix(everyone, beat, best)
    record = records(everyone, beat)
    order = sorted(everyone, key=lambda one: (
        record[one][1] - record[one][0], record[one][1], one))

    def listed(one):
        return {'name': entries[one].name, 'won': record[one][0],
                'lost': record[one][1], 'of': len(entries) - 1,
                'place': order.index(one) + 1}

    return {
        'armies': len(entries),
        'fair': fair(results),
        'decided': decided(results),
        'tiers': ladder,
        'counters': {'all': counters(champions, beat),
                     'last': counters(last, beat)},
        'best': {'name': entries[best].name, 'won': won, 'lost': lost,
                 'of': len(entries) - 1},
        'mix': {'shares': sorted(((entries[one].name, share)
                                  for one, share in shares.items()),
                                 key=lambda held: (-held[1], held[0])),
                'holding': sum(share * 100 >= PARTS
                               for share in shares.values()),
                'largest': max(shares.values()),
                'gain': gain},
        'records': {entries[one].name: record[one] for one in everyone},
        'entered': [listed(one) for one in everyone
                    if there_as(entries[one]) == ENTERED],
        'bench': plain_play(entries, beat, last, listed),
    }


def read(game, size, seeds, entered=(), workers=1, told=None, *,
         bench=(), held_back=()):
    """Take a reading of a game: breed a run from each seed, fight the
    round robin, and work out the figures.

    `game` is anything with `fresh(draw)`, `changed(army, draw)` and
    `fight(first, second)`, which answers `FIRST`, `SECOND` or None for the
    winner, alone or followed by whatever else it says of the fight.
    `entered`, `bench` and `held_back` are armies to fight the round robin
    besides the champions, each a name and the army: those somebody asked
    for, those of the bench, which every new army of every run fights, and
    those no run is to meet. `told`, if given, is called with a line as the
    work goes on.
    """
    seeds = [int(seed) for seed in seeds]
    if len(seeds) < 2 or len(set(seeds)) != len(seeds):
        raise ValueError('a reading is of two runs or more, each from a '
                         'seed of its own')
    names = [name for name, _army in entered]
    if len(set(names)) != len(names):
        raise ValueError('two armies are entered under one name')
    others = [(name, army, kind) for kind, armies in (
        (BENCH, bench), (HELD_BACK, held_back), (None, entered))
        for name, army in armies]
    names = [name for name, _army, _kind in others]
    if len(set(names)) != len(names) or any(
            re.fullmatch(CHAMPIONS, name) for name in names):
        raise ValueError('two armies of the round robin would go by one '
                         'name')
    say = told or (lambda line: None)
    with Fights(game, workers) as fights:
        runs = []
        for number, seed in enumerate(seeds, 1):
            runs.append(breed(
                game, seed, size, fights,
                lambda generation, of, number=number: say(
                    f'run {number} of {len(seeds)}: generation '
                    f'{generation} of {of}'),
                bench=[army for _name, army in bench]))
        bred = fights.fought
        entries = taken(runs) + [Entry(name, army, kind=kind)
                                 for name, army, kind in others]
        say(f'the round robin of {len(entries)} armies')
        results = round_robin(entries, fights)
        fought = fights.fought
    return {'breeding': BREEDING, 'size': size, 'seeds': seeds,
            'runs': runs, 'bred': bred, 'fought': fought,
            'entries': entries, 'results': results,
            'figures': figures(entries, results)}


# ---------------------------------------------- the game: armies of cards

# what a new two-player game gives each side to spend
BUDGET = Player.DEFAULT_BUDGET

# the squares of an army's own half, each a column and a depth from its own
# edge, as an army is written
SQUARES = tuple(
    (column, depth)
    for depth in range(len(placement.rows(
        campaign.PLAYER_SEAT, campaign.SEATS, campaign.SIZE_Y)))
    for column in range(campaign.SIZE_X))

# the most types an army is bred with
MAX_TYPES = 8

# where a statistic is drawn and changed within. What a type may be is the
# game's to say, and it is asked of every army: these only keep the drawing
# from places it is sure to refuse
RANGES = {'attack': (0, 10), 'health': (1, 10), 'energy': (0, 100),
          'compute': (0, rule_program.MAX_COMPUTE)}

# how far a type may be made to see, where the game has sight: nothing in a
# game that has none, and then no army is drawn or changed any other way
# than it was, and nothing is said of sight
SIGHTS = tuple(getattr(campaign, 'SIGHTS', ()))
# the statistics a change may move, and sight among them where there is any
STATISTICS = campaign.DESIGN + (('sight',) if SIGHTS else ())
if SIGHTS:
    RANGES['sight'] = (0, SIGHTS[-1])

# how often a changed copy is tried again before the army is left as it is,
# and a fresh army drawn again before there is said to be none
TRIES = 50
DRAWS = 200

# what a fresh army's types begin as: the four stock doctrines, the
# headquarters and the soldier that Command gives ready made, a wall and a
# turret. Each has the name and symbol its type goes by and the attack it
# is drawn with
Kind = collections.namedtuple('Kind', 'name symbol attack')
KINDS = {
    'hunter': Kind('Hunter', 'h', (1, 10)),
    'explorer': Kind('Explorer', 'e', (0, 4)),
    'vanguard': Kind('Vanguard', 'v', (1, 10)),
    'warden': Kind('Warden', 'w', (1, 10)),
    'headquarters': Kind('Post', 'P', (0, 4)),
    'soldier': Kind('Lance', '!', (1, 10)),
    'wall': Kind('Wall', 'W', (0, 0)),
    'turret': Kind('Turret', 'T', (1, 10)),
}
# and where the game has sight, the three things a type that sees may be:
# a scout that walks at what is unknown and strikes nothing, a watch post
# that does nothing but see, and a sentry - a headquarters that sees,
# strikes back and never moves, with the alarm of Command first among its
# cards
if SIGHTS:
    KINDS.update({
        'lookout': Kind('Lookout', 'O', (0, 0)),
        'watch': Kind('Watch', 'I', (0, 0)),
        'sentry': Kind('Sentry', 'S', (1, 4)),
    })
# the alarm, as the level of Command that teaches it has it: when the
# nearest enemy is within two squares of my flag, everyone is to meet it
ALARM = {'when': {'id': 'flag_threatened', 'value': 2},
         'do': {'id': 'order', 'squad': rule_program.EVERYONE,
                'value': 'meet'}}
# the kinds that do not think, those a fresh army has only a few of, those
# that give the orders, and those the flag is safest with
STAND = ('wall', 'turret', 'watch')
FEW = STAND + ('lookout',)
COMMAND = ('headquarters', 'sentry')
KEEP = ('headquarters', 'sentry', 'warden', 'wall', 'turret')
# what a second type of a kind is called after its kind's own name, and what
# it is drawn as where its kind's own symbol is taken: nothing a type of
# the stock army is drawn as, which a seat played through the roles is
# handed
LATER = 'BCDEFGH'
SPARE = '23456789abcdfgijklmnqstuxyz'

# every card there is to draw: each condition, each action, and of the card
# that gives an order one for each order it may give
CONDITIONS = tuple(rule_program.CONDITIONS)
ACTIONS = tuple((action, None) for action in rule_program.ACTIONS
                if action != 'order') + tuple(
                    ('order', order) for order in rule_program.ORDERS)


def cost(army):
    """What an army's units cost."""
    costs = {held['name']: campaign.cost_of(held) for held in army['types']}
    return sum(costs[unit[0]] for unit in army['units'])


def _sight(held):
    """How far a type sees, which is nothing where it is written with no
    sight."""
    return int(held.get('sight') or 0)


def sight_cost(army):
    """What an army spent on sight: for each unit of a type that sees, what
    its type's sight costs."""
    costs = {held['name']: (campaign.cost_of(held)
                            - campaign.cost_of(dict(held, sight=0)))
             for held in army['types'] if _sight(held)}
    return sum(costs.get(unit[0], 0) for unit in army['units'])


# what a unit that sees is, by what its type gave up for it
SCOUT, WATCH_POST, TURRET, SENTRY = (
    'a scout that sees', 'a watch post', 'a turret that sees', 'a sentry')
SEEING = (SCOUT, WATCH_POST, TURRET, SENTRY)


def seeing(army):
    """What an army fields that sees: each of `SEEING` that a unit of it
    is. A type with no attack that thinks is a scout, one that does
    neither a watch post, one that strikes and does not think a turret,
    and one that does both a sentry, which is never moved."""
    fielded = {unit[0] for unit in army['units']}
    found = set()
    for held in army['types']:
        if held['name'] in fielded and _sight(held):
            strikes = int(held['attack']) > 0
            thinks = int(held.get('compute') or 0) > 0
            found.add(SENTRY if strikes and thinks else TURRET if strikes
                      else SCOUT if thinks else WATCH_POST)
    return [kind for kind in SEEING if kind in found]


def _free(army):
    """The squares of its half that nothing stands on, in their order."""
    stood = {(unit[2], unit[3]) for unit in army['units']}
    return [square for square in SQUARES if square not in stood]


def _called(army, name):
    """What the next unit of a type is called: its type and a number no
    unit of the army has."""
    names = {unit[1] for unit in army['units']}
    return next(called for called in (
        f'{name.lower()}{number}' for number in itertools.count(1))
        if called not in names)


def _stand(army, name, draw):
    """Stand one more unit of a type on a free square, if there is one."""
    free = _free(army)
    if not free:
        return False
    column, depth = draw.pick(free)
    army['units'].append([name, _called(army, name), column, depth])
    return True


def _acts(army):
    """Whether anything of an army can ever act. A wall cannot, and an army
    of nothing but walls has lost before it begins."""
    energy = {held['name']: held['energy'] for held in army['types']}
    return any(energy[unit[0]] > 0 for unit in army['units'])


def _a_number(low, high, draw, near=None):
    """A number of a card: any in its range, or one a little off another."""
    if near is None:
        return draw.between(low, high)
    return max(low, min(high, near + draw.pick((-3, -2, -1, 1, 2, 3))))


def _a_value(argument, draw):
    """What a card that takes a number, an amount or a signal is given."""
    if argument.kind == rule_program.SIGNAL:
        return draw.pick(rule_program.SIGNALS)
    if argument.kind == rule_program.AMOUNT and draw.chance(0.5):
        return draw.pick((rule_program.STEP, rule_program.STEP_AND_STRIKE))
    return _a_number(argument.low, argument.high, draw)


def _a_place(order, draw):
    """The place an order names, as a card holds it, or None for none."""
    place = [draw.between(low, high)
             for low, high in rule_program.ORDERS[order].place]
    return None if not place else place[0] if len(place) == 1 else place


def _squads(army, everyone=False):
    """The squads a card of this army may name: each of its types."""
    named = [held['name'] for held in army['types']]
    return named + [rule_program.EVERYONE] if everyone else named


def _an_order(army, order, draw):
    part = {'id': 'order', 'squad': draw.pick(_squads(army, everyone=True)),
            'value': order}
    place = _a_place(order, draw)
    if place is not None:
        part['place'] = place
    return part


def _a_card(army, draw):
    """Any card of the vocabulary: a condition and an action, each with
    whatever it asks for."""
    entry = rule_program.CONDITIONS[draw.pick(CONDITIONS)]
    when = {'id': entry.id}
    if entry.squad:
        when['squad'] = draw.pick(_squads(army))
    if entry.argument is not None:
        when['value'] = _a_value(entry.argument, draw)
    action, order = draw.pick(ACTIONS)
    if order is not None:
        return {'when': when, 'do': _an_order(army, order, draw)}
    entry = rule_program.ACTIONS[action]
    do = {'id': entry.id}
    if entry.argument is not None:
        do['value'] = _a_value(entry.argument, draw)
    return {'when': when, 'do': do}


# --- the changes, each small. One answers whether it changed anything

def _a_statistic(army, draw):
    held = draw.pick(army['types'])
    stat = draw.pick(STATISTICS)
    low, high = RANGES[stat]
    was = held.get(stat, 0)
    value = max(low, min(high, was + draw.pick((-2, -1, 1, 2))))
    if stat == 'sight' and not value:
        # a type that sees nothing is written with no sight, as every type
        # with none is
        held.pop('sight', None)
    else:
        held[stat] = value
    return value != was


def _a_card_added(army, draw):
    held = draw.pick(army['types'])
    if len(held['rules']) >= rule_program.MAX_RULES:
        return False
    held['rules'].insert(draw.below(len(held['rules']) + 1),
                         _a_card(army, draw))
    return True


def _a_card_taken_out(army, draw):
    carrying = [held for held in army['types'] if held['rules']]
    if not carrying:
        return False
    rules = draw.pick(carrying)['rules']
    del rules[draw.below(len(rules))]
    return True


def _a_card_moved(army, draw):
    carrying = [held for held in army['types'] if len(held['rules']) > 1]
    if not carrying:
        return False
    rules = draw.pick(carrying)['rules']
    card = rules.pop(draw.below(len(rules)))
    place = draw.below(len(rules))
    rules.insert(place if rules[place] != card else place + 1, card)
    return True


def _another(things, held, draw):
    """One of these that is not the one held, or the one held if it is
    alone."""
    others = [thing for thing in things if thing != held]
    return draw.pick(others) if others else held


def _renumbered(army, part, draw):
    """One side of a card with what it asks for changed: its number a
    little, its amount, its signal, or of an order the squad, the order or
    the place."""
    entry = (rule_program.CONDITIONS.get(part['id'])
             or rule_program.ACTIONS[part['id']])
    made = dict(part)
    if entry.id == 'order':
        what = draw.below(3)
        if what == 0:
            made['squad'] = _another(_squads(army, everyone=True),
                                     part['squad'], draw)
        elif what == 1 or 'place' not in part:
            made = _an_order(army, _another(
                tuple(rule_program.ORDERS), part['value'], draw), draw)
            made['squad'] = part['squad']
        else:
            ranges = rule_program.ORDERS[part['value']].place
            place = (list(part['place']) if isinstance(part['place'], list)
                     else [part['place']])
            which = draw.below(len(place))
            place[which] = _a_number(*ranges[which], draw, near=place[which])
            made['place'] = place[0] if len(place) == 1 else place
        return made
    if entry.squad and (entry.argument is None or draw.chance(0.5)):
        made['squad'] = _another(_squads(army), part['squad'], draw)
        return made
    argument = entry.argument
    if argument.kind == rule_program.SIGNAL:
        made['value'] = _another(rule_program.SIGNALS, part['value'], draw)
    elif isinstance(part['value'], str) or (
            argument.kind == rule_program.AMOUNT and draw.chance(0.25)):
        made['value'] = _another(
            (rule_program.STEP, rule_program.STEP_AND_STRIKE,
             _a_number(argument.low, argument.high, draw)),
            part['value'], draw)
    else:
        made['value'] = _a_number(argument.low, argument.high, draw,
                                  near=part['value'])
    return made


def _a_card_given_another_number(army, draw):
    asking = [(held, number, side)
              for held in army['types']
              for number, rule in enumerate(held['rules'])
              for side in ('when', 'do')
              if 'value' in rule[side] or 'squad' in rule[side]]
    if not asking:
        return False
    held, number, side = draw.pick(asking)
    rule = held['rules'][number]
    made = _renumbered(army, rule[side], draw)
    changed = made != rule[side]
    held['rules'][number] = dict(rule, **{side: made})
    return changed


def _a_unit_added(army, draw):
    return _stand(army, draw.pick(army['types'])['name'], draw)


def _a_unit_removed(army, draw):
    others = [unit for unit in army['units'] if unit[1] != army['flag']]
    if not others:
        return False
    army['units'].remove(draw.pick(others))
    return True


def _a_unit_moved(army, draw):
    free = _free(army)
    if not free:
        return False
    unit = draw.pick(army['units'])
    unit[2], unit[3] = draw.pick(free)
    return True


def _a_unit_made_another_type(army, draw):
    if len(army['types']) < 2:
        return False
    unit = draw.pick(army['units'])
    carried = army['flag'] == unit[1]
    unit[0] = _another([held['name'] for held in army['types']], unit[0],
                       draw)
    # it is called after its type, as every unit here is
    unit[1] = ''
    unit[1] = _called(army, unit[0])
    if carried:
        army['flag'] = unit[1]
    return True


def _the_flag_given_to_another(army, draw):
    others = [unit[1] for unit in army['units'] if unit[1] != army['flag']]
    if not others:
        return False
    army['flag'] = draw.pick(others)
    return True


def _a_type_dropped(army, draw):
    if len(army['types']) < 2:
        return False
    name = draw.pick(army['types'])['name']
    left = [unit for unit in army['units'] if unit[0] != name]
    if not left:
        return False
    army['types'] = [held for held in army['types'] if held['name'] != name]
    army['units'] = left
    if army['flag'] not in {unit[1] for unit in left}:
        army['flag'] = draw.pick(left)[1]
    return True


class Cards:
    """The game, for the league: armies made of cards, at so many points a
    side on the default board.

    An army is written as a level's reference is. A fresh one begins from
    types that work; a changed copy differs a little; and either is kept
    only if the game accepts it, every program fitting its type's compute,
    with what points are left spent on more units. A fight is
    `Campaign.duel`, in a game made and deleted under `folder`, which is
    nowhere a game of anybody's is kept.
    """

    def __init__(self, folder, budget=BUDGET):
        self.folder = str(folder)
        self.budget = int(budget)
        self._needs = {}

    # --- what the game says

    def _campaign(self):
        """This process's own campaign to fight in. A worker is handed the
        game and makes its own, so that no two share a game."""
        mine = (self.folder, os.getpid())
        if mine not in _CAMPAIGNS:
            _CAMPAIGNS[mine] = campaign.Campaign(make_campaign_store(
                'sqlite', os.path.join(*map(str, mine))), 'measure')
        return _CAMPAIGNS[mine]

    def fight(self, first, second):
        """Fight two armies, the first in the first seat: which won, and
        the turn the fight ended on."""
        fought = self._campaign().duel(
            {campaign.OPPONENT_SEAT: first, campaign.PLAYER_SEAT: second},
            self.budget)
        return ({campaign.OPPONENT_SEAT: FIRST,
                 campaign.PLAYER_SEAT: SECOND}.get(fought['winner']),
                fought['turn'])

    def refusal(self, army):
        """Why the game would not have this army, or None."""
        return self._campaign().refusal(army, self.budget)

    # --- making an army one the game accepts

    def _needed(self, army, held):
        """The least compute that carries a type's cards in this army, or
        None where no compute does."""
        field = campaign.field_for(
            held['name'], army['types'],
            [{'type': unit[0], 'name': unit[1]} for unit in army['units']])
        # a type that sees and strikes is a sentry once it thinks, and a
        # sentry's steps cost it nothing: it is priced as one that thinks
        design = (dict(held, compute=max(1, held['compute']))
                  if _sight(held) else held)
        asked = json.dumps([held['attack'], held['health'], held['rules'],
                            sorted(field.squads.items()), field.mine,
                            field.askers, _sight(held) > 0])
        if asked not in self._needs:
            self._needs[asked] = campaign.priced(
                design, held['rules'], None, field)['compute_needed']
        return self._needs[asked]

    def _spent(self, army, draw):
        """Spend what points are left on more units, while a type can be
        afforded and a square is free."""
        while True:
            left = self.budget - cost(army)
            afforded = [held['name'] for held in army['types']
                        if campaign.cost_of(held) <= left]
            if not afforded or not _stand(army, draw.pick(afforded), draw):
                return army

    def _kept(self, army, draw):
        """An army made fit to be asked of the game, or None where it cannot
        be: no type without a unit, every type with the compute its cards
        need, nothing over the budget, and nothing left that could be
        spent. Units are taken away while it costs too much, and never the
        one that carries the flag."""
        while True:
            standing = {unit[0] for unit in army['units']}
            army['types'] = [held for held in army['types']
                             if held['name'] in standing]
            for held in army['types']:
                if held['compute'] > 0 or held['rules']:
                    needed = self._needed(army, held)
                    if needed is None:
                        return None
                    held['compute'] = max(held['compute'], needed)
            if cost(army) <= self.budget:
                return self._spent(army, draw)
            others = [unit for unit in army['units']
                      if unit[1] != army['flag']]
            if not others:
                return None
            army['units'].remove(draw.pick(others))

    # --- a fresh army

    def _a_type(self, army, kind, draw):
        """A type of a kind with statistics drawn at random, under a name
        and a symbol the army does not use. It thinks with the compute its
        cards need once it stands in the army."""
        made = KINDS[kind]
        names = {held['name'] for held in army['types']}
        name = next(name for name in [made.name] + [
            made.name + letter for letter in LATER] if name not in names)
        symbols = {held['symbol'] for held in army['types']}
        symbol = next(each for each in made.symbol + SPARE
                      if each not in symbols)
        attack = draw.between(*made.attack)
        health = draw.between(*RANGES['health'])
        if kind == 'wall':
            return {'name': name, 'symbol': symbol, 'attack': 0,
                    'health': health, 'energy': 0, 'compute': 0, 'rules': []}
        if kind == 'watch':
            return {'name': name, 'symbol': symbol, 'attack': 0,
                    'health': health, 'energy': 0, 'compute': 0, 'rules': [],
                    'sight': draw.pick(SIGHTS)}
        if kind == 'turret':
            return {'name': name, 'symbol': symbol, 'attack': attack,
                    'health': health,
                    'energy': attack + draw.between(0, 10),
                    'compute': 0, 'rules': []}
        ready = campaign.command_levels()[0].ready['types']
        if kind in COMMAND:
            soldiers = [held['name'] for held in army['types']
                        if any(rule['do']['id'] == 'obey'
                               for rule in held['rules'])]
            rules = rule_program.about_squads(ready[0]['rules'], {
                ready[1]['name']: draw.pick(soldiers or _squads(
                    army, everyone=True))})
            if kind == 'sentry':
                rules = [copy.deepcopy(ALARM)] + list(rules)
        elif kind == 'soldier':
            rules = ready[1]['rules']
        else:
            rules = rule_program.doctrine(
                'explorer' if kind == 'lookout' else kind)
        made = {'name': name, 'symbol': symbol, 'attack': attack,
                'health': health,
                # a step and a strike, and some to spare
                'energy': (rule_program.move_fare(health) + attack
                           + draw.between(0, 12)),
                'compute': 1, 'rules': rule_program.normalise(rules)}
        if kind in ('lookout', 'sentry'):
            made['sight'] = draw.pick(SIGHTS)
        return made

    def _fresh(self, draw):
        """A fresh army as it is drawn, which the game may yet refuse."""
        kinds = list(dict.fromkeys(
            draw.pick(tuple(KINDS)) for _ in range(draw.between(1, 4))))
        # the headquarters and the soldier come together, the soldier first
        # so that the headquarters has it to give its order to; and a
        # sentry gives orders as a headquarters does
        commands = [kind for kind in kinds if kind in COMMAND]
        if commands or 'soldier' in kinds:
            kinds = (['soldier']
                     + [kind for kind in kinds
                        if kind not in ('soldier',) + COMMAND]
                     + (commands or ['headquarters']))
        army = {'types': [], 'units': [], 'flag': None}
        kind_of = {}
        for kind in kinds:
            held = self._a_type(army, kind, draw)
            army['types'].append(held)
            kind_of[held['name']] = kind
            _stand(army, held['name'], draw)
        for held in army['types']:
            if held['compute'] > 0:
                held['compute'] = min(
                    RANGES['compute'][1],
                    (self._needed(army, held) or 0) + draw.between(0, 2))
        # one of each that gives orders, a few of what stands or scouts,
        # and of the rest all that the points will pay for
        for held in army['types']:
            if kind_of[held['name']] in FEW:
                for _ in range(draw.between(0, 2)):
                    _stand(army, held['name'], draw)
        ranks = [held for held in army['types']
                 if kind_of[held['name']] not in FEW + COMMAND]
        while True:
            left = self.budget - cost(army)
            afforded = [held['name'] for held in ranks
                        if campaign.cost_of(held) <= left]
            if not afforded or not _stand(army, draw.pick(afforded), draw):
                break
        kept = [unit[1] for unit in army['units']
                if kind_of[unit[0]] in KEEP]
        army['flag'] = (draw.pick(kept) if kept and draw.chance(0.75)
                        else draw.pick(army['units'])[1])
        return army

    def fresh(self, draw):
        """A fresh army: one to four kinds of type with statistics drawn at
        random, on squares drawn at random, the flag most often on a unit
        that stays at home. Where the game has sight a kind may be one that
        sees, as far as is drawn. One the game refuses is drawn again, and
        so is one of nothing but walls."""
        for _ in range(DRAWS):
            army = self._kept(self._fresh(draw), draw)
            if (army is not None and _acts(army)
                    and self.refusal(army) is None):
                return army
        raise ValueError(f'no army the game accepts was drawn at '
                         f'{self.budget} points a side')

    # --- a changed copy

    def _a_type_added(self, army, draw):
        if len(army['types']) >= MAX_TYPES or not _free(army):
            return False
        held = self._a_type(army, draw.pick(tuple(KINDS)), draw)
        army['types'].append(held)
        return _stand(army, held['name'], draw)

    def varied(self, army, draw):
        """A changed copy of an army, and the kinds of change that made it:
        one to three of them, each small. A copy the game refuses, or that
        cannot be made to fit, is tried again; after `TRIES` the army is
        answered as it was, with no change named."""
        for _ in range(TRIES):
            made = copy.deepcopy(army)
            kinds = []
            for _ in range(draw.between(1, 3)):
                kind = draw.pick(CHANGES)
                change = (self._a_type_added if kind == 'a type added'
                          else _CHANGE[kind])
                if change(made, draw):
                    kinds.append(kind)
            made = self._kept(made, draw) if kinds else None
            if (made is not None and made != army
                    and self.refusal(made) is None):
                return made, kinds
        return copy.deepcopy(army), []

    def changed(self, army, draw):
        return self.varied(army, draw)[0]


_CAMPAIGNS = {}

# the kinds of change, each by what it is called, and how often each is
# drawn against the others
_CHANGE = {
    'a statistic': _a_statistic,
    'a card added': _a_card_added,
    'a card taken out': _a_card_taken_out,
    'a card moved': _a_card_moved,
    'a card given another number': _a_card_given_another_number,
    'a unit added': _a_unit_added,
    'a unit removed': _a_unit_removed,
    'a unit moved': _a_unit_moved,
    'a unit made another type': _a_unit_made_another_type,
    'the flag given to another unit': _the_flag_given_to_another,
    'a type added': None,
    'a type dropped': _a_type_dropped,
}
_OFTEN = {'a statistic': 3, 'a unit moved': 3, 'a card added': 2,
          'a card given another number': 2}
CHANGES = tuple(kind for kind in _CHANGE
                for _ in range(_OFTEN.get(kind, 1)))


# -------------------------------------------------------- armies as files

def described(army):
    """An army in a line: how many it has of each type, each type as its
    attack, health, energy and compute, with how far it sees where it
    does, and who carries the flag."""
    many = collections.Counter(unit[0] for unit in army['units'])
    types = ', '.join(
        f"{many[held['name']]} {held['name']} {held['attack']}/"
        f"{held['health']}/{held['energy']}/{held.get('compute', 0)}"
        + (f' sees {_sight(held)}' if _sight(held) else '')
        for held in army['types'] if many[held['name']])
    return f"{types}; the flag on {army['flag']}"


def _dumped(data):
    return yaml.safe_dump(data, sort_keys=False, default_flow_style=None,
                          allow_unicode=True, width=100)


def _in_order(held):
    """A type as it is written: with how far it sees, where it sees, after
    its compute and among its statistics, whichever change gave it."""
    if 'sight' not in held:
        return dict(held)
    made = {}
    for key, value in held.items():
        if key != 'sight':
            made[key] = value
        if key == 'compute':
            made['sight'] = held['sight']
    made.setdefault('sight', held['sight'])
    return made


def write_army(army, path, note=''):
    """Write an army as a file, in the form a level's reference army is
    written in: its types with their cards, its units and its flag. A type
    whose program is in C has it written beside the file, under `programs`,
    and named as a doctrine names it. `note` is said at the head."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    types = []
    for held in army['types']:
        design = _in_order(held)
        if design.get('program'):
            file = Path('programs') / f"{path.stem}-{design['name']}.c"
            (path.parent / file).parent.mkdir(exist_ok=True)
            (path.parent / file).write_text(design['program'],
                                            encoding='utf-8')
            design['program'] = file.as_posix()
            design.pop('rules', None)
        types.append(design)
    head = ''.join(f'# {line}\n' for line in note.splitlines())
    path.write_text(head + _dumped({
        'types': types, 'units': [list(unit) for unit in army['units']],
        'flag': army['flag']}), encoding='utf-8')
    return path


def load_army(path):
    """An army from its file. A type's `program`, where it has one, names a
    file of C beside the army's, as a doctrine's does, and is read here."""
    path = Path(path)
    with open(path, encoding='utf-8') as file:
        data = yaml.safe_load(file)
    if not isinstance(data, dict) or not isinstance(
            data.get('types'), list):
        raise ValueError(f'{path}: an army is written as its types, its '
                         f'units and its flag')
    types = []
    for held in data['types']:
        design = dict(held)
        if design.get('program'):
            design['program'] = (path.parent / str(design['program'])
                                 ).read_text(encoding='utf-8')
        types.append(design)
    return {'types': types,
            'units': [list(unit) for unit in data.get('units') or []],
            'flag': data.get('flag')}


def write_doctrine(army, name, folder):
    """Write an army out as a doctrine `matches/arena.py` plays through the
    real roles: `<name>.yaml` in the folder, and beside it under `programs`
    the program of every type that thinks, in C. A type's cards are written
    as the program the game makes of them for this army, which is what its
    units run in a fight of a reading. Answers the doctrine's file."""
    folder = Path(folder)
    (folder / 'programs').mkdir(parents=True, exist_ok=True)
    types = []
    for design in campaign.army_setup(army, campaign.PLAYER_SEAT)['types']:
        held = {key: design[key]
                for key in ('name', 'symbol') + campaign.DESIGN}
        if design.get('sight'):
            # how far it sees, after its statistics, where it sees
            held['sight'] = design['sight']
        if design.get('program'):
            file = Path('programs') / f"{name}-{design['name']}.c"
            (folder / file).write_text(design['program'], encoding='utf-8')
            held['program'] = file.as_posix()
        types.append(held)
    path = folder / f'{name}.yaml'
    path.write_text(_dumped({
        'name': name, 'doctrine': described(army),
        # the seat is handed the stock army, and gives it back first
        'rebuild': True, 'types': types,
        'units': [list(unit) for unit in army['units']],
        'flag': army['flag']}), encoding='utf-8')
    return path


# ------------------------------------------- a reading of the game itself

class Refused(Exception):
    """An army that was entered is one the game refuses."""


# where the bench is kept: armies written by hand, each one plain idea
BENCH_FOLDER = ROOT / 'matches' / 'bench'


def entrants(paths):
    """The armies entered from these files, each with the name it goes by:
    its file's, or `entered-` and its file's where that is what a champion,
    an army of the bench or an army held back is called."""
    armies = []
    for path in paths:
        name = Path(path).stem
        if re.fullmatch(rf'{CHAMPIONS}|(bench|held)-.*', name):
            name = f'entered-{name}'
        armies.append((name, load_army(path)))
    return armies


def the_bench(folder=BENCH_FOLDER):
    """The armies of the bench, in the order of their files' names, each
    with the name it goes by: `bench-` and its file's."""
    return [(f'bench-{path.stem}', load_army(path))
            for path in sorted(Path(folder).glob('*.yaml'))]


def the_doctrines():
    """The doctrines the game ships that are written as armies of their
    own, each with the name it goes by: `held-` and its file's. They are
    held back: no run meets one. A doctrine with no units of its own fields
    the stock army, and is not among them."""
    return [(f'held-{name}', load_army(content.doctrine_path(name)))
            for name in content.doctrine_names()
            if content.read_doctrine(name).get('units')]


def _refusal(game, name, army):
    """Why the game would not have this army, or None, and `Refused` where
    it is not written as an army is."""
    try:
        return game.refusal(army)
    except (KeyError, TypeError, ValueError) as error:
        raise Refused(f'{name}: it is not written as an army is '
                      f'({error})') from error


def take(size, seeds, budget=BUDGET, enter=(), workers=1, told=None, *,
         bench=None, held_back=None):
    """Take a reading of the game: armies of cards at `budget` points a side
    on the default board, with the bench, the doctrines the game ships and
    `enter` fighting the round robin besides, each a name and an army.

    The fights are fought in games made and deleted in a folder of their
    own, which is gone when the reading is taken. An army entered that the
    game refuses stops the reading before it begins, with the game's own
    refusal: somebody asked for it. An army of the bench or a doctrine that
    the game refuses at this budget takes no part, and the reading is taken
    without it. `bench` and `held_back`, where they are given, stand in for
    the bench that is kept and the doctrines that are shipped."""
    with tempfile.TemporaryDirectory(prefix='depth-') as folder:
        game = Cards(folder, budget)
        for name, army in enter:
            refusal = _refusal(game, name, army)
            if refusal is not None:
                raise Refused(f'{name}: {refusal}')
        fitting = [[(name, army) for name, army in armies
                    if _refusal(game, name, army) is None]
                   for armies in (the_bench() if bench is None else bench,
                                  the_doctrines() if held_back is None
                                  else held_back)]
        return read(game, size, seeds, enter, workers, told,
                    bench=fitting[0], held_back=fitting[1])


def commit():
    """The commit of the game that is measured, and whether what is measured
    is not what was committed: a file of the game, of the bench or this one
    has changed. None where there is no telling."""
    def git(*asked):
        return subprocess.run(['git', '-C', str(ROOT), *asked], check=True,
                              capture_output=True, text=True).stdout.strip()
    try:
        return git('rev-parse', 'HEAD'), bool(git(
            'status', '--porcelain', '--', 'src', 'matches/depth.py',
            'matches/bench'))
    except (OSError, subprocess.CalledProcessError):
        return None, False


def under(size, budget=BUDGET):
    """What a reading is taken under, besides its seeds: the commit of the
    game, the board, the budget and the name of its size."""
    at, changed = commit()
    return {'commit': at, 'uncommitted': changed,
            'board': [campaign.SIZE_X, campaign.SIZE_Y],
            'budget': int(budget), 'size': size}


def _ranges(reading):
    """Each band of a reading as people count them, from 1: its generations
    and how many of its champions fought the round robin."""
    held = collections.Counter(entry.band for entry in reading['entries'])
    return [{'band': band + 1,
             'generations': [first, last], 'armies': held[band]}
            for band, (first, last) in enumerate(
                bands(reading['size'].generations))]


def _steps(ladder):
    """Each band after the first against the tier below it: the two bands,
    what it won, lost and neither, and whether it is a tier, was too small
    to say, or neither."""
    steps, below = [], 0
    for band in range(1, ladder['most'] + 1):
        won, lost, neither = ladder['table'][band, below]
        steps.append({
            'band': band + 1, 'against': below + 1, 'won': won, 'lost': lost,
            'neither': neither,
            'verdict': ('a tier' if band in ladder['tiers'] else
                        'too few to say' if (band, below) in ladder['too_few']
                        else None)})
        if band in ladder['tiers']:
            below = band
    return steps


def _bench(plain):
    """The Bench figure as plain data: the armies of the bench and those
    held back that took part, by name; how the last band stands against
    each list; whether its champions are short of plain play; and each
    army with what the last band won and lost of its pairings with it,
    its own record and its place."""
    def stood(kind):
        won, lost, pairings = plain['against'][kind]
        return {'won': won, 'lost': lost, 'pairings': pairings}

    return {
        'armies': [held['name'] for held in plain['each']
                   if held['kind'] == BENCH],
        'held back': [held['name'] for held in plain['each']
                      if held['kind'] == HELD_BACK],
        'the last band': {'armies': plain['last'],
                          'against the bench': stood(BENCH),
                          'against the armies held back': stood(HELD_BACK)},
        'short of plain play': plain['short'],
        'each': [{'name': held['name'], 'as': held['kind'],
                  'the last band won': held['last'][0],
                  'the last band lost': held['last'][1],
                  'won': held['won'], 'lost': held['lost'],
                  'of': held['of'], 'place': held['place']}
                 for held in plain['each']]}


def _seen(entries):
    """What these armies have of sight: how many there are, how many field
    a unit that sees, what those spent on it, and how many field each thing
    a unit that sees may be."""
    armies = [entry.army for entry in entries]
    fielded = [seeing(army) for army in armies]
    return {'armies': len(armies),
            'that see': sum(1 for kinds in fielded if kinds),
            'points spent on sight': sum(map(sight_cost, armies)),
            **{f'with {kind}': sum(1 for kinds in fielded if kind in kinds)
               for kind in SEEING}}


def sight(reading):
    """The Sight figure as plain data: of the champions, and of those of
    the last band, how many see and what they spent on it; and of the mix
    no army beats, the share that is armies that see, whoever bred or
    wrote them."""
    entries = reading['entries']
    champions = [entry for entry in entries if entry.run is not None]
    most = reading['figures']['tiers']['most']
    sees = {entry.name for entry in entries if seeing(entry.army)}
    shares = reading['figures']['mix']['shares']
    return {
        'champions': _seen(champions),
        'the last band': _seen([entry for entry in champions
                                if entry.band == most]),
        'the mix': {
            'share that sees': round(sum(
                share for name, share in shares if name in sees), 5),
            'armies that see': sum(
                1 for name, share in shares
                if name in sees and share * 100 >= PARTS)}}


def summary(reading, terms):
    """A reading as plain data: what it was taken under, and every figure
    with the counts it comes from. Where the game has sight, what the
    reading says of it is among them, and in a game with none nothing is."""
    told = _summary(reading, terms)
    if SIGHTS:
        told['sight'] = sight(reading)
    return told


def _summary(reading, terms):
    read_ = reading['figures']
    ladder, size = read_['tiers'], reading['size']
    return {
        'commit': terms['commit'], 'uncommitted': terms['uncommitted'],
        'board': terms['board'], 'budget': terms['budget'],
        'breeding': reading['breeding'],
        'size': {'name': terms['size'], 'runs': len(reading['seeds']),
                 'generations': size.generations, 'new': size.new},
        'seeds': reading['seeds'],
        'fights': {'breeding': reading['bred'],
                   'round robin': reading['fought'] - reading['bred'],
                   'all': reading['fought']},
        'armies': read_['armies'],
        'fair': {'changed with the seat': read_['fair'][0],
                 'pairings': read_['fair'][1]},
        'decided': {'had a winner': read_['decided'][0],
                    'fights': read_['decided'][1]},
        'tiers': {
            'found': ladder['found'], 'most': ladder['most'],
            'ladder': [band + 1 for band in ladder['tiers']],
            'bands': _ranges(reading),
            'against the tier below': _steps(ladder),
            'every band against every earlier': [
                {'band': later + 1, 'against': earlier + 1, 'won': won,
                 'lost': lost, 'neither': neither}
                for (later, earlier), (won, lost, neither)
                in sorted(ladder['table'].items())]},
        'counters': {
            where: {'circular': circular, 'threes': threes}
            for where, (circular, threes) in (
                ('all champions', read_['counters']['all']),
                ('the last band', read_['counters']['last']))},
        'best': read_['best'],
        'mix': {'holding two parts in a hundred': read_['mix']['holding'],
                'largest': round(read_['mix']['largest'], 5),
                'gain': round(read_['mix']['gain'], 5),
                'shares': [{'name': name, 'share': round(share, 5)}
                           for name, share in read_['mix']['shares']]},
        'entered': read_['entered'],
        'bench': _bench(read_['bench']),
        'records': [
            {'name': entry.name, 'run': entry.run,
             'generation': entry.generation,
             'band': None if entry.band is None else entry.band + 1,
             'won': read_['records'][entry.name][0],
             'lost': read_['records'][entry.name][1]}
            for entry in reading['entries']],
    }


def _in_a_hundred(part, whole):
    return f'{100 * part / whole:.1f} in 100' if whole else 'none to count'


def _place(number):
    last = 'th' if 10 <= number % 100 <= 20 else {
        1: 'st', 2: 'nd', 3: 'rd'}.get(number % 10, 'th')
    return f'{number}{last}'


def _stood(sums, what):
    """How the last band stood against the bench, or the armies held back,
    in words."""
    if not sums['pairings']:
        return f'met none of {what}'
    return (f"won {sums['won']:,} and lost {sums['lost']:,} of its "
            f"{sums['pairings']:,} pairings with {what}")


def report(reading, terms):
    """A reading as it is printed: what it was taken under, and the six
    figures, each with the counts it comes from."""
    told = summary(reading, terms)
    army = {entry.name: entry.army for entry in reading['entries']}
    size, fights, ladder = told['size'], told['fights'], told['tiers']
    plain = told['bench']
    against = [(what, plain['the last band'][f'against {what}'])
               for what in ('the bench', 'the armies held back')]
    none = 'none that the game accepts at this budget'
    at = ('a commit that is not known' if told['commit'] is None
          else f"commit {told['commit'][:12]}")
    lines = [
        f"How deep the game is: a reading at {told['budget']} points a side "
        f"on the {told['board'][0]} by {told['board'][1]} board",
        f"  the game at {at}"
        + (', with changes that are not committed' if told['uncommitted']
           else ''),
        f"  breeding {told['breeding']}, the {size['name']} size: "
        f"{size['runs']} runs of {size['generations']} generations of "
        f"{size['new']} new armies, from seeds "
        f"{', '.join(map(str, told['seeds']))}",
        f"  the bench: {', '.join(plain['armies']) or none}",
        f"  held back: {', '.join(plain['held back']) or none}",
        f"  {fights['all']:,} fights: {fights['breeding']:,} to breed the "
        f"armies, and {fights['round robin']:,} in the round robin of "
        f"{told['armies']}",
    ]
    if plain['short of plain play']:
        lines.append(
            '  its champions are short of plain play: the last band lost '
            'more pairings than it won with ' + ' and with '.join(
                what for what, sums in against
                if sums['lost'] > sums['won']))
    lines += [
        '',
        f"Fair      {told['fair']['changed with the seat']:,} of "
        f"{told['fair']['pairings']:,} pairings changed with the seat",
        f"Decided   {told['decided']['had a winner']:,} of "
        f"{told['decided']['fights']:,} fights had a winner",
        f"Tiers     {ladder['found']} of {ladder['most']}: a tier is a band "
        f"that wins {TIMES} for every 1 it loses to the tier below,",
        f"          in at least {ENOUGH} pairings with a winner against "
        f"runs it never met",
    ]
    steps = {step['band']: step for step in ladder['against the tier below']}
    for band in ladder['bands']:
        first, last = band['generations']
        row = (f"            band {band['band']}  "
               + (f'generation {first}' if first == last
                  else f'generations {first} to {last}').ljust(22)
               + f"{band['armies']:3} armies  ")
        step = steps.get(band['band'])
        if step is None:
            row += 'where the count begins'
        else:
            row += (f"won {step['won']:,} and lost {step['lost']:,} of "
                    f"{step['won'] + step['lost'] + step['neither']:,} "
                    f"against band {step['against']}"
                    + (f": {step['verdict']}" if step['verdict'] else ''))
        lines.append(row)
    if ladder['most']:
        lines.append('          every band against every earlier one, won '
                     'and lost:')
        lines.append('            band' + ''.join(
            f'{earlier:>12}' for earlier in range(1, ladder['most'] + 1)))
        table = {(held['band'], held['against']): held
                 for held in ladder['every band against every earlier']}
        for later in range(2, ladder['most'] + 2):
            lines.append(f'            {later:>4}' + ''.join(
                f"{table[later, earlier]['won']:>7,}-"
                f"{table[later, earlier]['lost']:<4,}"
                for earlier in range(1, later)))
    everyone, last = (told['counters'][where]
                      for where in ('all champions', 'the last band'))
    holding = told['mix']['holding two parts in a hundred']
    lines += [
        f"Counters  {everyone['circular']:,} of {everyone['threes']:,} "
        f"threes of champions with a winner in every pairing beat each "
        f"other in a circle",
        f"          ({_in_a_hundred(everyone['circular'], everyone['threes'])}"
        f"); of the last band, {last['circular']:,} of {last['threes']:,} "
        f"({_in_a_hundred(last['circular'], last['threes'])})",
        f"Best      {told['best']['name']} won {told['best']['won']} and "
        f"lost {told['best']['lost']} of its {told['best']['of']} pairings",
        f"            {described(army[told['best']['name']])}",
        'Mix       ' + (
            '1 army holds' if holding == 1 else f'{holding} armies hold')
        + f" {PARTS} parts in 100 or more of the mix no army beats; the "
        f"largest share is {100 * told['mix']['largest']:.1f} in 100",
    ]
    for held in told['mix']['shares']:
        if held['share'] * 100 >= PARTS:
            lines.append(f"            {100 * held['share']:5.1f}  "
                         f"{held['name']}  {described(army[held['name']])}")
    lines.append(
        f"          the mix is played out and not solved: the army that "
        f"does best against it gains {told['mix']['gain']:.3f} of a pairing")
    if not plain['each']:
        lines.append('Bench     no army of the bench and none held back took '
                     'part: there is nothing to set the last band against')
    else:
        lines += [
            f"Bench     the last band {_stood(against[0][1], against[0][0])},",
            f"          and {_stood(against[1][1], against[1][0])}"
            + (': its champions are short of plain play'
               if plain['short of plain play'] else ''),
            f"          each army, what the last band won and lost of its "
            f"{plain['the last band']['armies']} pairings with it, and its "
            f"own record and place:"]
        width = max(len(held['name']) for held in plain['each'])
        for held in plain['each']:
            lines.append(
                f"            {held['name']:<{width}}  won "
                f"{held['the last band won']:>2} and lost "
                f"{held['the last band lost']:>2}; itself won {held['won']} "
                f"and lost {held['lost']} of its {held['of']} pairings, "
                f"{_place(held['place'])} of {told['armies']}")
    if 'sight' in told:
        lines += _sight_said(told['sight'])
    for held in told['entered']:
        lines.append(
            f"Entered   {held['name']} won {held['won']} and lost "
            f"{held['lost']} of its {held['of']} pairings, and is "
            f"{_place(held['place'])} of {told['armies']}")
        lines.append(f"            {described(army[held['name']])}")
    lines.append('A type is given as its attack/health/energy/compute'
                 + (', and how far it sees where it does.'
                    if 'sight' in told else '.'))
    return '\n'.join(lines)


def _sight_said(seen):
    """The Sight figure as it is printed."""
    def said(held, opening):
        kinds = ', '.join(f"{held[f'with {kind}']:,} with {kind}"
                          for kind in SEEING if held[f'with {kind}'])
        line = (f"{opening}, and spent "
                f"{held['points spent on sight']:,} points on sight")
        return [line + ':', f'            {kinds}'] if kinds else [line]

    everyone, last, held = (seen[part] for part in (
        'champions', 'the last band', 'the mix'))
    return [
        *said(everyone,
              f"Sight     {everyone['that see']:,} of "
              f"{everyone['armies']:,} champions field a unit that sees"),
        *said(last,
              f"          of the last band, {last['that see']:,} of "
              f"{last['armies']:,} do"),
        f"          armies that see hold {100 * held['share that sees']:.1f}"
        f" parts in 100 of the mix no army beats, and "
        f"{held['armies that see']} of them hold {PARTS} parts or more"]


def write(reading, terms, folder):
    """Write what a reading leaves in a folder: `reading.yaml`, what it was
    taken under and its figures; `armies`, every army of the round robin as
    a file that can be entered again; and `results.csv`, every fight of the
    round robin. Nothing written tells the time or the machine, so the same
    reading writes the same folder."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'reading.yaml').write_text(
        _dumped(summary(reading, terms)), encoding='utf-8')
    seeds = reading['seeds']
    for entry in reading['entries']:
        write_army(entry.army, folder / 'armies' / f'{entry.name}.yaml', (
            f'{entry.name}: the champion of generation '
            f'{entry.generation} of run {entry.run}, from seed '
            f'{seeds[entry.run - 1]}' if entry.run is not None
            else f'{entry.name}: ' + {
                BENCH: 'an army of the bench',
                HELD_BACK: 'an army that was held back, a doctrine the '
                           'game ships',
                ENTERED: 'an army that was entered'}[there_as(entry)])
            + f'\n{described(entry.army)}')
    with open(folder / 'results.csv', 'w', encoding='utf-8',
              newline='') as file:
        rows = csv.writer(file, lineterminator='\n')
        rows.writerow(['first seat', 'second seat', 'winner', 'turn'])
        for (one, other), fights in reading['results'].items():
            names = (reading['entries'][one].name,
                     reading['entries'][other].name)
            for seats, (winner, turn) in zip((names, names[::-1]), fights):
                rows.writerow([*seats, '' if winner is None
                               else seats[winner], turn])
    return folder


# ------------------------------------------------------------ the command

def _arguments(argv):
    parser = argparse.ArgumentParser(
        description='Take a reading of how deep the game is: breed armies '
                    'of cards at equal points, fight them, and print the '
                    'six figures - Fair, Decided, Tiers, Counters, the '
                    'best all-rounder with the mix no army beats, and '
                    'Bench, which is how the champions of the last band '
                    'stand against plain play. The armies of the bench, '
                    'kept under matches/bench, and the doctrines the game '
                    'ships, which are held back from the breeding, fight '
                    'the round robin beside the champions.'
                    + (' The game has sight, so a seventh figure, Sight, '
                       'says how many champions field a unit that sees, '
                       'what they spent on it, and the share of the mix '
                       'that is armies that see.' if SIGHTS else ''),
        epilog='The same seeds and size give the same reading, on any '
               'number of workers. A reading changes nothing of the game.')
    parser.add_argument(
        '--size', choices=tuple(SIZES), default='usual',
        help='how much is bred: ' + '; '.join(
            f'{name}, {size.runs} runs of {size.generations} generations '
            f'of {size.new} new armies' for name, size in SIZES.items())
        + ' (default: usual, which is about an hour on four cores)')
    parser.add_argument(
        '--seeds', type=int, nargs='+', metavar='SEED',
        help='the seed of each run, two or more and no two the same '
             '(default: 1, 2 and so on, one for each run of the size)')
    parser.add_argument(
        '--budget', type=int, default=BUDGET, metavar='POINTS',
        help='the points each army has to spend (default: %(default)s, '
             'what a new two-player game gives a side). An army of the '
             'bench or a doctrine the game refuses at it takes no part')
    parser.add_argument(
        '--enter', nargs='+', default=[], metavar='ARMY',
        help='army files to fight the round robin besides the champions: '
             "each written as a level's reference army is, in cards or "
             'with programs in C named as a doctrine names them. An army '
             'entered is in no band and counts toward no tier. One the '
             'game refuses stops the reading')
    parser.add_argument(
        '--out', metavar='FOLDER',
        help='where to write what the reading was taken under, every army '
             'of the round robin as a file, and every result (default: '
             'matches/depth/<size>-<seeds>, and with the armies entered '
             '-with-<their names>)')
    parser.add_argument(
        '--workers', type=int, default=os.cpu_count() or 1, metavar='MANY',
        help='how many processes fight (default: one for each core, '
             '%(default)s here). The reading is the same whatever it is')
    parser.add_argument(
        '--doctrine', nargs='+', default=[], metavar='ARMY',
        help='take no reading: write these army files out under --out as '
             'doctrines, each with its programs in C beside it, for '
             'matches/arena.py to play through the real roles')
    args = parser.parse_args(argv)
    if args.doctrine and not args.out:
        parser.error('--doctrine needs --out, the folder to write them in')
    size = SIZES[args.size]
    if args.seeds is None:
        args.seeds = list(range(1, size.runs + 1))
    if len(args.seeds) < 2 or len(set(args.seeds)) != len(args.seeds):
        parser.error('--seeds takes two seeds or more, no two the same')
    return args


def _told(line):
    print(line, file=sys.stderr, flush=True)


def folder_of(size, seeds, budget=BUDGET, entered=()):
    """Where a reading is written unless it is said: a folder of its own
    under `matches/depth` for each size, seeds, budget and armies entered,
    so that a reading with an army entered is not written over the one
    without."""
    named = [size, *map(str, seeds)]
    if budget != BUDGET:
        named += ['at', str(budget)]
    if entered:
        named += ['with', *(entered if len(entered) <= 3
                            else (str(len(entered)), 'entered'))]
    return ROOT / 'matches' / 'depth' / '-'.join(named)


def main(argv=None):
    args = _arguments(argv)
    try:
        if args.doctrine:
            for path in args.doctrine:
                print(write_doctrine(load_army(path), Path(path).stem,
                                     args.out))
            return 0
        enter = entrants(args.enter)
        # what is measured is the game as it is now, before an hour of
        # fights and not after
        terms = under(args.size, args.budget)
        reading = take(SIZES[args.size], args.seeds, args.budget, enter,
                       args.workers, _told)
    except (Refused, GameError, OSError, ValueError,
            yaml.YAMLError) as error:
        print(error, file=sys.stderr)
        return 2
    print(report(reading, terms))
    folder = write(reading, terms, args.out or folder_of(
        args.size, args.seeds, args.budget, [name for name, _army in enter]))
    print(f'Written to {folder}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
