"""The program compiler: what a type's program is allowed to say.

A program is checked when it is set, not when it runs: a word that is not in
the set and not defined, a definition or comment left open, a structure left
unbalanced, a `say` without a name, a number that does not fit a cell or
more memory than there is, is refused naming the line. What a program would
*do* is never a reason to refuse it: one that would loop for ever or take
from an empty stack is accepted and stopped when it runs.
"""

import pytest

from board_game_concept.domain.program import (
    CALL_TICKS, CELL_MAX, CELL_MIN, CONSTANTS, DEFINING, MEMORY_CELLS,
    NUMBER_TICKS, STACK_EFFECTS, TICKS, Program, ProgramError)


EVERY_WORD = """\
\\ every word of the machine, once
variable here
20 constant patience
create seen 8 allot
: twice ( n -- n n ) dup ;
: walk ( -- ) north move hold ;
1 2 dup drop swap over rot nip tuck 2dup 2drop 2swap >r r>
+ - 1+ 1- negate abs sign min max * / mod and or xor invert
= <> < > 0= 0<
here @ here ! seen patience
if else then begin until begin again begin while repeat
twice walk exit
pos health energy flag? me turn extent dist my-flag enemy-flag contact
flag-supply flags-left
map enemy-at nearest-friend nearest-enemy nearest-unknown
say all 7 3 5 say keep1 recv flush
move hold sleep halt
north east south west unknown empty friend enemy off-board true false
"""


def refused(text):
    with pytest.raises(ProgramError) as caught:
        Program(text)
    return caught.value


class TestWhatIsAccepted:

    def test_every_word_is_known(self):
        program = Program(EVERY_WORD)
        ran = {item.op for item in program.code}
        ran |= {item.word.lower() for item in program.code}
        for word in TICKS:
            if word in DEFINING or word in ('then', 'begin'):
                continue   # they mark a place and run nothing
            assert word in ran, word

    def test_every_word_has_a_stack_effect_and_a_price(self):
        assert set(STACK_EFFECTS) == set(TICKS)
        for word, cost in TICKS.items():
            assert isinstance(cost, int) and cost >= 0, word

    def test_the_constants_are_the_numbers_the_machine_uses(self):
        assert [CONSTANTS[d] for d in ('north', 'east', 'south', 'west')] == [1, 2, 3, 4]
        assert [CONSTANTS[k] for k in ('unknown', 'empty', 'friend', 'enemy', 'off-board')] == [0, 1, 2, 3, 4]
        assert (CONSTANTS['true'], CONSTANTS['false']) == (-1, 0)

    def test_an_empty_program(self):
        assert len(Program('')) == 0
        assert len(Program(None)) == 0
        assert len(Program('\\ only a comment\n( and another )')) == 0
        assert Program('').ticks == 0

    def test_a_program_is_its_text(self):
        assert Program('pos') == Program('pos')
        assert Program('pos') != Program('pos drop')
        assert hash(Program('pos')) == hash(Program('pos'))

    def test_comments_cost_nothing(self):
        program = Program('pos ( -- x y ) \\ where am I')
        assert [item.word for item in program.code] == ['pos']
        assert program.listing()[0][2] == 1

    def test_a_comment_may_span_lines(self):
        program = Program('( a comment\nthat goes on\nand on ) pos')
        assert [item.word for item in program.code] == ['pos']
        assert program.listing()[2][2] == 1

    def test_a_comment_closes_mid_word(self):
        program = Program('( n -- ) dup ( x) drop')
        assert [item.word for item in program.code] == ['dup', 'drop']

    def test_case_does_not_matter(self):
        program = Program('NORTH Move')
        assert [item.op for item in program.code] == ['lit', 'move']
        assert program.code[0].arg == 1

    def test_a_definition_before_its_use(self):
        program = Program(': step north move ;\nstep')
        assert 'step' in program.words
        assert program.code[-1].op == 'call'
        assert program.code[-1].arg == program.words['step'][1]

    def test_a_program_that_would_loop_is_accepted(self):
        assert Program('begin again')
        assert Program('begin 0 until')

    def test_a_program_that_would_fault_is_accepted(self):
        assert Program('drop')
        assert Program('1024 @')

    def test_a_sleep_of_any_length_is_accepted(self):
        assert Program('500 sleep')
        assert Program('0 sleep')
        assert Program('-5 sleep')

    def test_numbers_that_fit_a_cell(self):
        program = Program(f'{CELL_MIN} {CELL_MAX} -1 0 7')
        assert [item.arg for item in program.code] == [CELL_MIN, CELL_MAX, -1, 0, 7]

    def test_definitions_and_the_top_level_may_interleave(self):
        program = Program('pos\n: a drop ;\na\n: b drop ;\nb')
        words = [item.word for item in program.code[program.start:]]
        assert words == ['pos', 'a', 'b']

    def test_the_top_level_comes_after_every_definition(self):
        program = Program('pos\n: a drop ;\na')
        assert program.start == 2     # drop ;
        assert program.code[program.start].word == 'pos'

    def test_a_definition_may_use_an_earlier_one(self):
        program = Program(': a 1 ;\n: b a a ;\nb')
        assert program.definitions['b'][1] == 1 + 2 * (CALL_TICKS + 2)


