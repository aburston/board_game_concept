"""Whether a level needs command: its shipped solution's units fought over a
spread of formations, with the solution's cards and with plainer ones.

    python tests/command_check.py LEVEL [FORMATIONS]

prints how many formations each plan wins. The tests ask the same of every
level of Command from the third on.
"""

import collections
import concurrent.futures
import copy
import os
import random
import sys
import tempfile

from board_game_concept.domain import rule_program
from board_game_concept.service import campaign as service
from board_game_concept.storage.campaign_store import make_campaign_store

SOLUTION = 'solution'
CHARGE = 'charge'

ALWAYS = {'id': 'always'}
EVERYONE_GO = {'when': ALWAYS, 'do': {
    'id': 'order', 'squad': rule_program.EVERYONE, 'value': 'flag'}}
HOLD = {'when': ALWAYS, 'do': {'id': 'hold'}}

COMMAND_CARDS = {entry.id for entry in rule_program.COMMAND}


def plans():
    """Every plan, by name: the solution, a charge, and each doctrine of the
    rule language in place of the cards."""
    return [SOLUTION, CHARGE] + [
        offer['name'] for offer in rule_program.doctrines()]


def commands(design):
    return any(rule['do']['id'] == 'order' for rule in design['rules'])


def with_plan(setup, plan):
    """A solution's army with another plan's cards."""
    setup = copy.deepcopy(setup)
    if plan == SOLUTION:
        return setup
    for design in setup['types']:
        if commands(design):
            design['rules'] = [EVERYONE_GO, HOLD] if plan == CHARGE else [HOLD]
        elif plan != CHARGE and any(
                rule[side]['id'] in COMMAND_CARDS
                for rule in design['rules'] for side in ('when', 'do')):
            design['rules'] = rule_program.doctrine(plan)
    return setup


def scattered(setup, seed):
    """The army with those it commands on squares chosen by a seed. They keep
    their order from left to right, so that a squad meant for one side is not
    sent to the other, and each has a column to itself while there are columns
    enough. Whoever commands stays put."""
    setup = copy.deepcopy(setup)
    chosen = random.Random(seed)
    leaders = {design['name'] for design in setup['types'] if commands(design)}
    led = sorted((unit for unit in setup['units']
                  if unit['type'] not in leaders), key=lambda unit: unit['x'])
    taken = {(unit['x'], unit['y']) for unit in setup['units']
             if unit['type'] in leaders}
    rows = [service._depth_row(service.PLAYER_SEAT, depth)
            for depth in (1, 2, 3)]
    # the eight columns an army opens in
    wide = [service.FIRST_COLUMN + x
            for x in range(service.SIZE_X - 2 * service.FIRST_COLUMN)]
    columns = sorted(wide * (len(led) // len(wide))
                     + chosen.sample(wide, len(led) % len(wide)))
    for column, unit in zip(columns, led):
        square = chosen.choice([(column, row) for row in rows
                                if (column, row) not in taken])
        taken.add(square)
        unit['x'], unit['y'] = square
    return setup


def fight(level, setup):
    """One fight, by the campaign's own way of setting a formation and
    resolving it. Returns the game and what became of it."""
    with tempfile.TemporaryDirectory() as folder:
        campaign = service.Campaign(
            make_campaign_store('sqlite', folder), 'check', backend='sqlite')
        mine, _score = campaign._player_setup(
            {'types': setup['types']}, level,
            {'units': setup['units'], 'flag': setup['flag']})
        game = campaign._resolve('check', level.budget, {
            service.OPPONENT_SEAT: service.doctrine_setup(
                level.opponent, level.base, service.OPPONENT_SEAT),
            service.PLAYER_SEAT: mine}, hide_flags=level.hides_flags)
        return game, game.read_progress()['outcome']


def won(level, setup):
    return fight(level, setup)[1].get('winner') == service.PLAYER_SEAT


def _one(asked):
    level, plan, seed = asked
    setup = with_plan(service.reference_setup(level), plan)
    return won(level, scattered(setup, seed))


def survey(level, formations, only=None):
    """How many of so many formations each plan wins, by its name."""
    asked = [(level, plan, seed) for plan in (only or plans())
             for seed in range(formations)]
    wins = collections.Counter({plan: 0 for _level, plan, _seed in asked})
    with concurrent.futures.ProcessPoolExecutor(os.cpu_count()) as workers:
        for (_level, plan, _seed), win in zip(
                asked, workers.map(_one, asked, chunksize=4)):
            wins[plan] += win
    return dict(wins)


if __name__ == '__main__':
    LEVEL = {level.number: level for level in service.command_levels()}[
        int(sys.argv[1])]
    COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    for NAME, WINS in survey(LEVEL, COUNT).items():
        print(f'{NAME:10} {WINS:4} of {COUNT}')
