"""The last band of one reading against the last band of another.

    [WORKERS=n] [REGEN=1 ...] python cross.py <checkout> <reading> \
        <reading>

Every army of the first's last band fights every army of the second's, in
both seats, in the game of the checkout and under whatever rule the
environment asks of it. It says whether one breeding bred
stronger armies than another, which the figures of a reading do not: they
say only how its own armies stand to each other.

It is kept beside the readings it was run on and is no part of the game.
"""
import os
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402


def last_band(folder):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    band = {r['name']: r['band'] for r in told['records']}
    most = max(b for b in band.values() if b is not None)
    return {n: depth.load_army(folder / 'armies' / f'{n}.yaml')
            for n in sorted(band) if band[n] == most}


def main(one, other):
    ours, theirs = last_band(one), last_band(other)
    pairs = [(a, b) for a in ours for b in theirs]
    with tempfile.TemporaryDirectory() as tmp:
        game = depth.Cards(tmp)
        refused = [n for n, army in {**ours, **theirs}.items()
                   if game.refusal(army)]
        assert not refused, refused
        workers = int(os.environ.get('WORKERS', 4))
        with depth.Fights(game, workers) as fights:
            results = list(fights(
                pair for a, b in pairs
                for pair in ((ours[a], theirs[b]), (theirs[b], ours[a]))))
    won = lost = neither = seat = decided = 0
    per = {}
    for i, (a, b) in enumerate(pairs):
        there, back = results[2 * i], results[2 * i + 1]
        decided += ((depth.winner_of(there) is not None)
                    + (depth.winner_of(back) is not None))
        winner, agreed = depth.paired(there, back)
        seat += not agreed
        tally = per.setdefault(a, [0, 0])
        if winner == depth.FIRST:
            won += 1
            tally[0] += 1
        elif winner == depth.SECOND:
            lost += 1
            tally[1] += 1
        else:
            neither += 1
    print(f'{Path(one).name} ({len(ours)}) against {Path(other).name} '
          f'({len(theirs)}) in {ROOT}:')
    print(f'   pairings won {won}, lost {lost}, neither {neither} of '
          f'{len(pairs)}; fights with a winner {decided} of '
          f'{2 * len(pairs)}; the seat changed {seat}')
    print('   each of the first: '
          + ' '.join(f'{n} {w}-{l}' for n, (w, l) in sorted(per.items())))


if __name__ == '__main__':
    main(sys.argv[2], sys.argv[3])
