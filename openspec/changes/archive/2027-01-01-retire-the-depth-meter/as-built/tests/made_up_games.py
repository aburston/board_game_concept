"""Three games whose depth is known, for the depth meter to be proven on.

The meter is written against three things a game has: a fresh army, a
changed copy of one, and the result of a fight. Each game here is those
three and nothing else, small enough to say beforehand what a reading of it
must be. They are in a module of their own so that a worker process can be
handed one.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'matches'))
import depth  # noqa: E402


def _circle(first, second):
    """Rock, paper, scissors of two numbers from 0 to 2: each beats the one
    below it, and 0 beats 2."""
    return {1: depth.FIRST, 2: depth.SECOND}.get((first - second) % 3)


class HigherNumberWins:
    """All ladder. An army is a number, a fresh one is 0, and a changed copy
    is one more. The higher wins from either seat, and equals have no
    winner."""

    def fresh(self, _draw):
        return 0

    def changed(self, army, _draw):
        return army + 1

    def fight(self, first, second):
        if first == second:
            return None
        return depth.FIRST if first > second else depth.SECOND


class RockPaperScissors:
    """All counters. An army is rock, paper or scissors, and a fresh one or
    a changed copy is any of the three."""

    def fresh(self, draw):
        return draw.below(3)

    def changed(self, _army, draw):
        return draw.below(3)

    def fight(self, first, second):
        return _circle(first, second)


class LevelsAndStyles:
    """Both. An army is a level and a style. Two levels higher wins;
    otherwise the style decides, as rock, paper, scissors. A changed copy is
    a level higher one time in four, and of another style the rest."""

    def fresh(self, draw):
        return 0, draw.below(3)

    def changed(self, army, draw):
        level, style = army
        if draw.chance(0.25):
            return level + 1, style
        return level, draw.below(3)

    def fight(self, first, second):
        if abs(first[0] - second[0]) >= 2:
            return depth.FIRST if first[0] > second[0] else depth.SECOND
        return _circle(first[1], second[1])


class TheSeatDecides:
    """Unfair. Whoever sits first wins, whatever the armies are."""

    def fresh(self, draw):
        return draw.below(100)

    def changed(self, army, _draw):
        return army + 1

    def fight(self, _first, _second):
        return depth.FIRST
