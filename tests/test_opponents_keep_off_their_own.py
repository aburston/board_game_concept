"""An opponent does not beat itself.

Friendly fire is total, so a program that steps without asking whether one of
its own stands on the square strikes it - and where that is the flag carrier,
hands the player the fight. The guard and the fugitive once did. Each is
tested alone with a friend in its way, every opponent the campaign ships is
fought and its orders read, and every shipped solution is held to striking the
enemy flag itself.
"""

import copy
import sys
from pathlib import Path

import pytest

from conftest import retuning
from board_game_concept import campaign as content
from board_game_concept.domain import army_map, compiler, program
from board_game_concept.service import campaign as service

from test_campaign_service import a_new_campaign

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'matches'))
import basics as measuring  # noqa: E402

# fights are resolved to their end, which SQLite does in a fraction of the
# time, and what they show is the programs' and not the storage's
pytestmark = pytest.mark.backend('sqlite')

LEVELS = {level.key: level for level in service.levels()}
PROVEN = [key for key in LEVELS if not key.startswith(service.DOCTRINE)]

# how many formations each level is fought with beside its shipped solution
SAMPLE = 4

NORTH, EAST, SOUTH, WEST = (program.DIRECTIONS[way] for way in
                            ('north', 'east', 'south', 'west'))
STEPS = {NORTH: (0, -1), EAST: (1, 0), SOUTH: (0, 1), WEST: (-1, 0)}


# ------------------------------------------------------- each program alone

def ordered(name, at, friends=(), enemy=None, compute=4, memory=None):
    """What a program shipped for the opponents orders, standing at a square
    of an empty board with these friends, and this enemy known."""
    known = army_map.ArmyMap()
    if enemy is not None:
        known.enemies[enemy] = (1, 3, 6)
    standing = {f'friend{number}': square
                for number, square in enumerate(friends)}
    snapshot = program.Snapshot(2, 8, 8, 1, dict(standing, me=at), {}, known)
    result = program.run(
        compiler.compile(content.read_program(f'programs/{name}')).program,
        snapshot,
        {'x': at[0], 'y': at[1], 'health': 10, 'energy': 15, 'flag': False,
         'number': 0},
        None, {} if memory is None else memory, [], compute, 15, 0)
    assert result.halted is None
    return result.order


@pytest.mark.parametrize('enemy, step', [
    ((3, 1), EAST),     # a diagonal is met along the row
    ((4, 0), EAST), ((0, 0), WEST), ((2, 2), SOUTH)])
def test_a_guard_steps_at_an_enemy_and_not_onto_its_own(enemy, step):
    at = (2, 0)
    assert ordered('guard8.c', at, enemy=enemy) == step
    x, y = STEPS[step]
    taken = (at[0] + x, at[1] + y)
    assert ordered('guard8.c', at, [taken], enemy) is None
    # a friend anywhere else is nothing to it
    assert ordered('guard8.c', at, [(7, 7)], enemy) == step


def test_a_fugitive_walks_its_row_and_not_onto_its_own():
    memory = {}
    assert ordered('fugitive.c', (3, 0), memory=memory) == EAST
    assert ordered('fugitive.c', (3, 0), [(4, 0)], memory=memory) is None
    # it goes on the way it was going, once its own has moved
    assert ordered('fugitive.c', (3, 0), memory=memory) == EAST
    # turned at the edge, and away from an enemy, it asks of the other side
    assert ordered('fugitive.c', (7, 0)) == WEST
    assert ordered('fugitive.c', (7, 0), [(6, 0)]) is None
    assert ordered('fugitive.c', (3, 0), enemy=(5, 0)) == WEST
    assert ordered('fugitive.c', (3, 0), [(2, 0)], enemy=(5, 0)) is None


# ----------------------------------------------------- every level, as fought

