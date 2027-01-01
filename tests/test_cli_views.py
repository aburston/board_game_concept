"""What a `show` command has to say, checked without printing any of it.

The views are the one place the table and the JSON both read from, so what is
asserted here is asserted about both formats at once.
"""

from board_game_concept.domain import army
from board_game_concept import Board, Player, UnitType
from board_game_concept.cli import views
from board_game_concept.http import views as http_views
from board_game_concept.service import games

from game_harness import GameHarness


def a_game(tmp_path):
    """Two players, a type each, a unit each, deployed and resolved."""
    harness = GameHarness(tmp_path)
    harness.create(4, 4, [1, 2])
    harness.deploy(1, [('tank', 'T', 3, 5, 10)], [('tank', 'alpha', 0, 0)])
    harness.deploy(2, [('scout', 'S', 1, 2, 10)], [('scout', 'recon', 3, 3)])
    harness.resolve()
    return harness


def test_types_view_lists_every_type_with_its_statistics(tmp_path):
    session = a_game(tmp_path).session(0)

    entries = views.types_view(session.getPlayers())

    by_name = {entry['name']: entry for entry in entries}
    assert by_name['tank'] == {
        'player': 1, 'name': 'tank', 'symbol': 'T',
        'attack': 3, 'health': 5, 'energy': 10, 'compute': 0, 'sight': 0,
        'program': False, 'cost': 18, 'sprite': 'fighter'}
    assert by_name['scout']['player'] == 2


def test_types_view_lists_a_sight_and_counts_it_in_the_cost(tmp_path):
    harness = GameHarness(tmp_path, 'sees')
    harness.create(6, 6, [1, 2], default_army=False)
    harness.deploy(1, [('Scout', 's', 0, 4, 6, 2, None, 2),
                       ('Post', 'p', 0, 1, 0, 0, None, 1),
                       ('Wall', 'W', 0, 10, 0)], [('Wall', 'w1', 0, 0)])
    by_name = {entry['name']: entry for entry in views.types_view(
        harness.session(1).getPlayers())}
    assert (by_name['Scout']['sight'], by_name['Scout']['cost']) == (2, 24)
    assert (by_name['Post']['sight'], by_name['Post']['cost']) == (1, 5)
    assert (by_name['Wall']['sight'], by_name['Wall']['cost']) == (0, 10)


def test_a_design_that_was_met_is_listed_with_its_sight(tmp_path):
    met = [{'owner': 2, 'name': 'Post', 'symbol': 'p', 'attack': 0,
            'health': 1, 'energy': 0, 'sight': 2, 'first_seen': 3,
            'last_seen': 4},
           {'owner': 2, 'name': 'Wall', 'symbol': 'W', 'attack': 0,
            'health': 10, 'energy': 0, 'first_seen': 3, 'last_seen': 3}]
    post, wall = http_views.types_seen_view(met)
    # its sight is disclosed with its attack, health and energy, and the
    # cost counts it; nothing is said of how it thinks
    assert (post['sight'], post['cost']) == (2, 13)
    assert (wall['sight'], wall['cost']) == (0, 10)
    assert 'compute' not in post and 'program' not in post


def test_units_view_carries_the_units_own_statistics(tmp_path):
    session = a_game(tmp_path).session(0)

    entries = views.units_view(session.getBoard())

    alpha = [entry for entry in entries if entry['name'] == 'alpha'][0]
    assert alpha['player'] == 1
    assert alpha['type'] == 'tank'
    assert alpha['symbol'] == 'T'
    assert (alpha['x'], alpha['y']) == (0, 0)
    assert alpha['state'] == 'holding'
    assert alpha['direction'] is None
    assert alpha['health'] == 5


def test_units_view_says_a_unit_is_moving_and_where(tmp_path):
    # an order is a controller's now, held on the unit until the turn
    # resolves, so the view is taken from the board that holds it
    client = a_game(tmp_path).session(1)
    client.getBoard().getUnitByName('alpha')[0].move(UnitType.EAST)

    entries = views.units_view(client.getBoard())

    alpha = [entry for entry in entries if entry['name'] == 'alpha'][0]
    assert alpha['state'] == 'moving'
    assert alpha['direction'] == 'east'


