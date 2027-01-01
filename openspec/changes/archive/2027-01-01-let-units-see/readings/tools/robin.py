"""Fight the round robin of a reading again in another checkout of the game.

    [WORKERS=n] [BLINDFOLD=12] robin.py <checkout> <reading> <out folder>

The armies are the ones the reading kept, and what is written is what the
meter would have said of them: the same armies under another rule. In a
checkout that `patches/blindfold.py` has been run on, with BLINDFOLD as 12,
nobody sees. Fought in the checkout the reading was taken in, it writes the
reading's own figures again.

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


def main(folder, out):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    entries = []
    for held in told['records']:
        name = held['name']
        army = depth.load_army(folder / 'armies' / f'{name}.yaml')
        if held['run'] is not None:
            entries.append(depth.Entry(name, army, held['run'],
                                       held['generation'], held['band'] - 1))
        else:
            kind = (depth.BENCH if name.startswith('bench-')
                    else depth.HELD_BACK if name.startswith('held-')
                    else None)
            entries.append(depth.Entry(name, army, kind=kind))
    with tempfile.TemporaryDirectory() as tmp:
        game = depth.Cards(tmp)
        refused = [e.name for e in entries if game.refusal(e.army)]
        assert not refused, refused
        workers = int(os.environ.get('WORKERS', 4))
        with depth.Fights(game, workers) as fights:
            results = depth.round_robin(entries, fights)
    size = told['size']['name']
    reading = {'breeding': told['breeding'], 'size': depth.SIZES[size],
               'seeds': told['seeds'], 'runs': None,
               'bred': told['fights']['breeding'],
               'fought': told['fights']['breeding'] + 2 * len(results),
               'entries': entries, 'results': results,
               'figures': depth.figures(entries, results)}
    terms = depth.under(size, told['budget'])
    depth.write(reading, terms, out)
    print(depth.report(reading, terms))


if __name__ == '__main__':
    main(sys.argv[2], sys.argv[3])
