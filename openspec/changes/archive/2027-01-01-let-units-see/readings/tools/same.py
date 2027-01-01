"""The same armies under two rules: two reading folders that hold the
same round robin, fought in two checkouts. How many fights ended
otherwise, how many with another winner, and how each army's record
moved. Nothing is fought.

usage: same.py <reading folder> <reading folder>"""
import csv
import sys
from pathlib import Path

import yaml


def fights(folder):
    held = {}
    path = Path(folder) / 'results.csv'
    with open(path, encoding='utf-8', newline='') as file:
        for row in csv.DictReader(file):
            pair = (row['first seat'], row['second seat'])
            held[pair] = (row['winner'], int(row['turn']))
    return held


def records(folder):
    told = yaml.safe_load((Path(folder) / 'reading.yaml').read_text())
    return {record['name']: record for record in told['records']}


def margin(record):
    return record['won'] - record['lost']


def main(one, other):
    a, b = fights(one), fights(other)
    assert set(a) == set(b), 'not the same round robin'
    differ = sum(a[pair] != b[pair] for pair in a)
    winner = sum(a[pair][0] != b[pair][0] for pair in a)
    before, after = records(one), records(other)
    moved = {name: margin(after[name]) - margin(before[name])
             for name in before}
    same = sum(1 for move in moved.values() if move == 0)
    untouched = sum(
        1 for name in before
        if all(a[pair] == b[pair] for pair in a if name in pair))
    mean = sum(abs(move) for move in moved.values()) / len(moved)
    order = sorted(moved.items(), key=lambda item: item[1])
    print(f'{one} -> {other}')
    print(f'   {differ} of {len(a)} fights ended otherwise, '
          f'{winner} with another winner')
    print(f'   {untouched} of {len(before)} armies had no fight end '
          f'otherwise; {same} have the record they had; the mean move '
          f'in won less lost is {mean:.1f}')
    print('   most gained: ' + ', '.join(
        f'{name} {move:+d}' for name, move in reversed(order[-5:])))
    print('   most lost:   ' + ', '.join(
        f'{name} {move:+d}' for name, move in order[:5]))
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
