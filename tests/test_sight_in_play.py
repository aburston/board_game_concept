"""Sight where it meets the rest of the game: what a rule list becomes on a
sentry, what the words and cards that read the map answer for an enemy that
was only seen, what both stores keep, and what a seat is told.

The board's own part of `unit-sight` is held in `test_unit_sight.py`.
"""

import copy
import json
import os
import re
import sqlite3

import pytest
import yaml

from board_game_concept import Game
from board_game_concept.domain import UnitType, rule_program
from board_game_concept.domain.army_map import ArmyMap
from board_game_concept.domain.compiler import compile
from board_game_concept.domain.program import (
    MAP_EMPTY, MAP_ENEMY, Snapshot, run)
from board_game_concept.domain.rule_program import (
    ACTED_ON, EVERYONE, Field, NOT_REACHED, PASSED_ON, PASSED_OVER, UNMOVED)
from board_game_concept.service import campaign as service
from board_game_concept.service import commands, games, turn_feed
from board_game_concept.service.commands import AddType, AddUnit
from board_game_concept.service.errors import GameError
from board_game_concept.service.turn import contacts_on, state_record
from board_game_concept.storage.serialise import (
    restore_draft, serialise_draft)

from c_programs import HOLD, program
from game_harness import DEFAULT_BACKEND, GameHarness
from test_campaign_service import a_new_campaign
from test_think_phase import setup, unit

NORTH, EAST, SOUTH, WEST = 1, 2, 3, 4
THEIRS, MINE = service.OPPONENT_SEAT, service.PLAYER_SEAT
BACKENDS = ('yaml', 'sqlite')


def rule(when, do, when_value=None, do_value=None):
    made = {'when': {'id': when}, 'do': {'id': do}}
    if when_value is not None:
        made['when']['value'] = when_value
    if do_value is not None:
        made['do']['value'] = do_value
    return made


def order(squad, what, place=None):
    do = {'id': 'order', 'squad': squad, 'value': what}
    if place is not None:
        do['place'] = place
    return {'when': {'id': 'always'}, 'do': do}


# a sentry, and the same type with no sight, which moves
SENTRY = {'name': 'Sentry', 'symbol': 's', 'attack': 1, 'health': 5,
          'energy': 5, 'compute': 11, 'sight': 2}
MOVER = {key: value for key, value in SENTRY.items() if key != 'sight'}
# two squads, for the cards that name one
FIELD = Field({'Lance': 1, 'Sentry': 2}, 'Sentry', ())


def think(listed, design, field=rule_program.NOBODY, at=(3, 6), known=None,
          friends=None, inbox=None, memory=None, flag=(0, 7), turn=5):
    """One run of a rule list for a unit of this design, as the seat at the
    bottom of the board, whose enemy's edge is row 0."""
    generated = rule_program.generate(design, listed, field)
    snapshot = Snapshot(turn, 8, 8, 2, dict(friends or {}, me=at),
                        {1: (3, 0), 2: flag}, known or ArmyMap(), edge=7)
    result = run(compile(generated.source).program, snapshot,
                 {'x': at[0], 'y': at[1], 'health': design['health'],
                  'energy': 30, 'flag': False, 'number': 0},
                 None, {} if memory is None else memory,
                 [] if inbox is None else inbox, design['compute'], 30, 0)
    assert result.halted is None
    return result, rule_program.statuses(
        generated.lines, generated.end, sorted(result.ran), result.halted)


# ------------------------------------------- a step on a sentry passes on

STEP_THEN_HOLD = [rule('always', 'forward'), rule('always', 'hold')]


def test_a_sentrys_step_passes_on_and_the_rule_below_settles_the_turn():
    result, read = think(STEP_THEN_HOLD, SENTRY)
    assert result.order == 'hold'
    assert read == [PASSED_ON, ACTED_ON]


def test_the_same_list_on_a_type_with_no_sight_steps():
    result, read = think(STEP_THEN_HOLD, MOVER)
    assert result.order == NORTH
    assert read == [ACTED_ON, NOT_REACHED]


@pytest.mark.parametrize('move', sorted(rule_program.MOVES))
def test_every_action_that_steps_passes_on_on_a_sentry(move):
    known = ArmyMap()
    known.enemies[(3, 3)] = (4, -1, -1)
    result, read = think([rule('always', move), rule('always', 'hold')],
                         SENTRY, known=known)
    assert result.order == 'hold' and read == [PASSED_ON, ACTED_ON]
    # and the same action is a step on the type that moves
    moved, _read = think([rule('always', move), rule('always', 'hold')],
                         MOVER, known=known)
    assert moved.order in (NORTH, EAST, SOUTH, WEST)


def test_the_moves_are_every_action_that_steps_and_no_other():
    stepping = {entry.id for entry in rule_program.EVERY
                if entry.kind == rule_program.ACTION
                and (entry.words.startswith('step ')
                     or entry.words.startswith('explore'))}
    assert rule_program.MOVES == stepping
    assert len(rule_program.MOVES) == 18


def test_a_sentry_with_nothing_but_steps_gives_no_order():
    result, read = think([rule('always', 'forward'),
                          rule('always', 'to_enemy_flag')], SENTRY)
    assert result.order is None
    assert read == [PASSED_ON, PASSED_ON]


