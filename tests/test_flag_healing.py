"""What a flag does besides keep its army in the game: it mends the hurt
units that come home to it, from a supply that runs out.

Healing comes after the turn's fighting and its rest, and is decided for every
flag from the board those left, so nothing here depends on who is held first.
"""

import pytest

from board_game_concept.domain import UnitType
from board_game_concept.domain.board import (
    HEAL_BLOCK, HEAL_REACH, REFILL, SUPPLY)
from board_game_concept.service import replay

from c_programs import HOLD, WALK_EAST, WALK_WEST, program
from game_harness import GameHarness
from test_think_phase import setup, unit


def kind(name, health=9, attack=2, energy=20, compute=0, code=None, sight=1):
    return UnitType(name, name[0].lower(), attack, health, energy, compute,
                    code, sight=sight)


KEEP = kind('Keep')
FAR = (2, [(KEEP, [('theirs', 15, 15)])])


def home(*hurt, flag=(5, 5), others=(FAR,), made=None):
    """A flag at `flag` with a unit `h<n>` of 5 health, of the 9 it was built
    with, on each square of `hurt`."""
    made = made or kind('Hurt')
    board, players = setup(
        (1, [(KEEP, [('flag', *flag)]),
             (made, [(f'h{at}', *square) for at, square in enumerate(hurt)])]),
        *others, size=(16, 16))
    for at in range(len(hurt)):
        unit(board, players, 1, f'h{at}').health = 5
    return board, players


def health(board, players, number=1):
    return [each.health for each in sorted(board.units, key=lambda u: u.name)
            if each.player.number == number and each.name.startswith('h')]


def kinds(events):
    return [event.kind for event in events]


# --- whom it heals

@pytest.mark.parametrize('square, healed', [
    ((6, 5), True), ((7, 5), True), ((7, 7), True), ((3, 4), True),
    ((8, 5), False), ((5, 8), False), ((8, 8), False)])
def test_it_heals_within_two_squares_diagonals_counting_as_one(square, healed):
    board, players = home(square)
    board.commit(turn=1)
    assert health(board, players) == [6 if healed else 5]
    assert board.supplyOf(1) == (SUPPLY - 1 if healed else SUPPLY)


def test_it_heals_a_health_a_turn_and_never_past_the_design():
    board, players = home((6, 5))
    for turn, after in enumerate((6, 7, 8, 9, 9), 1):
        events = board.commit(turn=turn)
        assert health(board, players) == [after]
        assert ('healed' in kinds(events)) is (turn < 5)
    assert board.supplyOf(1) == SUPPLY - 4


def test_the_carrier_and_a_wall_are_not_healed():
    wall = UnitType('Wall', 'W', 0, 10, 0, 0)
    board, players = home((6, 5), made=wall)
    unit(board, players, 1, 'flag').health = 3
    events = board.commit(turn=1)
    assert health(board, players) == [5]
    assert unit(board, players, 1, 'flag').health == 3
    assert board.supplyOf(1) == SUPPLY
    assert not {'healed', 'heal_stopped'} & set(kinds(events))


def test_an_enemys_flag_does_nothing_for_it():
    board, players = home((10, 10), others=[
        (2, [(KEEP, [('theirs', 11, 10)])])])
    board.commit(turn=1)
    assert health(board, players) == [5]
    assert board.supplyOf(2) == SUPPLY


def test_a_flag_that_has_fallen_heals_nobody():
    board, players = home((6, 5))
    flag = unit(board, players, 1, 'flag')
    flag.destroyed, flag.on_board = True, False
    board.commit(turn=1)
    assert health(board, players) == [5]


