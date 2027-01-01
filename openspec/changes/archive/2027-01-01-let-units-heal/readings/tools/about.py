"""A round robin fought again under another rule, beside the one it was:
how many fights ended otherwise, how long fights are, who gained.

    [CAP=100] python about.py <reading as it was> <the same again>

Nothing is fought. With CAP, the reading as it was is read as if its fights
had been stopped at that turn, as the other's were: a fight won later than
that has no winner. That is exact, since a fight goes the same way every
time.

It is kept beside the readings it was run on and is no part of the game.
"""
import csv
import os
import sys
from pathlib import Path

import yaml

CAP = int(os.environ.get('CAP', '0'))


def fights(folder, cap=0):
    """Every fight of a round robin: its winner's name and its turn, by
    the army in the first seat and the army in the second."""
    held = {}
    with open(Path(folder) / 'results.csv', encoding='utf-8',
              newline='') as file:
        for row in csv.DictReader(file):
            winner, turn = row['winner'], int(row['turn'])
            if cap and turn > cap:
                winner, turn = '', cap
            held[(row['first seat'], row['second seat'])] = (winner, turn)
    return held


def margins(held):
    """Each army's fights won less its fights lost."""
    found = {}
    for (first, second), (winner, _turn) in held.items():
        found.setdefault(first, 0)
        found.setdefault(second, 0)
        if winner:
            assert winner in (first, second), winner
            found[winner] += 1
            found[second if winner == first else first] -= 1
    return found


def records(folder):
    told = yaml.safe_load((Path(folder) / 'reading.yaml').read_text())
    return {record['name']: record for record in told['records']}


def turns(held):
    decided = sorted(turn for winner, turn in held.values() if winner)
    undecided = [turn for winner, turn in held.values() if not winner]
    cap = CAP or 500
    capped = sum(1 for turn in undecided if turn >= cap)
    return (f'{len(decided)} decided, on turn '
            f'{sum(decided) / len(decided):.1f} at the mean and '
            f'{decided[len(decided) // 2]} at the middle; '
            f'{len(undecided)} undecided, {capped} of them at the cap of '
            f'{cap}')


def main(one, other):
    a, b = fights(one, CAP), fights(other)
    assert set(a) == set(b), 'not the same round robin'
    differ = sum(a[pair] != b[pair] for pair in a)
    winner = sum(a[pair][0] != b[pair][0] for pair in a)
    lost = sum(1 for pair in a if a[pair][0] and not b[pair][0])
    gained = sum(1 for pair in a if not a[pair][0] and b[pair][0])
    flipped = sum(1 for pair in a if a[pair][0] and b[pair][0]
                  and a[pair][0] != b[pair][0])
    before = records(one)
    was, now = margins(a), margins(b)
    moved = {name: now[name] - was[name] for name in before}
    untouched = sum(
        1 for name in before
        if all(a[pair] == b[pair] for pair in a if name in pair))
    mean = sum(abs(move) for move in moved.values()) / len(moved)
    order = sorted(moved.items(), key=lambda item: item[1])
    print(f'{Path(one).name} -> {Path(other).name}')
    print(f'   {differ} of {len(a)} fights ended otherwise, {winner} with '
          f'another winner: {flipped} went to the other army, {lost} that '
          f'had a winner have none, {gained} that had none have one')
    print(f'   as it was: {turns(a)}')
    print(f'   again:     {turns(b)}')
    if CAP:
        stopped = [pair for pair in b
                   if not b[pair][0] and b[pair][1] >= CAP]
        often = {}
        for pair in stopped:
            for name in pair:
                often[name] = often.get(name, 0) + 1
        print(f'   of the {len(stopped)} stopped at the cap again, '
              f'{sum(1 for pair in stopped if a[pair][0])} had a winner as '
              'it was; the armies most often in them, of the '
              f'{2 * (len(before) - 1)} fights of each: ' + ', '.join(
                  f'{name} {many}' for name, many in sorted(
                      often.items(), key=lambda item: -item[1])[:6]))
    print(f'   {untouched} of {len(before)} armies had no fight end '
          'otherwise; the mean move in fights won less lost is '
          f'{mean:.1f}')
    print('   most gained: ' + ', '.join(
        f'{name} {move:+d}' for name, move in reversed(order[-6:])))
    print('   most lost:   ' + ', '.join(
        f'{name} {move:+d}' for name, move in order[:6]))
    print('   the bench and the held back: ' + ', '.join(
        f'{name} {was[name]:+d} to {now[name]:+d}'
        for name in sorted(before) if before[name]['band'] is None))
    bands = {}
    for name, move in moved.items():
        bands.setdefault(before[name]['band'], []).append(move)
    print('   by band (net move, armies): ' + '; '.join(
        f"{'entered' if band is None else 'band ' + str(band)}: "
        f'{sum(moves):+d} over {len(moves)}'
        for band, moves in sorted(
            bands.items(), key=lambda item: (item[0] is None, item[0]))))


if __name__ == '__main__':
    main(*sys.argv[1:])