def test_an_order_is_not_a_step_and_a_sentry_gives_it():
    listed = [order(EVERYONE, 'flag'), rule('always', 'forward'),
              rule('always', 'hold')]
    result, read = think(listed, SENTRY, FIELD)
    assert sorted(tuple(each[1:]) for each in result.said) == [
        (0, 1 * 16 + 1, 0), (0, 2 * 16 + 1, 0)]
    assert result.order == 'hold'
    assert read == [PASSED_ON, PASSED_ON, ACTED_ON]
    assert rule_program.warnings(
        listed, {'Lance': [[rule('always', 'obey')]], 'Sentry': [listed]},
        SENTRY) == [{'rule': 1, 'kind': UNMOVED, 'above': None}]


def test_a_sentry_does_as_it_was_told_only_where_that_is_to_hold():
    listed = [rule('always', 'obey'), rule('always', 'sleep', do_value=2)]

    def told(what, place=0):
        return (0, 2 * 16 + rule_program.ORDERS[what].number, place)

    # told to hold, it holds; told to take the flag, which is a walk away,
    # it takes no step and its next rule is tried
    held, read = think(listed, SENTRY, FIELD, inbox=[told('hold')])
    assert held.order == 'hold' and read == [ACTED_ON, NOT_REACHED]
    sent, read = think(listed, SENTRY, FIELD, inbox=[told('flag')])
    assert sent.order is None and sent.sleep == 2
    assert read == [PASSED_ON, ACTED_ON]
    # a line on the row it stands on is where it is: it holds there
    in_line, _read = think(listed, SENTRY, FIELD, inbox=[told('line', 2)])
    assert in_line.order == 'hold'
    # and the type that moves walks
    moved, _read = think(listed, MOVER, FIELD, inbox=[told('flag')])
    assert moved.order == NORTH


def test_a_sentry_is_written_no_helper_of_a_step():
    source = rule_program.generate(SENTRY, STEP_THEN_HOLD).source
    assert 'void unmoved(void) { }' in source
    assert 'fight_step' not in source and 'move(' not in source
    plain = rule_program.generate(MOVER, STEP_THEN_HOLD).source
    assert 'unmoved' not in plain and 'fight_step' in plain


@pytest.mark.parametrize('design', [
    MOVER, dict(MOVER, sight=0), dict(SENTRY, attack=0),
    dict(SENTRY, compute=0, energy=5)])
def test_a_type_that_is_no_sentry_becomes_the_c_it_became(design):
    """A type with no sight, a scout that sees and a turret that sees: each
    is written as the same type with no word of sight is."""
    listed = [rule('energy_below', 'sleep', 3, 1), rule('always', 'obey'),
              rule('always', 'to_enemy'), rule('always', 'hold')]
    bare = {key: value for key, value in design.items() if key != 'sight'}
    assert (rule_program.generate(design, listed, FIELD)
            == rule_program.generate(bare, listed, FIELD))
    if design['compute']:
        assert (rule_program.price(design, listed, FIELD)
                == rule_program.price(bare, listed, FIELD))
    assert rule_program.warnings(listed, {}, design) == []


def test_a_step_costs_a_sentry_what_doing_nothing_costs():
    sentry = rule_program.price(SENTRY, STEP_THEN_HOLD)
    mover = rule_program.price(MOVER, STEP_THEN_HOLD)
    assert sentry['rules'][0]['act'] < mover['rules'][0]['act']
    assert sentry['most'] < mover['most']
    assert sentry['rules'][1] == mover['rules'][1]


def test_a_rule_whose_action_steps_is_said_never_to_act_on_a_sentry():
    listed = [rule('always', 'forward'), rule('energy_below', 'back', 3),
              order(EVERYONE, 'flag'), rule('always', 'hold')]
    squads = {'Lance': [[rule('always', 'obey')]], 'Sentry': [listed]}
    assert rule_program.warnings(listed, squads, SENTRY) == [
        {'rule': 0, 'kind': UNMOVED, 'above': None},
        {'rule': 1, 'kind': UNMOVED, 'above': None}]
    # nothing is said of the same list on a type that moves, or where the
    # caller names no type
    assert rule_program.warnings(listed, squads, MOVER) == []
    assert rule_program.warnings(listed, squads) == []


def test_nothing_is_said_of_any_list_the_game_ships():
    """No shipped solution, given unit or stock doctrine has a rule that
    never acts for being a step on a sentry: none of them sees."""
    lists = [(dict(SENTRY, sight=0), list(listed))
             for _name, _says, listed in rule_program.DOCTRINES]
    for level in service.levels():
        for held in service.reference_setup(level)['types']:
            if 'rules' in held:
                assert 'sight' not in held
                lists.append((held, held['rules']))
    assert len(lists) > 60
    for design, listed in lists:
        assert not [warned for warned in rule_program.warnings(
            listed, {}, design) if warned['kind'] == UNMOVED]


# -------------------------------------------------- what reads the map

def a_map(seen=(), met=()):
    """A map holding enemies that were seen and never met, and ones met."""
    known = ArmyMap()
    for square in seen:
        known.enemies[square] = (4, -1, -1)
    for square in met:
        known.enemies[square] = (4, 2, 6)
    return known


@pytest.mark.parametrize('kind', ['seen', 'met'])
def test_an_enemy_within_so_many_squares_may_be_one_that_was_seen(kind):
    known = a_map(**{kind: [(3, 4)]})
    listed = [rule('enemy_within', 'hold', 2), rule('always', 'sleep',
                                                    do_value=1)]
    near, _read = think(listed, MOVER, known=known)
    assert near.order == 'hold'
    far, _read = think(listed, MOVER, known=known, at=(3, 7))
    assert far.order is None and far.sleep == 1
    none, _read = think(listed, MOVER)
    assert none.order is None and none.sleep == 1


