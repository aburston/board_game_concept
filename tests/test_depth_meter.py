"""The depth meter, held to the `depth-meter` capability.

How deep the game is cannot be tested: it is the question. What is tested is
what a reading stands on. Two armies written as files are fought by the game
and by nothing else, an army the game would refuse is fought by nobody, and a
pairing is two fights, one from each seat. The league and its figures are
worked by hand on results small enough to check, and then read three made-up
games whose depth is known: one that is all ladder, one that is all counters,
and one that is both.
"""

import collections
import copy
import csv
import hashlib
import itertools
import json
import re
import shlex
import shutil
import subprocess
import sys

import pytest
import yaml

from board_game_concept.domain import Player, placement, rule_program
from board_game_concept.service import campaign as service
from board_game_concept.service import games
from board_game_concept.service.commands import AddType, AddUnit
from board_game_concept.service.errors import GameError

from conftest import past_workshop
from game_harness import GameHarness
from made_up_games import (HigherNumberWins, LevelsAndStyles,
                           RockPaperScissors, TheSeatDecides, depth)
from test_campaign_service import ACCOUNT, a_campaign, a_new_campaign, win

BUDGET = Player.DEFAULT_BUDGET
THEIRS, MINE = service.OPPONENT_SEAT, service.PLAYER_SEAT


def rule(when, do, when_value=None, do_value=None):
    made = {'when': {'id': when}, 'do': {'id': do}}
    if when_value is not None:
        made['when']['value'] = when_value
    if do_value is not None:
        made['do']['value'] = do_value
    return made


POST = {'name': 'Post', 'symbol': 'P', 'attack': 1, 'health': 5, 'energy': 5,
        'compute': 1, 'rules': [rule('always', 'hold')]}
HUNTER = {'name': 'Hunter', 'symbol': 'h', 'attack': 5, 'health': 8,
          'energy': 14, 'compute': 7,
          'rules': rule_program.doctrine('hunter')}

# three that walk at the enemy's flag, and a post that carries their own
RAIDERS = {'types': [POST, HUNTER],
           'units': [['Post', 'post1', 3, 0], ['Hunter', 'hunter1', 2, 3],
                     ['Hunter', 'hunter2', 4, 3], ['Hunter', 'hunter3', 5, 2]],
           'flag': 'post1'}
# one post, which stands where it is
GARRISON = {'types': [POST], 'units': [['Post', 'post1', 4, 0]],
            'flag': 'post1'}
# the raiders with eyes, one of each thing a unit that sees may be: their
# post sees a step and strikes back, which makes it a sentry; a watch post
# does nothing but see; a scout walks at what is unknown; and a turret
# sees what is beside it
SEER = {'name': 'Seer', 'symbol': 's', 'attack': 0, 'health': 4, 'energy': 6,
        'compute': 3, 'rules': rule_program.doctrine('explorer'), 'sight': 2}
WATCH = {'name': 'Watch', 'symbol': 'I', 'attack': 0, 'health': 3,
         'energy': 0, 'compute': 0, 'rules': [], 'sight': 3}
GUN = {'name': 'Gun', 'symbol': 'T', 'attack': 4, 'health': 6, 'energy': 8,
       'compute': 0, 'rules': [], 'sight': 1}
WATCHERS = {'types': [dict(POST, sight=1), HUNTER, WATCH, SEER, GUN],
            'units': RAIDERS['units'] + [
                ['Watch', 'watch1', 3, 3], ['Seer', 'seer1', 0, 3],
                ['Gun', 'gun1', 4, 0]],
            'flag': 'post1'}


@pytest.fixture(name='measuring')
def _measuring(tmp_path):
    return a_new_campaign(tmp_path)


def changed(army, **changes):
    return dict(copy.deepcopy(army), **changes)


def with_type(army, name, **changes):
    """The army with one of its types changed."""
    made = copy.deepcopy(army)
    for held in made['types']:
        if held['name'] == name:
            held.update(changes)
    return made


def as_army(setup, seat):
    """What a seat fields, written as an army: each unit by its depth from
    the seat's own edge."""
    rows = placement.rows(seat, service.SEATS, service.SIZE_Y)
    return {'types': setup['types'], 'flag': setup['flag'],
            'units': [[unit['type'], unit['name'], unit['x'],
                       unit['y'] - rows[0] if rows[0] == 0
                       else rows[-1] - unit['y']]
                      for unit in setup['units']]}


# ------------------------------------------------- two armies, one fight

def test_a_fight_of_two_armies_answers_who_won_and_on_which_turn(measuring):
    fought = measuring.duel({THEIRS: GARRISON, MINE: RAIDERS})
    assert fought['winner'] == MINE and fought['decided']
    assert fought['turn'] > 1
    again = measuring.duel({THEIRS: GARRISON, MINE: RAIDERS}, BUDGET)
    assert again == fought


def test_the_army_of_either_seat_may_win(measuring):
    fought = measuring.duel({THEIRS: RAIDERS, MINE: GARRISON})
    assert fought['winner'] == THEIRS and fought['decided']


def test_a_fight_that_stops_undecided_has_no_winner(measuring):
    fought = measuring.duel({THEIRS: GARRISON, MINE: GARRISON})
    assert fought['winner'] is None and not fought['decided']
    assert fought['turn'] >= 1


def test_a_fight_both_flags_fall_in_is_drawn_and_has_no_winner(measuring):
    """Two lone carriers that step onto each other's squares at once: each
    strikes the other down, and nobody is left to have won."""
    duellist = dict(HUNTER, attack=10, health=1, energy=20)
    lone = {'types': [duellist], 'units': [['Hunter', 'hunter1', 3, 3]],
            'flag': 'hunter1'}
    fought = measuring.duel({THEIRS: lone, MINE: lone})
    assert fought['winner'] is None and fought['decided']


@pytest.mark.parametrize('key, command', (
    ('1', None), ('5', None), ('command-1', 0), ('command-7', 6)))
def test_a_levels_solution_ends_against_its_opponent_as_the_level_does(
        tmp_path, key, command):
    """The level's reference army in the player's seat, and its opponent
    written as an army in the other, end for the same seat on the same turn
    as the level fought through the campaign."""
    campaign = a_campaign(tmp_path)
    if command is None:
        document = campaign.read()
        document['won'] = list(range(1, int(key)))
        campaign.store.write(campaign.account_id, document)
    else:
        past_workshop(campaign, command)
    result = win(campaign, key)
    level = campaign.challenge(key)
    theirs = as_army(service.doctrine_setup(level.opponent, level.base,
                                            THEIRS), THEIRS)
    fought = campaign.duel({THEIRS: theirs, MINE: level.reference},
                           level.budget)
    assert fought == {'winner': MINE, 'decided': True,
                      'turn': result['outcome']['turn']}


def test_nothing_of_a_fight_is_kept(measuring):
    measuring.duel({THEIRS: GARRISON, MINE: RAIDERS})
    measuring.pairing(RAIDERS, GARRISON)
    assert measuring.refusal(RAIDERS) is None
    assert measuring.store.fights(ACCOUNT) == []
    # and no campaign was begun by it
    assert measuring.store.read(ACCOUNT) is None


def test_a_campaign_is_as_it_was_after_a_fight_of_two_armies(tmp_path):
    campaign = a_campaign(tmp_path)
    win(campaign, '1')
    before = copy.deepcopy(campaign.read())
    kept = campaign.store.fights(ACCOUNT)
    campaign.duel({THEIRS: GARRISON, MINE: RAIDERS})
    assert campaign.read() == before
    assert campaign.store.fights(ACCOUNT) == kept != []


# ----------------------------------------------- an army the game refuses

def a_seat(tmp_path, budget=BUDGET):
    """The player's seat of a multiplayer game with nothing in it."""
    harness = GameHarness(tmp_path / 'multiplayer')
    harness.create(service.SIZE_X, service.SIZE_Y,
                   [(THEIRS, budget), (MINE, budget)], default_army=False)
    return harness.session(MINE)


def its_own_words(seat, army, commit=False):
    """What a multiplayer seat is told of the same army."""
    setup = service.army_setup(army, MINE)
    with pytest.raises(GameError) as refused:
        service.field(seat, setup)
        if commit:
            seat.clientSave()
    return str(refused.value)


def test_an_army_over_budget_is_refused_in_the_games_words(
        measuring, tmp_path):
    words = its_own_words(a_seat(tmp_path, 60), RAIDERS)
    assert 'budget' in words
    assert measuring.refusal(RAIDERS, 60) == words
    with pytest.raises(GameError) as refused:
        measuring.duel({THEIRS: GARRISON, MINE: RAIDERS}, 60)
    assert str(refused.value) == words


def test_a_unit_outside_its_half_is_refused_in_the_games_words(
        measuring, tmp_path):
    astray = changed(RAIDERS, units=RAIDERS['units'] + [
        ['Hunter', 'hunter4', 0, 4]])
    words = its_own_words(a_seat(tmp_path), astray)
    assert "the other player's half" in words
    assert measuring.refusal(astray) == words


def test_an_army_with_no_flag_is_refused_in_the_games_words(
        measuring, tmp_path):
    flagless = changed(RAIDERS, flag=None)
    words = its_own_words(a_seat(tmp_path), flagless, commit=True)
    assert 'must carry your flag' in words
    assert measuring.refusal(flagless) == words
    nobody = changed(RAIDERS, flag='hunter9')
    words = its_own_words(a_seat(tmp_path / 'again'), nobody)
    assert 'no unit of yours called hunter9' in words
    assert measuring.refusal(nobody) == words


@pytest.mark.parametrize('stat, value', (
    ('attack', 11), ('health', 0), ('energy', 101), ('compute', 21)))
def test_a_statistic_out_of_range_is_refused_in_the_games_words(
        measuring, tmp_path, stat, value):
    beyond = with_type(RAIDERS, 'Hunter', **{stat: value})
    design = {key: held for key, held in beyond['types'][1].items()
              if key != 'rules'}
    with pytest.raises(GameError) as multiplayer:
        games.define_type(a_seat(tmp_path), AddType(**design))
    assert stat in str(multiplayer.value)
    assert measuring.refusal(beyond) == str(multiplayer.value)


def test_two_units_on_one_square_are_refused_in_the_games_words(
        measuring, tmp_path):
    crowded = changed(RAIDERS, units=RAIDERS['units'] + [
        ['Hunter', 'hunter4', 2, 3]])
    seat = a_seat(tmp_path)
    service.field(seat, service.army_setup(RAIDERS, MINE))
    with pytest.raises(GameError) as multiplayer:
        games.deploy_unit(seat, AddUnit(type_name='Hunter', name='hunter4',
                                        x=2, y=4))
    assert measuring.refusal(crowded) == str(multiplayer.value)


def test_a_program_that_does_not_fit_its_compute_is_refused(measuring):
    """The game would field it, and stop its thinking half way through a
    turn. It is no army a reading is taken of."""
    priced = service.priced(HUNTER, HUNTER['rules'])
    assert priced['fits'] and priced['compute_needed'] > 1
    slow = with_type(RAIDERS, 'Hunter', compute=1)
    assert measuring.refusal(slow) == (
        f"Hunter: a turn of its program can cost {priced['most']} ticks, "
        f"and compute 1 buys 100")
    enough = with_type(RAIDERS, 'Hunter', compute=priced['compute_needed'])
    assert measuring.refusal(enough) is None
    with pytest.raises(GameError, match='Hunter: a turn of its program'):
        measuring.duel({THEIRS: slow, MINE: GARRISON})


def test_a_card_the_vocabulary_does_not_hold_is_refused(measuring):
    unknown = with_type(RAIDERS, 'Hunter', rules=[rule('always', 'fly')])
    assert measuring.refusal(unknown) == (
        'Hunter: rule 1: there is no action called fly')


def test_a_refused_army_is_fought_by_nobody_and_nothing_is_kept(measuring):
    with pytest.raises(GameError):
        measuring.duel({THEIRS: changed(RAIDERS, flag=None), MINE: GARRISON})
    with pytest.raises(GameError):
        measuring.pairing(GARRISON, changed(RAIDERS, flag=None))
    assert measuring.store.fights(ACCOUNT) == []


# ------------------------------------------------- an army written in C

HOLDS = '''#include <unit.h>

int main(void) {
    hold();
}
'''

LOOPS = '''#include <unit.h>

int main(void) {
    int turns = 0;
    while (turns < 3) {
        turns = turns + 1;
    }
    hold();
}
'''


def in_c(program, compute=1):
    return {'types': [dict(POST, compute=compute, rules=None,
                           program=program)],
            'units': [['Post', 'post1', 4, 0]], 'flag': 'post1'}


def test_an_army_may_carry_programs_written_in_c(measuring):
    assert measuring.refusal(in_c(HOLDS)) is None
    fought = measuring.duel({THEIRS: in_c(HOLDS), MINE: RAIDERS})
    assert fought['winner'] == MINE
    assert fought == measuring.duel({THEIRS: GARRISON, MINE: RAIDERS})


def test_a_program_in_c_is_refused_as_the_compiler_refuses_it(measuring):
    broken = in_c(HOLDS.replace('hold();', 'hold()'))
    refused = measuring.refusal(broken)
    assert refused.startswith('Post: the program is refused at line')


def test_a_program_in_c_is_held_to_its_compute_unless_it_loops(measuring):
    hunts = service.army_setup(RAIDERS, MINE)['types'][1]['program']
    assert measuring.refusal(in_c(hunts, compute=2)) is None
    assert measuring.refusal(in_c(hunts, compute=1)).startswith(
        'Post: a turn of its program can cost')
    # a loop has no dearest turn: the game stops it at its cap as it runs
    assert measuring.refusal(in_c(LOOPS)) is None


# ----------------------------------------------- a pairing is two fights

@pytest.mark.parametrize('fights, winner, agreed', (
    # both won by one army
    ((service.FIRST, service.FIRST), service.FIRST, True),
    ((service.SECOND, service.SECOND), service.SECOND, True),
    # one won, and one that nobody won
    ((service.FIRST, None), service.FIRST, False),
    ((None, service.SECOND), service.SECOND, False),
    # one each
    ((service.FIRST, service.SECOND), None, False),
    ((service.SECOND, service.FIRST), None, False),
    # neither
    ((None, None), None, True),
))
def test_who_won_a_pairing_and_whether_its_fights_agreed(
        fights, winner, agreed):
    assert service.pairing_won(*fights) == (winner, agreed)


def test_a_pairing_is_fought_once_from_each_seat(measuring):
    pairing = measuring.pairing(RAIDERS, GARRISON)
    assert (pairing['winner'], pairing['agreed']) == (service.FIRST, True)
    assert [fight['seat'] for fight in pairing['fights']] == [THEIRS, MINE]
    for fight in pairing['fights']:
        seats = {fight['seat']: RAIDERS,
                 THEIRS + MINE - fight['seat']: GARRISON}
        fought = measuring.duel(seats)
        assert fought['winner'] == fight['seat']
        assert fought['turn'] == fight['turn']
        assert fight['winner'] == service.FIRST


def test_a_pairing_names_its_armies_in_the_order_given(measuring):
    pairing = measuring.pairing(GARRISON, RAIDERS)
    assert (pairing['winner'], pairing['agreed']) == (service.SECOND, True)
    nobody = measuring.pairing(GARRISON, GARRISON)
    assert (nobody['winner'], nobody['agreed']) == (None, True)
    assert [fight['winner'] for fight in nobody['fights']] == [None, None]


# ------------------------------------------------- the league, on any game

USUAL, SMALL = depth.SIZES['usual'], depth.SIZES['small']
SEEDS = (1, 2, 3, 4)

# a new army's pairing with an opponent, as its two fights: the one it
# fought from the first seat, and the one from the second
WON = (depth.FIRST, depth.SECOND)
LOST = (depth.SECOND, depth.FIRST)
NOBODY = (None, None)


def bred(game, seed, size=USUAL):
    with depth.Fights(game) as fights:
        return depth.breed(game, seed, size, fights)


def test_a_seed_draws_the_same_whatever_it_is_asked_for():
    """What a seed decides is drawn from `random()` alone, the one thing the
    standard generator keeps from one version of Python to the next."""
    import random
    draw, same = depth.Draw(7), random.Random(7)
    assert [draw.below(10) for _ in range(5)] == [
        int(same.random() * 10) for _ in range(5)]
    assert draw.between(3, 5) == 3 + int(same.random() * 3)
    assert draw.pick('abcd') == 'abcd'[int(same.random() * 4)]
    assert draw.chance(0.5) == (same.random() < 0.5)
    assert {depth.Draw(1).between(2, 4) for _ in range(3)} <= {2, 3, 4}


def test_a_new_army_fights_the_newest_champions_and_some_of_the_old():
    """A run's twentieth generation has nineteen champions to fight."""
    met = depth.opponents(range(1, 20))
    assert met[-3:] == [17, 18, 19]
    assert len(met) == len(set(met)) == 8
    assert met[0] == 1
    assert sum(generation <= 10 for generation in met) >= 2
    # while there are no more than eight, all of them
    assert depth.opponents(range(1, 9)) == list(range(1, 9))
    assert depth.opponents([1]) == [1]
    assert depth.opponents([]) == []


def test_the_champion_wins_most_and_loses_least():
    assert depth.best_of([[LOST, WON], [WON, LOST], [WON, WON]]) == 2
    assert depth.best_of([[WON, WON], [NOBODY, NOBODY], [LOST, WON]]) == 0
    # fights are counted, and not pairings: a fight won is better than none
    half = (depth.FIRST, None)
    assert depth.best_of([[NOBODY], [half], [LOST]]) == 1
    assert depth.score([WON, half, LOST, NOBODY]) == 1


def test_of_equals_the_champion_did_better_against_the_newest():
    # each won one pairing and lost one; the newest opponent is the last
    assert depth.best_of([[WON, LOST], [LOST, WON]]) == 1
    assert depth.best_of([[WON, NOBODY, NOBODY], [NOBODY, NOBODY, WON]]) == 1


def test_of_those_the_champion_is_the_first_made():
    assert depth.best_of([[WON, WON], [WON, WON], [WON, WON]]) == 0
    assert depth.best_of([[LOST, WON], [WON, WON], [WON, WON]]) == 1


def test_where_the_higher_number_wins_the_champions_rise():
    champions = bred(HigherNumberWins(), 1)
    assert len(champions) == USUAL.generations
    assert champions == sorted(champions)
    assert champions[0] == 0 and champions[-1] > 50


def test_a_run_begins_against_one_fresh_army_that_is_no_champion():
    """The first generation is all fresh, and fights the army the run began
    with; the second fights the first champion, and so on."""
    class Counting(HigherNumberWins):
        def __init__(self):
            self.made, self.fought = [], []

        def fresh(self, draw):
            self.made.append('fresh')
            return super().fresh(draw)

        def changed(self, army, draw):
            self.made.append('changed')
            return super().changed(army, draw)

        def fight(self, first, second):
            self.fought.append((first, second))
            return super().fight(first, second)

    game = Counting()
    champions = bred(game, 1, depth.Size(2, 3, 16))
    # one to begin with, sixteen fresh, then twelve changed and four fresh
    assert game.made == (['fresh'] * 17 + (['changed'] * 12 + ['fresh'] * 4)
                         * 2)
    # 16 new armies, twice each: against one, then one, then two
    assert len(game.fought) == 16 * 2 * (1 + 1 + 2)
    assert champions == [0, 1, 2]


