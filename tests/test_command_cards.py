"""The cards by which one unit commands others: `command-cards`.

What each says and refuses, what one run of a soldier does with an order, and
what a formation does over turns when somebody in it gives them. Which of them
a campaign has is `test_campaign_service.py`'s to say.
"""

import hashlib
import itertools
import random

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
    (order('Lance', 'line'), 'number from 1 to 16'),
    (order('Lance', 'line', 17), 'number from 1 to 16'),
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


# the C of every doctrine and of every card of Workshop alone, which the
# command cards are to leave as it is
BEFORE = '95fabfc4c4866be4264c175e3de30599e587236777fba0b5dafb0cb5b918044b'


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
             {'id': 'fewer_left', 'squad': 'Lance', 'value': 16},
             {'id': 'flag_threatened', 'value': 20}, {'id': 'no_orders'},
             {'id': 'silence', 'value': 100},
             {'id': 'heard', 'value': 'alarm'}]
    dos = [{'id': 'obey'}, {'id': 'report'}] + [
        order(squad, each.id, {0: None, 1: 8, 2: [8, 8]}[len(each.place)])['do']
        for squad in ('Lance', EVERYONE, 'Gone')
        for each in rules_of.ORDERS.values()]
    for when, do in itertools.product(whens, dos):
        compile(rules_of.generate(
            DESIGN, [{'when': when, 'do': do}], field).source)


# --- one run of a soldier


LANCE = Field({'Lance': 1, 'Post': 2}, 'Lance', ('post1',))


def think(listed, inbox, at=(3, 6), friends=None, field=LANCE, memory=None,
          number=0, energy=30, turn=5, known=None):
    """One run, as the seat at the bottom, whose first row is 7."""
    snapshot = program.Snapshot(
        turn, 8, 8, 2, dict(friends or {}, me=at), {1: (3, 0), 2: (0, 7)},
        known or ArmyMap(), edge=7)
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
        ['post1', 0, 1001, 1], ['post1', 0, 1001, 101]]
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
    away, there = (0, rules_of.REPORT + 1, 1), (0, rules_of.REPORT + 1, 101)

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


# --- the cards of levels five to eight


@pytest.mark.parametrize('made, said', [
    (order('Lance', 'goto', [3, 5]),
     'always, order the Lance squad to go to column 3, row 5'),
    (order(EVERYONE, 'back', when={
        'id': 'fewer_left', 'squad': 'Lance', 'value': 3}),
     'when the Lance squad has fewer than 3 left, order everyone to fall '
     'back'),
    (order('Lance', 'meet', when={'id': 'flag_threatened', 'value': 3}),
     'when the nearest enemy is within 3 squares of my flag, order the Lance '
     'squad to meet the nearest enemy'),
    (dict(HOLD, when={'id': 'silence', 'value': 4}),
     'when I have heard no order for 4 turns, hold'),
    (dict(HOLD, when={'id': 'no_orders'}), 'when I have no orders, hold')])
def test_a_later_card_reads_as_a_sentence(made, said):
    assert rules_of.sentence(rules_of.normalise([made])[0]) == said


@pytest.mark.parametrize('place', [None, 3, [3], [3, 17], [17, 3], [0, 3],
                                   [1, 2, 3]])
def test_a_square_is_a_column_and_a_row(place):
    with pytest.raises(RuleError, match='a column and a row, each from 1'):
        rules_of.normalise([order('Lance', 'goto', place)])


@pytest.mark.parametrize('inbox, at, orders', [
    # column 1 is the leftmost, and row 2 the second from my own edge
    ([told('goto', rules_of.ACROSS + 2)], (3, 5), WEST),
    ([told('goto', rules_of.ACROSS + 2)], (1, 6), 'hold'),
    ([told('back', 1)], (3, 4), SOUTH), ([told('back', 1)], (3, 6), 'hold'),
    ([told('meet')], (3, 6), None)])
def test_a_later_order_is_carried_out(inbox, at, orders):
    assert think([OBEY], inbox, at).order == orders


def test_an_order_can_name_any_square_of_the_board():
    for column, row in ((16, 16), (1, 16), (16, 1), (9, 15)):
        [made] = rules_of.normalise([order('Lance', 'goto', [column, row])])
        assert made['do']['place'] == [column, row]
        source = rules_of.generate(DESIGN, [made], LANCE).source
        place = column * rules_of.ACROSS + row
        assert str(place) in source
        assert rules_of.message(told('goto', place), {'Lance': 1}) == (
            'Lance', 'goto', [column, row])
    with pytest.raises(RuleError, match='from 1 to 16'):
        rules_of.normalise([order('Lance', 'line', 17)])


@pytest.mark.parametrize('seat, start, corner', [
    (1, (12, 1), (15, 15)), (2, (12, 14), (15, 0))])