@pytest.mark.parametrize('kind', ['seen', 'met'])
def test_the_enemy_near_my_flag_may_be_one_that_was_seen(kind):
    listed = [rule('flag_threatened', 'hold', 2),
              rule('always', 'sleep', do_value=1)]
    near, _read = think(listed, MOVER, known=a_map(**{kind: [(1, 6)]}))
    assert near.order == 'hold'
    far, _read = think(listed, MOVER, known=a_map(**{kind: [(3, 5)]}))
    assert far.order is None and far.sleep == 1


@pytest.mark.parametrize('kind', ['seen', 'met'])
def test_a_step_towards_and_away_from_the_nearest_enemy_seen(kind):
    known = a_map(**{kind: [(3, 3)]})
    towards, _read = think([rule('always', 'to_enemy')], MOVER, known=known)
    assert towards.order == NORTH
    away, _read = think([rule('always', 'from_enemy')], MOVER, known=known)
    assert away.order == SOUTH
    # with nothing known there is no nearest enemy, and either passes on
    nowhere, read = think([rule('always', 'to_enemy'),
                           rule('always', 'from_enemy')], MOVER)
    assert nowhere.order is None and read == [PASSED_ON, PASSED_ON]


@pytest.mark.parametrize('kind', ['seen', 'met'])
def test_the_order_to_meet_the_nearest_leads_to_one_that_was_seen(kind):
    lance = dict(MOVER, name='Lance')
    field = Field({'Lance': 1, 'Sentry': 2}, 'Lance', ())
    told = [(0, 1 * 16 + rule_program.ORDERS['meet'].number, 0)]
    obeys = [rule('always', 'obey'), rule('always', 'hold')]
    sent, _read = think(obeys, lance, field, inbox=list(told),
                        known=a_map(**{kind: [(6, 6)]}))
    assert sent.order == EAST
    # with no enemy known the order leads nowhere, and it holds
    idle, read = think(obeys, lance, field, inbox=list(told))
    assert idle.order == 'hold' and read == [PASSED_ON, ACTED_ON]


def test_no_word_and_no_card_was_added_for_reading_what_is_seen():
    assert len(rule_program.VOCABULARY) == 34
    assert len(rule_program.COMMAND) == 9
    assert len(rule_program.ORDERS) == 7


# -------------------------------------------------------------- the alarm

ALARM = [{'when': {'id': 'flag_threatened', 'value': 2},
          'do': {'id': 'order', 'squad': EVERYONE, 'value': 'meet'}},
         rule('always', 'hold')]
MEET = rule_program.ORDERS['meet'].number


def alarm_given(sight):
    """The turns on which a headquarters with the card of Command 7 first
    gives the order to meet the nearest enemy, as an enemy that has met
    nothing walks up to it, stands beside it and then steps onto it."""
    design = {'name': 'Post', 'symbol': 'P', 'attack': 1, 'health': 5,
              'energy': 5, 'compute': 11}
    if sight:
        design['sight'] = sight
    field = Field({'Lance': 1, 'Post': 2}, 'Post', ())
    post = UnitType('Post', 'P', 1, 5, 5, 11,
                    rule_program.generate(design, ALARM, field).source,
                    sight=sight)
    # down column 4 to the post's own row, and then onto the post
    raider = UnitType('Raider', 'r', 1, 9, 30, 5, program(
        'if (pos().y > 0) move(NORTH);\n'
        'else if (turn() == 6) move(WEST);\n'
        'else hold();'))
    board, players = setup((1, [(post, [('post1', 3, 0)])]),
                           (2, [(raider, [('r1', 4, 4)])]))
    given, where = [], []
    for turn in range(1, 10):
        board.commit(turn=turn)
        said = unit(board, players, 1, 'post1').trace['said']
        if any(what % 16 == MEET for _to, _signal, what, _place in said):
            given.append(turn)
        raider_now = unit(board, players, 2, 'r1')
        where.append((raider_now.x, raider_now.y))
    # it ends turn 3 two steps from the post, having met nothing, and steps
    # onto it on turn 6
    assert where[:6] == [(4, 3), (4, 2), (4, 1), (4, 0), (4, 0), (4, 0)]
    return given


def test_a_headquarters_that_sees_gives_the_alarm_before_the_first_blow():
    assert alarm_given(2)[0] == 4


def test_the_same_headquarters_with_no_sight_gives_it_only_after_a_meeting():
    assert alarm_given(0)[0] == 7


def test_the_alarm_is_given_for_as_long_as_the_enemy_is_near():
    assert alarm_given(2) == [4, 5, 6, 7, 8, 9]


# ----------------------------------------------------- a type is made

def test_a_command_that_names_no_sight_makes_a_type_with_none():
    made = AddType(name='Scout', symbol='s', attack=0, health=4, energy=6,
                   compute=2)
    assert made.sight == 0
    record = commands.as_record(made)
    # and is recorded as it was before there was sight
    assert sorted(record) == ['attack', 'compute', 'energy', 'health',
                              'kind', 'name', 'program', 'sprite', 'symbol']
    assert commands.from_record(record).sight == 0


def test_a_command_carries_its_sight_and_a_draft_keeps_it():
    made = AddType(name='Scout', symbol='s', attack=0, health=4, energy=6,
                   compute=2, sight=2)
    assert commands.as_record(made)['sight'] == 2
    draft = serialise_draft([made], 3)
    again = restore_draft(json.loads(json.dumps(draft)), 3)
    assert [each.sight for each in again] == [2]
    plain = serialise_draft([AddType(name='Scout', symbol='s', attack=0,
                                     health=4, energy=6, compute=2)], 3)
    assert 'sight' not in json.dumps(plain)
    assert [each.sight for each in restore_draft(plain, 3)] == [0]


