"""The levels of Command: each can be won with the cards it teaches, and from
the third on cannot be done without them (`campaign-command`).
"""

import pytest

from board_game_concept.domain import rule_program
from board_game_concept.service import campaign as service

import command_check as check

# fights are resolved to their end, which SQLite does in a fraction of the
# time, and what they show is the cards' and not the storage's
pytestmark = pytest.mark.backend('sqlite')

LEVELS = service.command_levels()
NEEDING = [level for level in LEVELS if level.number >= 3]
FORMATIONS = 24


def name_of(level):
    return level.key


def needs_command(wins):
    """Whether a survey says a level needs command: its solution's cards win
    at least twice as often as any plainer ones."""
    return wins[check.SOLUTION] >= 2 * max(
        1, *(won for plan, won in wins.items() if plan != check.SOLUTION))


@pytest.mark.parametrize('level', LEVELS, ids=name_of)
def test_a_solution_wins_within_every_target_and_nothing_halts(level):
    setup = service.reference_setup(level)
    unlocked = rule_program.unlocked_by(
        rule_program.LAST_STEP + level.number)
    costs = {}
    for held in setup['types']:
        rule_program.normalise(held['rules'], unlocked)
        costs[held['name']] = service.cost_of(held)
        assert rule_program.price(held, held['rules'], service.field_for(
            held['name'], setup['types'], setup['units']))['fits']
    points = sum(costs[unit['type']] for unit in setup['units'])
    assert len(costs) <= level.types
    assert points <= level.targets['points']

    game, outcome = check.fight(level, setup)
    assert outcome['winner'] == service.PLAYER_SEAT
    assert outcome['turn'] <= level.targets['turns']
    assert service.Campaign._ticks(game) <= level.targets['ticks']
    mine = {unit['name'] for unit in setup['units']}
    assert not [trace for turn in game.turn_numbers()
                for trace in game.read_turn(turn).get('traces') or []
                if trace['unit'] in mine and trace.get('halted')]


def brought_by(level):
    """The ids of the cards and orders a level unlocks."""
    step = rule_program.LAST_STEP + level.number
    return rule_program.unlocked_by(step) - rule_program.unlocked_by(step - 1)


@pytest.mark.parametrize('level', LEVELS, ids=name_of)
def test_a_solution_needs_the_cards_its_level_brings(level):
    """With every rule that uses one taken out, it does not win."""
    new = brought_by(level)
    setup = service.reference_setup(level)
    for held in setup['types']:
        held['rules'] = [
            rule for rule in held['rules']
            if not {rule['when']['id'], rule['do']['id'],
                    rule_program.order_id(rule['do'].get('value'))} & new]
    assert setup != service.reference_setup(level)
    assert not check.won(level, setup)


def test_there_are_eight_levels_and_each_brings_a_card():
    assert [level.number for level in LEVELS] == list(range(1, 9))
    assert all(brought_by(level) for level in LEVELS)
    every = ({entry.id for entry in rule_program.COMMAND}
             | {rule_program.order_id(each) for each in rule_program.ORDERS})
    assert set().union(*(brought_by(level) for level in LEVELS)) == every


@pytest.mark.parametrize('level', NEEDING, ids=name_of)
@pytest.mark.parametrize('plan', check.plans()[1:])
def test_a_solutions_formation_does_not_win_without_its_cards(level, plan):
    assert not check.won(
        level, check.with_plan(service.reference_setup(level), plan))


@pytest.mark.parametrize('level', NEEDING, ids=name_of)
def test_a_level_needs_command_over_a_spread_of_formations(level):
    wins = check.survey(level, FORMATIONS)
    assert needs_command(wins), wins


def test_the_first_step_of_workshop_does_not_need_command():
    """The check can say no: a step whose army has no command card does as
    well without them."""
    wins = check.survey(service.ladder()[0], 6)
    assert wins[check.SOLUTION] and not needs_command(wins), wins


def test_no_campaign_offers_a_level_until_the_chapter_is_whole():
    assert not {level.key for level in LEVELS} & {
        level.key for level in service.levels()}
