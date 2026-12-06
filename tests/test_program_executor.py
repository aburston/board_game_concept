"""The machine that runs a program: what each word does and costs.

Every scenario here is one from the `unit-program` spec. The snapshot is built
by hand, so these hold the executor alone; how the board builds a snapshot is
`test_think_phase.py`'s.
"""

import pytest

from board_game_concept.domain.army_map import ArmyMap
from board_game_concept.domain.program import (
    CELL_MAX, CELL_MIN, DATA_DEPTH, MAP_EMPTY, MAP_ENEMY, MAP_FRIEND, MAP_OFF,
    MAP_UNKNOWN, MAX_SLEEP, RETURN_DEPTH, TICKS, Program, Result, Snapshot,
    cap, run, wrap)


def snapshot(turn=5, friends=None, flags=None, army_map=None, player=1):
    return Snapshot(turn, 8, 8, player,
                    friends if friends is not None else {'me': (3, 3)},
                    flags if flags is not None else {1: (3, 0), 2: (3, 7)},
                    army_map or ArmyMap())


ME = {'x': 3, 'y': 3, 'health': 4, 'energy': 10, 'flag': False, 'number': 2}

# the stack is gone when a run ends, so a test reads it back by storing it
# to memory from the top down: `depth` cells at 900 upwards, costing two
# ticks a cell, which `spent` allows for
READBACK = 900


def go(text, depth=0, snap=None, me=ME, contact=None, memory=None,
       inbox=None, compute=5, energy=10, meter=0):
    """Run a program and hand back the result, the top `depth` cells of
    the stack it left (bottom first) and the ticks it spent before the
    readback."""
    memory = memory if memory is not None else {}
    inbox = inbox if inbox is not None else []
    readback = ' '.join(f'{READBACK + n} !' for n in reversed(range(depth)))
    program = Program(text + '\n' + readback)
    result = run(program, snap or snapshot(), me, contact, memory, inbox,
                 compute, energy, meter)
    left = [memory.get(READBACK + n) for n in range(depth)]
    spent = result.ticks - (2 * depth if result.halted is None else 0)
    return result, left, spent


class TestTheStack:

    def test_a_number_is_pushed_for_a_tick(self):
        result, left, spent = go('7', 1)
        assert left == [7] and spent == 1

    def test_the_stack_words(self):
        assert go('1 2 dup', 3)[1] == [1, 2, 2]
        assert go('1 2 drop', 1)[1] == [1]
        assert go('1 2 swap', 2)[1] == [2, 1]
        assert go('1 2 over', 3)[1] == [1, 2, 1]
        assert go('1 2 3 rot', 3)[1] == [2, 3, 1]
        assert go('1 2 nip', 1)[1] == [2]
        assert go('1 2 tuck', 3)[1] == [2, 1, 2]
        assert go('1 2 2dup', 4)[1] == [1, 2, 1, 2]
        assert go('1 2 3 2drop', 1)[1] == [1]
        assert go('1 2 3 4 2swap', 4)[1] == [3, 4, 1, 2]

    def test_rot_costs_a_tick_each(self):
        result, left, spent = go('1 2 3 rot', 3)
        assert spent == 4

    def test_the_return_stack_keeps_a_value_aside(self):
        result, left, spent = go('5 >r 1 2 + r>', 2)
        assert left == [3, 5] and spent == 6

    def test_the_stacks_do_not_outlive_the_run(self):
        """A run leaves cells behind; the next begins empty, so `drop` on
        the next turn has nothing to take."""
        program = Program('1 2 3')
        memory = {}
        run(program, snapshot(), ME, None, memory, [], 5, 10, 0)
        result = run(Program('drop'), snapshot(), ME, None, memory, [], 5, 10, 0)
        assert result.halted == 1 and result.halted_word == 'drop'