# up its column to the far edge, and there it stays
TO_THE_EDGE = program('if (pos().y > 0) move(NORTH); else hold();')

SCOUT = ('Scout', 's', 0, 4, 6, 2, HOLD)
POST = ('Post', 'p', 0, 1, 0, 0, None)
KEEP = ('Keep', 'k', 2, 10, 5, 0, None)
RAIDER = ('Raider', 'r', 1, 9, 30, 5, TO_THE_EDGE)


def a_game(tmp_path, mine, theirs, backend=None, budget=None, name='sight'):
    """A game of two seats, each fielding these `(type, units)` pairs."""
    harness = GameHarness(tmp_path, name, backend=backend)
    harness.create(8, 8, [1, 2], budget=budget, default_army=False)
    for number, fielded in ((1, mine), (2, theirs)):
        harness.deploy(number, [spec for spec, _units in fielded],
                       [(spec[0], unit_name, x, y)
                        for spec, units in fielded
                        for unit_name, x, y in units])
    return harness


def test_a_type_made_by_a_command_sees_and_one_given_none_does_not(tmp_path):
    harness = a_game(tmp_path,
                     [(SCOUT + (2,), [('s1', 3, 0)]),
                      (('Plain', 'x') + SCOUT[2:], [('x1', 4, 0)])],
                     [(KEEP, [('k1', 3, 7)])])
    types = harness.session(1).getPlayers()[1]['types']
    assert types['Scout']['sight'] == 2
    assert types['Scout']['obj'].type_sight == 2
    assert 'sight' not in types['Plain']
    assert types['Plain']['obj'].type_sight == 0


def test_a_deployment_over_budget_by_its_sight_alone_is_refused(tmp_path):
    harness = GameHarness(tmp_path, 'budget')
    harness.create(8, 8, [1, 2], budget=20, default_army=False)
    client = harness.session(1)
    for name, sight in (('Plain', None), ('Sees', 2)):
        games.define_type(client, AddType(
            name=name, symbol=name[0], attack=0, health=4, energy=6,
            compute=2, program=HOLD, sight=sight))
    # defining it is free, and the type with no sight is deployed
    games.deploy_unit(client, AddUnit(type_name='Plain', name='p1', x=0, y=0))
    games.perform(client, commands.RemoveUnit(name='p1'))
    with pytest.raises(GameError, match='deploying a Sees costs 24 points, '
                                        'and only 20 of player 1'):
        games.deploy_unit(client, AddUnit(type_name='Sees', name='s1',
                                          x=0, y=0))


def test_a_refused_sight_is_refused_in_the_games_own_words(tmp_path):
    harness = GameHarness(tmp_path, 'refused')
    harness.create(8, 8, [1, 2], default_army=False)
    client = harness.session(1)
    with pytest.raises(GameError, match='error adding unit type: sight '
                                        'must be a value from 0 to 3'):
        games.define_type(client, AddType(
            name='Scout', symbol='s', attack=0, health=4, energy=6,
            compute=2, sight=4))


def test_setting_a_program_keeps_a_types_sight(tmp_path):
    harness = GameHarness(tmp_path, 'program')
    harness.create(8, 8, [1, 2], default_army=False)
    client = harness.session(1)
    games.define_type(client, AddType(
        name='Scout', symbol='s', attack=0, health=4, energy=6, compute=2,
        sight=3))
    games.set_program(client, commands.SetProgram(type_name='Scout',
                                                  program=HOLD))
    record = client.getPlayers()[1]['types']['Scout']
    assert record['sight'] == 3 and record['obj'].type_sight == 3
    assert record['obj'].program is not None


def _a_player_file(tmp_path, post):
    """A player file the administrator loads: a Cross, and three watch
    posts written as this says."""
    def line(index, type_name, name, symbol, attack, health, energy, x):
        return (f'  - {{ id: {index}, player: 1, type: "{type_name}", '
                f'name: "{name}", symbol: "{symbol}", attack: "{attack}", '
                f'health: "{health}", energy: "{energy}", x: {x}, y: 0, '
                f'state: 0, direction: 0, destroyed: False, '
                f'on_board: True }}\n')
    written = tmp_path / 'player.yaml'
    written.write_text(
        "number: 1\n"
        "budget: 50\n"
        "types:\n"
        f"  Post: {post}\n"
        "  Cross: {attack: '1', energy: '10', health: '10', name: Cross,"
        " symbol: X}\n"
        "units:\n"
        + line(0, 'Cross', 'alpha', 'X', 1, 10, 10, 0)
        + ''.join(line(index, 'Post', f'post{index}', 'P', 0, 1, 0,
                       2 * index) for index in (1, 2, 3)),
        encoding='utf-8')
    return str(written)


