"""What `Board.commit` reports about the turn it just resolved."""

import itertools

from board_game_concept import Board, Player, UnitType
from board_game_concept.domain import describe
from board_game_concept.domain.unit import exchangeAttacks


def kinds(events):
    return [event.kind for event in events]


def detail(events, kind):
    return [event.detail for event in events if event.kind == kind]


def owned(events, kind):
    """Which players each event of this kind says its units belong to.

    An event names a unit and says whose it is, because a name only has to be
    unique within one player's own units - see `visibility`.
    """
    return [event.detail.get('players') for event in events
            if event.kind == kind]


def without_owners(events, kind):
    """The detail of each event of this kind, less whose units it names."""
    return [{key: value for key, value in event.detail.items()
             if key != 'players'}
            for event in events if event.kind == kind]


def test_a_quiet_turn_reports_nothing():
    board = Board(3, 3)
    assert board.commit() == []


def test_a_deployment_is_reported():
    board = Board(3, 3)
    p1 = Player(1)
    board.add(p1, 0, 0, 'a1', UnitType('Attacker', 'A', 1, 5, 100))
    events = board.commit()
    assert kinds(events) == ['deployed']
    assert without_owners(events, 'deployed') == [
        {'unit': 'a1', 'x': 0, 'y': 0}]
    assert owned(events, 'deployed') == ['1']


def test_a_move_is_reported_with_where_it_ended():
    board = Board(3, 3)
    p1 = Player(1)
    board.add(p1, 0, 0, 'a1', UnitType('Attacker', 'A', 1, 5, 100))
    board.commit()

    board.getUnitByName('a1')[0].move(UnitType.EAST)
    events = board.commit()
    assert without_owners(events, 'moved') == [{'unit': 'a1', 'x': 1, 'y': 0}]
    assert owned(events, 'moved') == ['1']


def test_a_contest_reports_every_attack_and_who_held_the_square():
    board = Board(4, 2)
    p1, p2 = Player(1), Player(2)
    # the attacker's one strike is lethal, so the contest is decided in the
    # single exchange and a1 takes the square
    board.add(p1, 0, 0, 'a1', UnitType('Attacker', 'A', 4, 5, 100))
    board.add(p2, 1, 0, 'd1', UnitType('Defender', 'D', 2, 4, 100))
    board.commit()

    board.getUnitByName('a1')[0].move(UnitType.EAST)
    events = board.commit()

    assert 'engaged' in kinds(events)
    assert 'contested' in kinds(events)
    assert {'unit': 'a1', 'target': 'd1', 'damage': 4,
            'target_health': 4, 'target_player': 2} in without_owners(
        events, 'attacked')
    assert owned(events, 'attacked') == ['1,2', '1,2'], (
        'an attack is both players\' business')
    assert {'unit': 'd1', 'target': 'a1', 'damage': 2,
            'target_health': 5, 'target_player': 1} in without_owners(
        events, 'attacked')
    assert without_owners(events, 'destroyed') == [{'unit': 'd1'}]
    assert owned(events, 'destroyed') == ['2'], 'the unit that fell was theirs'
    assert without_owners(events, 'held') == [{'unit': 'a1', 'x': 1, 'y': 0}]
    assert owned(events, 'held') == ['1']


def test_an_undecided_contest_reports_the_retreat():
    board = Board(4, 2)
    p1, p2 = Player(1), Player(2)
    # the fare takes everything either of them has, so neither can pay for an
    # attack once it arrives and neither can win the square
    board.add(p1, 0, 0, 'a1', UnitType('Attacker', 'A', 9, 5, 5))
    board.add(p2, 2, 0, 'b1', UnitType('Brawler', 'B', 9, 5, 5))
    board.commit()

    board.getUnitByName('a1')[0].move(UnitType.EAST)
    board.getUnitByName('b1')[0].move(UnitType.WEST)
    events = board.commit()

    assert 'contested' in kinds(events)
    assert detail(events, 'attacked') == []
    retreated = {d['unit'] for d in detail(events, 'retreated')}
    assert retreated == {'a1', 'b1'}


def test_events_read_as_lines_of_text():
    board = Board(3, 3)
    p1 = Player(1)
    board.add(p1, 0, 0, 'a1', UnitType('Attacker', 'A', 1, 5, 100))
    assert describe(board.commit()) == 'a1 is placed at (0, 0)'


def test_a_units_numbers_survive_a_round_trip_as_numbers():
    """A unit written out and read back needs no converting on the way in."""
    from board_game_concept.storage.serialise import units_document

    board = Board(3, 3)
    p1 = Player(1)
    board.add(p1, 1, 2, 'a1', UnitType('Attacker', 'A', 3, 7, 40))
    board.commit()

    written = units_document(board)['units'][0]
    assert written['player'] == 1
    assert written['attack'] == 3
    assert written['health'] == 7
    assert written['energy'] == 40
    assert written['x'] == 1 and written['y'] == 2


def _facing_pair(attacker_energy=40, defender_energy=40):
    # the energies are the units', not the types': a type must be designed
    # holding at least its health, since that is what one move costs, and
    # spending it down is what play does. Set after the deployment turn has
    # resolved, because a unit holding less than its design recovers through it
    board = Board(4, 2)
    p1, p2 = Player(1), Player(2)
    board.add(p1, 0, 0, 'a', UnitType('A', 'A', 3, 6, 40))
    board.add(p2, 1, 0, 'b', UnitType('B', 'B', 3, 6, 40))
    board.commit()
    board.getUnitByName('a')[0].setEnergy(attacker_energy)
    board.getUnitByName('b')[0].setEnergy(defender_energy)
    return board