def test_it_heals_in_the_turn_a_unit_is_hurt_in_after_the_fight():
    striker = kind('Striker', compute=5, code=WALK_WEST, health=4)
    runner = kind('Runner', health=8)
    board, players = setup(
        (1, [(KEEP, [('flag', 2, 5)]), (runner, [('hit', 4, 5)])]),
        (2, [(KEEP, [('theirs', 15, 15)]), (striker, [('s', 5, 5)])]),
        size=(16, 16))
    # struck for 2, and the striker thrown back to three squares from the flag
    events = board.commit(turn=1)
    assert unit(board, players, 1, 'hit').health == 8 - 2 + 1
    told = kinds(events)
    assert told.index('struck' if 'struck' in told else 'attacked') \
        < told.index('healed')


# --- what it costs

def test_it_heals_all_or_none():
    board, players = home((6, 5), (4, 5), (5, 6), (5, 4))
    board.supplies[1] = (3, 0)
    events = board.commit(turn=1)
    assert health(board, players) == [5, 5, 5, 5]
    assert board.supplyOf(1) == 3
    (stopped,) = [event for event in events if event.kind == 'heal_stopped']
    assert (stopped.detail['reason'], stopped.detail['hurt'],
            stopped.detail['supply']) == ('supply', 4, 3)
    # one gives up its place
    away = unit(board, players, 1, 'h3')
    away.health = away.type_health
    board.commit(turn=2)
    assert health(board, players) == [6, 6, 6, 9]
    assert board.supplyOf(1) == 0


def test_the_supply_is_not_the_carriers_energy():
    spender = kind('Spender', energy=20, compute=5, code=HOLD)
    board, players = setup(
        (1, [(spender, [('flag', 5, 5)]), (KEEP, [('h0', 6, 5)])]), FAR,
        size=(16, 16))
    unit(board, players, 1, 'h0').health = 5
    unit(board, players, 1, 'flag').energy = 0
    board.commit(turn=1)
    assert health(board, players) == [6]
    assert unit(board, players, 1, 'flag').energy == UnitType.REST_GAIN


def test_it_refills_every_sixteenth_turn_from_the_one_that_spent_it():
    board, players = home((6, 5), (4, 5))
    for name in ('h0', 'h1'):
        unit(board, players, 1, name).health = 9
    for turn in range(1, 20):
        board.commit(turn=turn)
    assert board.supplyOf(1) == SUPPLY
    for name in ('h0', 'h1'):
        unit(board, players, 1, name).health = 8
    held = {}
    for turn in range(20, 54):
        board.commit(turn=turn)
        held[turn] = board.supplyOf(1)
    assert REFILL == 16
    assert {turn: held[turn] for turn in (20, 35, 36, 51, 52, 53)} == {
        20: 7, 35: 7, 36: 8, 51: 8, 52: 9, 53: 9}


# --- what stops it

@pytest.mark.parametrize('enemy, stopped', [
    ((7, 5), True), ((7, 7), True), ((8, 5), False)])
def test_an_enemy_within_two_squares_stops_it(enemy, stopped):
    wall = UnitType('Wall', 'W', 0, 10, 0, 0)
    board, players = home((4, 4), others=[
        (2, [(KEEP, [('theirs', 15, 15)]), (wall, [('w', *enemy)])])])
    events = board.commit(turn=1)
    assert health(board, players) == [5 if stopped else 6]
    assert [event.detail['reason'] for event in events
            if event.kind == 'heal_stopped'] == (['enemy'] if stopped else [])
    assert HEAL_BLOCK == HEAL_REACH == 2


def test_it_heals_again_once_the_raider_has_gone():
    leaving = kind('Leaving', compute=5, code=WALK_EAST)
    board, players = home((4, 4), others=[
        (2, [(KEEP, [('theirs', 15, 15)]), (leaving, [('l', 6, 5)])])])
    board.commit(turn=1)                 # at (7, 5), still two squares off
    assert health(board, players) == [5]
    board.commit(turn=2)
    assert health(board, players) == [6]


def test_a_unit_of_a_player_who_is_out_stops_nothing():
    board, players = home((4, 4), others=[
        FAR, (3, [(KEEP, [('fallen', 0, 15)]), (KEEP, [('left', 6, 5)])])])
    fallen = board.findUnit('fallen', players[3])
    fallen.destroyed, fallen.on_board = True, False
    board.commit(turn=1)
    assert health(board, players) == [6]