def _loaded(tmp_path, post, backend):
    harness = GameHarness(tmp_path, 'loaded', backend=backend)
    server = harness.session(0)
    games.set_board_size(server, commands.SetBoard(size_x=10, size_y=10))
    games.load_player(server, commands.LoadPlayer(
        path=_a_player_file(tmp_path, post)))
    assert server.serverSave()
    harness.resolve()
    return harness


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_player_file_makes_a_type_with_the_sight_it_names(
        tmp_path, backend):
    harness = _loaded(
        tmp_path, "{attack: '0', energy: '0', health: '1', name: Post, "
                  "symbol: P, sight: '2'}", backend)
    # a Cross is 21 and a watch post that sees two steps 13: the budget of
    # 50 buys two of them, and the third is refused for its sight alone
    assert sorted(harness.units()) == ['alpha', 'post1', 'post2']
    assert [refused['reason'] for refused in harness.rejections(1)] == [
        "deploying a Post costs 13 points, and only 3 of player 1's "
        "50-point budget are left"]
    standing = {each.name: each for each in harness.session(0).getBoard(
        ).units}
    assert [standing[name].type_sight
            for name in ('alpha', 'post1', 'post2')] == [0, 2, 2]
    types = harness.repository().read_player(1)['types']
    assert int(types['Post']['sight']) == 2 and 'sight' not in types['Cross']


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_player_file_that_names_no_sight_makes_a_type_with_none(
        tmp_path, backend):
    harness = _loaded(
        tmp_path, "{attack: '0', energy: '0', health: '1', name: Post, "
                  "symbol: P}", backend)
    # the same file, and every post is bought: each costs 1
    assert sorted(harness.units()) == ['alpha', 'post1', 'post2', 'post3']
    assert harness.rejections(1) == []
    assert all(each.type_sight == 0
               for each in harness.session(0).getBoard().units)
    assert all('sight' not in held for held in harness.repository(
        ).read_player(1)['types'].values())


# -------------------------------------------------------- both stores

def _watched(tmp_path, backend, sight=2, name='watched'):
    """A game in which a watch post sees a raider that walks up a column
    beside it and never meets anything, played to its end."""
    harness = a_game(
        tmp_path,
        [(('Flag', 'f', 1, 4, 10, 5, HOLD), [('flag1', 0, 0)]),
         (POST + ((sight,) if sight else ()), [('post1', 3, 1)])],
        [(RAIDER, [('r1', 4, 7)])], backend=backend, name=name)
    harness.play()
    return harness


def _turns(harness):
    repository = harness.repository()
    return {turn: repository.read_turn(turn)
            for turn in repository.turn_numbers()}


def test_a_game_with_a_type_that_sees_reads_the_same_from_either_store(
        tmp_path):
    games_of = {backend: _watched(tmp_path / backend, backend)
                for backend in BACKENDS}
    turns = {backend: _turns(game) for backend, game in games_of.items()}
    assert len(turns['yaml']) > 5
    assert turns['yaml'] == turns['sqlite']
    # and it is a game in which something was seen and nothing was met
    last = turns['yaml'][max(turns['yaml'])]
    assert [enemy[3:] for enemy in last['maps']['1']['enemies']] == [[-1, -1]]
    assert last['contacts'] == {}


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_type_that_sees_is_saved_and_loaded_with_its_sight(
        tmp_path, backend):
    harness = _watched(tmp_path, backend)
    repository = harness.repository()
    assert repository.read_player(1)['types']['Post']['sight'] == 2
    assert 'sight' not in repository.read_player(1)['types']['Flag']
    assert 'sight' not in repository.read_player(2)['types']['Raider']
    session = harness.session(0)
    post = next(each for each in session.getBoard().units
                if each.name == 'post1')
    assert post.type_sight == 2 and post.cost == 13
    stored = [each for each in repository.read_units()
              if each['name'] == 'post1']
    assert [each['type_sight'] for each in stored] == [2]
    assert all('type_sight' not in each
               for each in repository.read_units()
               if each['name'] != 'post1')
    # its units see as they did: the map is what the last turn left
    last = max(repository.turn_numbers())
    assert (session.getBoard().maps[1].record()
            == repository.read_turn(last)['maps']['1'])


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_game_goes_on_seeing_after_it_is_loaded(tmp_path, backend):
    """Resolved a turn at a time, each from the store, a game comes to what
    it comes to resolved in one go."""
    whole = _watched(tmp_path / 'whole', backend)
    stepped = a_game(
        tmp_path / 'stepped',
        [(('Flag', 'f', 1, 4, 10, 5, HOLD), [('flag1', 0, 0)]),
         (POST + (2,), [('post1', 3, 1)])],
        [(RAIDER, [('r1', 4, 7)])], backend=backend, name='watched')
    for _turn in range(6):
        stepped.resolve()
    ours, theirs = _turns(stepped), _turns(whole)
    assert len(ours) == 7
    for turn, record in ours.items():
        for part in ('units', 'maps', 'traces', 'contacts', 'events'):
            assert record[part] == theirs[turn][part], (turn, part)


def _without_sight_yaml(root):
    """The files of a YAML game that say anything of a sight: a key of that
    name, which a program's own `struct sighting` is not."""
    found = []
    for folder, _dirs, names in os.walk(root):
        for name in names:
            with open(os.path.join(folder, name), encoding='utf-8') as file:
                if re.search(r'\bsight"?:|type_sight|\bmet"?:|unmoved',
                             file.read()):
                    found.append(name)
    return found


def _strip_sqlite(root):
    """Make a database what the schema before sight would have written."""
    path = os.path.join(root, 'game.sqlite3')
    connection = sqlite3.connect(path)
    for table, column in (('unit_types', 'sight'), ('known_types', 'sight'),
                          ('units', 'type_sight'), ('orders', 'type_sight')):
        connection.execute(f'ALTER TABLE {table} DROP COLUMN {column}')
    connection.commit()
    connection.close()


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_game_stored_before_there_was_sight_opens_and_reads_as_it_did(
        tmp_path, backend):
    harness = _watched(tmp_path, backend, sight=0)
    before = _turns(harness)
    root = os.path.join(str(tmp_path), 'games', '_watched')
    if backend == 'yaml':
        # nothing of sight is written where nothing sees, so these are the
        # files a game had before there was any
        assert _without_sight_yaml(root) == []
    else:
        _strip_sqlite(root)
    session = harness.session(0)
    assert all(each.type_sight == 0 for each in session.getBoard().units)
    assert all('sight' not in held
               for number in (1, 2)
               for held in harness.repository().read_player(
                   number)['types'].values())
    assert _turns(harness) == before
    for record in before.values():
        assert all('type_sight' not in each for each in record['units'])
        assert all(sorted(army) == ['enemies', 'visited']
                   for army in record['maps'].values())
        assert all('unmoved' not in trace for trace in record['traces'])


