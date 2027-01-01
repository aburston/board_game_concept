"""Reading a line as a command.

The parser answers questions about shape - how many arguments, which are
numbers, which words are directions - and nothing about the game, so none of
these tests needs a board, a player or a file.
"""

import pytest

from board_game_concept.cli.parser import ParseError, parse
from board_game_concept.cli import roles
from board_game_concept.service import commands
from board_game_concept.domain import Player, UnitType


def refused(line):
    with pytest.raises(ParseError) as raised:
        parse(line)
    return raised.value.message


class TestBlankAndUnknown:

    def test_a_blank_line_is_no_command(self):
        assert parse('') is None
        assert parse('   ') is None

    def test_an_unknown_verb_is_refused(self):
        assert refused('wibble') == 'invalid command'
        assert refused('wibble with arguments') == 'invalid command'

    @pytest.mark.parametrize('line', [
        'add_player 1', 'add_unit Cross x1 0 0', 'set_board 4 4',
        'add_type Cross X 1 1 10', 'integer 1', 'subject show'])
    def test_the_parser_own_methods_are_not_verbs(self, line):
        # the verb used to be turned into a method name and looked up, so
        # every helper was reachable as a command the grammar does not contain
        assert refused(line) == 'invalid command'


class TestBareCommands:

    @pytest.mark.parametrize('line,expected', [
        ('help', commands.Help()),
        ('exit', commands.Exit()),
        ('reload', commands.Reload()),
        ('commit', commands.Commit()),
    ])
    def test_bare_commands(self, line, expected):
        assert parse(line) == expected


class TestShow:

    @pytest.mark.parametrize('subject', ['board', 'types', 'units', 'players', 'pending'])
    def test_every_subject(self, subject):
        assert parse(f'show {subject}') == commands.Show(subject=subject)

    def test_without_a_subject(self):
        assert refused('show') == 'invalid show command'

    def test_with_an_unknown_subject(self):
        assert refused('show wibble') == 'invalid show command'

    def test_a_subject_is_shown_as_a_table_by_default(self):
        assert parse('show units').format == 'table'

    @pytest.mark.parametrize(
        'subject', ['board', 'types', 'units', 'players', 'pending'])
    def test_every_subject_can_be_asked_for_as_json(self, subject):
        assert parse(f'show {subject} json') == commands.Show(
            subject=subject, format='json')

    def test_an_unknown_trailing_word_is_refused(self):
        # it used to be ignored, so a mistyped `json` printed a table
        assert refused('show units wibble') == 'invalid show command'

    def test_a_trailing_word_after_json_is_refused(self):
        assert refused('show units json wibble') == 'invalid show command'


class TestSetBoard:

    def test_two_dimensions(self):
        assert parse('set board 4 5') == commands.SetBoard(size_x=4, size_y=5)

    def test_without_a_subject(self):
        assert refused('set') == 'invalid set command'

    def test_with_an_unknown_subject(self):
        assert refused('set wibble 1 2') == 'invalid set command'

    @pytest.mark.parametrize('line', ['set board', 'set board 4', 'set board 4 5 6'])
    def test_wrong_number_of_dimensions(self, line):
        assert refused(line) == 'must provide x and y for size'

    @pytest.mark.parametrize('line', ['set board a b', 'set board 4 b'])
    def test_dimensions_that_are_not_numbers(self, line):
        assert refused(line) == 'x and y must be a numbers'


class TestAdd:

    def test_without_a_subject(self):
        assert refused('add') == 'invalid add command'

    def test_with_an_unknown_subject(self):
        assert refused('add wibble 1') == 'invalid add command'

    def test_a_player(self):
        assert parse('add player 2') == commands.AddPlayer(number=2)

    @pytest.mark.parametrize('line', ['add player', 'add player 1 2 3'])
    def test_a_player_with_the_wrong_arguments(self, line):
        assert refused(line) == (
            'must provide a player number and an optional budget')

    def test_a_player_with_a_budget(self):
        assert parse('add player 1 150') == commands.AddPlayer(
            number=1, budget=150)

    def test_a_player_without_a_budget_takes_the_default(self):
        assert parse('add player 1').budget == Player.DEFAULT_BUDGET

    def test_a_budget_that_is_not_a_number(self):
        assert refused('add player 1 lots') == 'budget must be a number'

    def test_a_player_that_is_not_a_number(self):
        assert refused('add player two') == 'player number must be a number'

    def test_a_type(self):
        assert parse('add type Cross X 1 2 10') == commands.AddType(
            name='Cross', symbol='X', attack=1, health=2, energy=10,
            compute=0)

    def test_a_type_with_compute(self):
        assert parse('add type Cross X 1 2 10 4') == commands.AddType(
            name='Cross', symbol='X', attack=1, health=2, energy=10,
            compute=4)

    def test_a_type_with_sight(self):
        assert parse('add type Scout s 0 4 6 2 2') == commands.AddType(
            name='Scout', symbol='s', attack=0, health=4, energy=6,
            compute=2, sight=2)

    def test_a_type_with_no_sight_named_has_none(self):
        assert parse('add type Scout s 0 4 6 2').sight == 0
        assert parse('add type Wall W 0 10 0').sight == 0

    @pytest.mark.parametrize('line', ['add type', 'add type Cross X 1 2',
                                      'add type Cross X 1 2 10 11 2 3'])
    def test_a_type_with_the_wrong_arguments(self, line):
        assert refused(line) == (
            'must provide 5 args for type, and optionally its compute and '
            'then its sight')

    def test_a_type_whose_statistics_are_not_numbers(self):
        assert refused('add type Cross X a 2 10') == (
            'attack, health, energy and compute must be numbers')

    def test_a_type_whose_sight_is_not_a_number(self):
        assert refused('add type Scout s 0 4 6 2 far') == (
            'sight must be a number')

    def test_a_unit(self):
        assert parse('add unit Cross x1 0 3') == commands.AddUnit(
            type_name='Cross', name='x1', x=0, y=3)

    @pytest.mark.parametrize('line', ['add unit', 'add unit Cross x1 0',
                                      'add unit Cross x1 0 3 4'])
    def test_a_unit_with_the_wrong_arguments(self, line):
        assert refused(line) == 'must provide 4 args for unit'

    def test_a_unit_whose_coordinates_are_not_numbers(self):
        assert refused('add unit Cross x1 a 3') == 'x and y must be numbers'


