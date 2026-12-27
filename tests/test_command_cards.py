"""The cards by which one unit commands others: `command-cards`.

What each says and refuses, what one run of a soldier does with an order, and
what a formation does over turns when somebody in it gives them. Which of them
a campaign has is `test_campaign_service.py`'s to say.
"""

import hashlib
import itertools

import pytest

from board_game_concept.domain import program
from board_game_concept.domain import rule_program as rules_of
from board_game_concept.domain.army_map import ArmyMap
from board_game_concept.domain.board import Board
from board_game_concept.domain.compiler import compile
from board_game_concept.domain.player import Player
from board_game_concept.domain.rule_program import EVERYONE, Field, RuleError
from board_game_concept.domain.unit import UnitType

DESIGN = {'attack': 5, 'health': 8, 'energy': 30, 'compute': 10}
ALWAYS = {'id': 'always'}
HOLD = {'when': ALWAYS, 'do': {'id': 'hold'}}
OBEY = {'when': ALWAYS, 'do': {'id': 'obey'}}
REPORT = {'when': ALWAYS, 'do': {'id': 'report'}}
NORTH, EAST, SOUTH, WEST = (program.DIRECTIONS[way] for way in
                            ('north', 'east', 'south', 'west'))


def order(squad, what, place=None, when=ALWAYS):
    do = {'id': 'order', 'squad': squad, 'value': what}
    if place is not None:
        do['place'] = place
    return {'when': when, 'do': do}


def formed_up(squad):
    return {'id': 'formed_up', 'squad': squad}


# --- what is refused, and how a card reads


@pytest.mark.parametrize('made, said', [
    (order('Lance', 'flag'),
     'always, order the Lance squad to take their flag'),
    (order(EVERYONE, 'line', 5),
     'always, order everyone to form a line on row 5'),
    (order('Lance', 'guard', when=formed_up('Runner')),
     'when the Runner squad has formed up, order the Lance squad to guard my '
     'flag'),
    ({'when': {'id': 'turn', 'value': 8}, 'do': {'id': 'obey'}},
     'when it is turn 8 or later, do as I was told'),
    (REPORT, 'always, report to headquarters')])
def test_a_command_card_reads_as_a_sentence(made, said):
    assert rules_of.sentence(rules_of.normalise([made])[0]) == said


@pytest.mark.parametrize('made, said', [
    ({'when': ALWAYS, 'do': {'id': 'order', 'value': 'flag'}},
     'needs a squad'),
    (order('Lance', 'dance'), 'an order is one of'),
    (order('Lance', 'line'), 'number from 1 to 10'),
    (order('Lance', 'line', 11), 'number from 1 to 10'),
    (order('Lance', 'hold', 3), 'names no place'),
    ({'when': ALWAYS, 'do': {'id': 'hold', 'squad': 'Lance'}},
     'is about no squad'),
    (dict(HOLD, when=formed_up(EVERYONE)), 'asked of one squad')])
def test_a_card_that_makes_no_sense_is_refused(made, said):
    with pytest.raises(RuleError, match=said):
        rules_of.normalise([made])


@pytest.mark.parametrize('level, made, said', [
    (1, order('Lance', 'guard'), 'level 2 of Command unlocks it'),
    (2, order('Lance', 'line', 5), 'level 3 of Command unlocks it'),
    (2, dict(HOLD, when=formed_up('Lance')), 'level 4 of Command unlocks it'),
    (0, OBEY, 'level 1 of Command unlocks it')])
def test_a_card_too_soon_is_refused(level, made, said):
    step = rules_of.LAST_STEP + level
    with pytest.raises(RuleError, match=said):
        rules_of.normalise([made], rules_of.unlocked_by(step))
    rules_of.normalise([made], rules_of.unlocked_by(step + 3))


def test_no_step_of_workshop_unlocks_a_command_card():
    unlocked = rules_of.unlocked_by(rules_of.LAST_STEP)
    assert not unlocked & {entry.id for entry in rules_of.COMMAND}
    assert not [each for each in unlocked if each.startswith('order')]


# --- the C: what was made before is as it was, and what is new compiles


# the C of every doctrine and of every card of Workshop alone, as it was before
# there were command cards
BEFORE = '51a76a34d523c22bc4bd174f28bbcbe9c442bd89ea19400fc066accae5479f24'


def workshops_programs():
    for _name, _says, listed in rules_of.DOCTRINES:
        yield list(listed)
    for entry in rules_of.VOCABULARY:
        part = {'id': entry.id}
        if entry.argument:
            part['value'] = (rules_of.SIGNALS[0]
                             if entry.argument.kind == rules_of.SIGNAL
                             else entry.argument.high)
        yield [dict(HOLD, when=part) if entry.kind == rules_of.CONDITION
               else {'when': ALWAYS, 'do': part}]


def test_a_program_with_no_command_card_is_the_c_it_was():
    field = Field({'Post': 1, 'Lance': 2}, 'Lance', ('post1',))
    texts = []
    for listed in workshops_programs():
        texts.append(rules_of.generate(DESIGN, listed).source)
        assert rules_of.generate(DESIGN, listed, field).source == texts[-1]
    assert hashlib.sha256(
        '\0'.join(texts).encode()).hexdigest() == BEFORE


