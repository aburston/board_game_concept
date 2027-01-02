"""How large a board may be, and where what is shipped stands on one."""

import pathlib
import re

import pytest

from board_game_concept import campaign as content
from board_game_concept.domain import Board, army
from board_game_concept.domain.board import MAX_SIZE, MIN_SIZE
from board_game_concept.service import campaign as service

from test_campaign_service import RUNNER, a_campaign

FORWARD = {'when': {'id': 'always'}, 'do': {'id': 'forward'}}


def test_the_limits_are_two_and_sixteen():
    assert (MIN_SIZE, MAX_SIZE) == (2, 16)
    for size in ((16, 16), (2, 2), (16, 2), (2, 16)):
        board = Board(*size)
        assert (board.size_x, board.size_y) == size


@pytest.mark.parametrize('size', [(17, 16), (16, 17), (1, 8), (8, 1)])
def test_a_size_outside_them_is_refused(size):
    with pytest.raises(AssertionError, match='from 2 to 16'):
        Board(*size)


def test_a_fight_of_the_campaign_is_on_the_default_board(tmp_path):
    campaign = a_campaign(tmp_path)
    service.with_reference(campaign, '1')
    campaign.fight('1')
    board = campaign.kept_turn('1', service.LATEST, 1)['board']
    assert len(board['rows']) == 16
    assert {len(row) for row in board['rows']} == {16}


@pytest.mark.parametrize('level', service.levels(), ids=lambda each: each.key)
def test_every_shipped_army_stands_in_the_middle_at_its_own_depth(level):
    """Column 0 of a file is the first of the middle eight, and its depth is
    counted from the army's own edge."""
    theirs = service.doctrine_setup(level.opponent, level.base,
                                    service.OPPONENT_SEAT)
    armies = [(level.opponent, theirs, lambda y: y)]
    if level.reference:
        # a level of Basics holds its formations read already, so its file
        # is asked
        source = (level.reference if level.given is None
                  else content.read_basics(level.number)['reference'])
        armies.append((source, service.reference_setup(level),
                       lambda y: 15 - y))
    for source, setup, depth in armies:
        assert all(4 <= unit['x'] < 12 for unit in setup['units'])
        if not source.get('units'):
            continue                     # the stock army, with changes
        written = sorted((kind, column, back) for kind, _name, column, back
                         in source['units'])
        stands = sorted((unit['type'], unit['x'] - 4, depth(unit['y']))
                        for unit in setup['units'])
        assert stands == written


def test_the_middle_is_filled_first_and_the_flanks_are_open(tmp_path):
    campaign = a_campaign(tmp_path)
    squares = campaign._fill_squares()
    assert len(squares) == len(set(squares)) == 48
    assert {(x, y) for x, y in squares[:24]} == {
        (x, y) for x in range(4, 12) for y in (13, 14, 15)}
    campaign.add_type(RUNNER, [FORWARD])
    for column in (0, 15):
        campaign.place('1', 'Runner', column, 8)
    assert {(0, 8), (15, 8)} <= {
        (unit['x'], unit['y'])
        for unit in campaign.formation('1')['units']}


def test_the_array_is_drawn_in_the_rules_as_it_is_deployed():
    text = (pathlib.Path(__file__).parent.parent
            / 'GAME_RULES.md').read_text(encoding='utf-8')
    assert 'columns 4 to 11 of the default' in text
    drawn = {(int(depth), x): symbol
             for depth, row in re.findall(
                 r'^    depth (\d)   ((?:\S  ){7}\S)', text, re.MULTILINE)
             for x, symbol in enumerate(row.split()) if symbol != '.'}
    symbols = {name: record['symbol']
               for name, record in army.types().items()}
    assert drawn == {(depth, x): symbols[type_name]
                     for depth, x, type_name, _name in army.ARRAY}
