"""Whether a checkout's game would field each army named, and what it costs.

    [ATTACK_CAP=5] python refusals.py <checkout> <army file> ...

It is kept beside the readings it was run on and is no part of the game.
"""
import sys
import tempfile
from pathlib import Path

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    game = depth.Cards(tmp)
    for file in sys.argv[2:]:
        army = depth.load_army(Path(file))
        print(f'{Path(file).stem:<12} {depth.cost(army):>4} points  '
              f'{game.refusal(army) or "fielded"}')
