"""What the cards that read health are worth to the armies of a reading
that carry one.

    [WORKERS=n] [REGEN=1 ...] [ONLY=last|all] python strip.py \
        <checkout> <reading folder>

Each such army fights every other army of its round robin again with those
cards taken out, in the game of the checkout and under whatever rule the
environment asks of it, and its record is set beside the one it has there
with the cards in. Both records are fought here, so the reading's own
results are not needed and the rule may be another than the one it was
bred under. ONLY says which armies are asked: those of the last band, which
is the default, or all.

It is kept beside the readings it was run on and is no part of the game.
"""
import copy
import os
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402


def stripped(army):
    made = copy.deepcopy(army)
    for held in made['types']:
        held['rules'] = [rule for rule in held.get('rules') or []
                         if rule['when']['id'] != 'health_below']
    return made


def carries(army):
    fielded = {unit[0] for unit in army['units']}
    return any(rule['when']['id'] == 'health_below'
               for held in army['types'] if held['name'] in fielded
               for rule in held.get('rules') or [])


def main(folder):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    records = {r['name']: r for r in told['records']}
    most = max(r['band'] for r in records.values() if r['band'] is not None)
    armies = {name: depth.load_army(folder / 'armies' / f'{name}.yaml')
              for name in records}
    which = os.environ.get('ONLY', 'last')
    some = [name for name, army in sorted(armies.items()) if carries(army)
            and (which == 'all' or records[name]['band'] == most)]
    print(f'== {folder.parent.name}/{folder.name}: {len(some)} armies with '
          'a card that reads health '
          f"({'every band' if which == 'all' else 'the last band'}); "
          f"REGEN={os.environ.get('REGEN', '0')} "
          f"REGEN_WHEN={os.environ.get('REGEN_WHEN', 'rest')}")
    if not some:
        return
    pairs, index = [], []
    for name in some:
        bare = stripped(armies[name])
        for other in sorted(armies):
            if other == name:
                continue
            pairs += [(armies[name], armies[other]),
                      (armies[other], armies[name]),
                      (bare, armies[other]), (armies[other], bare)]
            index.append((name, other))
    with tempfile.TemporaryDirectory() as tmp:
        game = depth.Cards(tmp)
        refused = [name for name in some
                   if game.refusal(stripped(armies[name]))]
        assert not refused, refused
        workers = int(os.environ.get('WORKERS', 4))
        with depth.Fights(game, workers) as fights:
            results = list(fights(pairs))
    tally = {name: [0, 0, 0, 0, 0] for name in some}
    for place, (name, _other) in enumerate(index):
        there, back, bare_there, bare_back = results[4 * place:4 * place + 4]
        winner, _agreed = depth.paired(there, back)
        tally[name][0] += winner == depth.FIRST
        tally[name][1] += winner == depth.SECOND
        winner, _agreed = depth.paired(bare_there, bare_back)
        tally[name][2] += winner == depth.FIRST
        tally[name][3] += winner == depth.SECOND
        tally[name][4] += (there != bare_there) + (back != bare_back)
    better = worse = same = worth = untouched = 0
    for name in some:
        won, lost, bare_won, bare_lost, differ = tally[name]
        gain = (won - lost) - (bare_won - bare_lost)
        better += gain > 0
        worse += gain < 0
        same += gain == 0
        untouched += differ == 0
        worth += gain
        print(f'   {name:<16} with the cards won {won:>3} lost {lost:>3}; '
              f'without won {bare_won:>3} lost {bare_lost:>3}; worth '
              f'{gain:+d}; {differ} of {2 * (len(armies) - 1)} fights '
              'ended otherwise')
    print(f'   the cards did better for {better}, worse for {worse}, the '
          f'same for {same}; {untouched} had no fight end otherwise; in '
          f'all worth {worth:+d} pairings over {len(some)} armies of '
          f'{len(armies) - 1} pairings each')


if __name__ == '__main__':
    main(sys.argv[2])
