"""Which armies of a reading carry a card that reads their health, and
what the card does.

    python retreats.py <reading folder> ...

Nothing is fought. A card counts when a unit of the army is of its type.
It steps away when what it does is go back, away from the enemy or to its
own flag, and it stands when it holds or sleeps.

It is kept beside the readings it was run on and is no part of the game.
"""
import sys
from pathlib import Path

import yaml

AWAY = {'back', 'force_back', 'from_enemy', 'force_from_enemy',
        'to_my_flag', 'force_to_my_flag'}
STILL = {'hold', 'sleep', 'sleep_long'}


def cards(army):
    """The cards of the army that ask after health, on a type a unit of the
    army is of: the type, the card's place among the type's, the value it
    asks for and what it does."""
    fielded = {unit[0] for unit in army['units']}
    found = []
    for held in army['types']:
        if held['name'] not in fielded:
            continue
        for place, rule in enumerate(held.get('rules') or []):
            if rule['when']['id'] == 'health_below':
                found.append((held['name'], place,
                              rule['when'].get('value'), rule['do']['id']))
    return found


def kind(action):
    return ('steps away' if action in AWAY
            else 'stands' if action in STILL else 'other')


def main(folders):
    for folder in folders:
        folder = Path(folder)
        told = yaml.safe_load((folder / 'reading.yaml').read_text())
        records = told['records']
        shares = {s['name']: s['share'] for s in told['mix']['shares']}
        print(f'== {folder.parent.name}/{folder.name}')
        print('   band  armies  read health  steps away  stands  other')
        bands = sorted({r['band'] for r in records if r['band'] is not None})
        held = {}
        for band in bands + [None]:
            names = [r['name'] for r in records if r['band'] == band]
            found = {name: cards(yaml.safe_load(
                (folder / 'armies' / f'{name}.yaml').read_text()))
                for name in names}
            held.update(found)
            some = [name for name in names if found[name]]
            tally = {what: sum(
                1 for name in some
                if any(kind(card[3]) == what for card in found[name]))
                for what in ('steps away', 'stands', 'other')}
            label = 'none' if band is None else band
            print(f'   {label!s:>4}  {len(names):>6}  {len(some):>11}  '
                  f"{tally['steps away']:>10}  {tally['stands']:>6}  "
                  f"{tally['other']:>5}")
        for part, name in sorted(
                ((part, name) for name, part in shares.items() if part),
                reverse=True):
            said = '; '.join(
                f'{kept}#{place} below {value} -> {action}'
                for kept, place, value, action in held.get(name, []))
            print(f'   mix {100 * part:5.1f}  {name:<18} {said}')


if __name__ == '__main__':
    main(sys.argv[1:])