class TestArithmetic:

    def test_the_words(self):
        assert go('7 3 +', 1)[1] == [10]
        assert go('7 3 -', 1)[1] == [4]
        assert go('7 1+', 1)[1] == [8]
        assert go('7 1-', 1)[1] == [6]
        assert go('7 negate', 1)[1] == [-7]
        assert go('-7 abs', 1)[1] == [7]
        assert go('-7 sign 0 sign 7 sign', 3)[1] == [-1, 0, 1]
        assert go('7 3 min 7 3 max', 2)[1] == [3, 7]
        assert go('6 7 *', 1)[1] == [42]
        assert go('7 2 / 7 2 mod', 2)[1] == [3, 1]

    def test_arithmetic_scenario(self):
        result, left, spent = go('7 3 - abs negate', 1)
        assert left == [-4] and spent == 5

    def test_multiplication_and_division_cost_two(self):
        assert go('6 7 *', 1)[2] == 4
        assert go('6 7 /', 1)[2] == 4
        assert go('6 7 mod', 1)[2] == 4
        assert TICKS['*'] == TICKS['/'] == TICKS['mod'] == 2

    def test_division_rounds_toward_zero(self):
        assert go('-7 2 / -7 2 mod', 2)[1] == [-3, -1]
        assert go('7 -2 / 7 -2 mod', 2)[1] == [-3, 1]
        assert go('-7 -2 / -7 -2 mod', 2)[1] == [3, -1]

    def test_quotient_and_remainder_agree(self):
        for a in (-7, -6, 0, 5, 7):
            for b in (-3, -2, 2, 3):
                result, left, _ = go(f'{a} {b} / {b} * {a} {b} mod +', 1)
                assert left == [a], (a, b)

    def test_division_by_zero_gives_zero_and_goes_on(self):
        result, left, spent = go('5 0 / 5 0 mod 9', 3)
        assert left == [0, 0, 9]
        assert result.halted is None

    def test_arithmetic_wraps(self):
        assert go(f'{CELL_MAX} 1+', 1)[1] == [CELL_MIN]
        assert go(f'{CELL_MIN} 1-', 1)[1] == [CELL_MAX]
        assert go(f'{CELL_MAX} {CELL_MAX} *', 1)[1] == [1]
        assert go(f'{CELL_MIN} negate', 1)[1] == [CELL_MIN]
        assert go(f'{CELL_MIN} abs', 1)[1] == [CELL_MIN]
        assert go(f'{CELL_MIN} -1 /', 1)[1] == [CELL_MIN]

    def test_wrap(self):
        assert wrap(CELL_MAX + 1) == CELL_MIN
        assert wrap(CELL_MIN - 1) == CELL_MAX
        assert wrap(2 ** 32) == 0
        assert wrap(5) == 5 and wrap(-5) == -5

    def test_logic_is_bitwise(self):
        assert go('6 3 and 6 3 or 6 3 xor', 3)[1] == [2, 7, 5]
        assert go('0 invert -1 invert 6 invert', 3)[1] == [-1, 0, -7]

    def test_flags_combine(self):
        result, left, _ = go('true false or invert', 1)
        assert left == [0]
        assert go('true true and', 1)[1] == [-1]


class TestComparison:

    def test_the_words(self):
        assert go('3 3 = 3 4 =', 2)[1] == [-1, 0]
        assert go('3 3 <> 3 4 <>', 2)[1] == [0, -1]
        assert go('2 5 < 5 2 <', 2)[1] == [-1, 0]
        assert go('2 5 > 5 2 >', 2)[1] == [0, -1]
        assert go('0 0= 1 0=', 2)[1] == [-1, 0]
        assert go('-1 0< 0 0< 1 0<', 3)[1] == [-1, 0, 0]

    def test_comparing_scenario(self):
        result, left, spent = go('2 5 < 0 0=', 2)
        assert left == [-1, -1] and spent == 5

    def test_anything_but_zero_is_true(self):
        assert go('7 if north move then')[0].order == 1
        assert go('-1 if north move then')[0].order == 1
        assert go('0 if north move then')[0].order is None


class TestMemory:

    def test_store_and_fetch(self):
        result, left, spent = go('7 100 ! 100 @', 1)
        assert left == [7] and spent == 5

    def test_memory_persists_across_runs(self):
        memory = {}
        go('7 100 !', memory=memory)
        result, left, _ = go('100 @', 1, memory=memory)
        assert left == [7]
        assert memory[100] == 7

    def test_memory_starts_cleared(self):
        assert go('0 @ 1023 @', 2)[1] == [0, 0]

    def test_the_last_cell_is_addressable(self):
        result, left, _ = go('42 1023 ! 1023 @', 1)
        assert left == [42] and result.halted is None

    def test_an_address_off_the_end_is_a_fault(self):
        result, _, _ = go('1024 @')
        assert (result.halted, result.halted_word) == (1, '@')
        result, _, _ = go('5 -1 !')
        assert (result.halted, result.halted_word) == (1, '!')
        result, _, _ = go('5 1024 !')
        assert result.halted == 1

    def test_variables_and_constants(self):
        result, left, spent = go('variable count\n20 constant patience\ncount @ 1+ count !\ncount @ patience', 2, memory={})
        assert left == [1, 20]
        assert spent == 5 + 3

    def test_an_array(self):
        result, left, _ = go('variable a\ncreate seen 8 allot\n7 seen 3 + !\nseen 3 + @ seen 3 +', 2)
        assert left == [7, 4]


