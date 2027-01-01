"""Some of the fights of a reading's round robin, fought again: how each
ended and on what turn.

    [REGEN=1 ...] python sample.py <checkout> <reading> <how many> [seed]

The pairs are drawn from the armies the reading kept, and the same seed
draws the same pairs. It was run to see what stopping a fight at turn 100
costs: without TURN_CAP a fight is resolved for 500 turns, as the game
resolves it.

It is kept beside the readings it was run on and is no part of the game.
"""
import collections
import random
import sys
import tempfile
import time
from pathlib import Path

import yaml

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402
from board_game_concept.service import campaign  # noqa: E402

folder = Path(sys.argv[2])
many = int(sys.argv[3])
told = yaml.safe_load((folder / 'reading.yaml').read_text())
names = sorted(record['name'] for record in told['records'])
draw = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
pairs = [tuple(draw.sample(names, 2)) for _ in range(many)]
armies = {name: depth.load_army(folder / 'armies' / f'{name}.yaml')
          for name in names}
ends = collections.Counter()
turns = collections.defaultdict(list)
began = time.time()
with tempfile.TemporaryDirectory() as tmp:
    game = depth.Cards(tmp)
    held = game._campaign()
    for first, second in pairs:
        setups = {
            campaign.OPPONENT_SEAT: campaign.army_setup(
                armies[first], campaign.OPPONENT_SEAT),
            campaign.PLAYER_SEAT: campaign.army_setup(
                armies[second], campaign.PLAYER_SEAT)}
        with held._measuring('duel'):
            repository = held._resolve('duel', game.budget, setups)
            outcome = (repository.read_progress() or {}).get('outcome') or {}
        how = ('won' if outcome.get('decided', True) and outcome.get('winner')
               else outcome.get('reason', 'drawn'))
        ends[how] += 1
        turns[how].append(int(outcome.get('turn') or 0))
took = time.time() - began
won = sorted(turns.get('won', []))
print('decided by turn 50: %d, 51 to 100: %d, 101 to 150: %d, 151 to 200: '
      '%d, later: %d' % (
          sum(1 for n in won if n <= 50),
          sum(1 for n in won if 50 < n <= 100),
          sum(1 for n in won if 100 < n <= 150),
          sum(1 for n in won if 150 < n <= 200),
          sum(1 for n in won if n > 200)))
print(f'{many} fights in {took:.0f} s ({took / many:.2f} s a fight)')
for how, count in ends.most_common():
    kept = sorted(turns[how])
    print(f'   {how:<8} {count:>4}  turns: mean {sum(kept) / len(kept):.0f}, '
          f'middle {kept[len(kept) // 2]}, most {kept[-1]}')
