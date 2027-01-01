"""What seeing was worth to the armies of a reading that see.

    [WORKERS=n] [ONLY=last|all] worth.py <blindfold checkout> <reading folder>

Each of them fights every other army of its round robin again blindfolded:
it is the same army, at the same cost, its sentries still never moved, and
its units see nothing. Its record is set beside the one it had, and the
difference is what seeing was worth to it.

The checkout is one that `patches/blindfold.py` has been run on. With ONLY
as `all` every army that sees is asked; without it, those of the last band
and those that were entered. It is kept beside the readings it was run on
and is no part of the game.
"""
import csv
import os
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402


def fought(game, pairs, seat):
    os.environ['BLINDFOLD'] = str(seat)
    try:
        workers = int(os.environ.get('WORKERS', 4))
        with depth.Fights(game, workers) as fights:
            return list(fights(pairs))
    finally:
        del os.environ['BLINDFOLD']


def main(folder):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    records = {r['name']: r for r in told['records']}
    most = max(r['band'] for r in records.values() if r['band'] is not None)
    armies = {n: depth.load_army(folder / 'armies' / f'{n}.yaml')
              for n in records}
    which = os.environ.get('ONLY', 'last')
    seers = [n for n, a in sorted(armies.items()) if depth.seeing(a)
             and (which == 'all' or records[n]['band'] == most
                  or records[n]['band'] is None)]
    asked = ('every one' if which == 'all'
             else 'of the last band, and those entered')
    print(f'== {folder.parent.name}/{folder.name}: {len(seers)} armies '
          f'that see ({asked})')
    if not seers:
        return
    index = [(name, other) for name in seers for other in sorted(armies)
             if other != name]
    with tempfile.TemporaryDirectory() as tmp:
        game = depth.Cards(tmp)
        # the blindfolded army in the first seat, and then in the second
        there = fought(game, [(armies[a], armies[b]) for a, b in index], 1)
        back = fought(game, [(armies[b], armies[a]) for a, b in index], 2)
    # every fight of the reading, by who sat where: its winner and its turn
    was = {}
    with open(folder / 'results.csv', encoding='utf-8', newline='') as file:
        for row in csv.DictReader(file):
            was[(row['first seat'], row['second seat'])] = (
                row['winner'], int(row['turn']))
    tally = {name: [0, 0] for name in seers}
    otherwise = {name: [0, 0] for name in seers}
    for (name, other), one, two in zip(index, there, back):
        for seats, (winner, turn) in (((name, other), one),
                                      ((other, name), two)):
            now = ('' if winner is None else seats[winner], turn)
            otherwise[name][0] += now != was[seats]
            otherwise[name][1] += now[0] != was[seats][0]
        winner, _ = depth.paired(one, two)
        if winner == depth.FIRST:
            tally[name][0] += 1
        elif winner == depth.SECOND:
            tally[name][1] += 1
    better = worse = same = gained = 0
    by_kind = {}
    fights = 2 * (len(armies) - 1)
    for name in seers:
        had = records[name]
        won, lost = tally[name]
        worth = (had['won'] - had['lost']) - (won - lost)
        better += worth > 0
        worse += worth < 0
        same += worth == 0
        gained += worth
        kinds = depth.seeing(armies[name])
        for kind in kinds:
            by_kind.setdefault(kind, []).append(worth)
        print(f'   {name:<16} {", ".join(kinds):<44} '
              f'{depth.sight_cost(armies[name]):>3} points; '
              f'seeing won {had["won"]:>3} lost {had["lost"]:>3}; '
              f'blindfolded won {won:>3} lost {lost:>3}; '
              f'seeing is worth {worth:+d}; '
              f'{otherwise[name][0]} of {fights} fights ended otherwise, '
              f'{otherwise[name][1]} with another winner')
    print(f'   seeing did better for {better}, worse for {worse}, the same '
          f'for {same}; in all it was worth {gained:+d} pairings net over '
          f'{len(seers)} armies of {len(armies) - 1} pairings each')
    print(f'   of their {2 * len(index)} fights, '
          f'{sum(o[0] for o in otherwise.values())} ended otherwise '
          f'blindfolded, {sum(o[1] for o in otherwise.values())} of them '
          f'with another winner; '
          f'{sum(1 for o in otherwise.values() if not o[0])} of the '
          f'{len(seers)} armies had no fight end otherwise')
    for kind, worths in sorted(by_kind.items()):
        print(f'      armies with {kind}: {len(worths)}, worth '
              f'{sum(worths):+d} in all; better '
              f'{sum(w > 0 for w in worths)}, worse '
              f'{sum(w < 0 for w in worths)}, same '
              f'{sum(w == 0 for w in worths)}')


if __name__ == '__main__':
    main(sys.argv[2])