class TestControl:

    def test_if_then(self):
        assert go('1 if 7 then', 1)[1] == [7]
        result, left, spent = go('0 if 7 then 8', 1)
        assert left == [8] and spent == 1 + 1 + 1

    def test_if_else_then(self):
        assert go('1 if 7 else 8 then', 1)[1] == [7]
        assert go('0 if 7 else 8 then', 1)[1] == [8]
        # the true branch pays the else jump; the false branch does not
        assert go('1 if 7 else 8 then', 1)[2] == 1 + 1 + 1 + 1
        assert go('0 if 7 else 8 then', 1)[2] == 1 + 1 + 1

    def test_a_conditional_scenario(self):
        poor = dict(ME, energy=2)
        rich = dict(ME, energy=5)
        text = 'energy 3 < if 1 sleep else north move then'
        result = go(text, me=poor)[0]
        assert result.sleep == 1 and result.order is None
        result = go(text, me=rich)[0]
        assert result.order == 1 and result.sleep is None

    def test_begin_until(self):
        result, left, spent = go('3 begin 1- dup 0= until drop', 0)
        assert spent == 14

    def test_begin_while_repeat(self):
        result, left, spent = go('0 begin dup 3 < while 1+ repeat', 1)
        assert left == [3]
        # 0; three rounds of dup 3 < while 1+ repeat (6); the last round
        # dup 3 < while (4) falls out
        assert spent == 1 + 3 * 6 + 4

    def test_begin_again_runs_to_the_cap(self):
        result = go('begin again', compute=1)[0]
        assert result.halted == 1 and result.halted_word == 'again'
        assert result.ticks == cap(1)

    def test_a_loop_costs_what_it_runs(self):
        result = go('10 begin 1- dup 0= until drop')[0]
        assert result.ticks == 1 + 10 * 4 + 1

    def test_halt_ends_the_run_keeping_the_order(self):
        result = go('north move halt south move')[0]
        assert result.order == 1
        assert result.ticks == 2

    def test_halt_costs_nothing(self):
        assert TICKS['halt'] == 0
        assert go('halt')[0].ticks == 0

    def test_falling_off_the_end(self):
        result = go('north move')[0]
        assert result.order == 1 and result.halted is None


class TestDefinitions:

    def test_a_call_and_a_return(self):
        result, left, spent = go(': step north move ;\nstep 7', 1)
        assert result.order == 1 and left == [7]
        # the call, north, move, ; and 7
        assert spent == 1 + 1 + 1 + 1 + 1

    def test_calls_nest(self):
        result, left, spent = go(': a 1 ;\n: b a 2 ;\n: c b 3 ;\nc', 3)
        assert left == [1, 2, 3]
        assert spent == (1 + (1 + (1 + 1 + 1) + 1 + 1) + 1 + 1)

    def test_an_early_exit(self):
        result, left, _ = go(': a 1 2 = if exit then 7 ;\na', 1)
        assert left == [7]
        result, left, _ = go(': a 2 2 = if exit then 7 ;\na 8', 1)
        assert left == [8]

    def test_a_stray_exit_ends_the_run(self):
        result = go('north move exit south move')[0]
        assert result.order == 1 and result.halted is None
        assert result.ticks == 3

    def test_calls_too_deep(self):
        lines = [': d0 7 ;']
        for n in range(1, RETURN_DEPTH + 1):
            lines.append(f': d{n} d{n - 1} ;')
        # d16 calls d15 ... calls d0: the seventeenth nested call is d0
        text = '\n'.join(lines) + f'\nd{RETURN_DEPTH}'
        result = go(text)[0]
        assert result.halted == 2   # the line of `: d1 d0 ;`
        assert result.halted_word == 'd0'
        assert result.order is None
        # one less nests fine
        text = '\n'.join(lines[:-1]) + f'\nd{RETURN_DEPTH - 1}'
        assert go(text)[0].halted is None

    def test_the_call_itself_is_not_charged_at_the_fault(self):
        lines = [': d0 7 ;'] + [f': d{n} d{n - 1} ;' for n in range(1, RETURN_DEPTH + 1)]
        result = go('\n'.join(lines) + f'\nd{RETURN_DEPTH}')[0]
        assert result.ticks == RETURN_DEPTH   # sixteen calls, then the stop

    def test_r_push_shares_the_return_stack(self):
        text = ' '.join(['1 >r'] * RETURN_DEPTH)
        assert go(text)[0].halted is None
        result = go(text + ' 1 >r')[0]
        assert result.halted_word == '>r'

    def test_the_return_stack_does_not_outlive_the_run(self):
        program = Program(': a 1 sleep ;\na')
        result = run(program, snapshot(), ME, None, {}, [], 5, 10, 0)
        assert result.sleep == 1
        result = run(Program('exit north move'), snapshot(), ME, None, {}, [], 5, 10, 0)
        assert result.order is None and result.halted is None

    def test_a_value_left_on_the_return_stack_is_a_fault(self):
        result = go(': a 5 >r ;\na')[0]
        assert result.halted == 1 and result.halted_word == ';'

    def test_taking_a_return_address_as_a_value_is_a_fault(self):
        result = go(': a r> ;\na')[0]
        assert result.halted == 1 and result.halted_word == 'r>'
        result = go('r>')[0]
        assert result.halted == 1