def test_a_run_bred_alone_and_beside_another_has_the_same_champions():
    game, size = LevelsAndStyles(), depth.Size(2, 15, 16)
    alone = bred(game, 5, size)
    assert depth.read(game, size, [5, 6])['runs'][0] == alone
    assert depth.read(game, size, [9, 5, 6])['runs'][1] == alone
    assert bred(game, 6, size) != alone


def test_a_reading_is_of_two_runs_or_more_each_from_its_own_seed():
    with pytest.raises(ValueError, match='two runs or more'):
        depth.read(HigherNumberWins(), SMALL, [1])
    with pytest.raises(ValueError, match='a seed of its own'):
        depth.read(HigherNumberWins(), SMALL, [1, 1])


# ------------------------------------------------------- the round robin

def test_a_band_is_twice_as_long_as_the_one_before():
    assert depth.bands(1) == [(1, 1)]
    assert depth.bands(3) == [(1, 1), (2, 3)]
    assert depth.bands(63) == [(1, 1), (2, 3), (4, 7), (8, 15), (16, 31),
                               (32, 63)]
    assert depth.bands(20)[-1] == (16, 20)
    assert len(depth.bands(255)) == 8


def test_champions_of_every_band_of_every_run_fight_the_round_robin():
    """A reading of 63 generations has six bands, and up to six champions
    of each, spread evenly, are taken from each run."""
    runs = [[f'run {run}, generation {generation}'
             for generation in range(1, 64)] for run in range(1, 5)]
    entries = depth.taken(runs)
    assert len(entries) == 4 * (1 + 2 + 4 + 6 + 6 + 6)
    assert len({entry.name for entry in entries}) == len(entries)
    for run in range(1, 5):
        mine = [entry for entry in entries if entry.run == run]
        assert collections.Counter(entry.band for entry in mine) == {
            0: 1, 1: 2, 2: 4, 3: 6, 4: 6, 5: 6}
        last = [entry.generation for entry in mine if entry.band == 5]
        assert last[0] == 32 and last[-1] == 63
        assert last == sorted(set(last))
        for entry in mine:
            assert entry.army == f'run {run}, generation {entry.generation}'
            assert entry.name == f'r{run}g{entry.generation:02}'


class Written:
    """A game whose every fight is written down beforehand."""

    def __init__(self, fights):
        self.fights = fights
        self.asked = []

    def fight(self, first, second):
        self.asked.append((first, second))
        return self.fights[first, second]


def by_hand():
    """Four armies and their six pairings: `a` beats `b` from either seat;
    of `a` and `c` whoever sits first wins; nobody wins of `a` and `x`; `b`
    beats `c` from one seat and nobody wins from the other; `x`, which was
    entered, beats `b`, and `c` beats `x`."""
    entries = [depth.Entry('a', 'a', 1, 1, 0), depth.Entry('b', 'b', 2, 1, 0),
               depth.Entry('c', 'c', 1, 2, 1), depth.Entry('x', 'x')]
    game = Written({
        ('a', 'b'): depth.FIRST, ('b', 'a'): depth.SECOND,
        ('a', 'c'): depth.FIRST, ('c', 'a'): depth.FIRST,
        ('a', 'x'): None, ('x', 'a'): None,
        ('b', 'c'): depth.FIRST, ('c', 'b'): None,
        ('b', 'x'): depth.SECOND, ('x', 'b'): depth.FIRST,
        ('c', 'x'): depth.FIRST, ('x', 'c'): depth.SECOND})
    return entries, game