FIELDS = [rules_of.NOBODY, Field({'Lance': 1}, 'Lance', ()),
          Field({'Post': 2, 'Lance': 1}, 'Post', ('post1', 'post2'))]


@pytest.mark.parametrize('field', FIELDS)
def test_every_command_card_compiles(field):
    whens = [ALWAYS, {'id': 'turn', 'value': 100}, formed_up('Lance'),
             {'id': 'heard', 'value': 'alarm'}]
    dos = [{'id': 'obey'}, {'id': 'report'}] + [
        order(squad, each.id, each.place and each.place[1])['do']
        for squad in ('Lance', EVERYONE, 'Gone')
        for each in rules_of.ORDERS.values()]
    for when, do in itertools.product(whens, dos):
        compile(rules_of.generate(
            DESIGN, [{'when': when, 'do': do}], field).source)


# --- one run of a soldier


LANCE = Field({'Lance': 1, 'Post': 2}, 'Lance', ('post1',))


def think(listed, inbox, at=(3, 6), friends=None, field=LANCE, memory=None,
          number=0, energy=30, turn=5):
    """One run, as the seat at the bottom, whose first row is 7."""
    snapshot = program.Snapshot(
        turn, 8, 8, 2, dict(friends or {}, me=at), {1: (3, 0), 2: (0, 7)},
        ArmyMap(), edge=7)
    result = program.run(
        compile(rules_of.generate(DESIGN, listed, field).source).program,
        snapshot, {'x': at[0], 'y': at[1], 'health': 8, 'energy': energy,
                   'flag': False, 'number': number},
        None, {} if memory is None else memory, inbox, 10, energy, 0)
    assert result.halted is None
    return result


def told(what, place=0, squad=1):
    return 0, squad * 16 + rules_of.ORDERS[what].number, place


@pytest.mark.parametrize('inbox, at, orders', [
    ([told('flag')], (3, 6), NORTH),
    ([told('hold')], (3, 6), 'hold'),
    ([told('guard')], (3, 7), WEST), ([told('guard')], (1, 7), 'hold'),
    # row 4 of this seat is 4 squares up the board from the edge below it
    ([told('line', 4)], (3, 6), NORTH), ([told('line', 4)], (3, 4), 'hold'),
    ([told('line', 1)], (3, 6), SOUTH)])
def test_an_order_is_carried_out(inbox, at, orders):
    assert think([OBEY], inbox, at).order == orders


def test_with_no_order_the_next_card_is_tried():
    assert think([OBEY], []).order is None
    assert think([OBEY, HOLD], []).order == 'hold'
    # one meant for another squad is no order of mine
    assert think([OBEY], [told('flag', squad=2)]).order is None


def test_an_order_stands_until_another_comes_and_the_last_wins():
    memory = {}
    assert think([OBEY], [told('flag')], memory=memory).order == NORTH
    assert think([OBEY], [], memory=memory).order == NORTH
    assert think([OBEY], [told('flag'), told('hold')],
                 memory=memory).order == 'hold'


def test_a_card_above_settles_the_turn_first():
    tired = {'when': {'id': 'energy_below', 'value': 'step_and_strike'},
             'do': {'id': 'sleep', 'value': 1}}
    memory = {}
    slept = think([tired, OBEY], [told('flag')], energy=2, memory=memory)
    assert (slept.order, slept.sleep) == (None, 1)
    # and what it was told while it was tired is not lost
    assert think([tired, OBEY], [], memory=memory).order == NORTH


def test_it_never_steps_onto_its_own():
    around = {'a': (3, 5), 'b': (2, 6), 'c': (4, 6), 'd': (3, 7)}
    for what, place in (('flag', 0), ('line', 4), ('guard', 0)):
        assert think([OBEY], [told(what, place)],
                     friends=around).order is None
    # to a line it steps aside, half of them one way and half the other
    ahead = {'a': (3, 5)}
    assert {think([OBEY], [told('line', 4)], friends=ahead,
                  number=number).order for number in (0, 1)} == {EAST, WEST}


def test_a_signal_and_an_order_are_not_taken_for_each_other():
    listed = [{'when': {'id': 'heard', 'value': 'alarm'},
               'do': {'id': 'sleep', 'value': 2}}, OBEY]
    assert think(listed, [told('flag')]).order == NORTH
    assert think([OBEY], [(1, 0, 0)]).order is None
    memory = {}
    assert think(listed, [(1, 0, 0), told('flag')], memory=memory).sleep == 2
    assert think(listed, [], memory=memory).order == NORTH


def test_a_report_says_who_it_is_from_and_whether_it_is_in_place():
    away = think([REPORT, HOLD], [told('line', 4)])
    there = think([REPORT, HOLD], [told('line', 4)], at=(3, 4))
    assert [list(each) for each in (away.said + there.said)] == [
        ['post1', 0, 31, 1], ['post1', 0, 31, 101]]
    assert think([REPORT, HOLD], [], field=LANCE._replace(askers=())
                 ).said == []