def test_units_view_gives_a_destroyed_unit_no_position(tmp_path):
    harness = a_game(tmp_path)
    board = harness.session(0).getBoard()
    board.getUnitByName('alpha')[0].setDestroyed(True)

    entries = views.units_view(board)

    alpha = [entry for entry in entries if entry['name'] == 'alpha'][0]
    assert alpha['state'] == 'destroyed'
    assert alpha['x'] is None and alpha['y'] is None
    assert alpha['direction'] is None


def test_units_view_gives_an_undeployed_unit_no_position():
    # a unit waiting to be deployed holds the square it asked for and is not
    # standing on it yet, which is the board's own state rather than one a
    # session keeps for long: `deploy unit` resolves it at once
    board = Board(4, 4)
    board.add(Player(1), 1, 1, 'alpha', UnitType('tank', 'T', 3, 5, 10))

    entries = views.units_view(board)

    assert entries[0]['state'] == 'waiting'
    assert entries[0]['x'] is None and entries[0]['y'] is None


def test_players_view_marks_the_eliminated(tmp_path):
    session = a_game(tmp_path).session(0)

    entries = views.players_view(session.getPlayers(), eliminated=(2,),
                                 board=session.getBoard())

    # the administrator reads every record, so every player's points are known
    budget = Player.DEFAULT_BUDGET
    assert entries == [
        {'player': 1, 'status': 'active',
         'budget': budget, 'spent': 18, 'left': budget - 18},
        {'player': 2, 'status': 'eliminated',
         'budget': budget, 'spent': 13, 'left': budget - 13}]


def test_players_view_leaves_another_players_points_unknown(tmp_path):
    session = a_game(tmp_path).session(1)

    entries = views.players_view(session.getPlayers(),
                                 board=session.getBoard())

    by_number = {entry['player']: entry for entry in entries}
    assert by_number[1]['budget'] == Player.DEFAULT_BUDGET
    assert by_number[1]['spent'] == 18
    assert (by_number[2]['budget'], by_number[2]['spent'],
            by_number[2]['left']) == (None, None, None)


def test_pending_view_names_the_order_each_unit_holds(tmp_path):
    harness = a_game(tmp_path)
    harness.order(1, [('alpha', UnitType.NORTH)])

    entries = views.pending_view(harness.session(0).getPlayers())

    ordered = [entry for entry in entries if entry['unit'] == 'alpha'][0]
    assert ordered['player'] == 1
    assert ordered['order'] == 'move north'


def test_pending_view_is_empty_before_anyone_orders(tmp_path):
    harness = GameHarness(tmp_path)
    harness.create(4, 4, [1, 2])

    assert views.pending_view(harness.session(0).getPlayers()) == []


def test_board_view_holds_the_squares_and_a_legend(tmp_path):
    session = a_game(tmp_path).session(0)

    view = views.board_view(session.getBoard())

    assert (view['size_x'], view['size_y']) == (4, 4)
    assert len(view['rows']) == 4 and len(view['rows'][0]) == 4
    assert view['rows'][0][0] == 'T'
    assert view['rows'][3][3] == 'S'
    assert view['rows'][0][1] == ' '
    assert view['legend'] == [
        {'symbol': 'S', 'player': 2, 'type': 'scout'},
        {'symbol': 'T', 'player': 1, 'type': 'tank'}]


def test_board_view_of_an_empty_board_has_no_legend(tmp_path):
    harness = GameHarness(tmp_path)
    harness.create(3, 3, [1])

    view = views.board_view(harness.session(0).getBoard())

    assert view['legend'] == []
    assert view['rows'] == [[' '] * 3] * 3


def test_types_view_holds_the_catalogue_before_a_type_is_defined(tmp_path):
    """A player is registered with the default catalogue, and nothing else."""
    harness = GameHarness(tmp_path)
    harness.create(3, 3, [1])
    session = harness.session(0)

    listed = views.types_view(session.getPlayers())

    assert sorted(entry['name'] for entry in listed) == sorted(army.types())
    assert all(entry['player'] == 1 for entry in listed)
    assert views.units_view(session.getBoard()) == [], 'and nothing deployed'