class TestFaults:

    def test_taking_from_an_empty_stack(self):
        result = go('drop')[0]
        assert (result.halted, result.halted_word) == (1, 'drop')
        assert result.order is None and result.ticks == 0

    def test_a_fault_names_its_line_and_word(self):
        result = go('1\n2 +\n+')[0]
        assert (result.halted, result.halted_word) == (3, '+')
        assert result.ticks == 3

    def test_overflowing_the_data_stack(self):
        assert go(' '.join(['1'] * DATA_DEPTH))[0].halted is None
        result = go(' '.join(['1'] * (DATA_DEPTH + 1)))[0]
        assert result.halted == 1 and result.halted_word == '1'
        assert result.ticks == DATA_DEPTH

    def test_a_fault_drops_the_order(self):
        result = go('north move drop')[0]
        assert result.order is None
        assert (result.halted, result.halted_word) == (1, 'drop')

    def test_a_fault_is_not_a_refusal(self):
        assert Program('drop')
        assert Program('1024 @')


class TestSensors:

    def test_pos_health_energy_flag_me(self):
        me = dict(ME, flag=True)
        result, left, spent = go('pos health energy flag? me', 6, me=me)
        assert left == [3, 3, 4, 10, -1, 2]
        assert spent == 5
        assert go('flag?', 1)[1] == [0]

    def test_me_tells_units_apart(self):
        assert go('me', 1, me=dict(ME, number=0))[1] == [0]

    def test_turn_and_extent(self):
        result, left, spent = go('turn extent', 3)
        assert left == [5, 8, 8] and spent == 2

    def test_dist(self):
        result, left, spent = go('0 0 dist 3 7 dist', 2)
        assert left == [6, 4] and spent == 6

    def test_the_flags(self):
        result, left, spent = go('my-flag enemy-flag', 4)
        assert left == [3, 0, 3, 7]
        assert spent == 4

    def test_a_fallen_flag(self):
        assert go('my-flag', 2, snap=snapshot(flags={2: (3, 7)}))[1] == [-1, -1]
        assert go('enemy-flag', 2, snap=snapshot(flags={1: (3, 0)}))[1] == [-1, -1]

    def test_the_nearest_enemy_flag_by_distance_then_y_then_x(self):
        snap = snapshot(flags={1: (0, 0), 2: (3, 5), 3: (5, 3), 4: (1, 3)})
        assert go('enemy-flag', 2, snap=snap)[1] == [1, 3]

    def test_a_tie_is_settled_towards_the_seats_own_edge(self):
        snap = snapshot(flags={1: (0, 0), 2: (3, 5), 3: (5, 3), 4: (1, 3)})
        snap.edge = 7
        assert go('enemy-flag', 2, snap=snap)[1] == [3, 5]
        army = ArmyMap()
        for x in range(8):
            for y in range(8):
                army.visited[(x, y)] = 1
        del army.visited[(3, 1)]
        del army.visited[(3, 5)]
        snap = snapshot(army_map=army)
        assert go('nearest-unknown', 3, snap=snap)[1] == [3, 1, 2]
        snap.edge = 7
        assert go('nearest-unknown', 3, snap=snap)[1] == [3, 5, 2]

    def test_contact(self):
        result, left, spent = go('contact', 4, contact=(4, 3, 5, 9))
        assert left == [4, 3, 5, 9] and spent == 2
        assert go('contact', 4)[1] == [-1, -1, -1, -1]

    def test_map_kinds(self):
        army = ArmyMap()
        army.visited[(2, 2)] = 3
        army.enemies[(6, 6)] = (4, 8, 2)
        snap = snapshot(army_map=army, friends={'me': (3, 3), 'f': (1, 1)})
        assert go('2 2 map', 2, snap=snap)[1] == [MAP_EMPTY, 3]
        assert go('6 6 map', 2, snap=snap)[1] == [MAP_ENEMY, 4]
        assert go('1 1 map', 2, snap=snap)[1] == [MAP_FRIEND, 5]
        assert go('4 4 map', 2, snap=snap)[1] == [MAP_UNKNOWN, -1]
        assert go('8 0 map', 2, snap=snap)[1] == [MAP_OFF, -1]
        assert go('3 3 map', 2, snap=snap)[1] == [MAP_FRIEND, 5]
        assert go('2 2 map', 2, snap=snap)[2] == 5

    def test_the_map_answers_by_name(self):
        army = ArmyMap()
        army.enemies[(6, 6)] = (4, 8, 2)
        snap = snapshot(army_map=army)
        assert go('6 6 map drop enemy =', 1, snap=snap)[1] == [-1]

    def test_enemy_at(self):
        army = ArmyMap()
        army.enemies[(6, 6)] = (4, 8, 2)
        army.visited[(2, 2)] = 3
        snap = snapshot(army_map=army)
        result, left, spent = go('6 6 enemy-at', 2, snap=snap)
        assert left == [8, 2] and spent == 5
        assert go('2 2 enemy-at', 2, snap=snap)[1] == [-1, -1]
        assert go('9 9 enemy-at', 2, snap=snap)[1] == [-1, -1]

    def test_nearest(self):
        army = ArmyMap()
        army.enemies[(6, 3)] = (4, 8, 2)
        army.enemies[(3, 6)] = (4, 8, 2)
        for x in range(8):
            for y in range(8):
                army.visited[(x, y)] = 1
        del army.visited[(0, 7)]
        snap = snapshot(army_map=army,
                        friends={'me': (3, 3), 'a': (3, 1), 'b': (5, 3)})
        assert go('nearest-friend', 3, snap=snap)[1] == [3, 1, 2]
        assert go('nearest-enemy', 3, snap=snap)[1] == [6, 3, 3]
        result, left, spent = go('nearest-unknown', 3, snap=snap)
        assert left == [0, 7, 7] and spent == 4

    def test_nearest_of_nothing(self):
        assert go('nearest-enemy', 3)[1] == [-1, -1, -1]
        assert go('nearest-friend', 3)[1] == [-1, -1, -1]
        everywhere = ArmyMap()
        for x in range(8):
            for y in range(8):
                everywhere.visited[(x, y)] = 1
        assert go('nearest-unknown', 3, snap=snapshot(army_map=everywhere))[1] == [-1, -1, -1]

    def test_a_sensors_cost_does_not_depend_on_its_answer(self):
        army = ArmyMap()
        for n in range(12):
            army.enemies[(n % 8, n // 8 + 5)] = (4, 8, 2)
        crowded = go('nearest-enemy', 3, snap=snapshot(army_map=army))[2]
        empty = go('nearest-enemy', 3)[2]
        assert crowded == empty == 4


class TestTheRadio:

    def test_say(self):
        result, _, spent = go('7 3 5 say runner1')
        assert result.said == [('runner1', 7, 3, 5)]
        assert spent == 8

    def test_say_keeps_the_name_as_written(self):
        result = go('1 2 3 say Keep1 4 5 6 say all')[0]
        assert result.said == [('Keep1', 1, 2, 3), ('all', 4, 5, 6)]

    def test_recv(self):
        inbox = [(7, 3, 5), (1, 1, 1)]
        result, left, spent = go('recv', 4, inbox=inbox)
        assert left == [7, 3, 5, -1] and spent == 2
        assert inbox == [(1, 1, 1)]

    def test_recv_with_nothing_waiting(self):
        result, left, _ = go('recv', 4)
        assert left == [0, 0, 0, 0]

    def test_flush(self):
        inbox = [(7, 3, 5), (1, 1, 1)]
        result, left, spent = go('flush recv', 4, inbox=inbox)
        assert left == [0, 0, 0, 0] and inbox == [] and spent == 3


class TestTheActuators:

    def test_move(self):
        assert go('north move')[0].order == 1
        assert go('east move')[0].order == 2
        assert go('south move')[0].order == 3
        assert go('west move')[0].order == 4
        assert go('3 move')[0].order == 3

    def test_a_later_move_replaces_an_earlier(self):
        assert go('south move north move')[0].order == 1

    def test_a_direction_that_is_not_one(self):
        result = go('north move 9 move 7', 1)[0]
        assert result.order == 1 and result.halted is None
        assert go('0 move')[0].order is None

    def test_hold(self):
        result = go('hold')[0]
        assert result.order == 'hold' and result.ticks == 1

    def test_sleep_ends_the_run(self):
        result = go('3 sleep north move')[0]
        assert result.sleep == 3 and result.order is None
        assert result.ticks == 2

    def test_sleep_clamps(self):
        assert go('500 sleep')[0].sleep == MAX_SLEEP
        assert go('0 sleep')[0].sleep == 1
        assert go('-5 sleep')[0].sleep == 1
        assert go('100 sleep')[0].sleep == 100


class TestTheCapAndTheMeter:

    def test_the_cap_halts_within_a_turn(self):
        result = go('begin again', compute=5)[0]
        assert result.ticks == 500
        assert result.halted == 1 and result.halted_word == 'again'
        assert result.charged == 1 and result.meter == 0

    def test_a_halted_programs_order_is_dropped(self):
        result = go('north move begin again', compute=1)[0]
        assert result.order is None
        assert result.halted == 1 and result.halted_word == 'again'

    def test_the_meter_carries_across_turns(self):
        program = Program(' '.join(['1 drop'] * 30))   # 60 ticks
        meter = 0
        charged = 0
        for _turn in range(4):
            result = run(program, snapshot(), ME, None, {}, [], 2, 10, meter)
            meter = result.meter
            charged += result.charged
        assert charged == 1 and meter == 40

    def test_thinking_when_the_energy_is_gone(self):
        poor = dict(ME, energy=0)
        result = go(' '.join(['1 drop'] * 60), me=poor, energy=0, compute=1)[0]
        assert result.halted == 1 and result.halted_word == 'drop'
        assert result.ticks == 99
        assert result.order is None

    def test_compute_buys_ticks(self):
        text = ' '.join(['1 drop'] * 150)   # 300 ticks
        three = go(text, compute=3, energy=10)[0]
        six = go(text, compute=6, energy=10)[0]
        assert three.charged == 1 and three.meter == 0
        assert six.charged == 0 and six.meter == 300

    def test_no_compute_runs_nothing(self):
        result = run(Program('north move'), snapshot(), ME, None, {}, [], 0, 10, 0)
        assert result.order is None and result.ticks == 0

    def test_an_empty_program(self):
        result = run(Program(''), snapshot(), ME, None, {}, [], 5, 10, 7)
        assert result.ticks == 0 and result.meter == 7
        result = run(None, snapshot(), ME, None, {}, [], 5, 10, 7)
        assert result.meter == 7


class TestDeterminism:

    def test_the_same_board_gives_the_same_orders(self):
        text = ('variable count\n'
                'count @ 1+ count !\n'
                'nearest-unknown drop drop drop\n'
                'recv if 1 2 3 say all else drop drop drop then\n'
                'pos drop 4 < if east move else west move then')
        a = go(text, memory={}, inbox=[(1, 2, 3)])
        b = go(text, memory={}, inbox=[(1, 2, 3)])
        assert (a[0].order, a[0].said, a[0].ticks) == (b[0].order, b[0].said, b[0].ticks)

    def test_a_result_starts_empty(self):
        result = Result()
        assert result.order is None and result.said == [] and result.sleep is None
        assert result.ticks == 0 and result.halted is None and result.halted_word is None
