"""How long the fights of readings' round robins are.

    python turns.py <reading folder> ...

Of the fights with a winner: how many, and the turn they ended on at the
middle, for nine in ten, for ninety-nine in a hundred and at the most. Of
those with none: how many were stopped at the cap of 100 turns, and how
many sooner, where the game stops a fight nothing has happened in for
fifty turns or whose whole state repeats. Nothing is fought.

It is kept beside the readings it was run on and is no part of the game.
"""
import csv
import sys
from pathlib import Path

CAP = 100


def main(folders):
    for folder in folders:
        folder = Path(folder)
        decided, undecided = [], []
        with open(folder / 'results.csv', encoding='utf-8',
                  newline='') as file:
            for row in csv.DictReader(file):
                (decided if row['winner'] else undecided).append(
                    int(row['turn']))
        decided.sort()
        undecided.sort()
        many = len(decided)
        capped = sum(1 for turn in undecided if turn >= CAP)
        print(f'{folder.parent.name}/{folder.name}: {many} with a winner, '
              f'on turn {decided[many // 2]} at the middle, '
              f'{decided[int(many * .9)]} for nine in ten, '
              f'{decided[int(many * .99)]} for 99 in 100 and '
              f'{decided[-1]} at the most; {len(undecided)} with none, '
              f'{capped} at the cap and {len(undecided) - capped} sooner')


if __name__ == '__main__':
    main(sys.argv[1:])