class TestWhatIsRefused:

    def test_an_unknown_word(self):
        error = refused('pos\nfly\ndrop')
        assert error.line == 2
        assert 'fly' in error.message

    def test_a_word_used_before_it_is_defined(self):
        error = refused('pos\ndrop\nstep\n\\ later\n: step north move ;')
        assert error.line == 3

    def test_a_definition_that_uses_itself(self):
        error = refused(': loop loop ;')
        assert error.line == 1 and 'itself' in error.message

    def test_a_definition_left_open(self):
        error = refused('pos\n: step north move\ndrop')
        assert error.line == 2

    def test_a_definition_inside_a_definition(self):
        error = refused(': a 1\n: b 2 ;\n;')
        assert error.line == 2

    def test_a_semicolon_without_a_colon(self):
        assert refused('pos ;').line == 1

    def test_a_definition_cannot_start_inside_a_structure(self):
        error = refused('1 if\n: a 1 ;\nthen')
        assert error.line == 2

    def test_a_name_defined_twice(self):
        assert refused(': a 1 ;\n: a 2 ;').line == 2
        assert refused('variable a\n: a 2 ;').line == 2
        assert refused('3 constant a\nvariable a').line == 2

    def test_a_built_in_word_cannot_be_redefined(self):
        for text in (': dup dup dup ;', 'variable north', '1 constant if',
                     'create pos 3 allot'):
            error = refused(text)
            assert error.line == 1 and 'word of the machine' in error.message

    def test_a_number_is_not_a_name(self):
        assert refused('variable 7').line == 1

    def test_a_number_that_does_not_fit_a_cell(self):
        error = refused(f'1\n{CELL_MAX + 1}')
        assert error.line == 2 and 'cell' in error.message
        assert refused(f'{CELL_MIN - 1}').line == 1
        assert refused('4294967296').line == 1

    def test_an_if_with_no_then(self):
        error = refused('pos\n1 if drop\ndrop')
        assert error.line == 2 and 'if' in error.message

    def test_an_if_left_open_in_a_definition(self):
        error = refused(': a\n1 if drop\n;')
        assert error.line == 2

    def test_a_then_with_no_if(self):
        assert refused('pos\nthen').line == 2
        assert refused('begin then').line == 1

    def test_an_else_with_no_if(self):
        assert refused('pos\nelse').line == 2

    def test_two_elses(self):
        assert refused('1 if else\nelse then').line == 2

    def test_a_begin_with_no_end(self):
        error = refused('pos\nbegin drop\ndrop')
        assert error.line == 2 and 'begin' in error.message

    def test_until_again_and_repeat_without_a_begin(self):
        assert refused('pos\n1 until').line == 2
        assert refused('pos\nagain').line == 2
        assert refused('pos\nrepeat').line == 2

    def test_a_while_without_a_begin_or_a_repeat(self):
        assert refused('1 while').line == 1
        error = refused('begin 1 while drop\nuntil')
        assert error.line == 2
        error = refused('pos\nbegin 1 while drop')
        assert error.line == 2

    def test_a_comment_never_closed(self):
        error = refused('pos\n( an open comment\ndrop')
        assert error.line == 2

    def test_say_with_no_name(self):
        error = refused('1 2 3\nsay')
        assert error.line == 2 and 'say' in error.message

    def test_constant_without_a_number(self):
        assert refused('constant x').line == 1
        assert refused('pos constant x').line == 1
        assert refused('5 constant').line == 1

    def test_defining_words_inside_a_definition(self):
        assert refused(': a 5 constant x ;').line == 1
        assert refused(': a variable x ;').line == 1
        assert refused(': a create x 3 allot ;').line == 1

    def test_defining_words_inside_a_structure(self):
        assert refused('1 if variable x then').line == 1

    def test_create_takes_a_number_and_allot(self):
        assert refused('create x').line == 1
        assert refused('create x allot').line == 1
        assert refused('create x 3').line == 1
        assert refused('create x 0 allot').line == 1
        assert refused('create x 3 drop').line == 1

    def test_allot_on_its_own(self):
        assert refused('pos\n3 allot').line == 2

    def test_too_much_memory(self):
        assert Program(f'create big {MEMORY_CELLS} allot').allocated == MEMORY_CELLS
        error = refused(f'create big {MEMORY_CELLS} allot\nvariable one')
        assert error.line == 2 and 'memory' in error.message
        assert refused(f'create big {MEMORY_CELLS + 1} allot').line == 1

    def test_a_refusal_names_the_line(self):
        error = refused('pos\n\n\nfly')
        assert str(error) == 'line 4: fly is not a word'


