"""Armies that were in no reading, each against every army of one.

    [WORKERS=n] [REGEN=1 ...] [OUT=<file>] python versus.py <checkout> \
        <reading> <army file> ...

Each army named fights every army the reading kept, in both seats, under
whatever rule the environment asks of the checkout. Its pairings won and
lost are counted, and every fight is written to `OUT` when that is set, a
line a fight, so that two runs can be set side by side.

It is kept beside the readings it was run on and is no part of the game.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402


def main(folder, files):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    others = {held['name']: depth.load_army(
                  folder / 'armies' / f"{held['name']}.yaml")
              for held in told['records']}
    names = sorted(others)
    kept = {}
    with tempfile.TemporaryDirectory() as tmp:
        game = depth.Cards(tmp)
        refused = [n for n in names if game.refusal(others[n])]
        names = [n for n in names if n not in refused]
        print(f'== against {len(names)} armies of {folder.name}'
              + (f' ({len(refused)} refused)' if refused else ''))
        workers = int(os.environ.get('WORKERS', 4))
        with depth.Fights(game, workers) as fights:
            for file in files:
                army = depth.load_army(Path(file))
                refusal = game.refusal(army)
                if refusal:
                    print(f'   {Path(file).stem}: refused, {refusal}')
                    continue
                there = list(fights((army, others[n]) for n in names))
                back = list(fights((others[n], army) for n in names))
                won = lost = decided = 0
                turns = 0
                for one, two in zip(there, back):
                    winner, _ = depth.paired(one, two)
                    won += winner == depth.FIRST
                    lost += winner == depth.SECOND
                    decided += ((depth.winner_of(one) is not None)
                                + (depth.winner_of(two) is not None))
                    turns += one[1] + two[1]
                kept[Path(file).stem] = {
                    n: [list(a), list(b)]
                    for n, a, b in zip(names, there, back)}
                print(f'   {Path(file).stem:<14} won {won:>3} lost {lost:>3} '
                      f'of {len(names)}; fights with a winner {decided} of '
                      f'{2 * len(names)}; mean turns '
                      f'{turns / (2 * len(names)):.1f}', flush=True)
    if os.environ.get('OUT'):
        Path(os.environ['OUT']).write_text(json.dumps(kept))


if __name__ == '__main__':
    main(sys.argv[2], sys.argv[3:])