HEADQUARTERS = LANCE._replace(mine='Post')
PLAN = [order('Lance', 'flag', when=formed_up('Lance')),
        order('Lance', 'line', 5), HOLD]


def given(result):
    """The orders a run gave, as squads and what they were told."""
    return [(b // 16, b % 16, place) for _to, _a, b, place in result.said]


def test_a_plan_of_two_stages_is_remembered():
    memory = {}
    away, there = (0, 16 + rules_of.REPORT, 1), (0, 16 + rules_of.REPORT, 101)

    def turn(number, inbox):
        return given(think(PLAN, inbox, field=HEADQUARTERS, memory=memory,
                           turn=number))
    assert turn(1, []) == [(1, 4, 5)]
    assert turn(2, [away, there]) == [(1, 4, 5)]
    assert turn(3, [there, there]) == [(1, 1, 0)]
    # sent on from the line, none of them is in place and they still go on
    assert turn(4, [away, away]) == [(1, 1, 0)]
    assert turn(5, []) == [(1, 1, 0)]


def test_two_squads_are_ordered_in_one_turn_and_each_once():
    listed = [order('Lance', 'flag'), order('Post', 'guard'),
              order(EVERYONE, 'hold'), order('Gone', 'flag'), HOLD]
    result = think(listed, [], field=HEADQUARTERS)
    assert given(result) == [(1, 1, 0), (2, 3, 0)]
    assert result.order == 'hold'


# --- a formation over turns


def a_board(types, units, turns, enemies=()):
    """Units of the player at the bottom, whose first carries the flag, played
    for some turns. `types` is each type's rules by its name."""
    board, us, them = Board(8, 8), Player(2), Player(1)
    keep = UnitType('Keep', 'K', 1, 10, 5, 0)
    stands = [{'type': kind, 'name': name} for kind, name, _x, _y in units]
    made = {name: UnitType(
        name, name[0], *(DESIGN[stat] for stat in
                         ('attack', 'health', 'energy', 'compute')),
        rules_of.generate(DESIGN, listed, rules_of.field_of(
            {each: each for each in types}, stands, types, name)).source)
        for name, listed in types.items()}
    board.add(them, 7, 0, 'keep1', keep)
    board.findUnit('keep1', them).flag = True
    for kind, name, x, y in units:
        board.add(us, x, y, name, made[kind])
    board.findUnit(units[0][1], us).flag = True
    board.commit(turn=0)
    for turn in range(1, turns + 1):
        board.commit(turn=turn)
        assert not [each for each in board.traces if each.get('halted')]
    return {name: (board.findUnit(name, us).x, board.findUnit(name, us).y)
            for _kind, name, _x, _y in units}


def test_only_the_squad_that_was_ordered_goes():
    at = a_board({'Post': [order('Lance', 'line', 5), HOLD],
                  'Lance': [OBEY, HOLD], 'Runner': [OBEY, HOLD]},
                 [('Post', 'post1', 3, 7), ('Lance', 'lance1', 1, 6),
                  ('Lance', 'lance2', 2, 6), ('Runner', 'runner1', 5, 6)], 5)
    assert at == {'post1': (3, 7), 'lance1': (1, 3), 'lance2': (2, 3),
                  'runner1': (5, 6)}


def test_two_in_one_column_both_come_to_stand_on_the_row():
    at = a_board({'Post': [order('Lance', 'line', 4), HOLD],
                  'Lance': [OBEY, HOLD]},
                 [('Post', 'post1', 3, 7), ('Lance', 'lance1', 1, 5),
                  ('Lance', 'lance2', 1, 6), ('Lance', 'lance3', 1, 7)], 12)
    assert {at[name][1] for name in ('lance1', 'lance2', 'lance3')} == {4}


def test_two_headquarters_each_have_their_own_squad():
    at = a_board({'Post': [order('Lance', 'line', 5), HOLD],
                  'Tower': [order('Runner', 'line', 3), HOLD],
                  'Lance': [OBEY, HOLD], 'Runner': [OBEY, HOLD]},
                 [('Post', 'post1', 3, 7), ('Tower', 'tower1', 4, 7),
                  ('Lance', 'lance1', 1, 6), ('Runner', 'runner1', 5, 6)], 6)
    assert (at['lance1'], at['runner1']) == ((1, 3), (5, 5))


@pytest.mark.parametrize('first, last, row', [
    ('post1', 'tower1', 5), ('tower1', 'post1', 3)])
def test_of_two_orders_on_one_turn_the_later_name_is_obeyed(first, last, row):
    """The names are given to the two headquarters either way about."""
    at = a_board({'Post': [order('Lance', 'line', 5), HOLD],
                  'Tower': [order('Lance', 'line', 3), HOLD],
                  'Lance': [OBEY, HOLD]},
                 [('Post', first, 3, 7), ('Tower', last, 4, 7),
                  ('Lance', 'lance1', 1, 6)], 8)
    assert at['lance1'] == (1, row)