def test_the_far_corner_is_walked_to_from_either_seat(seat, start, corner):
    """Column 16, row 16: the last column of the enemy's own edge."""
    lance = UnitType('Lance', '!', 5, 8, 100, 10, rules_of.generate(
        DESIGN, [OBEY, HOLD], LANCE).source)
    board = Board(16, 16)
    players = {number: Player(number) for number in (1, 2)}
    board.add(players[seat], *start, 'lance1', lance)
    other = UnitType('Post', 'P', 0, 8, 0)
    board.add(players[3 - seat], 0, 15 if seat == 1 else 0, 'post1', other)
    board.settle()
    [walker] = board.getUnitByName('lance1')
    walker.inbox.append(told('goto', 16 * rules_of.ACROSS + 16))
    for _turn in range(40):
        board.commit()
    assert abs(walker.x - corner[0]) + abs(walker.y - corner[1]) <= 1


def report(number, inplace=False):
    return [(0, rules_of.REPORT + 1, 101 if inplace else 1)] * number


def test_how_many_are_left_is_asked_of_two_turns():
    listed = [dict(HOLD, when={'id': 'fewer_left', 'squad': 'Lance',
                               'value': 3})]
    memory = {}

    def short(number, reports):
        return think(listed, report(reports), field=HEADQUARTERS,
                     memory=memory, turn=number).order == 'hold'
    # nobody has reported yet, then three do; one rests a turn; two are left
    assert [short(turn, many) for turn, many in enumerate(
        [0, 0, 3, 2, 3, 2, 2, 0], 1)] == [
        False, False, False, False, False, False, True, True]


def test_silence_is_counted_from_the_turn_an_order_was_given():
    silent = [dict(HOLD, when={'id': 'silence', 'value': 4})]
    lost = [dict(HOLD, when={'id': 'no_orders'})]
    memory = {}
    # given on turn 10 and heard on 11
    think(silent, [told('flag')], memory=memory, turn=11)
    assert [think(silent, [], memory=memory, turn=turn).order
            for turn in (12, 13, 14, 15)] == [None, None, 'hold', 'hold']
    assert think(lost, [told('flag')]).order is None
    assert think(lost, []).order == 'hold'


@pytest.mark.parametrize('enemy, threatened', [
    ((2, 7), True), ((0, 4), True), ((0, 3), False), (None, False)])
def test_the_flag_is_threatened_by_the_nearest_enemy(enemy, threatened):
    known = ArmyMap()
    if enemy:
        known.enemies[enemy] = (1, 3, 6)
    listed = [dict(HOLD, when={'id': 'flag_threatened', 'value': 3})]
    # the flag stands on (0, 7)
    assert (think(listed, [], known=known).order == 'hold') == threatened


def test_a_second_in_command_takes_over():
    """The headquarters gives one order and no other; four turns after it, the
    second speaks for itself."""
    second = [order('Lance', 'line', 5, when={'id': 'silence', 'value': 4}),
              HOLD]
    types = {'Post': [order('Lance', 'line', 3, when={
        'id': 'number_of_type', 'value': 1}), {
            'when': ALWAYS, 'do': {'id': 'sleep_long'}}],
             'Second': second, 'Lance': [OBEY, HOLD]}
    units = [('Post', 'post1', 3, 7), ('Second', 'second1', 4, 7),
             ('Lance', 'lance1', 1, 6)]
    assert a_board(types, units, 4)['lance1'] == (1, 5)
    assert a_board(types, units, 9)['lance1'] == (1, 3)


def test_the_most_compute_is_twenty():
    assert program.cap(20) == 2000
    UnitType('Mind', 'M', 1, 5, 5, 20)
    with pytest.raises(AssertionError, match='from 0 to 20'):
        UnitType('Mind', 'M', 1, 5, 5, 21)


# --- what thinking costs


def full_headquarters():
    """Sixteen cards over three squads, with every question a headquarters may
    ask."""
    squads = ['Lance', 'Runner', 'Post']
    listed = []
    for squad in squads:
        listed += [
            order(squad, 'flag', when=formed_up(squad)),
            order(squad, 'back', when={
                'id': 'fewer_left', 'squad': squad, 'value': 2}),
            order(squad, 'line', 4)]
    return listed + [
        order('Lance', 'meet', when={'id': 'flag_threatened', 'value': 3}),
        order(EVERYONE, 'guard', when={'id': 'silence', 'value': 4}),
        order(EVERYONE, 'goto', [3, 4], when={'id': 'no_orders'}),
        order(EVERYONE, 'hold', when={'id': 'turn', 'value': 60}),
        REPORT, OBEY, HOLD]


THREE = Field({'Lance': 1, 'Post': 2, 'Runner': 3}, 'Post', ('post1',))