@pytest.mark.parametrize('backend', BACKENDS)
def test_an_older_game_in_setup_goes_on_and_may_be_given_sight(
        tmp_path, backend):
    """A game begun before there was sight, one seat committed and the other
    with a type drafted, is opened as it was left, and goes on with a type
    that sees."""
    harness = GameHarness(tmp_path, 'older', backend=backend)
    harness.create(8, 8, [1, 2], default_army=False)
    harness.deploy(2, [KEEP], [('Keep', 'k1', 3, 7)])
    games.perform(harness.session(1), AddType(
        name='Flag', symbol='f', attack=1, health=4, energy=10, compute=5,
        program=HOLD))
    root = os.path.join(str(tmp_path), 'games', '_older')
    if backend == 'yaml':
        assert _without_sight_yaml(root) == []
    else:
        _strip_sqlite(root)
    client = harness.session(1)
    assert client.dropped == []
    assert client.getPlayers()[1]['types']['Flag']['obj'].type_sight == 0
    games.perform(client, AddType(
        name='Post', symbol='p', attack=0, health=1, energy=0, compute=0,
        sight=2))
    # the draft holds the sight, for the session that opens it next
    client = harness.session(1)
    assert client.dropped == []
    assert client.getPlayers()[1]['types']['Post']['obj'].type_sight == 2
    for type_name, name, x, y in (('Flag', 'flag1', 0, 0),
                                  ('Post', 'post1', 3, 1)):
        games.perform(client, AddUnit(type_name=type_name, name=name,
                                      x=x, y=y))
    games.perform(client, commands.SetFlag(unit='flag1'))
    assert client.clientSave()
    harness.resolve()
    harness.resolve()
    repository = harness.repository()
    assert repository.read_player(1)['types']['Post']['sight'] == 2
    assert 'sight' not in repository.read_player(2)['types']['Keep']
    # and the post sees: the squares about it are known to be empty
    seen = {(x, y) for x, y, _turn in repository.read_turn(1)['maps']['1'][
        'visited']}
    assert {(3, 3), (1, 1), (5, 1), (2, 0), (4, 2)} <= seen


# up its column and onto the square the flag stands on
TO_THE_FLAG = program('if (pos().y > 1) move(NORTH); else hold();')


def test_a_met_design_is_kept_with_its_sight_in_either_store(tmp_path):
    kept = {}
    for backend in BACKENDS:
        harness = a_game(
            tmp_path / backend,
            [(('Flag', 'f', 1, 9, 10, 5, HOLD), [('flag1', 4, 1)]),
             (POST + (3,), [('post1', 0, 0)])],
            [(('Raider', 'r', 0, 9, 30, 5, TO_THE_FLAG, 1), [('r1', 4, 7)])],
            backend=backend, name='met')
        harness.play()
        repository = harness.repository()
        kept[backend] = (repository.read_known_types(1),
                         repository.read_known_types(2))
        mine, theirs = kept[backend]
        # the raider, a scout that sees, was met by the flag: its sight is
        # disclosed with its attack, health and energy, and nothing of how it
        # thinks
        assert [(each['name'], each['attack'], each['health'], each['energy'],
                 each['sight']) for each in mine] == [('Raider', 0, 9, 30, 1)]
        assert not {'compute', 'program', 'machine'} & set(mine[0])
        # the flag has no sight, and is remembered with none; the watch post
        # was never met, and is told of nowhere
        assert [each['name'] for each in theirs] == ['Flag']
        assert 'sight' not in theirs[0]
    assert kept['yaml'] == kept['sqlite']


def test_the_client_lists_a_design_it_met_with_its_sight(tmp_path, capsys):
    """`show designs` and `show types`, as a player's client and an
    observer's draw them: a design that was met is listed with how far it
    sees and a cost that counts it, and a type never met is not listed."""
    from board_game_concept.cli import render   # pylint: disable=import-outside-toplevel
    from board_game_concept.cli.backend import LocalSession   # pylint: disable=import-outside-toplevel
    harness = a_game(
        tmp_path,
        [(('Flag', 'f', 1, 9, 10, 5, HOLD), [('flag1', 4, 1)]),
         (POST + (3,), [('post1', 0, 0)])],
        [(('Raider', 'r', 0, 9, 30, 5, TO_THE_FLAG, 1), [('r1', 4, 7)])],
        name='listed')
    harness.play()

    def shown(number, subject, draw):
        session = LocalSession(harness.repository(), number)
        session.load()
        draw(session.getView(subject))
        lines = capsys.readouterr().out.splitlines()
        head = lines[0].split()
        return [dict(zip(head, line.split())) for line in lines[1:]]

    # the seat that met the raider is told how far it sees, and its cost
    # counts the 4 points of it with its attack, health and energy
    met, = shown(1, 'designs', render.print_designs)
    assert (met['NAME'], met['SIGHT'], met['COST']) == ('Raider', '1', '43')
    assert 'COMPUTE' not in met and 'PROGRAM' not in met
    # the raider's seat met the flag and never the watch post
    theirs = shown(2, 'designs', render.print_designs)
    assert [(each['NAME'], each['SIGHT']) for each in theirs] == [
        ('Flag', '0')]
    # a seat's own types are listed with their sight and what they cost
    own = {each['NAME']: each for each in shown(
        1, 'types', render.print_types) if each['PLAYER'] == '1'}
    assert (own['Post']['SIGHT'], own['Flag']['SIGHT']) == ('3', '0')
    assert int(own['Post']['COST']) == service.cost_of(
        {'attack': 0, 'health': 1, 'energy': 0, 'compute': 0, 'sight': 3})
    # and one that sees everything is shown every design with its sight
    every = {(each['PLAYER'], each['NAME']): each['SIGHT'] for each in shown(
        0, 'designs', render.print_designs)}
    assert every['1', 'Post'] == '3' and every['2', 'Raider'] == '1'
    assert every['1', 'Flag'] == '0'