class TestLoad:

    def test_without_a_subject(self):
        assert refused('load') == 'invalid load command'

    def test_with_an_unknown_subject(self):
        assert refused('load wibble file.yaml') == 'invalid load command'

    def test_a_board(self):
        assert parse('load board board.yaml') == commands.LoadBoard(
            path='board.yaml')

    def test_a_player(self):
        assert parse('load player player_1.yaml') == commands.LoadPlayer(
            path='player_1.yaml')

    @pytest.mark.parametrize('line,subject', [
        ('load board', 'board'), ('load player', 'player'),
        ('load board a b', 'board')])
    def test_with_the_wrong_arguments(self, line, subject):
        assert refused(line) == f'must provide 1 args for load {subject}'


class TestThereAreNoOrders:
    """A player gives no orders: every move is a controller's."""

    @pytest.mark.parametrize('line', ['move x1 north', 'hold x1', 'move',
                                      'move x1 nowhere'])
    def test_an_order_is_not_a_command(self, line):
        assert refused(line) == 'invalid command'


class TestSetProgram:

    def test_a_program_is_read_from_a_file(self):
        assert parse('set program Runner hunt.c') == commands.SetProgramFile(
            type_name='Runner', path='hunt.c')

    @pytest.mark.parametrize('line', ['set program', 'set program Runner',
                                      'set program Runner a.c b.c'])
    def test_with_the_wrong_arguments(self, line):
        assert refused(line) == (
            'must provide a type and the file holding its program')


class TestTheRecord:

    def test_a_program_is_shown_by_type(self):
        assert parse('show program Keep') == commands.Show(
            subject='program', name='Keep')
        assert parse('show program Keep json').format == 'json'
        assert refused('show program') == 'must provide the name of a type'

    def test_the_machine_code_is_shown_by_type_on_request(self):
        assert parse('show machine Keep') == commands.Show(
            subject='machine', name='Keep')
        assert parse('show machine Keep json').format == 'json'
        assert refused('show machine') == 'must provide the name of a type'
        assert refused('show machine Keep known') == 'invalid show command'

    def test_a_turn_is_shown_by_number(self):
        assert parse('show turn 12') == commands.Show(subject='turn', turn=12)
        assert parse('show turn 12 known') == commands.Show(
            subject='turn', turn=12, known=True)
        assert parse('show turn 12 known json') == commands.Show(
            subject='turn', turn=12, known=True, format='json')
        assert refused('show turn twelve') == 'the turn must be a number'
        assert refused('show turn 12 unknown') == 'invalid show command'

    def test_stepping(self):
        assert parse('next') == commands.Next()
        assert parse('prev') == commands.Prev()


class TestRoles:

    def test_the_server_may_size_the_board_and_the_others_may_not(self):
        command = parse('set board 4 4')
        assert roles.SERVER.allows(command)
        assert not roles.CLIENT.allows(command)
        assert not roles.OBSERVER.allows(command)

    @pytest.mark.parametrize('line', [
        'add type Cross X 1 1 10', 'add unit Cross x1 0 0',
        'set flag x1', 'set program Cross hunt.c', 'commit',
        'set board 4 4', 'load player p.yaml'])
    def test_the_observer_holds_nothing_that_writes(self, line):
        command = parse(line)
        assert not roles.OBSERVER.allows(command)
        assert roles.OBSERVER.refusal(command) == 'invalid command'

    def test_every_role_may_show_the_pending_orders_it_holds(self):
        """A player's session holds its own published orders and nobody's else.

        The client used to be refused this, which read as a rule about
        secrecy and was not one: a player's session is built from that
        player's own view, so `pending` is their own army and no part of
        anybody's plan. Refusing it meant an army that had been committed and
        not yet deployed could be read in a browser and not at a prompt.
        """
        command = parse('show pending')
        assert roles.CLIENT.allows(command)
        assert roles.SERVER.allows(command)
        assert roles.OBSERVER.allows(command)

    def test_only_the_observer_reloads(self):
        command = parse('reload')
        assert roles.OBSERVER.allows(command)
        assert not roles.SERVER.allows(command)
        assert not roles.CLIENT.allows(command)


class TestTheTreeIsWalkable:

    def test_a_command_is_visited_by_its_kind(self):
        seen = []

        class Recorder(commands.Visitor):
            def visit_add_unit(self, node):
                seen.append((node.type_name, node.x, node.y))

            def generic_visit(self, node):
                seen.append(node.kind)

        Recorder().visit(parse('add unit Cross x1 1 2'))
        Recorder().visit(parse('commit'))
        assert seen == [('Cross', 1, 2), 'commit']

    def test_a_command_names_what_it_is_missing(self):
        with pytest.raises(TypeError, match='size_y'):
            commands.SetBoard(size_x=4)