def formations(level):
    """What a level is fought with, as setups: the solution it ships with, or
    the last step's for a doctrine, and a few drawn by the one fixed seed."""
    solution = service.reference_setup(
        level if level.key in PROVEN else LEVELS[str(service.last_step())])
    stock = service.basics()[-1]
    drawn = level
    if level.given is None:
        drawn = copy.copy(stock)
        drawn.budget = level.budget
    return [solution] + [
        dict(formation, types=copy.deepcopy(list(drawn.given)))
        for formation in measuring.sample(drawn, SAMPLE)]


def fought(tmp_path, level, setup):
    """The turns of a level fought with this setup, and how it ended."""
    trials = a_new_campaign(tmp_path)
    if any('program' in held for held in setup['types']):
        mine, _ = trials._player_setup(
            {'hacker': {level.key: {'types': setup['types']}}}, level, setup)
    else:
        # as a doctrine, so that the types are the setup's whatever the level
        mine, _ = trials._player_setup({'types': setup['types']},
                                       LEVELS[f'{service.DOCTRINE}garrison'],
                                       setup)
    theirs = service.doctrine_setup(level.opponent, level.base,
                                    service.OPPONENT_SEAT)
    repository = trials._resolve('own', level.budget, {
        service.OPPONENT_SEAT: theirs, service.PLAYER_SEAT: mine})
    return ([repository.read_turn(turn) for turn in repository.turn_numbers()],
            repository.read_progress()['outcome'], theirs['flag'])


def steps_onto_its_own(turns):
    """Each order of the opponent's onto a square another of its units stood
    on when the turn began, as (turn, unit, who stood there)."""
    found = []
    for before, record in zip(turns, turns[1:]):
        stood = {unit['name']: (unit['x'], unit['y'])
                 for unit in before['units']
                 if int(unit['player']) == service.OPPONENT_SEAT
                 and int(unit['health']) > 0}
        held = {square: name for name, square in stood.items()}
        for trace in record['traces']:
            if (int(trace['player']) != service.OPPONENT_SEAT
                    or trace['order'] not in STEPS):
                continue
            x, y = stood[trace['unit']]
            step = STEPS[trace['order']]
            onto = held.get((x + step[0], y + step[1]))
            if onto is not None:
                found.append((record['turn'], trace['unit'], onto))
    return found


@pytest.mark.parametrize('key', LEVELS)
def test_no_opponent_steps_onto_its_own(tmp_path, key):
    level = LEVELS[key]
    for setup in formations(level):
        turns, _outcome, _flag = fought(tmp_path, level, setup)
        assert not steps_onto_its_own(turns), key


def blows_on(before, record, flag):
    """The blows struck on the opponent's flag carrier in a turn, as the
    players each was told to. Both sides may have a unit of its name, so a
    blow is known by the fight it was struck in and not by the name alone."""
    where = {(unit['x'], unit['y']) for board in (before, record)
             for unit in board['units'] if unit['name'] == flag
             and int(unit['player']) == service.OPPONENT_SEAT}
    found, here = [], False
    for event in record['events']:
        detail = event['detail']
        if event['kind'] == 'contested':
            here = (detail['x'], detail['y']) in where
        elif event['kind'] == 'collided':
            here = bool({(detail['x'], detail['y']),
                         (detail['to_x'], detail['to_y'])} & where)
        elif event['kind'] == 'attacked' and here and detail['target'] == flag:
            found.append(set(detail['players'].split(',')))
    return found


@retuning
@pytest.mark.parametrize('key', PROVEN)
def test_a_shipped_solution_strikes_the_flag_itself(tmp_path, key):
    level = LEVELS[key]
    turns, outcome, flag = fought(tmp_path, level,
                                  service.reference_setup(level))
    assert outcome['winner'] == service.PLAYER_SEAT
    blows = blows_on(turns[-2], turns[-1], flag)
    # told to both: one of the player's units struck it. A blow of its own
    # side's is told to that side alone
    assert {'1', '2'} in blows, f'{key} is won by the enemy striking itself'
