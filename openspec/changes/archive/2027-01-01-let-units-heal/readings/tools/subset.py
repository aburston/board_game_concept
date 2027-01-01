"""Part of a reading, as a reading of its own: the champions of some of its
runs with the bench and the armies held back, and the figures of the round
robin among them alone. Nothing is fought: the fights are the ones the
reading kept.

    [CAP=100] python subset.py <checkout> <reading> <out folder> <run> ...

With CAP, every fight is read as if it had been stopped at that turn: one
won later than that has no winner. That is exact, since a fight goes the
same way every time.

It is kept beside the readings it was run on and is no part of the game.
"""
import csv
import os
import sys
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402

CAP = int(os.environ.get('CAP', '0'))


def main(folder, out, runs):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    runs = sorted(int(run) for run in runs)
    entries = []
    for held in told['records']:
        name = held['name']
        if held['run'] is not None and held['run'] not in runs:
            continue
        army = depth.load_army(folder / 'armies' / f'{name}.yaml')
        if held['run'] is not None:
            entries.append(depth.Entry(name, army, 1 + runs.index(held['run']),
                                       held['generation'], held['band'] - 1))
        else:
            kind = (depth.BENCH if name.startswith('bench-')
                    else depth.HELD_BACK if name.startswith('held-')
                    else None)
            entries.append(depth.Entry(name, army, kind=kind))
    place = {entry.name: at for at, entry in enumerate(entries)}
    fought = {}
    with open(folder / 'results.csv', encoding='utf-8', newline='') as file:
        for row in csv.DictReader(file):
            first, second = row['first seat'], row['second seat']
            if first not in place or second not in place:
                continue
            winner, turn = row['winner'], int(row['turn'])
            if CAP and turn > CAP:
                winner, turn = '', CAP
            fought[(first, second)] = (
                None if not winner else 0 if winner == first else 1, turn)
    results = {}
    for one in range(len(entries)):
        for other in range(one + 1, len(entries)):
            a, b = entries[one].name, entries[other].name
            results[(one, other)] = (fought[(a, b)], fought[(b, a)])
    size = told['size']['name']
    reading = {'breeding': told['breeding'], 'size': depth.SIZES[size],
               'seeds': [told['seeds'][run - 1] for run in runs], 'runs': None,
               'bred': 0, 'fought': 2 * len(results),
               'entries': entries, 'results': results,
               'figures': depth.figures(entries, results)}
    terms = depth.under(size, told['budget'])
    depth.write(reading, terms, out)
    print(depth.report(reading, terms))


if __name__ == '__main__':
    main(sys.argv[2], sys.argv[3], sys.argv[4:])