def test_what_the_largest_headquarters_costs():
    """Everything at once, and it obeys and reports as well: more than the most
    compute allows for, which the workshop says. One that only commands two
    squads, asking as much of each, is well within it."""
    design = dict(DESIGN, compute=20)
    every = full_headquarters()
    assert len(every) == 16
    assert not rules_of.price(design, every, THREE)['fits']
    two = [rule for rule in every if rule['do'].get('squad') != 'Runner'
           and rule['do']['id'] not in ('obey', 'report')]
    price = rules_of.price(design, two, HEADQUARTERS)
    assert price['fits'] and price['most'] > program.cap(10)


@pytest.mark.parametrize('listed, field', [
    (full_headquarters(), THREE), (PLAN, HEADQUARTERS), ([REPORT, OBEY, HOLD],
                                                         LANCE)])
def test_no_run_costs_more_than_its_program_was_said_to(listed, field):
    """A great many inboxes, squares and neighbours, none dearer than the
    price."""
    design = dict(DESIGN, compute=20)
    most = rules_of.price(design, listed, field)['most']
    code = compile(rules_of.generate(design, listed, field).source).program
    chosen, worst = random.Random(7), 0
    for _run in range(150):
        memory = {}
        for turn in range(1, 5):
            inbox = [chosen.choice([
                (0, 16 * chosen.randint(0, 3) + chosen.randint(1, 7),
                 chosen.randint(1, 100)),
                (0, rules_of.REPORT + chosen.randint(1, 3),
                 chosen.choice([1, 101])), (1, 0, 0)])
                for _message in range(chosen.randint(0, 20))]
            squares = [(x, y) for x in range(8) for y in range(8)]
            chosen.shuffle(squares)
            known = ArmyMap()
            known.enemies[squares.pop()] = (1, 3, 6)
            at = squares.pop()
            friends = {f'f{n}': squares.pop() for n in range(20)}
            result = program.run(code, program.Snapshot(
                turn, 8, 8, 2, dict(friends, me=at), {1: (3, 0), 2: (0, 7)},
                known, edge=7), {
                    'x': at[0], 'y': at[1], 'health': 8, 'energy': 30,
                    'flag': False, 'number': turn}, None, memory, inbox, 20,
                30, 0)
            assert result.halted is None
            worst = max(worst, result.ticks)
    assert worst <= min(most, program.cap(20))
    assert worst > most / 3, (worst, most)     # and the price is not idle


SEEK = [{'when': {'id': 'flag_not_found'}, 'do': {'id': look}}
        for look in ('forward', 'explore')]


@pytest.mark.parametrize('sent', [('flag',), ('line', 'flag'), ('goto',),
                                  ('guard', 'back', 'meet'), ('hold',)])
def test_a_soldier_is_priced_for_the_orders_it_may_be_given(sent):
    """By somebody in its formation: an order nobody gives costs nothing.
    And no run of it costs more, with the enemy flag known of or not."""
    soldier = [REPORT, OBEY, *SEEK, HOLD]
    places = {'line': 8, 'goto': [8, 8]}
    field = rules_of.field_of(
        {'Lance': 'Lance', 'Post': 'Post'},
        [{'name': 'post1', 'type': 'Post'}, {'name': 'l1', 'type': 'Lance'}],
        {'Lance': soldier, 'Post': [
            order('Lance', each, places.get(each)) for each in sent]},
        'Lance')
    numbers = tuple(sorted(rules_of.ORDERS[each].number for each in sent))
    assert field.orders == numbers
    design = dict(DESIGN, compute=20)
    most = rules_of.price(design, soldier, field)['most']
    any_order = rules_of.price(design, soldier,
                               field._replace(orders=None))['most']
    # the dearest to carry out is to go to a square
    assert most == any_order if 'goto' in sent else most < any_order
    code = compile(rules_of.generate(design, soldier, field).source).program
    chosen, worst = random.Random(11), 0
    mine = field.squads['Lance']
    for _run in range(250):
        memory, found = {}, chosen.random() < 0.5
        for turn in range(1, 5):
            inbox = [(0, 16 * mine + chosen.choice(numbers),
                      8 * 32 + 8 if sent == ('goto',) else 8)
                     for _message in range(chosen.randint(0, 12))]
            squares = [(x, y) for x in range(16) for y in range(16)]
            chosen.shuffle(squares)
            known = ArmyMap()
            known.enemies[squares.pop()] = (1, 3, 6)
            at = squares.pop()
            friends = {f'f{n}': squares.pop() for n in range(60)}
            result = program.run(code, program.Snapshot(
                turn, 16, 16, 2, dict(friends, me=at),
                {1: (3, 0), 2: (0, 15)}, known, edge=15,
                known_flags={1: (3, 0)} if found else {}), {
                    'x': at[0], 'y': at[1], 'health': 8, 'energy': 30,
                    'flag': False, 'number': turn}, None, memory, inbox, 20,
                30, 0)
            assert result.halted is None
            worst = max(worst, result.ticks)
    assert most / 3 < worst <= most