def test_every_army_fights_every_other_from_both_seats():
    entries, game = by_hand()
    with depth.Fights(game) as fights:
        results = depth.round_robin(entries, fights)
        assert fights.fought == 12
    assert game.asked == [
        ('a', 'b'), ('b', 'a'), ('a', 'c'), ('c', 'a'), ('a', 'x'),
        ('x', 'a'), ('b', 'c'), ('c', 'b'), ('b', 'x'), ('x', 'b'),
        ('c', 'x'), ('x', 'c')]
    assert sorted(results) == [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    assert depth.beaten(results, 4) == [[0, 1, 0, 0],
                                        [-1, 0, 1, -1],
                                        [0, -1, 0, 1],
                                        [0, 1, -1, 0]]


def test_fair_and_decided_are_counted_from_the_round_robin():
    entries, game = by_hand()
    with depth.Fights(game) as fights:
        results = depth.round_robin(entries, fights)
    # `a` and `c`, and `b` and `c`, ended differently from the two seats
    assert depth.fair(results) == (2, 6)
    # three fights of the twelve had no winner
    assert depth.decided(results) == (9, 12)


def test_a_fight_may_say_more_than_who_won_it():
    assert depth.winner_of(depth.FIRST) == depth.FIRST
    assert depth.winner_of((depth.SECOND, 31)) == depth.SECOND
    assert depth.winner_of((None, 500)) is None
    assert depth.paired((depth.FIRST, 9), (depth.SECOND, 12)) == (
        depth.FIRST, True)
    assert depth.paired((depth.FIRST, 9), (depth.FIRST, 12)) == (None, False)


def test_where_the_seat_decides_every_pairing_changes_with_it():
    read = depth.read(TheSeatDecides(), SMALL, [1, 2])['figures']
    assert read['fair'] == (15, 15)
    assert read['decided'] == (30, 30)
    assert read['tiers']['found'] == 0
    assert read['counters'] == {'all': (0, 0), 'last': (0, 0)}


# ------------------------------------------------------------------ tiers

def a_league(bands, runs=2, each=10):
    """So many bands of champions, each of so many armies in so many runs.
    An army's place in its band of its run is in its generation."""
    return [depth.Entry(f'r{run}b{band}n{place}', None, run, place, band)
            for band in range(bands) for run in range(1, runs + 1)
            for place in range(each)]


def beat_as(entries, rule):
    """Who beat whom, from a rule that says of a later army and an earlier
    one whether the later won: True, False or None for nobody. Armies of one
    band have no winner between them."""
    beat = [[0] * len(entries) for _ in entries]
    for one, mine in enumerate(entries):
        for other, theirs in enumerate(entries):
            if mine.band > theirs.band:
                won = rule(mine, theirs)
                if won is not None:
                    beat[one][other] = 1 if won else -1
                    beat[other][one] = -beat[one][other]
    return beat


def in_a_hundred(many):
    """A later army beats an earlier one in so many pairings of a hundred,
    by their places in their bands."""
    return lambda mine, theirs: (
        mine.generation * 10 + theirs.generation < many)


def test_a_game_that_climbs_has_a_tier_at_every_band():
    """Each band beats the band before in nine pairings of ten."""
    entries = a_league(5)
    read = depth.tiers(entries, beat_as(entries, in_a_hundred(90)))
    assert read['tiers'] == [0, 1, 2, 3, 4]
    assert (read['found'], read['most']) == (4, 4)
    assert read['too_few'] == []
    # two runs of ten, so two hundred pairings between any two bands
    assert read['table'][1, 0] == (180, 20, 0)
    assert set(read['table']) == {(later, earlier) for later in range(5)
                                  for earlier in range(later)}


def test_a_gentle_slope_makes_every_second_band_a_tier():
    """Each band wins 58 in 100 against the band before, which is not
    twice as often as it loses, and 70 in 100 against the one before that,
    which is."""
    entries = a_league(6)

    def slope(mine, theirs):
        apart = mine.band - theirs.band
        return in_a_hundred(58 if apart == 1 else 70)(mine, theirs)

    read = depth.tiers(entries, beat_as(entries, slope))
    assert read['tiers'] == [0, 2, 4]
    assert (read['found'], read['most']) == (2, 5)
    assert read['table'][1, 0] == (116, 84, 0)
    assert read['table'][2, 0] == (140, 60, 0)
    assert read['table'][3, 2] == (116, 84, 0)
    assert read['too_few'] == []


def test_exactly_twice_as_often_is_a_tier_and_less_is_not():
    # two runs of thirty: 1,800 pairings between the bands, two in three won
    entries = a_league(2, each=30)
    twice = depth.tiers(entries, beat_as(
        entries, lambda mine, theirs: theirs.generation % 3 < 2))
    assert twice['table'][1, 0] == (1200, 600, 0)
    assert twice['tiers'] == [0, 1]
    entries = a_league(2)
    less = depth.tiers(entries, beat_as(entries, in_a_hundred(66)))
    assert less['table'][1, 0] == (132, 68, 0)
    assert less['tiers'] == [0]


def test_a_comparison_of_fewer_than_twenty_is_too_small_to_say():
    """The second band has won all nine of its decided pairings with the
    first, and nine have no winner. It is no tier, and the reading says
    there were too few. The third is held against the first, which is
    still the tier below."""
    entries = (a_league(2, each=3)
               + [entry._replace(band=2) for entry in a_league(1, each=5)])

    def nine(mine, _theirs):
        if mine.band == 2 or mine.run == 1:
            return True
        return None

    read = depth.tiers(entries, beat_as(entries, nine))
    assert read['table'][1, 0] == (9, 0, 9)
    assert read['tiers'] == [0, 2]
    assert read['too_few'] == [(1, 0)]
    assert read['table'][2, 0] == (30, 0, 0)
    assert (read['found'], read['most']) == (1, 2)


def test_a_bands_own_run_does_not_count():
    """The second band beats the first of its own run in every pairing, and
    loses to the first of the other run in every one."""
    entries = a_league(2, each=5)
    beat = beat_as(entries, lambda mine, theirs: mine.run == theirs.run)
    read = depth.tiers(entries, beat)
    assert read['table'][1, 0] == (0, 50, 0)
    assert read['tiers'] == [0] and read['too_few'] == []
    # and the other way about it is one, on the other run alone
    beat = beat_as(entries, lambda mine, theirs: mine.run != theirs.run)
    assert depth.tiers(entries, beat)['tiers'] == [0, 1]


def test_an_army_that_was_entered_is_in_no_band_and_counts_toward_no_tier():
    champions = a_league(3)
    beat = beat_as(champions, in_a_hundred(90))
    without = depth.tiers(champions, beat)
    assert without['tiers'] == [0, 1, 2]
    # it beats every champion there is
    entries = champions + [depth.Entry('mine', None)]
    beat = [row + [-1] for row in beat] + [[1] * len(champions) + [0]]
    assert depth.tiers(entries, beat) == without


# ------------------------- counters, the best all-rounder and the mix

CIRCLE = [[0, 1, -1],
          [-1, 0, 1],
          [1, -1, 0]]
LINE = [[0, 1, 1],
        [-1, 0, 1],
        [-1, -1, 0]]


def test_three_that_beat_each_other_in_a_circle_are_circular():
    assert depth.counters(range(3), CIRCLE) == (1, 1)
    backwards = [[-held for held in row] for row in CIRCLE]
    assert depth.counters(range(3), backwards) == (1, 1)
    assert depth.counters(range(3), LINE) == (0, 1)


def test_a_three_with_a_pairing_nobody_won_is_not_counted_either_way():
    undecided = [[0, 1, 0],
                 [-1, 0, 1],
                 [0, -1, 0]]
    assert depth.counters(range(3), undecided) == (0, 0)


def test_counters_are_counted_among_the_armies_named():
    """Four armies: the first three in a circle, and a fourth that beats
    them all. Of the four threes one is circular."""
    beat = [row + [-1] for row in CIRCLE] + [[1, 1, 1, 0]]
    assert depth.counters(range(4), beat) == (1, 4)
    assert depth.counters([0, 1, 3], beat) == (0, 1)
    assert depth.counters([0, 1], beat) == (0, 0)


def test_one_army_that_beats_all_is_the_best_and_the_whole_mix():
    beat = [[0, -1, 1, -1],
            [1, 0, -1, -1],
            [-1, 1, 0, -1],
            [1, 1, 1, 0]]
    best, record = depth.all_rounder(range(4), beat)
    assert (best, record) == (3, (3, 0))
    shares, gain = depth.mix(range(4), beat, best)
    assert shares == {3: 1.0} and gain == 0


def test_the_best_record_is_most_won_less_lost_then_fewest_lost():
    assert depth.records(range(3), LINE) == {0: (2, 0), 1: (1, 1), 2: (0, 2)}
    assert depth.all_rounder(range(3), LINE)[0] == 0
    # all equal in a circle: the earliest
    assert depth.all_rounder(range(3), CIRCLE) == (0, (1, 1))
    # one won and none lost is as good as two won and one lost, and has
    # lost fewer
    beat = [[0, 1, 1, -1],
            [-1, 0, 0, 0],
            [-1, 0, 0, 0],
            [1, 0, 0, 0]]
    assert depth.all_rounder(range(4), beat) == (3, (1, 0))


def test_three_in_a_circle_share_the_mix_about_a_third_each():
    shares, gain = depth.mix(range(3), CIRCLE, 0)
    assert sorted(shares) == [0, 1, 2]
    for share in shares.values():
        assert abs(share - 1 / 3) < 0.01
    assert abs(sum(shares.values()) - 1) < 1e-9
    assert 0 <= gain < 0.01


def test_no_army_does_better_than_evenly_against_the_mix():
    """Five armies, each beating the two after it round a ring. The mix is
    a fifth each, and the best any army does against it is next to
    nothing."""
    ring = [[{0: 0, 1: 1, 2: 1, 3: -1, 4: -1}[(other - one) % 5]
             for other in range(5)] for one in range(5)]
    shares, gain = depth.mix(range(5), ring, 0)
    assert all(abs(share - 0.2) < 0.01 for share in shares.values())
    assert len(shares) == 5 and 0 <= gain < 0.01
    worst = max(sum(ring[one][other] * share
                    for other, share in shares.items()) for one in range(5))
    assert abs(worst - gain) < 1e-9


def test_the_figures_of_a_round_robin_are_given_with_their_counts():
    """The four armies written by hand: of the three champions `a` has the
    best record, and the army entered is listed with its record and its
    place, and is in no figure of the champions."""
    entries, game = by_hand()
    with depth.Fights(game) as fights:
        results = depth.round_robin(entries, fights)
    read = depth.figures(entries, results)
    assert read['armies'] == 4
    assert read['fair'] == (2, 6) and read['decided'] == (9, 12)
    assert read['tiers']['most'] == 1 and read['tiers']['found'] == 0
    assert read['tiers']['too_few'] == [(1, 0)]
    assert read['records'] == {'a': (1, 0), 'b': (1, 2), 'c': (1, 1),
                               'x': (1, 1)}
    assert read['best'] == {'name': 'a', 'won': 1, 'lost': 0, 'of': 3}
    assert read['entered'] == [
        {'name': 'x', 'won': 1, 'lost': 1, 'of': 3, 'place': 3}]
    # `b`, `c` and `x` beat each other in a circle, and `x` is no champion
    assert read['counters'] == {'all': (0, 0), 'last': (0, 0)}
    assert depth.counters(range(4), depth.beaten(results, 4)) == (1, 1)
    assert sum(share for _name, share in read['mix']['shares']) == \
        pytest.approx(1)
    assert read['mix']['largest'] == max(
        share for _name, share in read['mix']['shares'])


def test_counters_are_given_for_all_champions_and_for_the_last_band():
    """Two bands of three champions, in two runs. The first band beat each
    other in a circle, and the last has a line."""
    entries = [depth.Entry(f'b{band}n{place}', None, 1 + place % 2, place,
                           band) for band in (0, 1) for place in range(3)]
    results = {}
    for one, other in itertools.combinations(range(6), 2):
        mine, theirs = entries[one], entries[other]
        if mine.band != theirs.band:
            winner = depth.SECOND           # the later band wins
        elif mine.band == 0:
            winner = (depth.FIRST if (other - one) % 3 == 1
                      else depth.SECOND)
        else:
            winner = depth.FIRST
        results[one, other] = (winner, {depth.FIRST: depth.SECOND,
                                        depth.SECOND: depth.FIRST}[winner])
    read = depth.figures(entries, results)
    assert read['counters']['last'] == (0, 1)
    # of the twenty threes, only the first band's is circular
    assert read['counters']['all'] == (1, 20)


# ---------------------------------- the bench and the armies held back

class Recording(HigherNumberWins):
    """The game where the higher number wins, keeping every army it made
    and every fight it was asked for, in order."""

    def __init__(self):
        self.made, self.fought = [], []

    def fresh(self, draw):
        self.made.append('fresh')
        return super().fresh(draw)

    def changed(self, army, draw):
        self.made.append('changed')
        return super().changed(army, draw)

    def fight(self, first, second):
        self.fought.append((first, second))
        return super().fight(first, second)


def test_the_bench_and_the_armies_held_back_fight_the_round_robin_in_no_band():
    """Two armies of a bench, one held back and one entered, beside the six
    champions of a small reading. Each fights every other from both seats,
    says what it is there as, and is listed with its record and place."""
    reading = depth.read(
        HigherNumberWins(), SMALL, [1, 2], [('mine', 3)],
        bench=[('bench-low', 1), ('bench-high', 2)],
        held_back=[('held-top', 1000)])
    entries = reading['entries']
    assert [entry.name for entry in entries] == [
        'r1g1', 'r1g2', 'r1g3', 'r2g1', 'r2g2', 'r2g3', 'bench-low',
        'bench-high', 'held-top', 'mine']
    assert [depth.there_as(entry) for entry in entries] == (
        ['champion'] * 6 + ['bench', 'bench', 'held back', 'entered'])
    assert [entry.army for entry in entries[6:]] == [1, 2, 1000, 3]
    for entry in entries[6:]:
        assert (entry.run, entry.generation, entry.band) == (None, None, None)
    assert reading['fought'] - reading['bred'] == 10 * 9
    assert sorted(reading['results']) == list(
        itertools.combinations(range(10), 2))
    read = reading['figures']
    assert read['armies'] == 10
    listed = {held['name']: held for held in read['bench']['each']}
    assert list(listed) == ['bench-low', 'bench-high', 'held-top']
    assert [held['kind'] for held in listed.values()] == [
        'bench', 'bench', 'held back']
    # the army held back is higher than all nine others
    top = listed['held-top']
    assert (top['won'], top['lost'], top['of'], top['place']) == (9, 0, 9, 1)
    assert read['best'] == {'name': 'held-top', 'won': 9, 'lost': 0, 'of': 9}
    assert [held['name'] for held in read['entered']] == ['mine']
    assert set(read['records']) == {entry.name for entry in entries}


def test_tiers_and_counters_are_what_they_are_without_the_bench():
    """The same champions, counted with the bench and an army held back in
    their round robin and again without: Tiers and Counters are the same,
    and Fair and Decided are of every army there is."""
    game, size = LevelsAndStyles(), depth.Size(2, 31, 16)
    reading = depth.read(game, size, [1, 2], bench=[('bench-rock', (3, 0))],
                         held_back=[('held-paper', (40, 1))])
    champions = [place for place, entry in enumerate(reading['entries'])
                 if entry.run is not None]
    assert champions == list(range(len(reading['entries']) - 2))
    alone = depth.figures(
        [reading['entries'][place] for place in champions],
        {pair: fights for pair, fights in reading['results'].items()
         if pair[1] < len(champions)})
    read = reading['figures']
    assert read['tiers'] == alone['tiers']
    assert read['counters'] == alone['counters']
    assert alone['counters']['all'][1] > 0 and alone['tiers']['most'] == 4
    assert read['fair'][1] == alone['fair'][1] + 2 * len(champions) + 1
    assert read['decided'][1] == 2 * read['fair'][1]
    assert alone['bench']['each'] == [] and not alone['bench']['short']


def a_last_band(champions=24, bench=5, held=6):
    """A round robin by hand: a champion of the first band in each of two
    runs, so many of the last band, and after them so many armies of a
    bench and so many held back."""
    entries = [depth.Entry(f'r{run}g1', None, run, 1, 0) for run in (1, 2)]
    entries += [depth.Entry(f'r{1 + place % 2}g{2 + place}', None,
                            1 + place % 2, 2 + place, 1)
                for place in range(champions)]
    entries += [depth.Entry(f'bench-{place}', None, kind=depth.BENCH)
                for place in range(bench)]
    entries += [depth.Entry(f'held-{place}', None, kind=depth.HELD_BACK)
                for place in range(held)]
    return entries


def fought_as(entries, bench, held, first=NOBODY):
    """Results in which the last band's pairings with the bench, counted in
    order, are so many won, then so many lost, and the rest nobody's; the
    same with the armies held back; the first band's with either end as
    `first` says; and no other pairing has a winner."""
    plan = {depth.BENCH: bench, depth.HELD_BACK: held}
    counted = collections.Counter()
    results = {}
    for one, other in itertools.combinations(range(len(entries)), 2):
        mine, theirs = entries[one], entries[other]
        results[one, other] = NOBODY
        if theirs.kind in plan and mine.band == 0:
            results[one, other] = first
        elif theirs.kind in plan and mine.band == 1:
            won, lost = plan[theirs.kind]
            counted[theirs.kind] += 1
            results[one, other] = (WON if counted[theirs.kind] <= won
                                   else LOST if counted[theirs.kind]
                                   <= won + lost else NOBODY)
    return results


@pytest.mark.parametrize('bench, held, short', (
    # past the bench, and past the armies held back
    ((116, 1), (93, 35), False),
    # short of the bench
    ((38, 64), (93, 35), True),
    # short of the armies held back, and of them alone
    ((116, 1), (35, 93), True),
    # as many lost as won is not more lost than won
    ((60, 60), (72, 72), False)))
def test_bench_is_the_pairings_the_last_band_won_and_lost(bench, held, short):
    """Twenty-four champions of the last band, five armies of a bench and
    six held back, as a usual reading has them. The figure is the two sums,
    and the champions are short of plain play where either has more lost
    than won. Nothing the first band did is in it."""
    entries = a_last_band()
    for first in (NOBODY, LOST, WON):
        read = depth.figures(entries, fought_as(entries, bench, held, first))[
            'bench']
        assert read['against'] == {depth.BENCH: (*bench, 120),
                                   depth.HELD_BACK: (*held, 144)}
        assert read['last'] == 24 and read['short'] is short
        assert [army['name'] for army in read['each']] == (
            [f'bench-{place}' for place in range(5)]
            + [f'held-{place}' for place in range(6)])
        for kind, (won, lost) in ((depth.BENCH, bench),
                                  (depth.HELD_BACK, held)):
            mine = [army for army in read['each'] if army['kind'] == kind]
            assert sum(army['last'][0] for army in mine) == won
            assert sum(army['last'][1] for army in mine) == lost
        for army in read['each']:
            assert army['of'] == len(entries) - 1
            assert 1 <= army['place'] <= len(entries)
            assert sum(army['last']) <= 24


def test_with_no_bench_and_nothing_held_back_there_is_nothing_to_count():
    entries = a_last_band(bench=0, held=0)
    read = depth.figures(entries, fought_as(entries, (0, 0), (0, 0)))['bench']
    assert read == {'each': [], 'last': 24, 'short': False, 'against': {
        depth.BENCH: (0, 0, 0), depth.HELD_BACK: (0, 0, 0)}}
    # and an army that was entered is in neither sum
    entries.append(depth.Entry('mine', None))
    results = fought_as(entries, (0, 0), (0, 0))
    results.update({pair: LOST for pair in results if pair[1] == 26})
    read = depth.figures(entries, results)
    assert read['bench']['each'] == [] and not read['bench']['short']
    assert read['entered'][0]['won'] == 26


def test_an_army_held_back_is_met_by_no_run_and_may_be_out_of_reach():
    """Where the higher number wins, an army held back that is higher than
    any that is bred. No fight of the breeding has it in it, the last band
    has lost every pairing with it, and the champions are short of plain
    play. One that every champion beats says nothing of the kind."""
    game, size = Recording(), depth.Size(2, 7, 6)
    reading = depth.read(game, size, [1, 2], held_back=[('held-top', 1000)])
    bred, armies = reading['bred'], len(reading['entries'])
    assert bred > 0 and all(1000 not in pair for pair in game.fought[:bred])
    assert sum(1000 in pair for pair in game.fought[bred:]) == 2 * (armies - 1)
    read = reading['figures']['bench']
    assert read['last'] == 8
    assert read['against'] == {depth.BENCH: (0, 0, 0),
                               depth.HELD_BACK: (0, 8, 8)}
    assert read['short'] is True
    below = depth.read(HigherNumberWins(), size, [1, 2],
                       held_back=[('held-low', -1)])['figures']['bench']
    assert below['against'][depth.HELD_BACK] == (8, 0, 8)
    assert below['short'] is False


# ------------------------------------------- breeding against the bench

def generations_of(fought, size, bench):
    """The fights one run was bred with, as a game recorded them: for each
    generation, each new army in the order it was made and the armies it
    met. A pairing is two fights, the new army in the first seat and then
    in the second."""
    place, generations = 0, []
    for generation in range(1, size.generations + 1):
        met = len(bench) + (min(generation - 1, depth.NEWEST + depth.OLDER)
                            or 1)
        new = []
        for _ in range(size.new):
            fights = fought[place:place + 2 * met]
            place += 2 * met
            army = fights[0][0]
            others = [other for _army, other in fights[0::2]]
            assert fights[0::2] == [(army, other) for other in others]
            assert fights[1::2] == [(other, army) for other in others]
            new.append((army, others))
        generations.append(new)
    assert place == len(fought)
    return generations


def test_a_new_army_fights_every_army_of_the_bench_and_then_its_champions():
    """Twenty generations where the higher number wins, with a bench of two
    armies lower than any that is bred. A new army of the first generation,
    the second and the twentieth fights each of them once from either seat,
    ahead of what it fights without a bench."""
    game, size, bench = Recording(), depth.Size(2, 20, 6), [-2, -1]
    with depth.Fights(game) as fights:
        champions = depth.breed(game, 1, size, fights, bench=bench)
    generations = generations_of(game.fought, size, bench)
    for generation in (1, 2, 20):
        assert len(generations[generation - 1]) == size.new
        for _army, met in generations[generation - 1]:
            assert met[:2] == bench
            assert all(other >= 0 for other in met[2:])
    # the first generation fights the fresh army the run began with
    assert [met for _army, met in generations[0]] == [[-2, -1, 0]] * 6
    # the second the one champion, and the twentieth eight of nineteen
    assert [met for _army, met in generations[1]] == [
        [-2, -1, champions[0]]] * 6
    assert [met for _army, met in generations[19]] == [
        bench + depth.opponents(champions[:19])] * 6
    assert len(generations[19][0][1]) == 2 + 8
    # a bench every new army beats changes no champion
    assert champions == bred(HigherNumberWins(), 1, size)
    assert game.made[:7] == ['fresh'] * 7


class AWall(HigherNumberWins):
    """Where the higher number wins, with one army that is no number: a
    wall. It beats an odd number. An even one beats it, or where it `holds`
    neither wins."""

    def __init__(self, holds):
        self.holds = holds

    def fight(self, first, second):
        if 'wall' not in (first, second):
            return super().fight(first, second)
        number = second if first == 'wall' else first
        if number == 'wall' or (self.holds and number % 2 == 0):
            return None
        wall, other = ((depth.FIRST, depth.SECOND) if first == 'wall'
                       else (depth.SECOND, depth.FIRST))
        return wall if number % 2 else other


def test_the_score_is_counted_over_the_bench_and_the_champions():
    """The second generation is twelve armies one higher than the first
    champion and four that are its equal. With no bench the higher is the
    next champion. With a wall on the bench that the higher loses to and
    its equal beats, the equal is."""
    size = depth.Size(2, 2, 16)
    assert bred(HigherNumberWins(), 1, size) == [0, 1]
    game = AWall(holds=False)
    with depth.Fights(game) as fights:
        assert depth.breed(game, 1, size, fights, bench=['wall']) == [0, 0]


def test_the_newest_champion_still_decides_between_two_that_are_level():
    """A wall the higher loses to and its equal does not beat. The higher
    lost a pairing and won one, its equal won none and lost none, and they
    are level. The higher did better against the newest champion, which is
    fought last, and is the next."""
    size = depth.Size(2, 2, 16)
    game = AWall(holds=True)
    with depth.Fights(game) as fights:
        assert depth.breed(game, 1, size, fights, bench=['wall']) == [0, 1]
    assert depth.best_of([[LOST, WON], [NOBODY, NOBODY]]) == 0
    assert depth.best_of([[WON, LOST], [NOBODY, NOBODY]]) == 1


def test_the_breeding_kept_is_the_fourth_and_there_is_no_other():
    """Four ways of breeding were judged and one is kept. It is what every
    reading is taken with, and there is no asking for another."""
    assert depth.BREEDING == 4
    game = HigherNumberWins()
    assert depth.read(game, SMALL, [1, 2])['breeding'] == 4
    with pytest.raises(TypeError):
        depth.read(game, SMALL, [1, 2], breeding=2)


def test_the_new_armies_of_a_first_generation_are_all_fresh():
    """A bench of three armies. Each new army of a run's first generation
    is fresh, and fights every army of the bench and then the fresh army
    the run began with. No army of the bench is among them."""
    game, bench = Recording(), [-3, -2, -1]
    reading = depth.read(
        game, SMALL, [1, 2],
        bench=[(f'bench-{-army}', army) for army in bench])
    fought = game.fought[:reading['bred']]
    half = len(fought) // 2
    for run in (fought[:half], fought[half:]):
        first = generations_of(run, SMALL, bench)[0]
        assert [army for army, _met in first] == [0] * 6
        assert [others for _army, others in first] == [[-3, -2, -1, 0]] * 6
    # the fresh army a run begins with, the six of its first generation,
    # and the two in six that are fresh in each generation after
    assert game.made.count('fresh') == 2 * (1 + 6 + 2 * (6 - 6 * 3 // 4))
    # and every army of the bench fights the round robin all the same
    assert [entry.name for entry in reading['entries']][6:] == [
        'bench-3', 'bench-2', 'bench-1']


def test_a_bench_may_be_more_armies_than_a_generation_has_new_ones():
    """No army of the bench stands among the new armies, so nothing limits
    how many of them there are."""
    game, size, bench = Recording(), depth.Size(2, 3, 2), [1, 2, 3]
    with depth.Fights(game) as fights:
        assert len(depth.breed(game, 1, size, fights, bench=bench)) == 3
    for generation in generations_of(game.fought, size, bench):
        assert [met[:3] for _army, met in generation] == [bench] * 2


def test_a_run_bred_against_the_bench_is_the_same_beside_another():
    game, size = LevelsAndStyles(), depth.Size(2, 15, 16)
    bench = [('bench-a', (1, 0)), ('bench-b', (3, 1)), ('bench-c', (5, 2))]
    with depth.Fights(game) as fights:
        alone = depth.breed(game, 5, size, fights,
                            bench=[army for _name, army in bench])
    for seeds, place in (([5, 6], 0), ([9, 5, 6], 1)):
        assert depth.read(game, size, seeds, bench=bench)['runs'][
            place] == alone
    # and the bench is part of what decides it
    assert alone != bred(game, 5, size)


def test_with_no_bench_a_run_is_bred_against_its_own_champions_alone():
    """Where no army of the bench takes part, the new armies of a run fight
    champions of that run and nothing else."""
    size = depth.Size(2, 15, 16)
    for game in (HigherNumberWins(), LevelsAndStyles()):
        reading = depth.read(game, size, [1, 2])
        assert reading['runs'] == [bred(game, seed, size) for seed in (1, 2)]
        assert reading['bred'] == 2 * 16 * 2 * (1 + sum(
            min(generation - 1, 8) for generation in range(2, 16)))


@pytest.fixture(name='ladder_with_a_bench', scope='module')
def _ladder_with_a_bench():
    return depth.read(HigherNumberWins(), USUAL, SEEDS,
                      bench=[('bench-one', 1)])


def test_a_bench_on_the_ladder_begins_no_run_and_is_left_behind(
        ladder_with_a_bench, ladder):
    """Where the higher number wins, a bench of one army that is higher
    than a fresh one. No run begins from it: the first champion of every
    run is a fresh army, which lost to it. The last band has won every
    pairing with it, and the ladder is read as it was."""
    reading = ladder_with_a_bench
    assert [run[0] for run in reading['runs']] == [0] * 4
    assert reading['runs'] == ladder['runs']
    for run in reading['runs']:
        assert run == sorted(run) and run[-1] > 50
    read = reading['figures']
    assert read['armies'] == 101
    assert read['bench']['last'] == 24
    assert read['bench']['against'] == {depth.BENCH: (24, 0, 24),
                                        depth.HELD_BACK: (0, 0, 0)}
    assert read['bench']['short'] is False
    assert read['tiers']['found'] == read['tiers']['most'] == 5
    assert read['counters']['all'][0] == 0
    # two fights more for each new army in every generation
    assert reading['bred'] == ladder['bred'] + 4 * 63 * 16 * 2


def test_no_two_armies_of_a_round_robin_go_by_one_name():
    game = HigherNumberWins()
    for others in (dict(entered=[('same', 1)], bench=[('same', 2)]),
                   dict(bench=[('same', 1)], held_back=[('same', 2)]),
                   dict(bench=[('same', 1), ('same', 2)]),
                   dict(held_back=[('r1g1', 2)])):
        with pytest.raises(ValueError, match='would go by one name'):
            depth.read(game, SMALL, [1, 2], **others)


# ------------------------------------------- the same from the same seeds

def test_a_reading_is_the_same_on_one_worker_and_on_four_and_twice():
    game, size = LevelsAndStyles(), depth.Size(2, 7, 6)
    one = depth.read(game, size, [3, 4])
    four = depth.read(game, size, [3, 4], workers=4)
    again = depth.read(game, size, [3, 4], workers=4)
    assert one == four == again
    assert one['fought'] > one['bred'] > 0
    assert depth.read(game, size, [3, 5]) != one


def test_the_same_bench_gives_the_same_reading_and_another_gives_another():
    """A reading is decided by its bench and the armies held back besides
    its seeds and sizes, and not by how many cores it is taken on."""
    game, size = LevelsAndStyles(), depth.Size(2, 7, 6)
    armies = dict(bench=[('bench-a', (2, 0)), ('bench-b', (4, 1))],
                  held_back=[('held-c', (6, 2))])
    one = depth.read(game, size, [3, 4], **armies)
    four = depth.read(game, size, [3, 4], workers=4, **armies)
    assert one == four
    assert one['bred'] == depth.read(game, size, [3, 4])['bred'] + (
        2 * 7 * 6 * 2 * 2)
    # seven champions of each run, the two of the bench and the one held
    # back
    assert one['fought'] - one['bred'] == 17 * 16
    other = depth.read(game, size, [3, 4], bench=[
        ('bench-a', (2, 0)), ('bench-b', (2, 1))], held_back=armies[
        'held_back'])
    assert other['runs'] != one['runs']
    held = depth.read(game, size, [3, 4], bench=armies['bench'],
                      held_back=[('held-c', (7, 2))])
    assert held['runs'] == one['runs'] and held != one


def test_fights_are_read_back_in_the_order_they_were_handed_out():
    game = LevelsAndStyles()
    pairs = [((level, level % 3), ((level * 7) % 5, (level + 1) % 3))
             for level in range(200)]
    with depth.Fights(game) as fights:
        here = fights(pairs)
    with depth.Fights(game, workers=4) as fights:
        there = fights(iter(pairs))
        assert fights.fought == 200
    assert here == there == [game.fight(*pair) for pair in pairs]


# ---------------------------------------- games whose depth is known

@pytest.fixture(name='ladder', scope='module')
def _ladder():
    return depth.read(HigherNumberWins(), USUAL, SEEDS)


@pytest.fixture(name='circle', scope='module')
def _circle():
    return depth.read(RockPaperScissors(), USUAL, SEEDS)


@pytest.fixture(name='both', scope='module')
def _both():
    return depth.read(LevelsAndStyles(), USUAL, SEEDS)


def test_a_usual_reading_is_four_runs_of_63_generations(ladder):
    assert USUAL == (4, 63, 16)
    assert [len(run) for run in ladder['runs']] == [63] * 4
    assert ladder['figures']['armies'] == 100
    # each pairing of the hundred, from both seats
    assert ladder['fought'] - ladder['bred'] == 100 * 99
    assert ladder['bred'] == 4 * 16 * 2 * (
        1 + sum(min(generation - 1, 8) for generation in range(2, 64)))
    assert ladder['breeding'] == depth.BREEDING


def test_all_ladder_reads_a_tier_at_every_band_and_no_counter(ladder):
    read = ladder['figures']
    assert read['tiers']['found'] == read['tiers']['most'] == 5
    assert read['tiers']['too_few'] == []
    circular, threes = read['counters']['all']
    assert circular == 0 and threes > 100000
    assert read['counters']['last'][0] == 0
    assert read['fair'][0] == 0
    # the mix is one army, the best, which nobody beat
    assert read['mix']['shares'] == [(read['best']['name'], 1.0)]
    assert read['mix']['holding'] == 1 and read['mix']['gain'] == 0
    assert read['best']['lost'] == 0


def test_all_counters_reads_no_tier_and_every_three_circular(circle):
    read = circle['figures']
    assert read['tiers']['found'] == 0 and read['tiers']['most'] == 5
    for circular, threes in read['counters'].values():
        assert circular == threes > 0
    # a third of the mix to each kind
    assert read['mix']['holding'] == 3
    kinds = {name: circle['entries'][place].army for place, name in enumerate(
        entry.name for entry in circle['entries'])}
    assert sorted(kinds[name] for name, _share in read['mix']['shares']) == [
        0, 1, 2]
    for _name, share in read['mix']['shares']:
        assert abs(share - 1 / 3) < 0.02


def test_levels_and_styles_reads_tiers_and_counters_both(both):
    read = both['figures']
    assert 1 <= read['tiers']['found'] <= read['tiers']['most'] == 5
    circular, threes = read['counters']['all']
    assert 1 <= circular < threes


# ------------------------------------------------- armies made of cards

THOUSAND = 1000


def written(army):
    return json.dumps(army, sort_keys=True)


class Asked(depth.Cards):
    """The game, keeping what it said of every army it was asked about."""

    def __init__(self, folder, budget=BUDGET):
        super().__init__(folder, budget)
        self.said = {}

    def refusal(self, army):
        said = super().refusal(army)
        self.said[written(army)] = said
        return said


@pytest.fixture(name='cards', scope='module')
def _cards(tmp_path_factory):
    return Asked(tmp_path_factory.mktemp('cards'))


@pytest.fixture(name='fresh', scope='module')
def _fresh(cards):
    draw = depth.Draw(1)
    return [cards.fresh(draw) for _ in range(THOUSAND)]


def units_of(army):
    return [{'type': unit[0], 'name': unit[1]} for unit in army['units']]


def fits(army):
    """Whether every type's cards fit its compute, as the game prices them,
    and no type that does not think carries any."""
    for held in army['types']:
        if not held['compute']:
            if held['rules']:
                return False
        elif not service.priced(held, held['rules'], None, service.field_for(
                held['name'], army['types'], units_of(army)))['fits']:
            return False
    return True


def spent(army, budget=BUDGET):
    """Whether an army has spent what it can: it is within the budget, and
    what is left buys no unit of any of its types, or there is no square
    left to stand one on."""
    left = budget - depth.cost(army)
    return 0 <= left and (len(army['units']) == len(depth.SQUARES) or all(
        service.cost_of(held) > left for held in army['types']))


def gives_orders(held):
    return any(card['do']['id'] == 'order' for card in held['rules'])


def carrier(army):
    """The type of the unit that carries the flag."""
    unit = next(unit for unit in army['units'] if unit[1] == army['flag'])
    return next(held for held in army['types'] if held['name'] == unit[0])


def sees(held):
    """How far a type sees, which is nothing where it is written with no
    sight."""
    return int(held.get('sight') or 0)


def stands(held):
    """A type that neither strikes, nor moves, nor thinks."""
    return held['attack'] == held['energy'] == held['compute'] == 0


def is_a_wall(held):
    return stands(held) and not sees(held)


def what_sees(held):
    """What a type that sees is, by what it gave up for it."""
    strikes, thinks = held['attack'] > 0, held['compute'] > 0
    return ('a sentry' if strikes and thinks
            else 'a turret that sees' if strikes
            else 'a scout that sees' if thinks else 'a watch post')


def test_every_fresh_army_is_one_the_game_accepts(cards, fresh, measuring):
    """The game was asked about each of a thousand as it stands, and refused
    none. What it says is what the service says of an army, asked again of
    some, and of those every program fits its compute as the game prices
    it."""
    for army in fresh:
        assert cards.said[written(army)] is None
    for army in fresh[::40]:
        assert measuring.refusal(army) is None
        assert fits(army)


def test_every_fresh_army_spends_what_it_can(fresh):
    for army in fresh:
        assert spent(army)
    # and most of them nearly all of it
    assert sum(depth.cost(army) >= BUDGET - 20 for army in fresh) > 900


def test_fresh_armies_are_of_every_kind_the_meter_names(fresh):
    assert any(len(army['types']) == 1 for army in fresh)
    assert any(len(army['types']) > 2 for army in fresh)
    commanded = [army for army in fresh
                 if any(gives_orders(held) for held in army['types'])]
    assert 100 < len(commanded) < 900
    assert any(is_a_wall(held) for army in fresh for held in army['types'])
    # the flag is on a unit that gives no orders, in an army that has one
    # that does, and elsewhere on a unit that fights
    assert any(not gives_orders(carrier(army)) for army in commanded)
    assert any(carrier(army)['attack'] > 0 and carrier(army)['compute'] > 0
               and not gives_orders(carrier(army)) for army in commanded)
    # every square of its half, and every statistic the game allows a type
    # that fights
    assert {(unit[2], unit[3]) for army in fresh
            for unit in army['units']} == set(depth.SQUARES)
    types = [held for army in fresh for held in army['types']]
    assert {held['attack'] for held in types} == set(range(11))
    assert {held['health'] for held in types} == set(range(1, 11))


def test_fresh_armies_begin_from_the_stock_types(fresh):
    """The four stock doctrines, the headquarters and the soldier that
    Command gives ready made, a wall and a turret. And of what sees: a
    scout with the explorer's cards and no attack, a watch post, and a
    sentry, which is a headquarters that strikes back with the alarm of
    Command first among its cards."""
    ready = service.command_levels()[0].ready['types']
    alarm, = rule_program.normalise([depth.ALARM])
    begun = collections.Counter()
    commanded = 0
    for army in fresh:
        for held in army['types']:
            for name in ('hunter', 'explorer', 'vanguard', 'warden'):
                if held['rules'] == rule_program.normalise(
                        rule_program.doctrine(name)):
                    # only the scout sees, and it strikes nothing
                    assert not sees(held) or (
                        name == 'explorer' and held['attack'] == 0)
                    begun['lookout' if sees(held) else name] += 1
            if held['rules'] == rule_program.normalise(ready[1]['rules']):
                begun['soldier'] += 1
                assert not sees(held)
            if gives_orders(held):
                orders = [card['do']['squad'] for card in held['rules']
                          if card['do']['id'] == 'order']
                if sees(held):
                    begun['sentry'] += 1
                    # the alarm is first and to everyone, and then its
                    # order to the soldiers that came with it
                    assert held['rules'][0] == alarm
                    assert orders == [rule_program.EVERYONE, 'Lance']
                    assert what_sees(held) == 'a sentry'
                else:
                    begun['headquarters'] += 1
                    # its order is to the soldiers that came with it
                    assert orders == ['Lance']
            if stands(held):
                begun['watch' if sees(held) else 'wall'] += 1
            elif not held['compute']:
                begun['turret'] += 1
                assert held['attack'] > 0 and held['energy'] > 0
                assert not sees(held)
        commanded += any(gives_orders(held) for held in army['types'])
    assert set(begun) == set(depth.KINDS)
    assert len(depth.KINDS) == 11
    assert min(begun.values()) > 100
    # what gives the orders and the soldier come together
    assert begun['soldier'] == commanded
    assert begun['headquarters'] + begun['sentry'] >= commanded
    # and no army is of walls and watch posts alone, which has lost before
    # it begins
    assert all(any(not stands(held) for held in army['types'])
               for army in fresh)


def test_fresh_armies_hold_what_sees_at_every_sight(fresh):
    """Among a thousand fresh armies are armies with a scout that sees,
    with a watch post and with a sentry, each at every sight there is, and
    armies with nothing that sees."""
    assert depth.SIGHTS == service.SIGHTS == (1, 2, 3)
    found = collections.defaultdict(set)
    fielding = collections.Counter()
    for army in fresh:
        mine = {what_sees(held) for held in army['types'] if sees(held)}
        assert depth.seeing(army) == [
            kind for kind in depth.SEEING if kind in mine]
        fielding.update(mine or ['nothing that sees'])
        for held in army['types']:
            # a type that sees nothing is written with no sight
            assert 'sight' not in held or held['sight'] in depth.SIGHTS
            if sees(held):
                found[what_sees(held)].add(held['sight'])
    assert found == {'a scout that sees': {1, 2, 3}, 'a watch post': {1, 2, 3},
                     'a sentry': {1, 2, 3}}
    assert min(fielding.values()) > 100
    assert 300 < fielding['nothing that sees'] < 700
    # what its sight costs an army is what its units that see paid for it
    for army in fresh[::25]:
        price = {held['name']: service.cost_of(held) - sum(
            held[stat] for stat in service.DESIGN) for held in army['types']}
        assert depth.sight_cost(army) == sum(
            price[unit[0]] for unit in army['units'])
        assert (depth.sight_cost(army) > 0) == bool(depth.seeing(army))


def test_a_sentry_begins_with_the_alarm_command_teaches():
    """The alarm a fresh sentry is given is the first card of the post in
    the solution of the level of Command that teaches it."""
    alarm = next(level for level in service.command_levels()
                 if level.name == 'Alarm')
    post = alarm.reference['types'][0]
    assert post['rules'][0] == depth.ALARM
    assert depth.KINDS['sentry'].attack[0] > 0
    assert depth.COMMAND == ('headquarters', 'sentry')


def test_the_same_seed_draws_the_same_fresh_armies(fresh, tmp_path):
    game, draw = depth.Cards(tmp_path), depth.Draw(1)
    assert [game.fresh(draw) for _ in range(40)] == fresh[:40]
    other = depth.Draw(2)
    assert [game.fresh(other) for _ in range(5)] != fresh[:5]


def test_an_army_is_not_drawn_where_none_can_be_afforded(tmp_path):
    with pytest.raises(ValueError, match='0 points'):
        depth.Cards(tmp_path, 0).fresh(depth.Draw(1))
    # and at a tenth of the budget one is
    poor = depth.Cards(tmp_path, 32)
    army = poor.fresh(depth.Draw(1))
    assert depth.cost(army) <= 32 and spent(army, 32)


@pytest.fixture(name='chain', scope='module')
def _chain(cards, fresh):
    """One army changed a thousand times over: each copy in turn, with the
    kinds of change that made it."""
    draw = depth.Draw(2)
    army = next(army for army in fresh if len(army['types']) > 2)
    made = [(army, [])]
    for _ in range(THOUSAND):
        made.append(cards.varied(army, draw))
        army = made[-1][0]
    return made


def test_every_changed_army_is_one_the_game_accepts(cards, chain, measuring):
    for (before, _), (army, kinds) in zip(chain, chain[1:]):
        assert cards.said[written(army)] is None
        assert kinds and army != before
        assert spent(army)
    for army, _kinds in chain[::40]:
        assert measuring.refusal(army) is None
        assert fits(army)


def test_a_change_that_costs_too_much_is_not_fought_as_it_is(cards, fresh):
    """Every unit of an army that has spent what it can is made two points
    dearer. The game would refuse that. What is kept of it is within the
    budget, with fewer units and the flag where it was."""
    army = next(army for army in fresh if len(army['types']) == 1
                and army['types'][0]['compute']
                and 2 * len(army['units']) > BUDGET - depth.cost(army))
    dearer = copy.deepcopy(army)
    dearer['types'][0]['energy'] += 2
    assert depth.cost(dearer) > BUDGET
    assert 'budget' in cards.refusal(dearer)
    kept = cards._kept(                     # pylint: disable=protected-access
        copy.deepcopy(dearer), depth.Draw(3))
    assert depth.cost(kept) <= BUDGET and spent(kept)
    assert cards.refusal(kept) is None
    assert len(kept['units']) < len(dearer['units'])
    assert kept['flag'] == dearer['flag'] and kept['types'] == dearer['types']


def test_every_kind_of_change_has_been_made(chain):
    made = collections.Counter(
        kind for _army, kinds in chain for kind in kinds)
    assert set(made) == set(depth.CHANGES)
    assert len(set(depth.CHANGES)) == 12
    assert min(made.values()) >= 10
    # one to three of them at a time
    assert {len(kinds) for _army, kinds in chain[1:]} == {1, 2, 3}


def test_every_card_of_the_vocabulary_has_been_held(chain):
    held = collections.defaultdict(set)
    for army, _kinds in chain:
        for design in army['types']:
            for card in design['rules']:
                for part in card.values():
                    held['cards'].add(part['id'])
                    if part['id'] == 'order':
                        held['orders'].add(part['value'])
                    if part['id'] in ('tell', 'heard'):
                        held['signals'].add(part['value'])
    assert held['cards'] == {entry.id for entry in rule_program.EVERY}
    assert held['orders'] == set(rule_program.ORDERS)
    assert held['signals'] == set(rule_program.SIGNALS)


def test_a_change_moves_how_far_a_type_sees(cards, fresh, chain):
    """A change of a statistic may be of its sight: a type comes to see,
    sees further or less far and stops seeing, a step or two at a time,
    and one that sees nothing is written with no sight."""
    assert depth.STATISTICS == service.DESIGN + ('sight',)
    assert depth.RANGES['sight'] == (0, 3)
    draw = depth.Draw(7)
    army = copy.deepcopy(fresh[0])
    moved, held_at = collections.Counter(), set()
    for _ in range(2000):
        was = {held['name']: sees(held) for held in army['types']}
        before = copy.deepcopy(army)
        changed_it = depth._a_statistic(    # pylint: disable=protected-access
            army, draw)
        assert changed_it == (army != before)
        for held in army['types']:
            assert ('sight' in held) == (sees(held) > 0)
            held_at.add(sees(held))
            moved[sees(held) - was[held['name']]] += 1
    assert set(moved) == {-2, -1, 0, 1, 2} and held_at == {0, 1, 2, 3}
    # and among a thousand changed copies of one army are armies with each
    # thing a unit that sees may be, the turret no fresh army has among
    # them, and armies with nothing that sees
    seen = collections.Counter()
    for made, _kinds in chain:
        seen.update(depth.seeing(made) or ['nothing that sees'])
        assert all('sight' not in held or held['sight'] in depth.SIGHTS
                   for held in made['types'])
    assert set(seen) == set(depth.SEEING) | {'nothing that sees'}


def test_changes_reach_what_a_fresh_army_never_is(chain):
    """A type that does not think and one that does, the flag on a unit that
    fights, one type and eight, few units and many."""
    armies = [army for army, _kinds in chain]
    assert {len(army['types']) for army in armies} >= set(range(1, 6))
    assert max(len(army['types']) for army in armies) <= depth.MAX_TYPES
    assert any(not held['compute'] for army in armies
               for held in army['types'])
    assert any(carrier(army)['attack'] > 0 and carrier(army)['compute'] > 0
               for army in armies)
    many = [len(army['units']) for army in armies]
    assert min(many) < 8 and max(many) > 16
    # and a statistic by a point or two
    assert {abs(now[stat] - was[stat])
            for (before, _), (after, kinds) in zip(chain, chain[1:])
            if kinds == ['a statistic']
            for was in before['types'] for now in after['types']
            if was['name'] == now['name']
            for stat in ('attack', 'health', 'energy')} == {0, 1, 2}


def test_the_same_seed_makes_the_same_changes(chain, tmp_path):
    game, draw = depth.Cards(tmp_path), depth.Draw(2)
    army = chain[0][0]
    for made in chain[1:41]:
        assert game.varied(army, draw) == made
        army = made[0]


def test_a_changed_copy_leaves_the_army_it_was_made_from_as_it_was(cards):
    draw = depth.Draw(4)
    army = cards.fresh(draw)
    kept = copy.deepcopy(army)
    for _ in range(20):
        assert cards.changed(army, draw) != kept
        assert army == kept


# ------------------------------------------ a reading of the game itself

SMALL = depth.SIZES['small']


@pytest.fixture(name='small', scope='module')
def _small(tmp_path_factory):
    return depth.read(depth.Cards(tmp_path_factory.mktemp('small')), SMALL,
                      [1, 2])


def test_a_small_reading_of_the_game_ends_in_its_figures(small, measuring):
    """Two runs of three generations of six, from the first fresh army to
    the figures."""
    assert SMALL == (2, 3, 6)
    assert [len(run) for run in small['runs']] == [3, 3]
    # a generation's six fight one army, then one champion, then two, each
    # from both seats; and the six champions fight each other
    assert small['bred'] == 2 * 6 * 2 * (1 + 1 + 2)
    assert small['fought'] - small['bred'] == 6 * 5
    read = small['figures']
    assert read['armies'] == 6
    assert [entry.name for entry in small['entries']] == [
        'r1g1', 'r1g2', 'r1g3', 'r2g1', 'r2g2', 'r2g3']
    assert [entry.band for entry in small['entries']] == [0, 1, 1] * 2
    assert read['fair'][1] == 15 and read['decided'][1] == 30
    assert 0 < read['decided'][0] <= 30
    # two bands, and four pairings between them that are not of one run
    assert read['tiers']['most'] == 1
    assert sum(read['tiers']['table'][1, 0]) == 4
    assert read['tiers']['too_few'] == [(1, 0)] and not read['tiers']['found']
    assert read['best']['name'] in read['records']
    assert abs(sum(share for _name, share in read['mix']['shares']) - 1) < 1e-9
    # every fight is the game's: who won it, and the turn it ended on
    for there, back in small['results'].values():
        for winner, turn in (there, back):
            assert winner in (depth.FIRST, depth.SECOND, None) and turn >= 1
    # and every champion is an army the game accepts
    for entry in small['entries']:
        assert measuring.refusal(entry.army) is None
        assert fits(entry.army) and spent(entry.army)


def test_a_result_of_a_reading_is_what_the_game_says_of_that_fight(
        small, measuring):
    # the shortest of them, to be quick about it
    (one, other), (there, back) = min(
        small['results'].items(),
        key=lambda held: held[1][0][1] + held[1][1][1])
    first, second = small['entries'][one].army, small['entries'][other].army
    for armies, result in (((first, second), there), ((second, first), back)):
        fought = measuring.duel(dict(zip((THEIRS, MINE), armies)))
        assert result == ({THEIRS: depth.FIRST, MINE: depth.SECOND}.get(
            fought['winner']), fought['turn'])


def test_the_same_seeds_give_the_same_reading_of_the_game(small, tmp_path):
    """Taken again, on four workers, it is the same in every figure, every
    army and every result. Other seeds give another."""
    again = depth.read(depth.Cards(tmp_path / 'again'), SMALL, [1, 2],
                       workers=4)
    assert again == small
    other = depth.read(depth.Cards(tmp_path / 'other'), SMALL, [1, 3])
    assert other['runs'][0] == small['runs'][0]
    assert other['runs'][1] != small['runs'][1]


# ------------------------------------- the command, and what it leaves

ROOT = depth.ROOT
COMMAND = [sys.executable, str(ROOT / 'matches' / 'depth.py')]
# the doctrines the game ships, and one of them: eleven Lances and a Keep,
# with programs in C
DOCTRINES = ROOT / 'src' / 'board_game_concept' / 'campaign' / 'doctrines'
LANCERS = DOCTRINES / 'lancers.yaml'
# what the armies of the bench and the doctrines held back go by in a
# reading
BENCH_NAMES = ['bench-fort', 'bench-glass', 'bench-lances', 'bench-pikes',
               'bench-turrets']
HELD_NAMES = ['held-bulwark', 'held-executioner', 'held-fugitive',
              'held-heavies', 'held-lancers', 'held-runners']


def game_files():
    """Every file of the game under `src/`, by what it holds."""
    return {path.relative_to(ROOT).as_posix():
            hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted((ROOT / 'src').rglob('*'))
            if path.is_file() and '__pycache__' not in path.parts}


def kept_games():
    """What stands where the game keeps its games when it is run from its
    own folder."""
    return sorted(path.name for path in ROOT.iterdir()
                  if path.name != '.pytest_cache') + sorted(
        path.name for path in (ROOT / 'games').glob('*'))


@pytest.fixture(name='benched', scope='module')
def _benched():
    """A small reading of the game as the command takes one, with nothing
    entered: bred against the bench that is kept, and with the bench and
    the doctrines the game ships in its round robin."""
    return depth.take(SMALL, [1, 2], workers=4)


def test_a_small_reading_fights_the_bench_and_begins_from_fresh_armies(
        benched, bench, small):
    """Every new army of every generation fights the whole bench, and no
    army of the bench is among the new armies of a run."""
    assert benched['breeding'] == depth.BREEDING == 4
    # six new armies, twice each: against the five of the bench and one
    # more, then one, then two
    assert benched['bred'] == 2 * 6 * 2 * ((5 + 1) + (5 + 1) + (5 + 2))
    assert benched['fought'] - benched['bred'] == 17 * 16
    assert [entry.name for entry in benched['entries']] == [
        'r1g1', 'r1g2', 'r1g3', 'r2g1', 'r2g2', 'r2g3'
        ] + BENCH_NAMES + HELD_NAMES
    assert [entry.army for entry in benched['entries'][6:11]] == [
        bench[name[len('bench-'):]] for name in BENCH_NAMES]
    # no run begins from the bench: no champion of either is an army of
    # it. But it is part of what decides who the champions are
    for run in benched['runs']:
        assert not any(army in bench.values() for army in run)
    assert benched['runs'] != small['runs']


def test_the_same_seeds_sizes_and_bench_give_the_same_reading_of_the_game(
        benched):
    """On one core and on four it is the same in every figure, every army
    and every result. With another bench it is another reading."""
    assert depth.take(SMALL, [1, 2], workers=4) == benched
    two = depth.the_bench()[:2]
    one = depth.take(SMALL, [1, 2], workers=1, bench=two, held_back=())
    four = depth.take(SMALL, [1, 2], workers=4, bench=two, held_back=())
    assert one == four
    assert one['bred'] == 2 * 6 * 2 * ((2 + 1) + (2 + 1) + (2 + 2))
    assert one['runs'] != benched['runs']


Taken = collections.namedtuple('Taken', 'run folder told before after')


@pytest.fixture(name='taken', scope='module')
def _taken(tmp_path_factory):
    """A small reading taken from the command line, with an army in C
    entered: how the command ended, the folder it wrote and what is in its
    `reading.yaml`, and the game's files before and after."""
    folder = tmp_path_factory.mktemp('taken')
    before = game_files(), kept_games()
    run = subprocess.run(
        COMMAND + ['--size', 'small', '--out', 'out', '--enter',
                   str(LANCERS)],
        cwd=folder, capture_output=True, text=True, check=False)
    after = game_files(), kept_games()
    told = (yaml.safe_load((folder / 'out' / 'reading.yaml').read_text())
            if run.returncode == 0 else None)
    return Taken(run, folder / 'out', told, before, after)


def test_a_reading_is_taken_by_one_command(taken):
    assert taken.run.returncode == 0, taken.run.stderr
    printed = taken.run.stdout
    assert ('How deep the game is: a reading at 320 points a side on the 8 '
            'by 8 board') in printed
    assert ('breeding 4, the small size: 2 runs of 3 generations of 6 new '
            'armies, from seeds 1, 2') in printed
    assert printed.rstrip().endswith('Written to out')
    # how far it has got is told as it goes, and not in the reading
    assert 'run 2 of 2: generation 3 of 3' in taken.run.stderr
    assert 'run 2 of 2' not in printed


def test_every_figure_is_printed_with_the_counts_it_comes_from(taken):
    printed, told = taken.run.stdout, taken.told
    # six champions, five armies of the bench, six doctrines held back and
    # the army that was entered
    assert ('762 fights: 456 to breed the armies, and 306 in the round robin '
            'of 18') in printed
    assert told['fights'] == {'breeding': 456, 'round robin': 306, 'all': 762}
    fair, decided = told['fair'], told['decided']
    assert fair['pairings'] == 153 and decided['fights'] == 306
    assert (f"Fair      {fair['changed with the seat']} of 153 pairings "
            f"changed with the seat") in printed
    assert (f"Decided   {decided['had a winner']} of 306 fights had a "
            f"winner") in printed
    assert 'Tiers     0 of 1: a tier is a band that wins 2 for every 1' \
        in printed
    step, = told['tiers']['against the tier below']
    assert (f"band 2  generations 2 to 3      4 armies  won {step['won']} "
            f"and lost {step['lost']} of 4 against band 1: too few to say"
            ) in printed
    assert 'band 1  generation 1            2 armies' in printed
    everyone = told['counters']['all champions']
    last = told['counters']['the last band']
    assert (f"Counters  {everyone['circular']} of {everyone['threes']} "
            f"threes of champions") in printed
    assert (f"of the last band, {last['circular']} of {last['threes']} "
            ) in printed
    best = told['best']
    assert (f"Best      {best['name']} won {best['won']} and lost "
            f"{best['lost']} of its 17 pairings") in printed
    mix = told['mix']
    assert f"largest share is {100 * mix['largest']:.1f} in 100" in printed
    assert printed.count('\n            ') >= 2 + mix[
        'holding two parts in a hundred']
    for held in mix['shares']:
        if held['share'] >= 0.02:
            assert f"{100 * held['share']:5.1f}  {held['name']}  " in printed
    assert abs(sum(held['share'] for held in mix['shares']) - 1) < 1e-3


def test_the_command_says_what_it_takes(capsys):
    run = subprocess.run(COMMAND + ['--help'], capture_output=True,
                         text=True, check=False)
    assert run.returncode == 0
    said = ' '.join(run.stdout.split())
    for named in ('--size', 'small', 'usual', 'long', '--seeds', '--budget',
                  '--enter', '--out', '--workers', '--doctrine',
                  '4 runs of 63 generations of 16 new armies',
                  '4 runs of 255 generations', 'six figures', 'Fair',
                  'Decided', 'Tiers', 'Counters', 'best all-rounder', 'mix',
                  'Bench', 'matches/bench', 'held back',
                  'a seventh figure, Sight', 'field a unit that sees'):
        assert named in said, named
    # with nothing said it is a usual reading on the game's own defaults
    args = depth._arguments([])             # pylint: disable=protected-access
    assert (args.size, args.seeds, args.budget, args.enter, args.out) == (
        'usual', [1, 2, 3, 4], Player.DEFAULT_BUDGET, [], None)
    assert depth.SIZES[args.size] == (4, 63, 16)
    # how a run is bred is not something the command takes
    assert '--breeding' not in said and not hasattr(args, 'breeding')
    assert depth._arguments(                # pylint: disable=protected-access
        ['--size', 'long', '--seeds', '7', '8']).seeds == [7, 8]
    for wrong in (['--seeds', '1'], ['--seeds', '1', '1'], ['--size', 'big'],
                  ['--doctrine', 'mine.yaml'], ['--breeding', '4']):
        with pytest.raises(SystemExit):
            depth._arguments(wrong)         # pylint: disable=protected-access
    capsys.readouterr()


def test_a_reading_leaves_the_game_as_it_was(taken):
    """No file under `src/` has changed, and nothing has been added where
    the game keeps its games: not beside the game, and not in the folder
    the command was run in, which holds what it was asked to write and
    nothing else."""
    assert taken.run.returncode == 0
    assert taken.before == taken.after
    assert [path.name for path in taken.folder.parent.iterdir()] == ['out']
    assert sorted(path.name for path in taken.folder.iterdir()) == [
        'armies', 'reading.yaml', 'results.csv']


def test_a_reading_says_what_it_was_taken_under(taken):
    told = taken.told
    at, changed = depth.commit()
    assert told['commit'] == at and told['uncommitted'] == changed
    if at is not None:
        assert len(at) == 40 and f'commit {at[:12]}' in taken.run.stdout
    assert told['board'] == [8, 8] and told['budget'] == 320
    assert told['seeds'] == [1, 2]
    assert told['size'] == {'name': 'small', 'runs': 2, 'generations': 3,
                            'new': 6}
    assert told['breeding'] == depth.BREEDING == 4
    assert told['bench']['armies'] == BENCH_NAMES
    assert told['bench']['held back'] == HELD_NAMES
    assert told['fights']['all'] == 762
    # and nothing of when or where: the same reading writes the same file
    assert 'time' not in told and 'date' not in told


def test_every_army_of_the_round_robin_is_written_as_a_file(taken, benched):
    """Each champion is a file in the form a level's reference army is
    written in, and is the army the same seeds breed anywhere."""
    names = [held['name'] for held in taken.told['records']]
    assert names == [entry.name for entry in benched['entries']] + ['lancers']
    assert names[6:] == BENCH_NAMES + HELD_NAMES + ['lancers']
    assert sorted(path.stem for path in (taken.folder / 'armies').glob(
        '*.yaml')) == sorted(names)
    reference = service.command_levels()[0].reference
    for entry in benched['entries'][:6]:
        path = taken.folder / 'armies' / f'{entry.name}.yaml'
        assert depth.load_army(path) == entry.army
        held = yaml.safe_load(path.read_text())
        assert list(held) == list(reference) == ['types', 'units', 'flag']
        for design in held['types']:
            # as a reference army's are, with how far it sees after its
            # compute where it sees
            keys = list(design)
            assert [key for key in keys if key != 'sight'] == list(
                reference['types'][0])
            if 'sight' in design:
                assert keys[keys.index('compute') + 1] == 'sight'
                assert design['sight'] in depth.SIGHTS
        assert path.read_text().startswith(
            f'# {entry.name}: the champion of generation {entry.generation} '
            f'of run {entry.run}, from seed {entry.run}\n# ')


def results_of(folder):
    """Every fight a reading's folder holds: the army in the first seat,
    the army in the second, the winner or nothing, and the turn."""
    with open(folder / 'results.csv', encoding='utf-8', newline='') as file:
        head, *rows = list(csv.reader(file))
    assert head == ['first seat', 'second seat', 'winner', 'turn']
    return rows


def counted_again(folder, told):
    """Hold what a folder's `reading.yaml` says to its `results.csv`: every
    army fought every other once from either seat, and Decided, Fair and
    each army's record are what those fights come to."""
    rows = results_of(folder)
    names = [held['name'] for held in told['records']]
    assert sorted((first, second) for first, second, _, _ in rows) == sorted(
        itertools.permutations(names, 2))
    fights = {(first, second): winner for first, second, winner, _ in rows}
    for first, second, winner, turn in rows:
        assert winner in ('', first, second) and int(turn) >= 1
    assert len(rows) == told['decided']['fights'] == told['fights'][
        'round robin']
    assert sum(bool(winner) for winner in fights.values()) == told[
        'decided']['had a winner']
    won, lost = collections.Counter(), collections.Counter()
    changed_with_the_seat = 0
    for one, other in itertools.combinations(names, 2):
        there, back = fights[one, other], fights[other, one]
        winners = {there, back} - {''}
        changed_with_the_seat += there != back
        if len(winners) == 1:
            winner = winners.pop()
            won[winner] += 1
            lost[other if winner == one else one] += 1
    assert told['fair'] == {'changed with the seat': changed_with_the_seat,
                            'pairings': len(names) * (len(names) - 1) // 2}
    assert [(won[held['name']], lost[held['name']])
            for held in told['records']] == [
        (held['won'], held['lost']) for held in told['records']]
    best = told['best']
    assert (best['won'], best['lost']) == (won[best['name']],
                                           lost[best['name']])
    return rows


def test_every_result_of_the_round_robin_is_written(taken):
    """One row a fight: who sat where, who won and on which turn. They are
    what Decided, Fair and every record are counted from."""
    rows = counted_again(taken.folder, taken.told)
    assert len(rows) == 18 * 17


def test_an_army_in_c_is_placed_and_the_tiers_are_as_without_it(
        taken, benched):
    """The Lancers the game ships as a doctrine, with programs in C, were
    entered. They have a record and a place, a file that can be entered
    again, and no band; and the champions and tiers are those of the
    reading taken without them."""
    entered, = taken.told['entered']
    assert entered['name'] == 'lancers' and entered['of'] == 17
    assert 1 <= entered['place'] <= 18
    assert entered['won'] + entered['lost'] <= 17
    assert (f"Entered   lancers won {entered['won']} and lost "
            f"{entered['lost']} of its 17 pairings, and is "
            ) in taken.run.stdout
    assert '11 Lance 8/2/10/4, 1 Keep 1/10/5/8; the flag on keep1' in \
        taken.run.stdout
    assert taken.told['records'][-1] == {
        'name': 'lancers', 'run': None, 'generation': None, 'band': None,
        'won': entered['won'], 'lost': entered['lost']}
    without = depth.summary(benched, depth.under('small'))
    assert taken.told['tiers'] == without['tiers']
    assert taken.told['counters'] == without['counters']
    assert sum(band['armies'] for band in taken.told['tiers']['bands']) == 6
    # written as it was entered, with its programs beside it
    path = taken.folder / 'armies' / 'lancers.yaml'
    assert depth.load_army(path) == depth.load_army(LANCERS)
    assert sorted(file.name for file in (path.parent / 'programs').glob(
        'lancers-*')) == ['lancers-Keep.c', 'lancers-Lance.c']
    assert 'program: programs/lancers-Lance.c' in path.read_text()


def test_the_bench_and_the_doctrines_the_game_ships_take_part(taken):
    """Every file of the bench and every doctrine that has units of its own
    is in the round robin under a name that says what it is there as, and
    is written with the champions as it was fought."""
    assert [f'bench-{path.stem}' for path in BENCH] == BENCH_NAMES
    assert sorted(
        f'held-{path.stem}' for path in DOCTRINES.glob('*.yaml')
        if yaml.safe_load(path.read_text(encoding='utf-8')).get('units')
    ) == HELD_NAMES
    assert len(list(DOCTRINES.glob('*.yaml'))) > len(HELD_NAMES)
    armies = taken.folder / 'armies'
    for name, kept in zip(BENCH_NAMES, BENCH):
        assert depth.load_army(armies / f'{name}.yaml') == depth.load_army(
            kept)
        assert (armies / f'{name}.yaml').read_text().startswith(
            f'# {name}: an army of the bench\n# ')
    for name in HELD_NAMES:
        assert depth.load_army(armies / f'{name}.yaml') == depth.load_army(
            DOCTRINES / f"{name[len('held-'):]}.yaml")
        assert (armies / f'{name}.yaml').read_text().startswith(
            f'# {name}: an army that was held back, a doctrine the game '
            f'ships\n# ')
    held = {entry['name']: entry for entry in taken.told['records']}
    for name in BENCH_NAMES + HELD_NAMES:
        assert (held[name]['run'], held[name]['generation'],
                held[name]['band']) == (None, None, None)


def test_bench_is_printed_with_the_counts_it_comes_from(taken):
    """The head names the bench and the armies held back. The figure is the
    last band's pairings with each, counted here again from the fights, and
    the head says so where its champions are short of plain play."""
    printed, told = taken.run.stdout, taken.told['bench']
    assert f"\n  the bench: {', '.join(BENCH_NAMES)}\n" in printed
    assert f"\n  held back: {', '.join(HELD_NAMES)}\n" in printed
    band = told['the last band']
    with_bench = band['against the bench']
    with_held = band['against the armies held back']
    assert band['armies'] == 4
    assert with_bench['pairings'] == 20 and with_held['pairings'] == 24
    assert (f"Bench     the last band won {with_bench['won']} and lost "
            f"{with_bench['lost']} of its 20 pairings with the bench,\n"
            f"          and won {with_held['won']} and lost "
            f"{with_held['lost']} of its 24 pairings with the armies held "
            f"back") in printed
    short = [what for what, sums in (('the bench', with_bench),
                                     ('the armies held back', with_held))
             if sums['lost'] > sums['won']]
    assert told['short of plain play'] is bool(short)
    head = printed.split('\n\n')[0]
    assert ('its champions are short of plain play' in head) is bool(short)
    if short:
        assert ('  its champions are short of plain play: the last band '
                'lost more pairings than it won with '
                + ' and with '.join(short) + '\n') in printed
    # each army of either, from the fights the folder holds
    fights = {(first, second): winner
              for first, second, winner, _ in results_of(taken.folder)}
    last = [held['name'] for held in taken.told['records']
            if held['band'] == 2]
    assert len(last) == 4
    assert [held['name'] for held in told['each']] == BENCH_NAMES + HELD_NAMES
    for held in told['each']:
        won = lost = 0
        for champion in last:
            winners = {fights[champion, held['name']],
                       fights[held['name'], champion]} - {''}
            won += winners == {champion}
            lost += winners == {held['name']}
        assert (held['the last band won'], held['the last band lost']) == (
            won, lost)
        assert held['as'] == ('bench' if held['name'] in BENCH_NAMES
                              else 'held back')
        assert held['of'] == 17 and 1 <= held['place'] <= 18
        assert (f"{held['name']:<16}  won {won:>2} and lost {lost:>2}; itself "
                f"won {held['won']} and lost {held['lost']} of its 17 "
                f"pairings, ") in printed
    for what, sums in (('bench', with_bench), ('held back', with_held)):
        mine = [held for held in told['each'] if held['as'] == what]
        assert sum(held['the last band won'] for held in mine) == sums['won']
        assert sum(held['the last band lost'] for held in mine) == sums[
            'lost']


def by_hand_reading(bench, held, armies=(5, 6)):
    """A reading whose round robin is written by hand: twenty-four
    champions in its last band, and what they won and lost with a bench and
    with armies held back."""
    entries = [entry._replace(army=RAIDERS)
               for entry in a_last_band(24, *armies)]
    results = fought_as(entries, bench, held)
    return {'breeding': depth.BREEDING, 'size': depth.Size(2, 3, 13),
            'seeds': [1, 2], 'runs': [], 'bred': 0,
            'fought': 2 * len(results), 'entries': entries,
            'results': results, 'figures': depth.figures(entries, results)}


@pytest.mark.parametrize('bench, held, short', (
    # past the bench
    ((116, 1), (93, 35), ()),
    # short of the bench
    ((38, 64), (93, 35), ('the bench',)),
    # short of one alone: past the bench, and not past the armies held back
    ((116, 1), (35, 93), ('the armies held back',)),
    ((38, 64), (53, 83), ('the bench', 'the armies held back'))))
def test_a_reading_says_at_its_head_where_its_champions_are_short(
        bench, held, short):
    printed = depth.report(by_hand_reading(bench, held),
                           depth.under('made up'))
    head, figures = printed.split('\n\n')
    assert ('  the bench: bench-0, bench-1, bench-2, bench-3, bench-4\n'
            '  held back: held-0, held-1, held-2, held-3, held-4, held-5\n'
            ) in head
    assert (f'Bench     the last band won {bench[0]} and lost {bench[1]} of '
            f'its 120 pairings with the bench,\n'
            f'          and won {held[0]} and lost {held[1]} of its 144 '
            f'pairings with the armies held back') in figures
    assert figures.index('\nMix ') < figures.index('\nBench ')
    line = ('  its champions are short of plain play: the last band lost '
            'more pairings than it won with ' + ' and with '.join(short))
    if short:
        assert head.splitlines()[-1] == line
        assert ('with the armies held back: its champions are short of '
                'plain play\n') in figures
    else:
        assert 'short of plain play' not in printed
    # every army of either is given with what the last band did with it,
    # its own record and its place
    for name in ('bench-0', 'bench-4', 'held-0', 'held-5'):
        assert re.search(
            rf'\n            {name} +won +\d+ and lost +\d+; itself won \d+ '
            rf'and lost \d+ of its 36 pairings, \d+(st|nd|rd|th) of 37\n',
            figures)


def test_a_reading_with_nothing_to_set_its_last_band_against_says_so():
    printed = depth.report(by_hand_reading((0, 0), (0, 0), armies=(0, 0)),
                           depth.under('made up'))
    head, figures = printed.split('\n\n')
    for what in ('the bench', 'held back'):
        assert (f'  {what}: none that the game accepts at this budget\n'
                ) in head
    assert ('\nBench     no army of the bench and none held back took part: '
            'there is nothing to set the last band against\n') in figures
    assert 'short of plain play' not in printed
    # and with a bench alone, the armies held back are said to be none
    printed = depth.report(by_hand_reading((60, 2), (0, 0), armies=(5, 0)),
                           depth.under('made up'))
    assert ('Bench     the last band won 60 and lost 2 of its 120 pairings '
            'with the bench,\n          and met none of the armies held back'
            '\n') in printed
    assert 'short of plain play' not in printed


def test_a_champions_file_entered_in_another_reading_fights_as_it_did(
        taken, benched):
    """The last champion of the second run is entered in a reading whose
    first run is the same. Against that run's champions it fights as it
    did, under the name it is entered by, and it is in no band."""
    path = taken.folder / 'armies' / 'r2g3.yaml'
    enter = depth.entrants([path])
    assert [name for name, _army in enter] == ['entered-r2g3']
    other = depth.take(SMALL, [1, 3], enter=enter, workers=4)
    assert other['runs'][0] == benched['runs'][0]
    assert [entry.name for entry in other['entries']] == [
        'r1g1', 'r1g2', 'r1g3', 'r2g1', 'r2g2', 'r2g3'
        ] + BENCH_NAMES + HELD_NAMES + ['entered-r2g3']
    again = other['entries'][-1]
    assert (again.run, again.generation, again.band) == (None, None, None)
    assert depth.there_as(again) == 'entered'
    assert again.army == benched['entries'][5].army
    for champion in range(3):
        assert other['results'][champion, 17] == benched['results'][
            champion, 5]
    read = other['figures']
    assert [held['name'] for held in read['entered']] == ['entered-r2g3']
    assert read['records']['entered-r2g3'][0] >= sum(
        depth.paired(*benched['results'][champion, 5])[0] == depth.SECOND
        for champion in range(3))
    # the tiers are counted over the champions alone
    assert sum(read['tiers']['table'][1, 0]) == 4


def a_file(folder, name, army):
    path = folder / f'{name}.yaml'
    path.write_text(yaml.safe_dump(army))
    return str(path)


def test_an_entrant_the_game_refuses_stops_the_reading(tmp_path, capsys):
    """Its flag is on no unit. The reading is not taken, nothing is written,
    and what is said is what the game says."""
    out = tmp_path / 'out'
    flagless = a_file(tmp_path, 'flagless', changed(RAIDERS, flag='nobody'))
    assert depth.main(['--size', 'small', '--out', str(out), '--enter',
                       flagless]) == 2
    said = capsys.readouterr()
    assert said.out == ''
    assert said.err.strip() == ('flagless: there is no unit of yours called '
                                'nobody to carry the flag')
    assert not out.exists()
    # so does one over the budget, one that is no army, and one that is not
    # there
    for name, army, wrong in (
            ('dear', changed(RAIDERS, units=RAIDERS['units'] + [
                ['Hunter', f'h{place}', place, 1] for place in range(8)]),
             'budget'),
            ('odd', {'types': 'none'}, 'an army is written as its types'),
            ('typeless', {'types': [{'name': 'Post'}], 'units': [],
                          'flag': None}, 'a type needs symbol')):
        assert depth.main(['--size', 'small', '--out', str(out), '--enter',
                           a_file(tmp_path, name, army)]) == 2
        assert wrong in capsys.readouterr().err
    assert depth.main(['--size', 'small', '--out', str(out), '--enter',
                       str(tmp_path / 'missing.yaml')]) == 2
    assert 'missing.yaml' in capsys.readouterr().err
    (tmp_path / 'other').mkdir()
    assert depth.main(['--size', 'small', '--out', str(out), '--enter',
                       a_file(tmp_path, 'twice', RAIDERS),
                       a_file(tmp_path / 'other', 'twice', RAIDERS)]) == 2
    assert 'two armies are entered under one name' in capsys.readouterr().err
    assert not out.exists()


def test_an_army_entered_under_another_kinds_name_goes_by_entered(tmp_path):
    for name in ('r2g3', 'bench-fort', 'held-fugitive'):
        assert [named for named, _army in depth.entrants(
            [a_file(tmp_path, name, RAIDERS)])] == [f'entered-{name}']
    # the name of a file of the bench, or of a doctrine, is nobody's
    for name in ('fort', 'fugitive', 'benchmark'):
        assert [named for named, _army in depth.entrants(
            [a_file(tmp_path, name, RAIDERS)])] == [name]


def test_a_bench_army_the_game_refuses_at_the_budget_takes_no_part():
    """At 60 points the raiders are over the budget, on a bench or held
    back, and the garrison is not. The reading is taken without them. One
    that is not written as an army is stops it."""
    reading = depth.take(
        SMALL, [1, 2], 60, workers=4,
        bench=[('bench-raiders', RAIDERS), ('bench-garrison', GARRISON)],
        held_back=[('held-raiders', RAIDERS)])
    assert [entry.name for entry in reading['entries']] == [
        'r1g1', 'r1g2', 'r1g3', 'r2g1', 'r2g2', 'r2g3', 'bench-garrison']
    assert depth.there_as(reading['entries'][-1]) == 'bench'
    assert reading['fought'] - reading['bred'] == 7 * 6
    read = reading['figures']['bench']
    assert [held['name'] for held in read['each']] == ['bench-garrison']
    assert read['against'][depth.HELD_BACK] == (0, 0, 0)
    with pytest.raises(depth.Refused, match='bench-odd: it is not written'):
        depth.take(SMALL, [1, 2], bench=[('bench-odd', {
            'types': [POST], 'units': 5, 'flag': 'post1'})], held_back=())


def test_an_army_is_read_back_from_its_file_as_it_was_written(tmp_path):
    """In cards, and with a program in C, which is written beside it and
    named as a doctrine names it."""
    path = depth.write_army(RAIDERS, tmp_path / 'raiders.yaml', 'three and '
                            'a post')
    assert path.read_text().startswith('# three and a post\ntypes:\n')
    assert depth.load_army(path) == RAIDERS
    in_c = with_type(RAIDERS, 'Hunter', program=service.army_setup(
        RAIDERS, MINE)['types'][1]['program'])
    for held in in_c['types']:
        if held['name'] == 'Hunter':
            del held['rules']
    path = depth.write_army(in_c, tmp_path / 'sub' / 'in_c.yaml')
    assert depth.load_army(path) == in_c
    assert (tmp_path / 'sub' / 'programs' / 'in_c-Hunter.c').read_text() == \
        in_c['types'][1]['program']
    assert depth.described(in_c) == ('1 Post 1/5/5/1, 3 Hunter 5/8/14/7; '
                                     'the flag on post1')


# ------------------------------------------- what seeing was worth

SEES_ALL = ['a scout that sees', 'a watch post', 'a turret that sees',
            'a sentry']


def test_what_sees_in_an_army_is_named_by_what_it_gave_up(measuring):
    """A type with no attack that thinks is a scout, one that does neither
    a watch post, one that strikes and does not think a turret, and one
    that does both a sentry. What an army spent on sight is what each unit
    of a type that sees paid for it."""
    assert measuring.refusal(WATCHERS) is None
    assert depth.seeing(WATCHERS) == list(depth.SEEING) == SEES_ALL
    assert depth.seeing(RAIDERS) == []
    # the post 4, the watch post 24, the scout 12 and the turret 4
    assert depth.sight_cost(WATCHERS) == 44 and depth.sight_cost(RAIDERS) == 0
    assert depth.cost(WATCHERS) == depth.cost(RAIDERS) + 27 + 25 + 22 + 4
    # a type nobody is of sees nothing for its army, and two of one pay
    # for it twice
    fewer = changed(WATCHERS, units=[unit for unit in WATCHERS['units']
                                     if unit[0] != 'Watch'])
    assert depth.seeing(fewer) == [
        'a scout that sees', 'a turret that sees', 'a sentry']
    assert depth.sight_cost(fewer) == 20
    more = changed(WATCHERS,
                   units=WATCHERS['units'] + [['Watch', 'watch2', 6, 3]])
    assert depth.seeing(more) == SEES_ALL and depth.sight_cost(more) == 68
    assert depth.described(WATCHERS) == (
        '1 Post 1/5/5/1 sees 1, 3 Hunter 5/8/14/7, 1 Watch 0/3/0/0 sees 3, '
        '1 Seer 0/4/6/3 sees 2, 1 Gun 4/6/8/0 sees 1; the flag on post1')
    assert depth.described(RAIDERS) == (
        '1 Post 1/5/5/1, 3 Hunter 5/8/14/7; the flag on post1')


def test_an_army_that_sees_is_written_with_how_far_and_read_back(tmp_path):
    """A type's sight is written after its compute, wherever a change left
    it, and a type that sees nothing is written as it always was."""
    path = depth.write_army(WATCHERS, tmp_path / 'watchers.yaml')
    assert depth.load_army(path) == WATCHERS
    for design, mine in zip(yaml.safe_load(path.read_text())['types'],
                            WATCHERS['types']):
        keys = list(design)
        assert [key for key in keys if key != 'sight'] == [
            key for key in mine if key != 'sight']
        assert design.get('sight') == mine.get('sight')
        if 'sight' in design:
            assert keys[keys.index('compute') + 1] == 'sight'
    # entered from its file, it is the army that was written
    (name, entered), = depth.entrants([path])
    assert name == 'watchers' and entered == WATCHERS
    # and an army that sees nothing is written byte for byte as it was
    # before there was sight to write
    plain = depth.write_army(RAIDERS, tmp_path / 'raiders.yaml')
    assert 'sight' not in plain.read_text()
    assert yaml.safe_load(plain.read_text()) == {
        'types': RAIDERS['types'], 'units': RAIDERS['units'],
        'flag': RAIDERS['flag']}


def seeing_reading():
    """A reading written by hand in which some armies see. Of its two
    champions of the first band one is the watchers; of the twenty-four of
    its last band three are the watchers and two the raiders with a post
    that sees two steps; and one army of the bench is the watchers."""
    sentries = with_type(RAIDERS, 'Post', sight=2)
    reading = by_hand_reading((116, 1), (93, 35))
    armies = {'r1g1': WATCHERS, 'bench-0': WATCHERS}
    last = [entry.name for entry in reading['entries'] if entry.band == 1]
    armies.update(dict.fromkeys(last[1:4], WATCHERS))
    armies.update(dict.fromkeys(last[4:6], sentries))
    reading['entries'] = [
        entry._replace(army=armies.get(entry.name, RAIDERS))
        for entry in reading['entries']]
    return reading, set(armies)


def test_a_reading_says_what_seeing_was_worth():
    """How many of its champions field a unit that sees, what they spent
    on sight and what it is that sees, the same of its last band, and the
    share of the mix that is armies that see."""
    reading, seers = seeing_reading()
    told = depth.summary(reading, depth.under('made up'))
    seen = told['sight']
    assert list(told)[-1] == 'sight'
    assert seen['champions'] == {
        'armies': 26, 'that see': 6, 'points spent on sight': 4 * 44 + 2 * 12,
        'with a scout that sees': 4, 'with a watch post': 4,
        'with a turret that sees': 4, 'with a sentry': 6}
    assert seen['the last band'] == {
        'armies': 24, 'that see': 5, 'points spent on sight': 3 * 44 + 2 * 12,
        'with a scout that sees': 3, 'with a watch post': 3,
        'with a turret that sees': 3, 'with a sentry': 5}
    # the mix is of an army that sees and one that does not, and whoever
    # bred or wrote an army that sees, its share is counted
    shares = {held['name']: held['share'] for held in told['mix']['shares']}
    assert set(shares) == {'r1g1', 'r1g2'} and 'r1g2' not in seers
    share = sum(shares.get(name, 0) for name in seers)
    many = sum(1 for name in seers if shares.get(name, 0) >= 0.02)
    assert seen['the mix'] == {'share that sees': round(share, 5),
                               'armies that see': many}
    assert 0 < share < 1 and many == 1
    printed = depth.report(reading, depth.under('made up'))
    assert (
        'Sight     6 of 26 champions field a unit that sees, and spent 200 '
        'points on sight:\n'
        '            4 with a scout that sees, 4 with a watch post, 4 with a '
        'turret that sees, 6 with a sentry\n'
        '          of the last band, 5 of 24 do, and spent 156 points on '
        'sight:\n'
        '            3 with a scout that sees, 3 with a watch post, 3 with a '
        'turret that sees, 5 with a sentry\n'
        f'          armies that see hold {100 * share:.1f} parts in 100 of '
        f'the mix no army beats, and {many} of them hold 2 parts or more\n'
    ) in printed
    assert printed.index('\nBench ') < printed.index('\nSight ')
    assert printed.endswith(
        'A type is given as its attack/health/energy/compute, and how far '
        'it sees where it does.')


def test_a_reading_in_which_nothing_sees_says_so():
    reading = by_hand_reading((116, 1), (93, 35))
    told = depth.summary(reading, depth.under('made up'))
    nothing = {'that see': 0, 'points spent on sight': 0,
               'with a scout that sees': 0, 'with a watch post': 0,
               'with a turret that sees': 0, 'with a sentry': 0}
    assert told['sight'] == {
        'champions': dict(nothing, armies=26),
        'the last band': dict(nothing, armies=24),
        'the mix': {'share that sees': 0, 'armies that see': 0}}
    assert (
        'Sight     0 of 26 champions field a unit that sees, and spent 0 '
        'points on sight\n'
        '          of the last band, 0 of 24 do, and spent 0 points on '
        'sight\n'
        '          armies that see hold 0.0 parts in 100 of the mix no army '
        'beats, and 0 of them hold 2 parts or more\n'
    ) in depth.report(reading, depth.under('made up'))


def test_a_reading_taken_by_the_command_says_what_seeing_was_worth(taken):
    """What `reading.yaml` says of sight is what the armies the reading
    wrote have of it, counted again from their files, and is what was
    printed."""
    told, printed = taken.told, taken.run.stdout
    armies = {held['name']: depth.load_army(
        taken.folder / 'armies' / f"{held['name']}.yaml")
        for held in told['records']}
    champions = [held for held in told['records'] if held['run'] is not None]
    most = max(held['band'] for held in champions)

    def counted(records):
        mine = [armies[held['name']] for held in records]
        kinds = [{what_sees(held) for held in army['types'] if sees(held)}
                 for army in mine]
        return {'armies': len(mine),
                'that see': sum(1 for held in kinds if held),
                'points spent on sight': sum(
                    service.cost_of(held) - service.cost_of(
                        {**held, 'sight': 0})
                    for army in mine for unit in army['units']
                    for held in army['types'] if held['name'] == unit[0]),
                **{f'with {kind}': sum(1 for held in kinds if kind in held)
                   for kind in SEES_ALL}}

    seen = told['sight']
    assert seen['champions'] == counted(champions)
    assert seen['the last band'] == counted(
        [held for held in champions if held['band'] == most])
    seers = {name for name, army in armies.items()
             if any(sees(held) for held in army['types'])}
    assert seen['the mix'] == {
        'share that sees': round(sum(
            held['share'] for held in told['mix']['shares']
            if held['name'] in seers), 5),
        'armies that see': sum(
            1 for held in told['mix']['shares']
            if held['name'] in seers and held['share'] >= 0.02)}
    everyone = seen['champions']
    assert (f"Sight     {everyone['that see']} of 6 champions field a unit "
            f"that sees, and spent {everyone['points spent on sight']} "
            f"points on sight") in printed
    assert (f"          armies that see hold "
            f"{100 * seen['the mix']['share that sees']:.1f} parts in 100 "
            f"of the mix no army beats") in printed
    # the bench and the doctrines the game ships see nothing
    assert not seers & set(BENCH_NAMES + HELD_NAMES + ['lancers'])
    # and an army that sees says so where it is described
    for name in seers:
        assert ' sees ' in depth.described(armies[name])


WITHOUT_SIGHT = """
import importlib.util, json, sys
sys.path[:0] = [{src!r}, {matches!r}]
from board_game_concept.service import campaign
# the game as it was before there was sight to buy
del campaign.SIGHTS
spec = importlib.util.spec_from_file_location('depth', {meter!r})
depth = importlib.util.module_from_spec(spec)
sys.modules['depth'] = depth
spec.loader.exec_module(depth)
game, draw = depth.Cards({folder!r}), depth.Draw(1)
army = game.fresh(draw)
drawn = [army]
for _ in range(150):
    drawn.append(game.fresh(draw))
for _ in range(150):
    army = game.varied(army, draw)[0]
    drawn.append(army)
reading = depth.read(game, depth.SIZES['small'], [1, 2])
terms = depth.under('small')
# the first two generations of a usual run from seed 1, bred against the
# bench as a reading breeds them
with depth.Fights(game, 1) as fights:
    run = depth.breed(game, 1, depth.Size(1, 2, depth.SIZES['usual'].new),
                      fights,
                      bench=[army for _name, army in depth.the_bench()])
print(json.dumps({{
    'sights': list(depth.SIGHTS), 'statistics': list(depth.STATISTICS),
    'kinds': list(depth.KINDS), 'ranges': sorted(depth.RANGES),
    'seeing': sum(1 for held in drawn for design in held['types']
                  if 'sight' in design),
    'summary': sorted(depth.summary(reading, terms)),
    'report': depth.report(reading, terms),
    'champions': [entry.army for entry in reading['entries']],
    'run': run}}))
"""


@pytest.fixture(name='without_sight', scope='module')
def _without_sight(tmp_path_factory):
    """What the meter does in a game with no sight to buy, which is the
    game as it was before there was any: taken in a process of its own,
    in which the game is read with its sight taken away."""
    run = subprocess.run(
        [sys.executable, '-c', WITHOUT_SIGHT.format(
            src=str(ROOT / 'src'), matches=str(ROOT / 'matches'),
            meter=str(ROOT / 'matches' / 'depth.py'),
            folder=str(tmp_path_factory.mktemp('without') / 'cards'))],
        capture_output=True, text=True, check=False)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


def test_a_reading_of_a_game_with_no_sight_says_nothing_of_sight(
        small, without_sight):
    """Where the game has no sight to buy, no army is drawn with any and
    none comes to have any, and a reading says nothing of sight: it has
    the figures it always had, and its champions are not those of the game
    with sight."""
    told = without_sight
    assert told['sights'] == [] and told['seeing'] == 0
    assert told['statistics'] == list(service.DESIGN)
    assert told['ranges'] == sorted(service.DESIGN)
    assert told['kinds'] == ['hunter', 'explorer', 'vanguard', 'warden',
                             'headquarters', 'soldier', 'wall', 'turret']
    with_sight = depth.summary(small, depth.under('small'))
    assert set(with_sight) - set(told['summary']) == {'sight'}
    assert 'sight' not in told['summary']
    assert 'Sight' not in told['report'] and 'sees' not in told['report']
    assert told['report'].endswith(
        'A type is given as its attack/health/energy/compute.')
    assert all('sight' not in held for army in told['champions']
               for held in army['types'])
    assert told['champions'] != [entry.army for entry in small['entries']]


def test_a_game_with_no_sight_breeds_what_was_bred_before_there_was_any(
        without_sight):
    """The readings that are kept were taken of the game before sight. In
    a game with no sight the meter draws and changes armies as it did
    then: the first two champions of the first run are those the kept
    reading holds, so a reading of the game with sight is set beside it
    and not beside another meter."""
    kept = ROOT / 'matches' / 'depth' / 'usual-1-2-3-4'
    assert 'sight' not in yaml.safe_load(
        (kept / 'reading.yaml').read_text(encoding='utf-8'))
    assert without_sight['run'] == [
        depth.load_army(kept / 'armies' / f'r1g{generation:02}.yaml')
        for generation in (1, 2)]


# -------------------------------------------- an army as a doctrine

def test_an_army_written_out_as_a_doctrine_fields_what_the_reading_fought(
        small, tmp_path):
    """Each champion is written as a doctrine with its programs beside it.
    Read as the game reads a doctrine, it fields in either seat what the
    army fields in a fight of a reading."""
    for entry in small['entries']:
        path = depth.write_doctrine(entry.army, entry.name, tmp_path)
        doctrine = yaml.safe_load(path.read_text())
        assert doctrine['name'] == entry.name and doctrine['rebuild'] is True
        assert doctrine['doctrine'] == depth.described(entry.army)
        for seat in service.SEATS:
            fought = service.army_setup(entry.army, seat)
            fielded = service.doctrine_setup(doctrine, tmp_path, seat)
            assert fielded['units'] == fought['units']
            assert fielded['flag'] == fought['flag']
            assert [dict(held, program=held['program'] or None)
                    for held in fielded['types']] == [
                dict(held, program=held.get('program'))
                for held in fought['types']]
        for held in doctrine['types']:
            thinks = held['compute'] > 0
            assert ('program' in held) == thinks
            if thinks:
                assert held['program'] == (
                    f"programs/{entry.name}-{held['name']}.c")
                assert (tmp_path / held['program']).read_text().strip()


def test_a_doctrine_says_how_far_its_types_see(tmp_path):
    """An army that sees, written out as a doctrine, says each type's sight
    after its compute, and a type that sees nothing is written as it always
    was. Read as the game reads a doctrine, it fields in either seat what
    the army fields in a fight of a reading."""
    path = depth.write_doctrine(WATCHERS, 'watchers', tmp_path)
    doctrine = yaml.safe_load(path.read_text())
    assert doctrine['doctrine'] == depth.described(WATCHERS)
    assert [(held['name'], held.get('sight'))
            for held in doctrine['types']] == [
        ('Post', 1), ('Hunter', None), ('Watch', 3), ('Seer', 2), ('Gun', 1)]
    for held in doctrine['types']:
        assert list(held) == [
            'name', 'symbol', 'attack', 'health', 'energy', 'compute'] + [
            key for key in ('sight', 'program') if key in held]
    for seat in service.SEATS:
        fought = service.army_setup(WATCHERS, seat)
        fielded = service.doctrine_setup(doctrine, tmp_path, seat)
        assert fielded['units'] == fought['units']
        assert fielded['flag'] == fought['flag']
        assert [dict(held, program=held['program'] or None)
                for held in fielded['types']] == [
            dict(held, program=held.get('program'))
            for held in fought['types']]
        assert [held.get('sight', 0) for held in fielded['types']] == [
            1, 0, 3, 2, 1]


@pytest.mark.slow
def test_an_army_that_sees_played_through_the_roles_ends_as_the_game_says(
        tmp_path, monkeypatch):
    """The watchers and the fort of the bench, written out as doctrines and
    played by `matches/arena.py` through the real roles from either seat:
    the winner and the turn are those the game gives each fight in a
    reading. They are not those of the same army with its sight taken
    away, so the roles fielded an army that sees."""
    import arena                        # pylint: disable=import-outside-toplevel
    monkeypatch.setattr(arena, 'LOGS', tmp_path / 'logs')
    (tmp_path / 'logs').mkdir()
    fort = depth.load_army(depth.BENCH_FOLDER / 'fort.yaml')
    blind = copy.deepcopy(WATCHERS)
    for held in blind['types']:
        held.pop('sight', None)
    game = depth.Cards(tmp_path / 'cards')
    armies = WATCHERS, fort
    fights = game.fight(WATCHERS, fort), game.fight(fort, WATCHERS)
    assert fights != (game.fight(blind, fort), game.fight(fort, blind))
    assert all(winner is not None for winner, _turn in fights)
    files = [depth.write_doctrine(army, name, tmp_path)
             for army, name in zip(armies, ('watchers', 'fort'))]
    for gameno, seats, (winner, turn) in zip((99993, 99994),
                                             ((0, 1), (1, 0)), fights):
        match = arena.Match(gameno, {
            1: arena.load_doctrine(files[seats[0]]),
            2: arena.load_doctrine(files[seats[1]])})
        try:
            outcome = match.play()
        finally:
            shutil.rmtree(arena.ROOT / 'games' / f'_{gameno}',
                          ignore_errors=True)
        assert outcome.startswith(
            f'game over: player {winner + 1} wins on turn {turn}'), (
            outcome, winner, turn)
        assert match.turns == turn


@pytest.mark.slow
def test_bred_armies_played_through_the_roles_end_as_the_reading_says(
        small, tmp_path, monkeypatch):
    """A pairing of champions, written out as doctrines and played by
    `matches/arena.py` through the real roles from either seat: the winner
    and the turn are those the reading gave each fight."""
    import arena                        # pylint: disable=import-outside-toplevel
    monkeypatch.setattr(arena, 'LOGS', tmp_path / 'logs')
    (tmp_path / 'logs').mkdir()
    # a pairing somebody won, between the runs
    (one, other), fights = next(
        held for held in small['results'].items()
        if small['entries'][held[0][0]].run != small['entries'][
            held[0][1]].run and depth.paired(*held[1])[0] is not None)
    entries = small['entries'][one], small['entries'][other]
    files = [depth.write_doctrine(entry.army, entry.name, tmp_path)
             for entry in entries]
    for gameno, seats, (winner, turn) in zip((99991, 99992),
                                             ((0, 1), (1, 0)), fights):
        match = arena.Match(gameno, {
            1: arena.load_doctrine(files[seats[0]]),
            2: arena.load_doctrine(files[seats[1]])})
        try:
            outcome = match.play()
        finally:
            shutil.rmtree(arena.ROOT / 'games' / f'_{gameno}',
                          ignore_errors=True)
        said = ('a draw' if winner is None and 'draw' in outcome
                else 'undecided' if winner is None
                else f'player {winner + 1} wins')
        assert outcome.startswith(f'game over: {said} on turn {turn}'), (
            outcome, winner, turn)
        assert match.turns == turn


# ------------------------------------------------ what the README says

def readme_commands():
    """The commands the README gives for measuring depth, as it writes
    them, each as its words."""
    text = (ROOT / 'README.md').read_text(encoding='utf-8')
    part = text.split('## Measuring how deep the game is')[1].split(
        '\n# ')[0]
    lines = [line.split('#')[0].strip()
             for block in re.findall(r'```\n(.*?)```', part, re.S)
             for line in block.splitlines()]
    return [shlex.split(line) for line in lines if line]


def run_as_written(words, tmp):
    """Run a command of the README from the game's folder, as it is
    written but for `/tmp`, which is this test's own."""
    assert words[0] == 'python'
    return subprocess.run(
        [sys.executable] + [word.replace('/tmp/', f'{tmp}/')
                            for word in words[1:]],
        cwd=ROOT, capture_output=True, text=True, check=False)


@pytest.fixture(name='readme', scope='module')
def _readme(tmp_path_factory):
    """The README's commands that take seconds, run in the order it gives
    them: each as it was written, and how it ended."""
    tmp = tmp_path_factory.mktemp('readme')
    return tmp, [(words, run_as_written(words, tmp))
                 for words in readme_commands()
                 if words[1] == 'matches/depth.py' and (
                     'small' in words or '--doctrine' in words)]


def test_the_commands_the_readme_gives_are_ones_the_command_takes():
    commands = readme_commands()
    assert [words[:2] for words in commands] == [
        ['python', 'matches/depth.py']] * 5 + [['python', 'matches/arena.py']]
    usual, others, small, entering, doctrines = (
        depth._arguments(words[2:])         # pylint: disable=protected-access
        for words in commands[:5])
    # the two readings that are written up
    assert (usual.size, usual.seeds) == ('usual', [1, 2, 3, 4])
    assert (others.size, others.seeds) == ('usual', [5, 6, 7, 8])
    assert small.size == entering.size == 'small'
    # a champion of the small reading before it, entered in one from other
    # seeds: an army that is not already in that round robin
    assert small.seeds == [1, 2] and entering.seeds == [3, 4]
    assert entering.enter == [f'{small.out}/armies/r1g3.yaml']
    assert len(doctrines.doctrine) == 2
    # a game number no series of the repository has played
    arena_words = commands[5]
    assert arena_words[2:4] == ['--game', '901']
    assert not list((ROOT / 'matches' / 'logs').glob('game_901*'))


def test_the_commands_the_readme_gives_run_as_written(readme):
    tmp, runs = readme
    assert len(runs) == 3
    for words, run in runs:
        assert run.returncode == 0, (words, run.stderr)
    (_, small), (_, entering), (_, doctrines) = runs
    assert 'the small size: 2 runs of 3 generations' in small.stdout
    assert 'Entered   entered-r1g3 won ' in entering.stdout
    assert 'in the round robin of 18\n' in entering.stdout
    assert doctrines.stdout.split() == [
        f'{tmp}/reading/doctrines/r1g3.yaml',
        f'{tmp}/reading/doctrines/r2g3.yaml']
    assert (tmp / 'reading' / 'armies' / 'r1g3.yaml').exists()
    assert depth.load_army(
        tmp / 'entered' / 'armies' / 'entered-r1g3.yaml') == depth.load_army(
        tmp / 'reading' / 'armies' / 'r1g3.yaml')
    assert (tmp / 'reading' / 'doctrines' / 'programs').is_dir()


@pytest.mark.slow
def test_the_readmes_two_armies_are_watched_through_the_roles(readme):
    """The last of its commands hands two doctrines to the arena, which
    plays them and writes its log where a series keeps its own."""
    tmp, _runs = readme
    words = readme_commands()[5]
    logs = ROOT / 'matches' / 'logs'
    assert not list(logs.glob('game_901*')) and not (
        ROOT / 'games' / '_901').exists()
    try:
        run = run_as_written(words, tmp)
        assert run.returncode == 0, run.stderr
        log = (logs / 'game_901.log').read_text(encoding='utf-8')
        assert '=== game 901: p1 r1g3 vs p2 r2g3' in log
        assert 'game over: ' in log
    finally:
        shutil.rmtree(ROOT / 'games' / '_901', ignore_errors=True)
        for left in logs.glob('game_901*'):
            left.unlink()


def test_a_budget_given_to_the_command_is_what_every_army_has(
        tmp_path, capsys):
    out = tmp_path / 'out'
    assert depth.main(['--size', 'small', '--budget', '100', '--seeds', '8',
                       '9', '--workers', '4', '--out', str(out)]) == 0
    printed = capsys.readouterr().out
    assert 'a reading at 100 points a side on the 8 by 8 board' in printed
    assert 'from seeds 8, 9' in printed
    told = yaml.safe_load((out / 'reading.yaml').read_text())
    assert told['budget'] == 100 and told['seeds'] == [8, 9]
    # no army of the bench and no doctrine is within a hundred points, so
    # none takes part, and the reading says so
    assert told['bench']['armies'] == told['bench']['held back'] == []
    assert told['bench']['each'] == []
    assert told['bench']['short of plain play'] is False
    for what in ('the bench', 'held back'):
        assert (f'\n  {what}: none that the game accepts at this budget\n'
                ) in printed
    assert ('Bench     no army of the bench and none held back took part: '
            'there is nothing to set the last band against') in printed
    assert 'short of plain play' not in printed
    assert told['armies'] == 6 and told['fights']['round robin'] == 30
    armies = [depth.load_army(path) for path in sorted(
        (out / 'armies').glob('*.yaml'))]
    assert len(armies) == 6
    for army in armies:
        assert spent(army, 100) and depth.cost(army) > 60


def test_a_reading_names_the_game_as_it_was_before_its_first_fight(
        monkeypatch, capsys):
    """A reading takes most of an hour, and what it measured is the game as
    it was when it began."""
    asked = []
    monkeypatch.setattr(depth, 'commit', lambda: (
        asked.append('the commit') or ('f' * 40, False)))

    def take(*_args, **_kwargs):
        asked.append('the reading')
        raise ValueError('no reading is taken here')
    monkeypatch.setattr(depth, 'take', take)
    assert depth.main(['--size', 'small']) == 2
    assert asked == ['the commit', 'the reading']
    assert 'no reading is taken here' in capsys.readouterr().err


def test_a_reading_is_written_to_a_folder_named_for_what_it_is_of():
    kept = ROOT / 'matches' / 'depth'
    assert depth.folder_of('usual', [1, 2, 3, 4]) == kept / 'usual-1-2-3-4'
    assert depth.folder_of('small', [8, 9], 100) == kept / 'small-8-9-at-100'
    assert depth.folder_of('usual', [1, 2, 3, 4], depth.BUDGET, [
        'lancers']) == kept / 'usual-1-2-3-4-with-lancers'
    assert depth.folder_of('usual', [5, 6], 200, ['a', 'b', 'c']) == (
        kept / 'usual-5-6-at-200-with-a-b-c')
    assert depth.folder_of('usual', [5, 6], 320, list('abcd')) == (
        kept / 'usual-5-6-with-4-entered')


def test_a_reading_with_an_army_entered_is_not_written_over_the_one_without(
        small, monkeypatch, capsys):
    """Unless it is said where, a reading with an army entered has a folder
    of its own: the one the write-up is of is left as it is."""
    written = []
    monkeypatch.setattr(depth, 'take', lambda *_args, **_kwargs: small)
    monkeypatch.setattr(depth, 'write', lambda _reading, _terms, folder: (
        written.append(folder) or folder))
    assert depth.main(['--size', 'small']) == 0
    assert depth.main(['--size', 'small', '--enter', str(LANCERS)]) == 0
    assert depth.main(['--size', 'small', '--enter', str(LANCERS),
                       '--out', 'elsewhere']) == 0
    kept = ROOT / 'matches' / 'depth'
    assert written == [kept / 'small-1-2', kept / 'small-1-2-with-lancers',
                       'elsewhere']
    assert 'Written to' in capsys.readouterr().out


# --------------------------------------------------- the bench that is kept

BENCH = sorted((ROOT / 'matches' / 'bench').glob('*.yaml'))


@pytest.fixture(name='bench', scope='module')
def _bench():
    return {path.stem: depth.load_army(path) for path in BENCH}


def test_the_bench_is_plain_armies_of_cards_the_game_accepts(bench, tmp_path):
    """Five, each one idea a person tries first. Every one is made of cards
    and is accepted at the budget a new two-player game gives a side."""
    assert sorted(bench) == ['fort', 'glass', 'lances', 'pikes', 'turrets']
    game = depth.Cards(tmp_path)
    assert game.budget == BUDGET
    for name, army in bench.items():
        assert game.refusal(army) is None, name
        assert depth.cost(army) <= BUDGET and fits(army), name
        for held in army['types']:
            assert 'program' not in held, (name, held['name'])
            assert isinstance(held['rules'], list), (name, held['name'])


def test_every_army_of_the_bench_loses_to_another_of_it(bench, tmp_path):
    """No army of the bench is the best of it: each loses both fights of a
    pairing to at least one other."""
    game = depth.Cards(tmp_path)
    loses_to = collections.defaultdict(set)
    for one, other in itertools.combinations(sorted(bench), 2):
        winner, agreed = depth.paired(
            game.fight(bench[one], bench[other]),
            game.fight(bench[other], bench[one]))
        if agreed and winner is not None:
            won, lost = (one, other) if winner == depth.FIRST else (other, one)
            loses_to[lost].add(won)
    assert sorted(loses_to) == sorted(bench), dict(loses_to)


# --------------------------------------------- the readings that are kept

WRITE_UP = ROOT / 'matches' / 'RESULTS-DEPTH.md'
# the readings it is of, each kept beside it and named for its seeds
KEPT = {seeds: ROOT / 'matches' / 'depth' / '-'.join(['usual', *map(str, seeds)])
        for seeds in ((1, 2, 3, 4), (5, 6, 7, 8))}
# what a write-up says at its head once the rules it was taken under have
# changed, once the bench it was taken with has, and once the armies held
# back have
SUPERSEDED = 'Taken under superseded rules.'
ANOTHER_BENCH = 'Taken with another bench.'
OTHERS_HELD_BACK = 'Taken with other armies held back.'
# and what it says there where the last band of a reading it is of lost
# more pairings than it won with the bench or with the armies held back
SHORT = 'short of plain play'


def kept(seeds):
    return yaml.safe_load(
        (KEPT[seeds] / 'reading.yaml').read_text(encoding='utf-8'))


def write_up():
    return WRITE_UP.read_text(encoding='utf-8')


@pytest.mark.parametrize('seeds', KEPT)
def test_the_write_up_says_at_its_head_what_it_was_taken_under(seeds):
    """Down to its second heading: the commit, the board, the budget, the
    seeds, the sizes and the bench, as the folders beside it have them."""
    told = kept(seeds)
    title, measured = write_up().split('\n## ')[:2]
    assert title.startswith('# ')
    assert measured.startswith('What was measured')
    assert told['uncommitted'] is False
    assert f"`{told['commit'][:7]}`" in measured
    assert told['board'] == [8, 8] and '8 x 8' in measured
    assert told['budget'] == 320 and '320 points' in measured
    assert tuple(told['seeds']) == seeds
    assert ', '.join(map(str, seeds)) in measured
    assert told['size'] == {'name': 'usual', 'runs': 4, 'generations': 63,
                            'new': 16}
    assert '4 runs of 63 generations of 16 new armies' in measured
    # the row of the table that says how the armies were bred
    assert f"| breeding | breeding {told['breeding']}:" in measured
    assert f"{told['fights']['all']:,}" in measured
    assert f'matches/depth/{KEPT[seeds].name}' in measured
    # the bench and the armies held back that took part, each by name
    assert told['bench']['armies'] == BENCH_NAMES
    assert told['bench']['held back'] == HELD_NAMES
    for name in BENCH_NAMES + HELD_NAMES:
        assert f'`{name}`' in measured, name


def test_the_write_up_says_at_its_head_where_the_champions_are_short():
    """Where the last band of a reading it is of lost more pairings than it
    won with the bench or with the armies held back, the write-up says
    before its first heading that the champions are short of plain play;
    and where neither did, it does not."""
    head = write_up().split('\n## ')[0]
    short = [seeds for seeds in KEPT
             if kept(seeds)['bench']['short of plain play']]
    assert (SHORT in head) is bool(short), short


@pytest.mark.parametrize('seeds', KEPT)
def test_what_the_write_up_says_is_in_the_folder_kept_beside_it(seeds):
    """The figures it gives are the folder's, the folder's are what its
    results come to, and every army it names has its file there."""
    text, told, folder = write_up(), kept(seeds), KEPT[seeds]
    rows = counted_again(folder, told)
    # a hundred champions, the five of the bench and the six held back
    assert len(rows) == 111 * 110 == told['fights']['round robin']
    fair, decided, ladder = told['fair'], told['decided'], told['tiers']
    band = told['bench']['the last band']
    bench, held = (band['against the bench'],
                   band['against the armies held back'])
    assert (band['armies'], bench['pairings'], held['pairings']) == (
        24, 120, 144)
    everyone = told['counters']['all champions']
    last = told['counters']['the last band']
    best = told['best']
    for said in (
            f"{fair['changed with the seat']:,} of {fair['pairings']:,}",
            f"{decided['had a winner']:,} of {decided['fights']:,}",
            f"{ladder['found']} of {ladder['most']}",
            f"{everyone['circular']:,} of {everyone['threes']:,}",
            f"{last['circular']:,} of {last['threes']:,}",
            f"`{best['name']}`",
            f"won {best['won']} and lost {best['lost']}",
            f"won {bench['won']} and lost {bench['lost']} of 120",
            f"won {held['won']} and lost {held['lost']} of 144"):
        assert said in text, said
    # the best all-rounder: its file, and each of its 220 fights
    assert (folder / 'armies' / f"{best['name']}.yaml").exists()
    assert sum(best['name'] in row[:2] for row in rows) == 220
    # every army the write-up names, and every army of the mix
    named = set(re.findall(
        r'`(r[1-4]g[0-9]{2}|(?:bench|held)-[a-z_]+)`', text))
    assert named >= {each['name'] for each in told['mix']['shares']
                     if each['share'] >= 0.02}
    files = {path.stem for path in (folder / 'armies').glob('*.yaml')}
    assert named <= files == {each['name'] for each in told['records']}
    assert len(files) == 111
    # each army of the bench and each held back, as the reading lists it
    for each in told['bench']['each']:
        assert (f"| `{each['name']}` | {each['the last band won']}-"
                f"{each['the last band lost']} |") in text, each['name']


@pytest.mark.parametrize('seeds', KEPT)
def test_the_write_up_is_of_todays_rules_or_says_that_it_is_not(
        seeds, tmp_path):
    """A write-up taken under rules that have since changed says so at its
    head. This one is held to that: every army it kept is asked of the game
    and some of its fights are fought again, and while the armies are
    accepted and the fights end as they did, it need say nothing."""
    if SUPERSEDED in write_up().split('\n## ')[0]:
        return
    since = (f'the rules have changed since {WRITE_UP.name} was taken, and '
             f'it must say so at its head with "{SUPERSEDED}"')
    game = depth.Cards(tmp_path)
    army = {path.stem: depth.load_army(path)
            for path in (KEPT[seeds] / 'armies').glob('*.yaml')}
    for name, held in sorted(army.items()):
        assert game.refusal(held) is None, f'{name} is refused: {since}'
        # an army that was bred has spent what it could; one written by
        # hand need not have
        if re.fullmatch(depth.CHAMPIONS, name):
            assert spent(held), f'{name} has points to spend: {since}'
    for first, second, winner, turn in results_of(KEPT[seeds])[::707]:
        won, on = game.fight(army[first], army[second])
        assert (('' if won is None else (first, second)[won]), on) == (
            winner, int(turn)), (
            f'{first} against {second} no longer ends as it did: {since}')


def changed_since(folder, names, today):
    """The armies a kept reading fought under these names that are not what
    goes by them today: another army, one that is gone, or one that has
    come since."""
    return sorted(
        {name for name in names
         if name not in today or depth.load_army(
             folder / 'armies' / f'{name}.yaml') != today[name]}
        | (set(today) - set(names)))


def test_an_army_of_a_bench_that_has_changed_since_is_found(tmp_path):
    depth.write_army(RAIDERS, tmp_path / 'armies' / 'bench-raiders.yaml', '')
    depth.write_army(GARRISON, tmp_path / 'armies' / 'bench-garrison.yaml',
                     '')
    names = ['bench-garrison', 'bench-raiders']
    today = {'bench-raiders': RAIDERS, 'bench-garrison': GARRISON}
    assert changed_since(tmp_path, names, today) == []
    # the file no longer holds the army that was fought
    first = RAIDERS['types'][0]
    other = with_type(RAIDERS, first['name'], health=first['health'] + 1)
    assert other != RAIDERS
    assert changed_since(tmp_path, names, dict(
        today, **{'bench-raiders': other})) == ['bench-raiders']
    # an army that is gone from the bench, and one that has come to it
    assert changed_since(tmp_path, names, {
        'bench-raiders': RAIDERS}) == ['bench-garrison']
    assert changed_since(tmp_path, names, dict(
        today, **{'bench-new': RAIDERS})) == ['bench-new']


@pytest.mark.parametrize('seeds', KEPT)
def test_the_write_up_is_of_todays_bench_or_says_that_it_is_not(seeds):
    """Each army of the bench and each army held back is kept as it was
    fought. While each is the army that goes by its name today, and no
    other has come or gone, the write-up need say nothing; once one is not,
    it says at its head that it was taken with another bench, or with other
    armies held back."""
    head = write_up().split('\n## ')[0]
    told, folder = kept(seeds), KEPT[seeds]
    for said, names, today in (
            (ANOTHER_BENCH, told['bench']['armies'], depth.the_bench()),
            (OTHERS_HELD_BACK, told['bench']['held back'],
             depth.the_doctrines())):
        since = changed_since(folder, names, dict(today))
        assert (said in head) is bool(since), (
            f'{since} changed since {WRITE_UP.name} was taken, and it must '
            f'say so at its head with "{said}"')


# ------------------------------ the readings the breedings were judged on

JUDGING = ROOT / 'matches' / 'RESULTS-BENCH.md'
JUDGED = ROOT / 'matches' / 'depth' / 'judged'


def judged():
    """What the judging says of each reading it is of: the cells of its row
    in the table that sets them side by side."""
    part = JUDGING.read_text(encoding='utf-8').split(
        '\n## The readings side by side\n')[1].split('\n## ')[0]
    return [[cell.strip() for cell in line.strip().strip('|').split('|')]
            for line in part.splitlines() if re.match(r'\| [1-4] \| ', line)]


def test_every_figure_the_judging_gives_of_a_reading_is_in_its_folder():
    """Each row of its table is a reading kept under `matches/depth/`: the
    figures it gives are that folder's, the folder's are what its results
    come to, and every reading is of the one commit the write-up names."""
    rows = judged()
    folders = [row[-1].strip('`') for row in rows]
    assert len(set(folders)) == len(folders)
    # every reading kept for the judging is in the table
    assert {f'judged/{path.name}' for path in JUDGED.iterdir()} <= set(
        folders)
    commits, read = set(), set()
    for (breeding, seeds, held, bench, tiers, counters, decided, fair,
         fights, _), name in zip(rows, folders):
        folder = ROOT / 'matches' / 'depth' / name
        told = yaml.safe_load(
            (folder / 'reading.yaml').read_text(encoding='utf-8'))
        assert len(counted_again(folder, told)) == 111 * 110
        band = told['bench']['the last band']
        last = told['counters']['the last band']
        assert (breeding, seeds, held, bench, tiers, counters, decided, fair,
                fights) == (
            str(told['breeding']),
            ', '.join(map(str, told['seeds'])),
            '{won}-{lost} of {pairings}'.format(
                **band['against the armies held back']),
            '{won}-{lost} of {pairings}'.format(**band['against the bench']),
            f"{told['tiers']['found']} of {told['tiers']['most']}",
            f"{last['circular']:,} of {last['threes']:,}",
            f"{told['decided']['had a winner']:,} of "
            f"{told['decided']['fights']:,}",
            f"{told['fair']['changed with the seat']:,} of "
            f"{told['fair']['pairings']:,}",
            f"{told['fights']['all']:,}"), name
        assert told['size'] == {'name': 'usual', 'runs': 4,
                                'generations': 63, 'new': 16}
        assert (told['board'], told['budget']) == ([8, 8], 320)
        assert told['bench']['armies'] == BENCH_NAMES
        assert told['bench']['held back'] == HELD_NAMES
        commits.add((told['commit'], told['uncommitted']))
        read.add((told['breeding'], tuple(told['seeds'])))
    # each of the four breedings on both sets of seeds
    assert read >= {(breeding, seeds) for breeding in (1, 2, 3, 4)
                    for seeds in ((1, 2, 3, 4), (5, 6, 7, 8))}
    (commit, uncommitted), = commits
    assert uncommitted is False
    assert f'`{commit[:7]}`' in JUDGING.read_text(encoding='utf-8')


def tables_of(section):
    """The rows of the tables of one section of the judging, as cells,
    less the rows that head them."""
    part = JUDGING.read_text(encoding='utf-8').split(
        f'\n## {section}\n')[1].split('\n## ')[0]
    return [[cell.strip() for cell in line.strip().strip('|').split('|')]
            for line in part.splitlines()
            if line.startswith('| ') and not line.startswith('|---')]


def readings_judged():
    """Each reading the judging is of, by its breeding and its seeds: its
    folder, and what its `reading.yaml` says."""
    found = {}
    for row in judged():
        folder = ROOT / 'matches' / 'depth' / row[-1].strip('`')
        told = yaml.safe_load(
            (folder / 'reading.yaml').read_text(encoding='utf-8'))
        found[told['breeding'], tuple(told['seeds'])] = (folder, told)
    return found


def held_back(told):
    """The pairings a reading's last band won and lost with the armies held
    back."""
    band = told['bench']['the last band']['against the armies held back']
    return band['won'], band['lost']


SETS = ((1, 2, 3, 4), (5, 6, 7, 8))


def test_the_rule_of_the_judging_is_counted_from_its_readings():
    """Whether breeding fights the bench, and which beginning is kept, are
    each what the rule of the design makes of the readings: the figures the
    judging gives for them are the folders', and what it keeps is what
    they come to."""
    read = readings_judged()
    text = JUDGING.read_text(encoding='utf-8')
    # with the bench and without: more pairings won and fewer lost
    rows = {row[0]: row[1:] for row in tables_of(
        'Whether breeding fights the bench') if row[0][0].isdigit()}
    for seeds in SETS:
        assert rows[', '.join(map(str, seeds))] == [
            'won {}, lost {}'.format(*held_back(read[breeding, seeds][1]))
            for breeding in (1, 2, 3, 4)]
        won, lost = held_back(read[1, seeds][1])
        for breeding in (2, 3, 4):
            mine, theirs = held_back(read[breeding, seeds][1])
            assert mine > won and theirs < lost
    assert '**Breeding fights the bench**' in text

    # which beginning: won less lost on each set, and the circular threes
    # of the last band over both
    def margin(breeding, seeds):
        won, lost = held_back(read[breeding, seeds][1])
        return won - lost

    def circular(breeding):
        last = [read[breeding, seeds][1]['counters']['the last band']
                for seeds in SETS]
        return (sum(each['circular'] for each in last),
                sum(each['threes'] for each in last))

    def better(one, other):
        return all(margin(one, seeds) > margin(other, seeds)
                   for seeds in SETS)
    rows = {int(row[1]): row[2:] for row in tables_of(
        'Which beginning is kept') if row[1].isdigit()}
    for breeding in (2, 3, 4):
        part, whole = circular(breeding)
        assert rows[breeding] == [
            f'{margin(breeding, SETS[0]):+d}',
            f'{margin(breeding, SETS[1]):+d}',
            f'{part:,} of {whole:,}: {100 * part / whole:.1f} in 100']
    beginnings = (2, 3, 4)
    over_both = [one for one in beginnings if all(
        better(one, other) for other in beginnings if other != one)]
    bettered_by_none = [one for one in beginnings if not any(
        better(other, one) for other in beginnings)]
    kept = over_both[0] if over_both else max(
        bettered_by_none,
        key=lambda one: circular(one)[0] / circular(one)[1])
    assert (over_both, bettered_by_none, kept) == ([], [2, 4], 4)
    assert f'Breeding {kept} is kept' in text


def test_what_the_judging_says_each_way_bred_is_in_its_folder():
    """The four tables of what was bred: the first champion of each run,
    what the last band fields and the best all-rounder; each run's last
    band against the armies held back; the last band against each army in
    no band, with that army's place; and each band against the armies held
    back."""
    read = readings_judged()
    rows = tables_of('What each way bred')
    label = {seeds: f'{seeds[0]} to {seeds[-1]}' for seeds in SETS}
    counted = {}
    for (breeding, seeds), (folder, told) in read.items():
        army = {path.stem: depth.load_army(path)
                for path in (folder / 'armies').glob('*.yaml')}
        fights = {(first, second): winner
                  for first, second, winner, _ in results_of(folder)}

        def won(one, other):
            winners = {fights[one, other], fights[other, one]} - {''}
            return len(winners) == 1 and winners.pop() == one
        last = [held['name'] for held in told['records']
                if held['band'] == len(told['tiers']['bands'])]
        assert len(last) == 24
        firsts = []
        for run in range(1, 5):
            same = [name for name in BENCH_NAMES
                    if army[name] == army[f'r{run}g01']]
            firsts.append(f"`{same[0].split('-', 1)[1]}`" if same
                          else 'fresh')
        on_a_wall = walls = fighters = hunters = 0
        for name in last:
            types = {design['name']: design for design in army[name]['types']}
            for kind, unit, *_ in army[name]['units']:
                design = types[kind]
                wall = design['energy'] == 0
                walls += wall
                on_a_wall += wall and unit == army[name]['flag']
                if not wall and design['attack'] and design.get('compute'):
                    fighters += 1
                    hunters += kind.startswith('Hunter')
        best = told['best']
        counted['bred', breeding, label[seeds]] = [
            ', '.join(firsts), str(on_a_wall), f'{walls / len(last):.1f}',
            str(100 * hunters // fighters),
            f"`{best['name']}`, {best['won']}-{best['lost']}"]
        counted['runs', breeding, label[seeds]] = [
            '{}-{}'.format(
                sum(won(name, other) for name in mine for other in HELD_NAMES),
                sum(won(other, name) for name in mine for other in HELD_NAMES))
            for mine in ([name for name in last
                          if name.startswith(f'r{run}g')]
                         for run in range(1, 5))]
        for each in told['bench']['each']:
            counted[each['name'], f'{breeding}, seeds {seeds[0]}-{seeds[-1]}'] = (
                f"{each['the last band won']}-{each['the last band lost']}, "
                f"{depth._place(each['place'])}")
        cells = []
        for number in range(1, len(told['tiers']['bands']) + 1):
            band = [held['name'] for held in told['records']
                    if held['band'] == number]
            mine = sum(won(name, other)
                       for name in band for other in HELD_NAMES)
            theirs = sum(won(other, name)
                         for name in band for other in HELD_NAMES)
            cells.append(
                f'{mine}-{theirs}, {round(100 * mine / (mine + theirs))}')
        counted['bands', breeding, label[seeds]] = cells
    bred = {(int(row[0]), row[1]): row[2:] for row in rows
            if row[0].isdigit() and len(row) == 7}
    runs = {(int(row[0]), row[1]): row[2:] for row in rows
            if row[0].isdigit() and len(row) == 6}
    bands = {(int(row[0]), row[1]): row[2:] for row in rows
             if row[0].isdigit() and len(row) == 8}
    assert len(bred) == len(runs) == len(bands) == len(read) == 8
    for (breeding, seeds), cells in bred.items():
        assert cells == counted['bred', breeding, seeds], (breeding, seeds)
    for (breeding, seeds), cells in runs.items():
        assert cells == counted['runs', breeding, seeds], (breeding, seeds)
    for (breeding, seeds), cells in bands.items():
        assert cells == counted['bands', breeding, seeds], (breeding, seeds)
    head = next(row for row in rows if row[0] == 'Army')
    armies = [row for row in rows if row[0].startswith('`')]
    assert [row[0].strip('`') for row in armies] == BENCH_NAMES + HELD_NAMES
    assert len(head) == 9
    for row in armies:
        for column, cell in zip(head[1:], row[1:]):
            assert cell == counted[row[0].strip('`'), column], (row[0], column)


# ------------------------------------------ what the coverage says of it

def test_every_test_the_coverage_names_for_the_meter_is_one_there_is():
    """`SPEC_COVERAGE.md` names the tests that hold each requirement of
    `depth-meter`. Each is a test of this file, and no requirement is left
    without one."""
    text = (ROOT / 'SPEC_COVERAGE.md').read_text(encoding='utf-8')
    part = text.split('## How deep the game is, is measured')[1].split(
        '\n## ')[0]
    rows = [line for line in part.splitlines()
            if line.startswith('| `depth-meter` — ')]
    assert len(rows) == 18
    with open(__file__, encoding='utf-8') as file:
        here = set(re.findall(r'^def (test_[a-z0-9_]+)\(', file.read(), re.M))
    for row in rows:
        named = re.findall(r'`(test_[a-z0-9_]+)`', row)
        assert named, row
        assert set(named) <= here, sorted(set(named) - here)
