#!/usr/bin/env python3
"""Measure how hard each level of Basics is.

A level is fought with a sample of the formations it allows, and the share
of them that win is how hard it is: the smaller the harder. Every level is
measured the same way, over a sample drawn by one fixed seed, so the shares
may be compared and a level measured twice has the same share. The seed is
the measuring's alone - nothing in a fight is left to chance.

A formation of an exact set is its units on squares of the player's half
drawn at random, one of them carrying the flag. A formation of a roster is
units of types drawn at random for as long as the budget pays for another,
placed the same way.

    python matches/basics.py            the share of every level
    python matches/basics.py 3 5        of these alone
"""

import argparse
import functools
import multiprocessing
import random
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
from board_game_concept.domain import placement  # noqa: E402
from board_game_concept.service import campaign  # noqa: E402
from board_game_concept.storage.campaign_store import (  # noqa: E402
    make_campaign_store)

SEED = 8
SAMPLE = 200


def formation(level, chance):
    """One formation the level allows, drawn with this source of chance."""
    if level.exact:
        types = [unit['type'] for unit in level.opens_with['units']]
    else:
        types = []
        left = level.budget
        while True:
            afforded = [held['name'] for held in level.given
                        if campaign.cost_of(held) <= left]
            if not afforded:
                break
            types.append(chance.choice(afforded))
            left -= next(campaign.cost_of(held) for held in level.given
                         if held['name'] == types[-1])
    rows = placement.rows(campaign.PLAYER_SEAT, campaign.SEATS,
                          campaign.SIZE_Y)
    squares = chance.sample([(x, y) for y in rows
                             for x in range(campaign.SIZE_X)], len(types))
    units = [{'type': name, 'name': f'{name.lower()}{number:02}',
              'x': x, 'y': y}
             for number, (name, (x, y)) in enumerate(zip(types, squares), 1)]
    return {'units': units, 'flag': chance.choice(units)['name']}


def sample(level, count=SAMPLE):
    """The formations a level is measured with."""
    chance = random.Random(SEED)
    return [formation(level, chance) for _ in range(count)]


def fought(level, formations):
    """What each formation scores, None for one that does not win."""
    with tempfile.TemporaryDirectory() as folder:
        trials = campaign.Campaign(make_campaign_store('sqlite', folder),
                                   'measure')
        return [trials.trial(level, each) for each in formations]


def share(level, count=SAMPLE, workers=4):
    """How many in a hundred of a level's sample win."""
    formations = sample(level, count)
    parts = [formations[start::workers] for start in range(workers)]
    # begun afresh and not forked, as whoever asks may have threads
    with ProcessPoolExecutor(
            workers, multiprocessing.get_context('spawn')) as pool:
        won = sum(score is not None for scores in
                  pool.map(functools.partial(fought, level), parts)
                  for score in scores)
    return 100 * won / count


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('level', nargs='*', type=int)
    wanted = parser.parse_args().level
    for level in campaign.basics():
        if not wanted or level.number in wanted:
            print(f'{level.number}  {level.name:16} '
                  f'{share(level):5.1f}% of {SAMPLE} formations win',
                  flush=True)


if __name__ == '__main__':
    main()