# --- the same whoever is held first, and for a game played through the service

def test_it_does_not_depend_on_the_order_units_are_held_in():
    def after(turned):
        board, players = home((6, 5), (4, 5), (5, 7), others=[
            (2, [(KEEP, [('theirs', 12, 5)]), (kind('Hurt'), [
                ('h8', 11, 5), ('h9', 12, 6)])])])
        for name in ('h8', 'h9'):
            unit(board, players, 2, name).health = 4
        if turned:
            board.units.reverse()
        for turn in range(1, 5):
            board.commit(turn=turn)
        return (health(board, players), health(board, players, 2),
                board.supplyOf(1), board.supplyOf(2))
    assert after(False) == after(True)


ROUND = program('if (pos().y < 2) { move(SOUTH); halt(); }\nmove(EAST);')


def fought(tmp_path):
    """Seat 1's Raider walks into a Guard of seat 2 that stands beside its
    flag, strikes it once for 3 and dies; the flag mends the Guard after."""
    harness = GameHarness(tmp_path)
    harness.create(10, 4, [1, 2], default_army=False)
    harness.deploy(1, [('Base', 'B', 1, 4, 10, 2, HOLD),
                       ('Raider', 'R', 3, 1, 10, 2, ROUND)],
                   [('Base', 'base1', 0, 0), ('Raider', 'raid1', 3, 1)])
    harness.deploy(2, [('Base', 'B', 1, 4, 10, 2, HOLD)],
                   [('Base', 'base2', 7, 3), ('Base', 'guard', 6, 2)])
    return harness, harness.play()


def test_the_record_keeps_each_turns_supply_and_every_seat_may_read_it(
        tmp_path):
    harness, _server = fought(tmp_path)
    repository = harness.repository()
    supplies = []
    for turn in repository.turn_numbers():
        record = repository.read_turn(turn)
        if not record['flags']:
            continue                    # as it was set up, before any turn
        flags = {flag['player']: flag['supply'] for flag in record['flags']}
        assert flags[1] == SUPPLY
        if not supplies or supplies[-1] != flags[2]:
            supplies.append(flags[2])
    assert supplies[:4] == [9, 8, 7, 6]
    # resolved, it is told to both
    last = repository.read_turn(repository.turn_numbers()[-1])['flags']
    for number in (1, 2):
        assert [flag['supply'] for flag in harness.session(number).flags()] \
            == [flag['supply'] for flag in last]


def test_only_its_player_is_told_what_a_flag_healed(tmp_path):
    harness, _server = fought(tmp_path)
    repository = harness.repository()
    healed = {1: 0, 2: 0}
    for turn in repository.turn_numbers():
        for number in healed:
            healed[number] += sum(
                event['kind'] == 'healed' for event
                in replay.seat_view(repository.read_turn(turn),
                                    number)['events'])
    assert healed == {1: 0, 2: 3}


def test_healing_does_not_keep_a_quiet_game_going(tmp_path):
    """The blow is the last thing that happens; the mending after it, and the
    supply that refills, are not counted as anything happening."""
    harness, server = fought(tmp_path)
    outcome = server.getOutcome()
    records = harness.repository()
    struck = max(turn for turn in records.turn_numbers()
                 if any(event['kind'] in ('attacked', 'destroyed') for event
                        in records.read_turn(turn)['events']))
    assert outcome['reason'] == 'quiet'
    assert outcome['turn'] == struck + 50


def test_a_supply_survives_being_saved_and_opened(tmp_path):
    harness, _server = fought(tmp_path)
    board = harness.session(0).getBoard()
    last = harness.repository().read_turn(
        harness.repository().turn_numbers()[-1])
    assert board.supplyOf(2) == {flag['player']: flag['supply']
                                 for flag in last['flags']}[2]
