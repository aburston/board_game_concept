"""Who gains and who loses when a round robin is fought again under another
rule, by how hard the army strikes.

    [CAP=100] python by_attack.py <reading as it was> <the same again>

Each army is put with those whose units that strike have a like mean
attack, and again with those whose strongest attack is alike. Of each lot
it says how many armies it is, their fights won less lost as it was and
again, a mean an army, and their fights with no winner of the 2 an army
fights with each other. The armies are read from the first folder. Nothing
is fought. With CAP, the reading as it was is read as if its fights had
been stopped at that turn.

It is kept beside the readings it was run on and is no part of the game.
"""
import collections
import sys
from pathlib import Path

import yaml

from about import CAP, fights, margins


def undecided(held):
    found = collections.Counter()
    for (first, second), (winner, _turn) in held.items():
        if not winner:
            found[first] += 1
            found[second] += 1
    return found


def said(label, rows, of):
    many = len(rows)
    was = sum(row['was'] for row in rows) / many
    now = sum(row['now'] for row in rows) / many
    return (f'   {label:>5}  {many:>3}   {was:+7.1f} -> {now:+7.1f}   '
            f'({now - was:+6.1f})    '
            f"{sum(row['none was'] for row in rows) / many:5.1f} -> "
            f"{sum(row['none now'] for row in rows) / many:5.1f} of {of}")


def main(one, other):
    one = Path(one)
    a, b = fights(one, CAP), fights(other)
    was, now = margins(a), margins(b)
    none_was, none_now = undecided(a), undecided(b)
    rows = []
    for name in was:
        army = yaml.safe_load(
            (one / 'armies' / f'{name}.yaml').read_text(encoding='utf-8'))
        types = {held['name']: held for held in army['types']}
        attacks = [types[unit[0]]['attack'] for unit in army['units']
                   if types[unit[0]]['attack'] > 0]
        rows.append({
            'mean': sum(attacks) / len(attacks) if attacks else 0,
            'most': max(attacks, default=0),
            'was': was[name], 'now': now[name],
            'none was': none_was[name], 'none now': none_now[name]})
    of = 2 * (len(was) - 1)
    head = ('armies   fights won less lost, a mean an army     '
            'fights with no winner')
    print(f'the mean attack of its units that strike    {head}')
    for label, low, high in (('<=3', -1, 3), ('3-5', 3, 5), ('5-7', 5, 7),
                             ('7-9', 7, 9), ('>9', 9, 10)):
        lot = [row for row in rows if low < row['mean'] <= high]
        if lot:
            print(said(label, lot, of))
    print(f'the strongest attack in the army            {head}')
    for label, low, high in (('<=5', -1, 5), ('6-7', 5, 7), ('8-9', 7, 9),
                             ('10', 9, 10)):
        lot = [row for row in rows if low < row['most'] <= high]
        if lot:
            print(said(label, lot, of))


if __name__ == '__main__':
    main(*sys.argv[1:])