# ---------------------------------------------- a sighting is not a contact

def test_nothing_that_is_seen_is_told_to_either_seat(tmp_path):
    harness = _watched(tmp_path, None)
    repository = harness.repository()
    turns = _turns(harness)
    del turns[0]        # setup: nothing is on the board yet
    seen_on = [turn for turn, record in turns.items()
               if record['maps']['1']['enemies']]
    assert len(seen_on) > 3
    for turn in seen_on:
        record = turns[turn]
        # the army's map holds an enemy of unknown design, and that is all
        assert [enemy[3:] for enemy in record['maps']['1']['enemies']
                ] == [[-1, -1]]
        assert record['contacts'] == {}
        assert 'met' not in record['maps']['1']
        # the one that is seen learns nothing of who saw it
        assert record['maps']['2']['enemies'] == []
    # no unit and no type of the other seat is listed for either
    own = {1: {'flag1', 'post1'}, 2: {'r1'}}
    for number in (1, 2):
        assert {each['name'] for each in repository.read_view(number)
                } == own[number]
        assert repository.read_known_types(number) == []
        told = repository.read_events(number)
        assert told and all(turn_feed.names_in(entry) <= own[number]
                            for entry in told)


def test_a_sighting_is_in_no_units_contacts():
    post = UnitType('Post', 'p', 0, 1, 0, 0, sight=3)
    runner = UnitType('Runner', 'n', 2, 6, 20, 5, HOLD)
    board, players = setup((1, [(post, [('p1', 3, 3)])]),
                           (2, [(runner, [('n1', 3, 5)])]))
    for turn in range(1, 4):
        board.commit(turn=turn)
        assert contacts_on(board) == {}
    assert board.maps[1].at(3, 5) == (MAP_ENEMY, 3, -1, -1)


# ------------------------------------------- a still game still repeats

def _still(tmp_path, sight, name):
    """A game in which nothing moves and nothing thinks: a turret that
    carries a flag on each side, and with them a watch post two steps from
    theirs - one that sees, one with no sight, or none at all."""
    post = [] if sight is None else [
        (POST + ((sight,) if sight else ()), [('post1', 3, 3)])]
    harness = a_game(
        tmp_path,
        [(('Turret', 't', 3, 6, 6, 0, None), [('t1', 0, 0)])] + post,
        [(('Turret', 't', 3, 6, 6, 0, None), [('t2', 3, 5)])], name=name)
    harness.play()
    return harness.repository().read_progress()['outcome']


def test_a_still_game_with_a_watch_post_ends_when_it_would_with_none(
        tmp_path):
    watched = _still(tmp_path, 2, 'watched')
    blind = _still(tmp_path, 0, 'blind')
    bare = _still(tmp_path, None, 'bare')
    assert watched == blind == bare
    assert bare['reason'] == 'repeated' and not bare['decided']
    assert bare['turn'] == 2 and bare['since'] == 1


# up its column to the far edge, where a turn of it costs 5 ticks: the meter
# of a unit with compute 1 holds 100, and comes round every 20 turns, and
# the game with it
WALKS_AND_STOPS = program('if (pos().y > 0) move(NORTH);')


@pytest.mark.parametrize('sight', [1, 2, 3])
def test_a_game_that_moves_and_then_stands_still_ends_as_it_would_blind(
        tmp_path, sight):
    """A raider walks up its column past a watch post and stops at the far
    edge, in its sight. From there nothing changes but the turn the post
    last saw it on, and the game is ended as having been here before on the
    turn the same game with a post that sees nothing is."""
    ended = []
    for seen, name in ((sight, 'watched'), (0, 'blind')):
        harness = a_game(
            tmp_path,
            [(('Turret', 't', 3, 6, 6, 0, None), [('t1', 0, 0)]),
             (POST + ((seen,) if seen else ()), [('post1', 3, 0)])],
            [(('Raider', 'r', 1, 9, 30, 1, WALKS_AND_STOPS),
              [('r1', 4, 7)])], name=name)
        harness.play()
        ended.append(harness.repository().read_progress()['outcome'])
    assert ended[0] == ended[1]
    assert ended[0]['reason'] == 'repeated' and ended[0]['turn'] < 40


def test_the_stamps_of_what_is_watched_are_no_part_of_the_state(tmp_path):
    harness = a_game(
        tmp_path,
        [(('Turret', 't', 3, 6, 6, 0, None), [('t1', 0, 0)]),
         (POST + (2,), [('post1', 3, 3)])],
        [(('Turret', 't', 3, 6, 6, 0, None), [('t2', 3, 5)])])
    harness.resolve()
    first = state_record(harness.session(0))
    harness.resolve()
    second = state_record(harness.session(0))
    assert first == second
    # the enemy that is watched is in it, without the turn it was seen on,
    # and the squares seen empty are not
    assert first['maps']['1'] == {'visited': [],
                                  'enemies': [[3, 5, None, -1, -1]]}
    # and what the map itself holds has moved on with the turn
    held = harness.session(0).getBoard().maps[1]
    assert held.at(3, 5) == (MAP_ENEMY, 2, -1, -1)
    assert held.at(3, 4) == (MAP_EMPTY, 2, -1, -1)