def test_engaging_a_standing_unit_costs_a_move():
    """unit-movement: every resolved move is charged for, engaging included."""
    board = _facing_pair()
    attacker = board.getUnitByName('a')[0]
    before = attacker.energy

    attacker.move(UnitType.EAST)
    board.commit()

    # the fare, which is the unit's health, and then the attacks the contest
    # landed
    spent = before - attacker.energy
    assert spent >= attacker.move_cost, "engaging a standing unit was free"


def test_crossing_open_ground_and_engaging_cost_the_same_move():
    open_ground = Board(4, 2)
    p1 = Player(1)
    open_ground.add(p1, 0, 0, 'lone', UnitType('A', 'A', 3, 6, 40))
    open_ground.commit()
    open_ground.getUnitByName('lone')[0].move(UnitType.EAST)
    open_ground.commit()
    crossing_cost = 40 - open_ground.getUnitByName('lone')[0].energy

    # the same move, but onto a square somebody is standing on. Read the cost
    # from the event log's own accounting rather than after combat has taken
    # its share
    engaging = _facing_pair()
    attacker = engaging.getUnitByName('a')[0]
    attacker.move(UnitType.EAST)
    energy_before = attacker.energy
    events = engaging.commit()
    attacks_landed = sum(1 for e in events
                         if e.kind == 'attacked' and e.detail['unit'] == 'a')
    engaging_cost = (energy_before - attacker.energy
                     - attacks_landed * attacker.attack)
    assert engaging_cost == crossing_cost


def test_a_unit_too_spent_to_attack_still_arrives():
    board = _facing_pair(attacker_energy=2)
    attacker = board.getUnitByName('a')[0]
    # exactly the fare - six health is two energy a square - and so nothing
    # left to attack with. Under simultaneous
    # resolution there is no order-independent moment at which "occupied" can
    # be tested, so a mover needs only the fare: it arrives and is inert in the
    # contest it walked into
    attacker.move(UnitType.EAST)
    events = board.commit()
    assert attacker.energy == 0 + UnitType.REST_GAIN, 'spent, then the gain'
    assert not any(e.kind == 'attacked' and e.detail['unit'] == 'a'
                   for e in events)
    assert not attacker.destroyed or attacker.health <= 0


def test_a_unit_that_cannot_pay_the_fare_does_not_move():
    board = _facing_pair(attacker_energy=1)
    attacker = board.getUnitByName('a')[0]
    attacker.setEnergy(0)
    attacker.move(UnitType.EAST)
    events = board.commit()
    assert (attacker.x, attacker.y) == (0, 0)
    assert attacker.energy == 0 + UnitType.REST_GAIN, 'paid nothing'
    assert [e.detail['reason'] for e in events if e.kind == 'refused'] == [
        'not enough energy to move']


def test_a_unit_woken_by_a_blow_reads_as_one():
    """Every kind the engine emits has words; a kind without them would be
    printed as its raw fields in every feed."""
    from board_game_concept.domain.events import record
    assert record('woken', {'unit': 'keep1', 'players': '1'})['text'] == \
        'keep1 is woken by the blow'


def _standing(number, name, attack, health):
    """A unit in a fight, able to pay for its strikes."""
    made = UnitType('T', 'T', attack, health, 40)
    made.setName(name)
    made.setPlayer(Player(number))
    return made


def _struck(events):
    """What each blow landed, and on what, in no order."""
    return sorted((d['unit'], d['target'], d['damage'], d['target_health'],
                   d['target_player']) for d in detail(events, 'attacked'))


def test_every_blow_says_the_health_it_was_struck_on():
    """Whatever order the square holds its units in."""
    for order in itertools.permutations(range(3)):
        units = [_standing(1, 'pawn', 1, 3), _standing(2, 'heavy', 8, 10),
                 _standing(2, 'runner', 3, 10)]
        events = []
        exchangeAttacks([units[index] for index in order], events)
        assert _struck(events) == [
            ('heavy', 'pawn', 8, 3, 1), ('heavy', 'runner', 8, 10, 2),
            ('pawn', 'heavy', 1, 10, 2), ('pawn', 'runner', 1, 10, 2),
            ('runner', 'heavy', 3, 10, 2), ('runner', 'pawn', 3, 3, 1)]


def test_a_second_exchange_says_what_the_first_left():
    unit = _standing(1, 'pawn', 0, 5)
    events, struck = [], set()
    exchangeAttacks([unit, _standing(2, 'a', 2, 9)], events, struck=struck)
    exchangeAttacks([unit, _standing(2, 'b', 10, 9)], events, struck=struck)
    assert _struck(events) == [('a', 'pawn', 2, 5, 1),
                               ('b', 'pawn', 10, 3, 1)]


def test_a_unit_struck_past_its_end_is_destroyed_once():
    events = []
    exchangeAttacks([_standing(1, 'pawn', 1, 3), _standing(2, 'heavy', 8, 9),
                     _standing(2, 'runner', 3, 10)], events)
    assert detail(events, 'destroyed') == [{'unit': 'pawn', 'players': '1'}]
    assert len([d for d in detail(events, 'attacked')
                if d['target'] == 'pawn']) == 2, 'both blows are still told'


def test_units_destroyed_together_are_each_told_once():
    """Two players' units of one name among them, which are two units."""
    events = []
    exchangeAttacks([_standing(1, 'pawn', 5, 3), _standing(2, 'pawn', 5, 3),
                     _standing(3, 'other', 5, 3)], events)
    assert sorted((d['unit'], d['players'])
                  for d in detail(events, 'destroyed')) == [
        ('other', '3'), ('pawn', '1'), ('pawn', '2')]
