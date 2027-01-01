"""Whether the patch does what it says, through the game's own harness.

    [REGEN=1] [REGEN_WHEN=rest|calm] [REGEN_WALLS=0] python check.py \
        <checkout>

Two units stand over a wall and a unit of the other side. One strikes the
wall, the other steps into the unit and then away, and the health of the
four is printed after each turn.

It is kept beside the readings it was run on and is no part of the game.
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/tests', ROOT + '/src']
from board_game_concept.domain import Player, UnitType  # noqa: E402
from game_harness import GameHarness  # noqa: E402


def game(tmp, tag, wall=(0, 10, 0), attacker=(2, 10, 20)):
    harness = GameHarness(Path(tmp) / tag)
    harness.create(6, 4, [1, 2], budget=Player.MAX_BUDGET)
    harness.deploy(1, [('X', 'X', *attacker)],
                   [('X', 'x1', 0, 1), ('X', 'x2', 1, 1)])
    harness.deploy(2, [('W', 'W', *wall), ('O', 'O', 3, 10, 20)],
                   [('W', 'w1', 0, 2), ('O', 'o1', 1, 2)])
    harness.resolve()
    return harness


def said(harness, names=('x1', 'x2', 'w1', 'o1')):
    units = harness.units()
    return ' '.join(f'{n}={units[n].health}' for n in names)


with tempfile.TemporaryDirectory() as tmp:
    h = game(tmp, 'a')
    print('start                               ', said(h))
    h.turn({1: [('x1', UnitType.SOUTH)], 2: []})
    print('x1 strikes the wall w1 for 2        ', said(h))
    h.turn({1: [], 2: []})
    print('nobody does anything                ', said(h))
    h.turn({1: [('x2', UnitType.SOUTH)], 2: []})
    print('x2 steps into o1: 2 and 3 exchanged ', said(h))
    h.turn({1: [], 2: []})
    print('nobody does anything                ', said(h))
    h.turn({1: [('x2', UnitType.NORTH)], 2: []})
    print('x2 steps away north                 ', said(h),
          ' x2 at', (h.units()['x2'].x, h.units()['x2'].y))
    for _ in range(4):
        h.turn({1: [], 2: []})
    print('four turns of nothing               ', said(h))
print('REGEN', os.environ.get('REGEN', '0'), 'REGEN_WHEN',
      os.environ.get('REGEN_WHEN', 'rest'))
