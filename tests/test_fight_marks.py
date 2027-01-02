"""What a fought-over square is marked with.

The shipped `marksFrom` is run through `node` over the events of a turn: the
health each side lost on a square, and who fell there. How the mark is drawn
is `test_unit_drawing.py`'s.
"""

import json
import shutil
import subprocess

import pytest

from test_static_serving import _function, _module

NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='node is not installed')


def marks(events, units=(), seat=1):
    """The marks a seat's page makes of these events, by square."""
    play = _module('play.js')
    script = (f"{_function(play, 'ownedBy')}\n{_function(play, 'marksFrom')}\n"
              f'const marks = marksFrom({json.dumps(events)}, '
              f'ownedBy({json.dumps(list(units))}, {seat}));\n'
              'console.log(JSON.stringify([...marks]));')
    done = subprocess.run([NODE, '-e', script], capture_output=True,
                          text=True, check=False)
    assert done.returncode == 0, done.stderr
    return dict(json.loads(done.stdout))


def blow(target, damage, health=None, player=None, x=1):
    detail = {'unit': 'somebody', 'target': target, 'damage': damage,
              'players': '1,2', 'x': x, 'y': 1}
    if health is not None:
        detail.update(target_health=health, target_player=player)
    return {'kind': 'attacked', 'fighting': True, 'detail': detail}


def fell(unit, player):
    return {'kind': 'destroyed', 'fighting': True,
            'detail': {'unit': unit, 'players': str(player), 'x': 1, 'y': 1}}


def lost(events, **more):
    mark = marks(events, **more)['1,1']
    return mark['taken'], mark['dealt']


@pytest.mark.parametrize('events, taken', [
    # struck for more than it had, by two
    ([blow('a', 10, 3, 1), blow('a', 3, 3, 1)], 3),
    # two units on one square, each capped for itself
    ([blow('a', 5, 2, 1), blow('b', 5, 8, 1)], 7),
    # struck again in a second exchange marked on the same square
    ([blow('a', 2, 5, 1), blow('a', 10, 3, 1)], 5),
    # and one that had more than it lost
    ([blow('a', 2, 9, 1), blow('a', 3, 9, 1)], 5),
])
def test_no_unit_loses_more_than_it_had(events, taken):
    assert lost(events) == (taken, 0)
    # the other side's figure is come to in the same way
    assert lost(events, seat=2) == (0, taken)
    # and somebody watching, who has no side, is given everybody's
    assert lost(events, seat=1000) == (0, taken)
    assert lost(list(reversed(events))) == (taken, 0)


def test_each_square_has_its_own_loss():
    made = marks([blow('a', 2, 5, 1), blow('a', 10, 3, 1, x=2)])
    assert made['1,1']['taken'] == 2
    assert made['2,1']['taken'] == 3


def test_units_of_one_name_are_told_apart_by_their_player():
    units = [{'name': 'pawn', 'player': 1}, {'name': 'pawn', 'player': 2}]
    events = [blow('pawn', 10, 3, 1), blow('pawn', 2, 8, 2)]
    assert lost(events, units=units) == (3, 2)
    assert lost(events, units=units, seat=2) == (2, 3)

    both = marks([fell('pawn', 1), fell('pawn', 2)], units=units)['1,1']
    assert both['fallen'] == ['pawn', 'pawn']
    assert both['lost'] == ['pawn']
    theirs = marks([fell('pawn', 2)], units=units)['1,1']
    assert theirs['fallen'] == ['pawn'] and theirs['lost'] == []


def test_a_turn_recorded_before_blows_carried_the_health():
    """Marked with the damage, as it always was, and by name alone."""
    units = [{'name': 'a', 'player': 1}, {'name': 'o', 'player': 2}]
    assert lost([blow('a', 10), blow('a', 3), blow('o', 4)],
                units=units) == (13, 4)


def test_a_recorded_turn_that_repeats_a_destruction_names_it_once():
    mark = marks([fell('a', 1), fell('a', 1), fell('o', 2)])['1,1']
    assert mark['fallen'] == ['a', 'o']
    assert mark['lost'] == ['a']
