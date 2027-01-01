"""The round robin of a reading fought again in a checkout that refuses
some of its armies, by the armies it accepts.

    [WORKERS=n] accepted.py <checkout> <reading>

`robin.py` wants every army accepted. Under a rule that refuses some, what
can still be said is how the fights of the rest ended: how many ended
otherwise than in the reading, how many with another winner, and how far
the record of each army moved over the pairings that were fought again.

It is kept beside the readings it was run on and is no part of the game.
"""
import csv
import itertools
import os
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402


def before(folder):
    held = {}
    with open(folder / 'results.csv', encoding='utf-8', newline='') as file:
        for row in csv.DictReader(file):
            pair = (row['first seat'], row['second seat'])
            held[pair] = (row['winner'], int(row['turn']))
    return held


def pairings(names, fights):
    """Won less lost of each army over the pairings of these armies."""
    margin = dict.fromkeys(names, 0)
    for one, other in itertools.combinations(names, 2):
        winners = {fights[(one, other)][0], fights[(other, one)][0]} - {''}
        if len(winners) == 1:
            won = winners.pop()
            margin[won] += 1
            margin[other if won == one else one] -= 1
    return margin


def main(folder):
    folder = Path(folder)
    told = yaml.safe_load((folder / 'reading.yaml').read_text())
    armies = {held['name']: depth.load_army(
        folder / 'armies' / f"{held['name']}.yaml")
        for held in told['records']}
    with tempfile.TemporaryDirectory() as tmp:
        game = depth.Cards(tmp)
        refused = {name: game.refusal(army)
                   for name, army in armies.items() if game.refusal(army)}
        names = [name for name in armies if name not in refused]
        pairs = list(itertools.permutations(names, 2))
        workers = int(os.environ.get('WORKERS', 4))
        with depth.Fights(game, workers) as fights:
            fought = list(fights(
                (armies[one], armies[other]) for one, other in pairs))
    after = {}
    for (one, other), result in zip(pairs, fought):
        winner = depth.winner_of(result)
        after[(one, other)] = (
            '' if winner is None else (one, other)[winner], result[1])
    held = before(folder)
    differ = sum(after[pair] != held[pair] for pair in pairs)
    winner = sum(after[pair][0] != held[pair][0] for pair in pairs)
    was = pairings(names, held)
    now = pairings(names, after)
    moved = {name: now[name] - was[name] for name in names}
    sees = [name for name in names if depth.seeing(armies[name])]
    for name, why in refused.items():
        print(f'   refused: {name}: {why}')
    print(f'   {len(names)} of {len(armies)} armies fought again; '
          f'{differ} of {len(pairs)} fights ended otherwise, '
          f'{winner} with another winner')
    print(f'   {sum(1 for name in names if moved[name])} armies have '
          f'another record; those that see moved '
          f'{sum(moved[name] for name in sees):+d} in all over '
          f'{len(sees)} armies, the others '
          f'{sum(moved[n] for n in names if n not in sees):+d}')
    order = sorted(moved.items(), key=lambda item: item[1])
    print('   most gained: ' + ', '.join(
        f'{name} {move:+d}' for name, move in reversed(order[-6:])))
    print('   most lost:   ' + ', '.join(
        f'{name} {move:+d}' for name, move in order[:6]))


if __name__ == '__main__':
    main(sys.argv[2])