class TestMemoryIsHandedOutInOrder:

    def test_variables_take_the_lowest_free_cells(self):
        program = Program('variable a\nvariable b\ncreate seen 8 allot\nvariable c')
        assert program.words['a'] == ('lit', 0)
        assert program.words['b'] == ('lit', 1)
        assert program.words['seen'] == ('lit', 2)
        assert program.words['c'] == ('lit', 10)
        assert program.allocated == 11

    def test_a_constant_takes_no_memory(self):
        program = Program('20 constant patience\nvariable a')
        assert program.words['patience'] == ('lit', 20)
        assert program.words['a'] == ('lit', 0)

    def test_a_constant_may_be_a_built_in_name_or_negative(self):
        program = Program('south constant ahead\n-1 constant none\nahead none')
        assert [item.arg for item in program.code] == [3, -1]


class TestPricing:
    """A line costs the words on it; a definition costs its body; a straight
    run costs the top level with every use of a definition expanded."""

    def ticks_of(self, text):
        return [entry[2] for entry in Program(text).listing()]

    def test_a_line_is_priced_by_its_words(self):
        assert self.ticks_of('pos dist 3 <') == [4]

    def test_a_number_a_constant_and_a_variable_cost_a_tick(self):
        program = Program('variable a\n7 constant b\n7 a b north')
        assert program.listing()[2][2] == 4 * NUMBER_TICKS

    def test_a_definition_and_its_uses(self):
        listing = Program(': step north move ;\nstep step').listing()
        assert listing[0] == (1, ': step north move ;', 3, ('step', 3))
        assert listing[1] == (2, 'step step', 2 * CALL_TICKS, None)

    def test_a_defining_word_costs_nothing(self):
        listing = Program('variable count\n20 constant patience\ncreate seen 4 allot').listing()
        assert [entry[2] for entry in listing] == [None, None, None]
        assert [entry[3] for entry in listing] == [None, None, None]

    def test_a_multi_line_definition(self):
        listing = Program(': step\n  north\n  move ;\nstep').listing()
        assert listing[0] == (1, ': step', None, ('step', 3))
        assert [entry[2] for entry in listing] == [None, 1, 2, 1]

    def test_a_definition_total_expands_its_calls(self):
        program = Program(': a 1 2 + ;\n: b a a ;\n: c b 5 ;\nc')
        assert program.definitions['a'][1] == 4
        assert program.definitions['b'][1] == 2 * (CALL_TICKS + 4) + 1
        assert program.definitions['c'][1] == (CALL_TICKS + 11) + 1 + 1
        assert program.ticks == CALL_TICKS + 14

    def test_a_straight_run_prices_the_top_level(self):
        program = Program(': step north move ;\nstep\npos drop drop\n3 begin 1- dup 0= until drop')
        # step: call 1 + body 3; pos drop drop: 3; the loop line once: 6
        assert program.ticks == 4 + 3 + 6

    def test_then_and_begin_cost_nothing(self):
        assert self.ticks_of('1 if 2 then\nbegin 1 until') == [3, 2]

    def test_a_blank_or_comment_line_has_no_ticks(self):
        assert self.ticks_of('\n\\ nothing\n( nor this )\npos') == [None, None, None, 1]

    def test_a_multi_line_comment_charges_the_lines_it_leaves(self):
        assert self.ticks_of('pos ( start\nmiddle\nend ) drop') == [1, None, 1]

    def test_the_whole_listing_names_every_source_line(self):
        text = 'pos\n\n: a drop ;\n\\ end'
        listing = Program(text).listing()
        assert [entry[0] for entry in listing] == [1, 2, 3, 4]
        assert [entry[1] for entry in listing] == text.splitlines()