def test_an_enemy_out_of_sight_keeps_its_turn_in_the_state(tmp_path):
    """What is remembered and no longer watched is stamped as it was, as an
    enemy that was met is: a program can tell how old it is."""
    known = ArmyMap()
    known.enemies[(7, 7)] = (1, -1, -1)
    harness = a_game(
        tmp_path,
        [(('Turret', 't', 3, 6, 6, 0, None), [('t1', 0, 0)]),
         (POST + (2,), [('post1', 3, 3)])],
        [(('Turret', 't', 3, 6, 6, 0, None), [('t2', 3, 5)])])
    harness.resolve()
    session = harness.session(0)
    session.getBoard().maps[1].enemies[(7, 7)] = (1, -1, -1)
    assert [7, 7, 1, -1, -1] in state_record(session)['maps']['1']['enemies']


# ------------------------------------------------- an army written down

SEES = {'types': [
    {'name': 'Post', 'symbol': 'P', 'attack': 1, 'health': 5, 'energy': 5,
     'compute': 11, 'sight': 2, 'rules': ALARM},
    {'name': 'Lance', 'symbol': '!', 'attack': 5, 'health': 8, 'energy': 14,
     'compute': 8, 'rules': [rule('always', 'obey'), rule('always', 'hold')]},
    {'name': 'Watch', 'symbol': 'w', 'attack': 0, 'health': 1, 'energy': 0,
     'compute': 0, 'sight': 1, 'rules': []}],
    'units': [['Post', 'post1', 3, 0], ['Lance', 'lance1', 2, 1],
              ['Lance', 'lance2', 4, 1], ['Watch', 'watch1', 3, 2]],
    'flag': 'post1'}
RAIDERS = {'types': [
    {'name': 'Post', 'symbol': 'P', 'attack': 1, 'health': 5, 'energy': 5,
     'compute': 1, 'rules': [rule('always', 'hold')]},
    {'name': 'Hunter', 'symbol': 'h', 'attack': 5, 'health': 8, 'energy': 14,
     'compute': 7, 'rules': rule_program.doctrine('hunter')}],
    'units': [['Post', 'post1', 3, 0], ['Hunter', 'hunter1', 2, 3],
              ['Hunter', 'hunter2', 4, 3]],
    'flag': 'post1'}


def test_an_army_written_with_sight_is_fielded_with_it():
    fielded = service.army_setup(SEES, MINE)
    assert [held.get('sight') for held in fielded['types']] == [2, None, 1]
    # the headquarters is a sentry: its cards are written for one
    assert 'unmoved' not in fielded['types'][0]['program']
    stepping = copy.deepcopy(SEES)
    stepping['types'][0]['rules'] = [rule('always', 'forward')] + ALARM
    assert 'unmoved();' in service.army_setup(
        stepping, MINE)['types'][0]['program']


def test_an_army_written_with_sight_costs_what_its_types_cost():
    assert [service.cost_of(held) for held in SEES['types']] == [
        22 + 12, 35, 1 + 4]
    assert service.cost_of(RAIDERS['types'][1]) == 34


def test_an_army_that_sees_is_fought_and_refused_by_the_game(tmp_path):
    measuring = a_new_campaign(tmp_path)
    assert measuring.refusal(SEES) is None
    fought = measuring.duel({THEIRS: RAIDERS, MINE: SEES})
    assert fought['turn'] > 3
    again = measuring.duel({THEIRS: RAIDERS, MINE: SEES})
    assert again == fought
    # a sight no type may have is refused in the game's own words
    bad = copy.deepcopy(SEES)
    bad['types'][2]['sight'] = 4
    assert measuring.refusal(bad) == (
        'error adding unit type: sight must be a value from 0 to 3')
    bad['types'][2]['sight'] = 'far'
    assert measuring.refusal(bad) == 'sight must be a number'
    # and an army over its budget by its sight alone
    dear = copy.deepcopy(SEES)
    dear['types'][2]['sight'] = 3
    assert measuring.refusal(SEES, 109) is None
    assert 'budget' in measuring.refusal(dear, 109)


def test_a_types_cards_are_priced_for_the_sentry_it_is():
    steps = [rule('always', 'forward'), rule('always', 'hold')]
    design = {'attack': 1, 'health': 5, 'energy': 5, 'compute': 11}
    moves = service.priced(design, steps)
    stays = service.priced(dict(design, sight=1), steps)
    assert stays['most'] < moves['most']
    assert service.priced(dict(design, sight=0), steps) == moves


def test_an_opposing_type_in_a_levels_file_may_be_given_a_sight():
    doctrine = {'rebuild': True, 'flag': 'keep1',
                'types': [{'name': 'Keep', 'symbol': 'K', 'attack': 1,
                           'health': 9, 'energy': 5, 'compute': 0,
                           'sight': 2},
                          {'name': 'Wall', 'symbol': 'W', 'attack': 0,
                           'health': 10, 'energy': 0}],
                'units': [['Keep', 'keep1', 3, 0], ['Wall', 'wall1', 3, 1]]}
    fielded = service.doctrine_setup(doctrine, None, THEIRS)
    assert [held.get('sight') for held in fielded['types']] == [2, None]


def test_no_opposing_type_of_a_shipped_level_has_a_sight():
    for level in service.levels():
        fielded = service.doctrine_setup(level.opponent, level.base, THEIRS)
        assert all('sight' not in held for held in fielded['types']), (
            level.key)
