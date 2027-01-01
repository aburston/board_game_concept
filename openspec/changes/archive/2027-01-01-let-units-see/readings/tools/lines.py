"""Two readings bred from the same seeds: run by run, how many champions
are the same army in both, and the first generation kept at which they
differ. Nothing is fought.

usage: lines.py <reading folder> <reading folder>"""
import sys
from pathlib import Path

import yaml


def armies(folder):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    held = {}
    for record in told['records']:
        if record['run'] is None:
            continue
        path = folder / 'armies' / f"{record['name']}.yaml"
        army = yaml.safe_load(path.read_text())
        held[(record['run'], record['generation'])] = army
    return held


def main(one, other):
    a, b = armies(one), armies(other)
    for run in sorted({run for run, _ in a}):
        kept = sorted(generation for r, generation in a if r == run)
        differs = [generation for generation in kept
                   if a[(run, generation)] != b.get((run, generation))]
        first = differs[0] if differs else None
        print(f'   run {run}: {len(kept) - len(differs)} of {len(kept)} '
              f'champions are the same army; the first kept generation '
              f'that differs: {first}')


if __name__ == '__main__':
    main(*sys.argv[1:])
