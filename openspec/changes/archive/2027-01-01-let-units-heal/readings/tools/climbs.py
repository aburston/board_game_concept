"""A line of each reading: how its later champions stand to its earlier
ones, and the figures that are read of two runs as of four.

    python climbs.py <reading folder> ...

The climb is the pairings later bands won of earlier ones, of those with a
winner, between armies of different runs. Nothing is fought.

It is kept beside the readings it was run on and is no part of the game.
"""
import sys
from pathlib import Path

import yaml


def main(folders):
    for folder in folders:
        folder = Path(folder)
        told = yaml.safe_load((folder / 'reading.yaml').read_text())
        rows = told['tiers']['every band against every earlier']
        won = sum(row['won'] for row in rows)
        lost = sum(row['lost'] for row in rows)
        decided, fair = told['decided'], told['fair']
        plain = told['bench']['the last band']
        bench = plain['against the bench']
        held = plain['against the armies held back']
        best = told['best']
        name = f'{folder.parent.name}/{folder.name}'
        print(f'{name:<44} climb {100 * won / (won + lost):5.1f} '
              f'({won}-{lost})  with a winner '
              f"{100 * decided['had a winner'] / decided['fights']:5.1f}  "
              f"seat {fair['changed with the seat']} of {fair['pairings']}"
              f"  bench {bench['won']}-{bench['lost']}  held "
              f"{held['won']}-{held['lost']}  best {best['name']} "
              f"{best['won']}-{best['lost']}")


if __name__ == '__main__':
    main(sys.argv[1:])
