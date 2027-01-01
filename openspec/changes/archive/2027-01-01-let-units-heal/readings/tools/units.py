"""What the armies of a reading's last band are made of.

    python units.py <reading folder> ...

Nothing is fought. A striker is a unit with attack, a turret a striker
that does not think, a wall a unit with no attack and no energy, and a
scout one with no attack that has energy. One blow destroys when the
striker's attack is at least the health the other unit is built with.

It is kept beside the readings it was run on and is no part of the game.
"""
import sys
from pathlib import Path

import yaml


def counted(values):
    found = {}
    for value in values:
        found[value] = found.get(value, 0) + 1
    return ' '.join(f'{value}:{many}' for value, many in sorted(found.items()))


def main(folders):
    for folder in folders:
        folder = Path(folder)
        told = yaml.safe_load((folder / 'reading.yaml').read_text())
        band = {r['name']: r['band'] for r in told['records']}
        most = max(b for b in band.values() if b is not None)
        units = {}      # an army's units as attack, health, energy, compute
        for name in sorted(band):
            if band[name] != most:
                continue
            army = yaml.safe_load(
                (folder / 'armies' / f'{name}.yaml').read_text(
                    encoding='utf-8'))
            types = {held['name']: held for held in army['types']}
            units[name] = [
                tuple(types[unit[0]][key]
                      for key in ('attack', 'health', 'energy', 'compute'))
                for unit in army['units']]
        every = [unit for held in units.values() for unit in held]
        strikers = [u for u in every if u[0] > 0]
        walls = [u for u in every if u[0] == 0 and u[2] == 0]
        scouts = [u for u in every if u[0] == 0 and u[2] > 0]
        turrets = [u for u in strikers if u[3] == 0]
        meetings = kills = 0
        for one in units:
            for other in units:
                if one == other:
                    continue
                for striker in units[one]:
                    if striker[0] == 0:
                        continue
                    for met in units[other]:
                        meetings += 1
                        kills += striker[0] >= met[1]
        many = len(strikers)
        hard = sum(1 for u in strikers if u[0] >= 9)
        tough = sum(1 for u in strikers if u[1] >= 9)
        print(f'== {folder.parent.name}/{folder.name}: the last band, '
              f'{len(units)} armies, {len(every)} units '
              f'({len(every) / len(units):.1f} an army)')
        print(f'   strikers {many}, of them turrets {len(turrets)}; '
              f'walls {len(walls)}; scouts {len(scouts)}')
        print('   strikers: mean attack '
              f'{sum(u[0] for u in strikers) / many:.1f}, mean health '
              f'{sum(u[1] for u in strikers) / many:.1f}, mean energy '
              f'{sum(u[2] for u in strikers) / many:.1f}; attack 9 or 10: '
              f'{hard} ({100 * hard / many:.0f} in 100); health 9 or 10: '
              f'{tough} ({100 * tough / many:.0f} in 100)')
        print('   strikers by attack: ' + counted(u[0] for u in strikers))
        print('   strikers by health: ' + counted(u[1] for u in strikers))
        print('   walls by health: ' + counted(u[1] for u in walls))
        print('   a striker meeting a unit of another army destroys it '
              f'with one blow in {100 * kills / meetings:.0f} of 100 '
              'meetings')


if __name__ == '__main__':
    main(sys.argv[1:])
