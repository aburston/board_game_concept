"""Armies that were in no reading, each against every army of one.

    [WORKERS=n] extra.py <blindfold checkout> <reading> <army file> ...

Each army named fights every army the reading kept, in both seats, and its
pairings won and lost are counted. One that sees fights them all again
blindfolded, and the difference is what seeing was worth to it.

The checkout is one that `patches/blindfold.py` has been run on. It is kept
beside the readings it was run on and is no part of the game.
"""
import os
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402


def fought(game, pairs, seat):
    if seat:
        os.environ['BLINDFOLD'] = str(seat)
    else:
        os.environ.pop('BLINDFOLD', None)
    try:
        workers = int(os.environ.get('WORKERS', 4))
        with depth.Fights(game, workers) as fights:
            return list(fights(pairs))
    finally:
        os.environ.pop('BLINDFOLD', None)


def record(there, back):
    won = lost = 0
    for one, two in zip(there, back):
        winner, _ = depth.paired(one, two)
        won += winner == depth.FIRST
        lost += winner == depth.SECOND
    return won, lost


def main(folder, files):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    others = {held['name']: depth.load_army(
                  folder / 'armies' / f"{held['name']}.yaml")
              for held in told['records']}
    names = sorted(others)
    print(f'== against the {len(names)} armies of '
          f'{folder.parent.name}/{folder.name}')
    with tempfile.TemporaryDirectory() as tmp:
        game = depth.Cards(tmp)
        for file in files:
            army = depth.load_army(Path(file))
            refused = game.refusal(army)
            if refused:
                print(f'   {Path(file).stem}: refused, {refused}')
                continue
            there = [(army, others[n]) for n in names]
            back = [(others[n], army) for n in names]
            seeing_there, seeing_back = (fought(game, there, 0),
                                         fought(game, back, 0))
            won, lost = record(seeing_there, seeing_back)
            line = (f'   {Path(file).stem:<18} {depth.described(army)}\n'
                    f'      won {won:>3} lost {lost:>3} of {len(names)}')
            if depth.seeing(army):
                blind_there, blind_back = (fought(game, there, 1),
                                           fought(game, back, 2))
                b_won, b_lost = record(blind_there, blind_back)
                differ = sum(a != b for a, b in zip(
                    seeing_there + seeing_back, blind_there + blind_back))
                other = sum(a[0] != b[0] for a, b in zip(
                    seeing_there + seeing_back, blind_there + blind_back))
                worth = (won - lost) - (b_won - b_lost)
                line += (f'; blindfolded won {b_won:>3} lost {b_lost:>3}; '
                         f'seeing is worth {worth:+d}'
                         f'; {differ} of {2 * len(names)} fights ended '
                         f'otherwise, {other} with another winner')
            print(line, flush=True)


if __name__ == '__main__':
    main(sys.argv[2], sys.argv[3:])
