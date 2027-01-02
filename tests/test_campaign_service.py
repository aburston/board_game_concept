"""The campaign service: an army, a formation for each step, and fights.

Driven in process against a store on a temporary directory. A test that is
about the two backends agreeing names both; the rest run on the backend the
suite is run for. Nothing here goes near `tests/games`.
"""

import copy
import os
import subprocess
import sys

import pytest

from board_game_concept import campaign as content
from board_game_concept.cli.session import make_repository
from board_game_concept.domain import Account, Kind, Player, army
from board_game_concept.domain import rule_program
from board_game_concept.service import campaign as service
from board_game_concept.service import games, registry
from board_game_concept.service.commands import AddType
from board_game_concept.service.errors import GameError, NotAuthorised
from board_game_concept.storage.campaign_store import make_campaign_store

from conftest import past_basics, past_hacker, past_workshop
from game_harness import DEFAULT_BACKEND, GameHarness

BACKENDS = ('yaml', 'sqlite')
SOURCE = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'src')
ACCOUNT = 7


def rule(when, do, when_value=None, do_value=None):
    made = {'when': {'id': when}, 'do': {'id': do}}
    if when_value is not None:
        made['when']['value'] = when_value
    if do_value is not None:
        made['do']['value'] = do_value
    return made


FORWARD = [rule('always', 'forward')]
RESTING = [rule('energy_below', 'sleep', 'step_and_strike', 1),
           rule('always', 'forward'), rule('always', 'sleep', do_value=1)]

RUNNER = {'name': 'Runner', 'symbol': 'r', 'attack': 2, 'health': 4,
          'energy': 10, 'compute': 1}
LANCE = {'name': 'Lance', 'symbol': '!', 'attack': 5, 'health': 6,
         'energy': 12, 'compute': 2}
WALL = {'name': 'Wall', 'symbol': 'W', 'attack': 0, 'health': 10,
        'energy': 0, 'compute': 0}


def a_new_campaign(tmp_path, backend=None, account=ACCOUNT):
    backend = backend or DEFAULT_BACKEND
    return service.Campaign(make_campaign_store(backend, str(tmp_path)),
                            account)


def a_campaign(tmp_path, backend=None, account=ACCOUNT):
    """A campaign at the beginning of Workshop."""
    return past_basics(a_new_campaign(tmp_path, backend, account))


@pytest.fixture(name='campaign')
def _campaign(tmp_path):
    return a_campaign(tmp_path)


def having_won(campaign, *steps):
    """Say these steps are won, without the fights: for a test about what a
    win allows rather than about winning."""
    document = campaign.read()
    document['won'] = sorted(set(document['won']) | set(steps))
    campaign.store.write(campaign.account_id, document)
    return campaign


def win(campaign, step):
    """Win a step with its reference army."""
    service.with_reference(campaign, step)
    result = campaign.fight(step)
    assert result['result'] == service.WON, result
    return result


def squares(formation):
    return {unit['name']: (unit['x'], unit['y'])
            for unit in formation['units']}


# ------------------------------------------------------- whose a campaign is

def an_account(kind, account_id=ACCOUNT):
    return Account('somebody', 'hash', kind, account_id=account_id)


def test_workshop_begins_with_step_one_open_and_no_army(campaign):
    overview = campaign.overview()
    assert overview['steps'][0]['state'] == 'open'
    assert [step['state'] for step in overview['steps'][1:]] == (
        ['not yet open'] * (len(overview['steps']) - 1))
    assert campaign.army() == []
    assert overview['types'] == 0 and overview['room'] == 1


def test_the_observer_has_no_campaign(tmp_path):
    store = make_campaign_store(DEFAULT_BACKEND, str(tmp_path))
    with pytest.raises(NotAuthorised, match='the observer has no campaign'):
        service.for_account(store, an_account(Kind.OBSERVER))
    for kind in (Kind.PLAYER, Kind.ADMINISTRATOR):
        assert service.for_account(store, an_account(kind)).army() == []


def test_one_accounts_campaign_is_not_anothers(tmp_path):
    mine = a_campaign(tmp_path, account=7)
    theirs = a_campaign(tmp_path, account=8)
    mine.add_type(RUNNER, FORWARD)
    assert [held['name'] for held in mine.army()] == ['Runner']
    assert theirs.army() == []


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_campaign_is_as_it_was_left_under_a_new_store(tmp_path, backend):
    first = a_campaign(tmp_path, backend)
    first.add_type(RUNNER, FORWARD)
    first.place('1', 'Runner', 9, 14)
    again = a_campaign(tmp_path, backend)
    assert again.army() == first.army()
    assert again.formation('1') == first.formation('1')


# ------------------------------------------------------------------ the army

def test_a_legal_design_is_held_and_costs_the_sum_of_its_numbers(campaign):
    held = campaign.add_type(dict(RUNNER, compute=2), FORWARD)
    assert held['cost'] == 18
    assert campaign.army() == [held]


@pytest.mark.parametrize('design', (
    dict(RUNNER, energy=0, compute=0),
    dict(RUNNER, health=14),
    dict(RUNNER, attack=0, health=10, energy=1, compute=2),
    dict(RUNNER, symbol='rr'),
))
def test_an_illegal_design_is_refused_as_any_setup_refuses_it(
        campaign, design, tmp_path):
    """The same sentence a multiplayer seat is given for the same design."""
    harness = GameHarness(tmp_path / 'multiplayer')
    harness.create(16, 16, [1, 2])
    with pytest.raises(GameError) as multiplayer:
        games.define_type(harness.session(1), AddType(**design))
    with pytest.raises(GameError) as refused:
        campaign.add_type(design, [])
    assert str(refused.value) == str(multiplayer.value)
    assert campaign.army() == []


def test_a_design_any_setup_accepts_is_accepted(campaign, tmp_path):
    harness = GameHarness(tmp_path / 'multiplayer')
    harness.create(16, 16, [1, 2])
    games.define_type(harness.session(1), AddType(**WALL))
    assert campaign.add_type(WALL)['cost'] == 10


def test_a_name_the_army_already_uses_is_refused(campaign):
    campaign.add_type(RUNNER, FORWARD)
    having_won(campaign, 1)
    with pytest.raises(GameError, match='already has a type called Runner'):
        campaign.add_type(dict(LANCE, name='Runner'))
    assert len(campaign.army()) == 1


def test_a_number_that_is_not_a_number_is_refused(campaign):
    with pytest.raises(GameError, match='must be numbers'):
        campaign.add_type(dict(RUNNER, attack='lots'))
    with pytest.raises(GameError, match='a type needs health'):
        campaign.add_type({'name': 'Runner', 'symbol': 'r', 'attack': 1})
    with pytest.raises(GameError, match='named in 1 to'):
        campaign.add_type(dict(RUNNER, name='two words'))


def test_the_army_grows_a_type_for_each_step_won(campaign):
    campaign.add_type(RUNNER, FORWARD)
    with pytest.raises(GameError, match='step 2 makes room for another, and '
                                        'winning step 1 opens it'):
        campaign.add_type(LANCE)
    assert campaign.overview()['next_room'] == 2
    assert len(campaign.army()) == 1
    having_won(campaign, 1)
    campaign.add_type(LANCE)
    assert [held['name'] for held in campaign.army()] == ['Runner', 'Lance']
    assert campaign.overview()['next_room'] == 3
    with pytest.raises(GameError, match='step 3 makes room for another'):
        campaign.add_type(WALL)


def test_after_the_last_step_the_army_holds_as_many_as_it_likes(campaign):
    last = service.last_step()
    having_won(campaign, *range(1, last + 1))
    for number in range(last + 1):
        campaign.add_type(dict(WALL, name=f'Wall{number}'))
    assert len(campaign.army()) == last + 1
    assert campaign.overview()['room'] is None


def test_a_type_carries_the_rule_program_it_is_given(campaign):
    campaign.add_type(RUNNER, FORWARD)
    assert campaign.army()[0]['rules'] == FORWARD
    assert 'forward();' in campaign.program('Runner')['program']


def test_a_locked_entry_is_refused_and_the_program_is_as_it_was(campaign):
    campaign.add_type(RUNNER, FORWARD)
    with pytest.raises(GameError) as refused:
        campaign.change_type('Runner', rules=[rule('always', 'explore')])
    assert '`explore, not onto my own` is not unlocked yet; step 6 unlocks it' in str(
        refused.value)
    assert campaign.army()[0]['rules'] == FORWARD
    with pytest.raises(GameError, match='step 2 unlocks it'):
        campaign.change_type('Runner', rules=[rule('always', 'hold')])
    assert campaign.army()[0]['rules'] == FORWARD


def test_a_type_with_no_compute_carries_no_program(campaign):
    with pytest.raises(GameError, match='has compute 0, so it has no '
                                        'controller'):
        campaign.add_type(WALL, FORWARD)
    campaign.add_type(WALL)
    with pytest.raises(GameError, match='no controller and no program'):
        campaign.program('Wall')


def test_what_a_step_unlocks_may_be_used_once_the_step_may_be_fought(
        campaign):
    assert set(campaign.overview()['unlocked']) == {
        'always', 'forward', 'energy_below', 'sleep'}
    campaign.add_type(RUNNER, RESTING)
    with pytest.raises(GameError, match='step 2 unlocks it'):
        campaign.change_type('Runner', rules=[rule('always', 'hold')])
    having_won(campaign, 1)
    assert 'hold' in campaign.overview()['unlocked']
    campaign.change_type('Runner', rules=[rule('always', 'hold')])


def test_a_type_is_changed_for_every_step(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    one, two = campaign.formation('1'), campaign.formation('2')
    campaign.change_type('Runner', {'health': 6})
    assert campaign.army()[0]['health'] == 6
    assert campaign.army()[0]['rules'] == FORWARD
    assert campaign.formation('1')['cost'] == one['cost'] + 2
    assert campaign.formation('2')['cost'] == two['cost'] + 2 * len(
        two['units'])


def test_a_change_that_is_refused_changes_nothing(campaign):
    campaign.add_type(RUNNER, FORWARD)
    before = campaign.army()
    with pytest.raises(GameError, match='health must be a value'):
        campaign.change_type('Runner', {'health': 40, 'attack': 3})
    assert campaign.army() == before
    with pytest.raises(GameError, match='no type called Lance'):
        campaign.change_type('Lance', {'health': 3})


def test_a_type_that_loses_its_controller_loses_its_program(campaign):
    campaign.add_type(RUNNER, FORWARD)
    campaign.change_type('Runner', {'compute': 0})
    assert campaign.army()[0]['rules'] == []


def test_removing_a_type_takes_its_units_out_of_every_formation(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(LANCE, FORWARD)
    campaign.place('1', 'Runner', 4, 13)
    campaign.place('2', 'Lance', 4, 12)
    campaign.place('2', 'Runner', 5, 12)
    assert campaign.formations_using('Runner') == ['1', '2']
    campaign.remove_type('Runner')
    assert [held['name'] for held in campaign.army()] == ['Lance']
    for step in ('1', '2'):
        assert 'Runner' not in campaign.formation(step)['types_used']
    assert campaign.formations_using('Runner') == []
    # the room it took may be used for another type
    campaign.add_type(WALL)


def test_removing_the_flag_carriers_type_leaves_no_carrier(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(LANCE, FORWARD)
    campaign.arrange('2', [{'type': 'Runner', 'x': 7, 'y': 15},
                           {'type': 'Lance', 'x': 4, 'y': 12}], 'runner1')
    assert campaign.formation('2')['flag'] == 'runner1'
    campaign.remove_type('Runner')
    formation = campaign.formation('2')
    assert formation['flag'] is None
    assert formation['refusal'] == 'a unit must carry the flag'
    with pytest.raises(GameError, match='a unit must carry the flag'):
        campaign.fight('2')
    campaign.set_flag('2', formation['units'][0]['name'])
    assert campaign.formation('2')['refusal'] is None


def test_a_rule_list_is_priced_for_a_design(campaign):
    price = service.priced(LANCE, RESTING)
    assert [priced['sentence'] for priced in price['rules']] == [
        rule_program.sentence(listed) for listed in RESTING]
    assert price['cap'] == 200 and price['fits'] is True
    assert price['most'] > 0
    small = service.priced(dict(LANCE, compute=0, energy=12), [])
    assert small['cap'] == 0
    with pytest.raises(GameError, match='step 6 unlocks it'):
        service.priced(LANCE, [rule('always', 'explore')],
                       rule_program.unlocked_by(1))


# ---------------------------------------------------------------- formations

def test_the_first_formation_is_one_unit_carrying_the_flag(campaign):
    campaign.add_type(RUNNER, FORWARD)
    formation = campaign.formation('1')
    assert squares(formation) == {'runner1': (7, 15)}
    assert formation['flag'] == 'runner1'
    assert formation['arranged'] is False
    assert formation['cost'] == 17 and formation['budget'] == 20
    assert formation['refusal'] is None


def test_an_empty_army_proposes_nothing(campaign):
    formation = campaign.formation('1')
    assert formation['units'] == [] and formation['flag'] is None
    assert formation['refusal'] == 'a unit must carry the flag'


@pytest.mark.parametrize('hardcore', [False, True])
def test_a_new_step_begins_with_the_step_befores_units_and_no_others(
        campaign, hardcore):
    """However cheap the newest type is, and however much is left."""
    if hardcore:
        index = campaign.store.read_index(campaign.account_id)
        campaign.store.write_index(campaign.account_id,
                                   dict(index, hardcore=[1]))
        campaign = service.Campaign(campaign.store, campaign.account_id)
        assert campaign.briefing('1')['hardcore']
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(dict(WALL, name='Peg', health=1), None)
    formation = campaign.formation('2')
    assert squares(formation) == {'runner1': (7, 15)}
    assert formation['flag'] == 'runner1'
    assert formation['cost'] == 17 and formation['budget'] == 45
    assert formation['refusal'] is None and not formation['arranged']


def test_every_chapter_begins_a_level_with_the_units_before_it(campaign):
    past_workshop(campaign, command=len(service.command_levels()))
    past_hacker(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(dict(WALL, name='Peg', health=1), None)
    stood = {'runner1': (4, 12), 'runner2': (5, 12)}
    units = [{'type': 'Runner', 'x': 4, 'y': 12},
             {'type': 'Runner', 'x': 5, 'y': 12}]
    hacker = service.hacker_levels()
    campaign.add_own_type(hacker[1].key, dict(WALL, name='Peg', health=1))
    for before, after in (
            (service.ladder()[-1], service.command_levels()[0]),
            (service.command_levels()[0], service.command_levels()[1]),
            (service.command_levels()[-1], service.harder_levels()[0]),
            (hacker[0], hacker[1])):
        campaign.arrange(before.key, units, 'runner2')
        opened = campaign.formation(after.key)
        assert not opened['arranged']
        assert squares(opened) == stood, after.key
        assert opened['flag'] == 'runner2'
        assert opened['cost'] < opened['budget']


def test_a_cleared_formation_stays_empty_until_it_is_put_back(tmp_path):
    for backend in BACKENDS:
        campaign = having_won(a_campaign(tmp_path / backend, backend), 1, 2)
        campaign.add_type(RUNNER, FORWARD)
        campaign.arrange('1', [{'type': 'Runner', 'x': 4, 'y': 12}], 'runner1')
        campaign.arrange('3', [{'type': 'Runner', 'x': 5, 'y': 12}], 'runner1')
        others = [campaign.formation(key) for key in '13']
        army = [held['name'] for held in campaign.army()]
        began = campaign.formation('2')
        cleared = campaign.arrange('2', [], None)
        assert cleared['units'] == [] and cleared['flag'] is None
        assert cleared['cost'] == 0 and cleared['arranged']
        again = a_campaign(tmp_path / backend, backend)
        assert again.formation('2') == cleared
        assert cleared['refusal'] == 'a unit must carry the flag'
        assert [again.formation(key) for key in '13'] == others
        assert [held['name'] for held in again.army()] == army
        assert again.propose('2') == began == again.formation('2')


def a_ladder(monkeypatch, budgets):
    """A ladder of steps with these budgets, each allowing one more type
    than the last, against the first step's post."""
    post = service.ladder()[0]
    made = tuple(
        service.Challenge(str(number), number, f'Step {number}', '', budget,
                          number, (), post.opponent, post.base)
        for number, budget in enumerate(budgets, start=1))
    monkeypatch.setattr(service, 'ladder', lambda: made)
    return made


def test_the_proposal_at_step_five_goes_back_to_the_first(
        campaign, monkeypatch):
    a_ladder(monkeypatch, (20, 45, 75, 110, 160))
    having_won(campaign, 1, 2, 3, 4)
    for name in 'ABCDE':
        campaign.add_type(dict(WALL, health=5, name=name,
                               symbol=name.lower()))
    for step in '12345':
        proposed = campaign.formation(step)
        assert squares(proposed) == {'a1': (7, 15)}
        assert proposed['flag'] == 'a1' and proposed['refusal'] is None


def test_a_proposal_copies_what_the_step_before_was_left_as(
        campaign, monkeypatch):
    a_ladder(monkeypatch, (20, 45, 75, 110, 160))
    having_won(campaign, 1, 2, 3, 4)
    peg = dict(WALL, health=5)
    for name in 'ABCDE':
        campaign.add_type(dict(peg, name=name, symbol=name.lower()))
    campaign.arrange('4', [{'type': 'A', 'x': 4, 'y': 12},
                           {'type': 'B', 'x': 5, 'y': 12},
                           {'type': 'C', 'x': 6, 'y': 12}], 'b1')
    five = campaign.formation('5')
    assert five['types_used'] == ['A', 'B', 'C']
    assert five['flag'] == 'b1'
    assert squares(five) == {'a1': (4, 12), 'b1': (5, 12), 'c1': (6, 12)}
    assert five['cost'] == 15 and five['budget'] == 160


def test_a_proposal_is_never_over_its_steps_budget_or_types(
        campaign, monkeypatch):
    a_ladder(monkeypatch, (20, 45, 30))
    having_won(campaign, 1, 2)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(LANCE, FORWARD)
    campaign.add_type(dict(WALL, name='Peg', health=9))
    campaign.arrange('2', [{'type': 'Runner', 'x': 4, 'y': 15},
                           {'type': 'Lance', 'x': 5, 'y': 15}], 'runner1')
    three = campaign.formation('3')
    # 30 points pay for the Runner and no Lance, and nothing takes its place
    assert squares(three) == {'runner1': (4, 15)}
    assert three['cost'] == 17 <= three['budget']


def test_a_formation_is_kept_as_it_was_left(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    moved = campaign.move('1', 'runner1', 4, 12)
    assert moved['arranged'] is True
    assert squares(campaign.formation('1')) == {'runner1': (4, 12)}
    # a type added later does not disturb a formation that was arranged
    campaign.add_type(LANCE, FORWARD)
    assert squares(campaign.formation('1')) == {'runner1': (4, 12)}


def test_changing_one_steps_formation_leaves_anothers(campaign):
    having_won(campaign, 1, 2)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(LANCE, FORWARD)
    campaign.add_type(WALL)
    campaign.place('3', 'Wall', 4, 12)
    three = campaign.formation('3')
    campaign.move('2', 'runner1', 11, 12)
    campaign.place('1', 'Runner', 10, 14)
    assert campaign.formation('3') == three


def test_a_unit_is_placed_moved_taken_back_and_given_the_flag(campaign):
    campaign.add_type(RUNNER, FORWARD)
    placed = campaign.place('1', 'Runner', 9, 12)
    assert squares(placed) == {'runner1': (7, 15), 'runner2': (9, 12)}
    assert placed['refusal'].startswith('the formation costs 34 points, 14 '
                                        'more than the 20')
    campaign.set_flag('1', 'runner2')
    taken = campaign.take_back('1', 'runner1')
    assert squares(taken) == {'runner2': (9, 12)}
    assert taken['flag'] == 'runner2' and taken['refusal'] is None
    campaign.take_back('1', 'runner2')
    assert campaign.formation('1')['flag'] is None
    # the proposal can be had back
    assert squares(campaign.propose('1')) == {'runner1': (7, 15)}
    assert campaign.formation('1')['arranged'] is False


def test_a_placement_is_refused_as_any_setup_refuses_it(campaign):
    campaign.add_type(RUNNER, FORWARD)
    with pytest.raises(GameError) as other_half:
        campaign.place('1', 'Runner', 3, 2)
    assert 'half' in str(other_half.value)
    with pytest.raises(GameError, match=r'\(7, 15\) is taken: runner1'):
        campaign.place('1', 'Runner', 7, 15)
    with pytest.raises(GameError, match='not on the board'):
        campaign.place('1', 'Runner', 3, 16)
    with pytest.raises(GameError, match='no type called Lance'):
        campaign.place('1', 'Lance', 4, 12)
    with pytest.raises(GameError, match='no unit called runner9'):
        campaign.move('1', 'runner9', 4, 12)
    with pytest.raises(GameError, match='a square is two numbers'):
        campaign.move('1', 'runner1', 'left', 4)
    assert campaign.formation('1')['arranged'] is False


def test_the_refusal_of_the_other_half_is_the_games_own(campaign, tmp_path):
    from board_game_concept.service.commands import AddUnit
    harness = GameHarness(tmp_path / 'multiplayer')
    harness.create(16, 16, [1, 2], default_army=False)
    seat = harness.session(2)
    with pytest.raises(GameError) as multiplayer:
        games.deploy_unit(seat, AddUnit(type_name='Runner', name='r1',
                                        x=3, y=2))
    campaign.add_type(RUNNER, FORWARD)
    with pytest.raises(GameError) as refused:
        campaign.place('1', 'Runner', 3, 2)
    assert str(refused.value) == str(multiplayer.value)


def test_a_step_that_is_not_open_has_no_formation(campaign):
    campaign.add_type(RUNNER, FORWARD)
    with pytest.raises(GameError, match='step 2 is not open: step 1 must be '
                                        'won first'):
        campaign.formation('2')
    with pytest.raises(GameError, match='there is no step 99'):
        campaign.formation('99')


# ------------------------------------------------------------- a step, loaded

HAND_WRITTEN = {
    'step': 1, 'name': 'A Hand-Written Step', 'lesson': 'reading a file',
    'asks': 'Break the post.',
    'targets': {'points': 10, 'turns': 20, 'ticks': 500},
    'budget': 60, 'types': 1, 'unlocks': ['always', 'forward'],
    'opponent': {
        'name': 'Two Posts', 'doctrine': 'two posts and a wall',
        'rebuild': True,
        'types': [
            {'name': 'Post', 'symbol': 'P', 'attack': 0, 'health': 3,
             'energy': 1, 'compute': 0},
            {'name': 'Guard', 'symbol': 'G', 'attack': 1, 'health': 10,
             'energy': 5, 'compute': 8, 'program': 'programs/warden.c'},
        ],
        'units': [['Post', 'post1', 2, 0], ['Post', 'post2', 5, 1],
                  ['Guard', 'guard1', 7, 3]],
        'flag': 'post2',
    },
    'reference': {
        'types': [dict(RUNNER, rules=FORWARD)],
        'units': [['Runner', 'runner1', 5, 0]],
        'flag': 'runner1',
    },
}


def test_a_hand_written_step_is_loaded_as_written():
    step = service.step_from(HAND_WRITTEN)
    assert (step.key, step.number, step.name) == ('1', 1,
                                                  'A Hand-Written Step')
    assert (step.budget, step.types) == (60, 1)
    assert step.unlocks == ('always', 'forward')
    setup = service.doctrine_setup(step.opponent, step.base,
                                   service.OPPONENT_SEAT)
    assert [(design['name'], design['attack'], design['health'],
             design['energy'], design['compute'])
            for design in setup['types']] == [
        ('Post', 0, 3, 1, 0), ('Guard', 1, 10, 5, 8)]
    assert setup['types'][0]['program'] is None
    assert 'sleep(MAX_SLEEP)' in setup['types'][1]['program']
    # depth is counted from the seat's own edge, which for seat 1 is row 0
    assert [(unit['name'], unit['x'], unit['y'])
            for unit in setup['units']] == [
        ('post1', 6, 0), ('post2', 9, 1), ('guard1', 11, 3)]
    assert setup['flag'] == 'post2'
    assert service.reference_setup(step)['units'] == [
        {'type': 'Runner', 'name': 'runner1', 'x': 9, 'y': 15}]


def test_a_loaded_steps_opponent_stands_on_the_board_as_written(
        campaign, monkeypatch):
    step = service.step_from(HAND_WRITTEN)
    monkeypatch.setattr(service, 'ladder', lambda: (step,))
    service.with_reference(campaign, '1')
    campaign.fight('1')
    first = campaign.kept_turn('1', service.LATEST, 1)
    theirs = {unit['name']: (unit['type'], unit['x'], unit['y'],
                             unit['flag'])
              for unit in first['units'] if unit['player'] == 1}
    assert theirs == {'post1': ('Post', 6, 0, False),
                      'post2': ('Post', 9, 1, True),
                      'guard1': ('Guard', 11, 3, False)}
    fight = campaign.read()['steps']['1'][service.LATEST]['fight']
    repository = make_repository(
        fight, backend=campaign.backend,
        base_path=campaign.store.root(ACCOUNT))
    held = repository.read_player(1)['types']
    assert sorted(held) == ['Guard', 'Post']
    assert held['Guard']['program'] == content.read_program(
        'programs/warden.c')
    assert sorted(repository.read_player(2)['types']) == ['Runner']


def test_a_doctrine_that_changes_the_stock_army_begins_from_it():
    """A fight's seats are given no stock army, so a doctrine written as
    changes to one is fielded as the catalogue and the default array with
    the changes made."""
    setup = service.doctrine_setup(content.read_doctrine('flag_hunt'),
                                   content.DOCTRINES, service.OPPONENT_SEAT)
    assert [(design['name'], design['program'])
            for design in setup['types']] == [
        (name, program) for name, *_rest, program in army.CATALOGUE]
    assert [(unit['type'], unit['name'], unit['x'], unit['y'])
            for unit in setup['units']] == army.placements(1, (1, 2), 16, 16)
    assert setup['flag'] == army.FLAG_UNIT
    garrison = service.doctrine_setup(content.read_doctrine('garrison'),
                                      content.DOCTRINES, 1)
    holds = content.read_program('programs/hold.c')
    programs = {design['name']: design['program']
                for design in garrison['types']}
    assert programs['Runner'] == holds and programs['Wall'] is None


# ------------------------------------------------------------------ fighting

def test_a_step_not_yet_open_is_refused_saying_which_must_be_won(campaign):
    campaign.add_type(RUNNER, FORWARD)
    with pytest.raises(GameError, match='step 3 is not open: step 2 must be '
                                        'won first'):
        campaign.fight('3')
    assert campaign.read()['fights'] == 0


def test_a_formation_over_budget_is_refused_saying_by_how_much(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(LANCE, FORWARD)
    campaign.arrange('2', [{'type': 'Lance', 'x': 4, 'y': 15},
                           {'type': 'Lance', 'x': 5, 'y': 15}], 'lance1')
    with pytest.raises(GameError, match='costs 50 points, 5 more than the '
                                        '45'):
        campaign.fight('2')
    assert campaign.read()['fights'] == 0
    assert campaign.store.fights(ACCOUNT) == []


def test_a_formation_of_too_many_types_is_refused(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(dict(WALL, name='Peg', health=1))
    having_won(campaign, 2)
    campaign.add_type(dict(WALL, name='Pin', health=1))
    campaign.arrange('2', [{'type': 'Runner', 'x': 4, 'y': 15},
                           {'type': 'Peg', 'x': 5, 'y': 15},
                           {'type': 'Pin', 'x': 6, 'y': 15}], 'runner1')
    with pytest.raises(GameError, match='uses 3 types and step 2 allows 2'):
        campaign.fight('2')


def test_a_formation_with_no_carrier_is_refused(campaign):
    campaign.add_type(RUNNER, FORWARD)
    campaign.arrange('1', [{'type': 'Runner', 'x': 7, 'y': 15}], None)
    with pytest.raises(GameError, match='a unit must carry the flag'):
        campaign.fight('1')


def test_a_formation_with_a_locked_rule_is_refused(campaign):
    """No change the service makes can leave one, so it is written into the
    document, as a campaign carried from a build with other steps would."""
    campaign.add_type(RUNNER, FORWARD)
    document = campaign.read()
    document['types'][0]['rules'] = [rule('always', 'explore')]
    campaign.store.write(ACCOUNT, document)
    with pytest.raises(GameError, match='Runner: rule 1: `explore, not onto '
                                        'my own` is not unlocked yet'):
        campaign.fight('1')


def test_a_proposed_formation_can_be_fought_unchanged(campaign):
    campaign.add_type(RUNNER, FORWARD)
    assert campaign.formation('1')['arranged'] is False
    proposed = campaign.formation('1')
    assert campaign.fight('1')['result'] == service.WON
    # and what was fought is the step's formation from here on, whatever
    # the army comes to hold
    having_won(campaign, 1)
    campaign.add_type(LANCE, FORWARD)
    kept = campaign.formation('1')
    assert kept['arranged'] is True
    assert (kept['units'], kept['flag']) == (proposed['units'],
                                             proposed['flag'])


def test_a_fight_answers_how_it_ended_what_it_scored_and_what_it_opened(
        campaign):
    result = win(campaign, '1')
    assert result['outcome']['winner'] == service.PLAYER_SEAT
    assert result['score']['points'] == 17
    assert result['score']['turns'] == result['outcome']['turn'] > 1
    kept = campaign.kept_fight('1', service.LATEST)
    assert result['score']['ticks'] == sum(
        trace['ticks'] for turn in kept['turns']
        for trace in campaign.kept_turn('1', service.LATEST, turn)['traces'])
    assert result['score']['ticks'] > 0
    assert result['opened'] == 2
    assert (result['fought'], result['wins']) == (1, 1)
    assert campaign.overview()['steps'][1]['state'] == 'open'


def _fight_records(campaign, step, which=service.LATEST):
    fight = campaign.read()['steps'][step][which]['fight']
    repository = make_repository(fight, backend=campaign.backend,
                                 base_path=campaign.store.root(ACCOUNT))
    return ([repository.read_turn(turn)
             for turn in repository.turn_numbers()],
            repository.read_progress())


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_fight_goes_as_a_multiplayer_game_of_the_same_setups_does(
        tmp_path, backend):
    """The two setups of a fight, committed by two players to a multiplayer
    game on the default board, give the same turns and the same outcome."""
    campaign = a_campaign(tmp_path / 'campaign', backend)
    win(campaign, '1')
    service.with_reference(campaign, '2')
    campaign.fight('2')
    turns, progress = _fight_records(campaign, '2')

    document = campaign.read()
    step = campaign.challenge('2')
    mine, _fought = campaign._player_setup(document, step,
                                           document['formations']['2'])
    theirs = service.doctrine_setup(step.opponent, step.base, 1)
    harness = GameHarness(tmp_path / 'multiplayer', backend=backend)
    harness.create(16, 16, [(1, step.budget), (2, step.budget)],
                   default_army=False)
    for seat, setup in ((1, theirs), (2, mine)):
        session = harness.session(seat)
        service.field(session, setup)
        assert session.clientSave()
    harness.play()
    repository = harness.repository()
    assert [repository.read_turn(turn)
            for turn in repository.turn_numbers()] == turns
    assert repository.read_progress() == progress
    assert len(turns) > 5


def test_the_same_fight_twice_goes_the_same_way(campaign):
    win(campaign, '1')
    first = _fight_records(campaign, '1')
    assert campaign.fight('1')['result'] == service.WON
    assert _fight_records(campaign, '1') == first


def test_a_fight_is_on_the_default_board_at_the_steps_budget(campaign):
    win(campaign, '1')
    fight = campaign.read()['steps']['1'][service.LATEST]['fight']
    repository = make_repository(fight, backend=campaign.backend,
                                 base_path=campaign.store.root(ACCOUNT))
    assert repository.read_board() == (army.DEFAULT_SIZE_X,
                                       army.DEFAULT_SIZE_Y)
    assert repository.is_campaign() is True
    assert sorted(repository.player_numbers()) == [1, 2]
    assert [repository.read_player(seat)['budget'] for seat in (1, 2)] == [
        20, 20]
    first = repository.read_turn(1)
    assert sorted((unit['player'], unit['name'])
                  for unit in first['units']) == [(1, 'post1'),
                                                  (2, 'runner1')]


# ------------------------------------------------------------------ progress

def an_army_that_cannot_win(campaign):
    """A unit that walks at the post and cannot strike it: undecided."""
    campaign.add_type(dict(RUNNER, attack=0), FORWARD)
    return campaign


def test_an_undecided_fight_opens_nothing_and_scores_nothing(campaign):
    result = an_army_that_cannot_win(campaign).fight('1')
    assert result['result'] == service.UNDECIDED
    assert result['outcome']['decided'] is False
    assert result['score'] is None and result['opened'] is None
    assert (result['fought'], result['wins'], result['best']) == (1, 0, {})
    overview = campaign.overview()
    assert overview['steps'][0]['state'] == 'open'
    assert overview['steps'][1]['state'] == 'not yet open'
    assert overview['room'] == 1


def test_a_draw_and_an_undecided_game_are_not_wins():
    result = service.Campaign._result
    assert result({'decided': True, 'winner': 2, 'turn': 9}) == service.WON
    assert result({'decided': True, 'winner': 1, 'turn': 9}) == service.LOST
    assert result({'decided': True, 'winner': None, 'turn': 9}) == (
        service.DRAWN)
    assert result({'decided': False, 'winner': None, 'turn': 9,
                   'reason': 'quiet'}) == service.UNDECIDED
    assert result(None) == service.UNDECIDED


def test_a_later_loss_locks_nothing(campaign):
    win(campaign, '1')
    win(campaign, '2')
    assert campaign.overview()['furthest'] == 3
    # a lone unit carrying the flag walks into the Keep of step two and is
    # destroyed by its first blow
    campaign.arrange('2', [{'type': 'Pike', 'x': 7, 'y': 15}], 'pike1')
    lost = campaign.fight('2')
    assert lost['result'] == service.LOST
    assert lost['score'] is None
    overview = campaign.overview()
    assert [step['state'] for step in overview['steps'][:3]] == [
        'won', 'won', 'open']
    assert (lost['fought'], lost['wins']) == (2, 1)
    assert overview['room'] == 3


def test_an_earlier_step_is_fought_again_with_the_army_as_it_now_is(
        campaign):
    """Under the earlier step's budget and types, with the types as they
    have since been changed and the vocabulary since unlocked."""
    win(campaign, '1')
    win(campaign, '2')
    campaign.change_type('Pike', {'attack': 3, 'health': 4},
                         [rule('energy_below', 'sleep', 2, 1)] + FORWARD)
    campaign.arrange('1', [{'type': 'Pike', 'x': 7, 'y': 15}], 'pike1')
    again = campaign.fight('1')
    assert again['result'] == service.WON
    assert again['score']['points'] == 18 <= 20
    fight = campaign.read()['steps']['1'][service.LATEST]['fight']
    repository = make_repository(fight, backend=campaign.backend,
                                 base_path=campaign.store.root(ACCOUNT))
    mine = repository.read_player(2)
    assert mine['budget'] == 20
    assert sorted(mine['types']) == ['Pike']
    assert mine['types']['Pike']['attack'] == 3
    assert 'energy() < 2' in mine['types']['Pike']['program']
    assert (again['fought'], again['wins']) == (2, 2)


def test_the_bests_of_a_step_are_kept_each_on_its_own(campaign):
    """A cheap win that is slow and a dear win that is quick: the best
    points are the first's and the best turns the second's."""
    campaign.add_type(RUNNER, FORWARD)
    cheap = campaign.fight('1')['score']
    campaign.change_type('Runner', {'attack': 6, 'health': 3})
    quick = campaign.fight('1')['score']
    assert cheap['points'] < quick['points']
    assert quick['turns'] < cheap['turns']
    best = campaign.overview()['steps'][0]['best']
    assert best['points'] == cheap['points']
    assert best['turns'] == quick['turns']
    assert best['ticks'] == min(cheap['ticks'], quick['ticks'])
    # a fight that is not won changes none of them
    campaign.change_type('Runner', {'attack': 0})
    assert campaign.fight('1')['result'] == service.UNDECIDED
    assert campaign.overview()['steps'][0]['best'] == best


def test_two_fights_are_kept_whole_for_a_step_and_the_rest_counted(campaign):
    """Five fights of one step: the count says five, the first win and the
    latest can be read turn by turn, and their two games are the only ones
    on disk."""
    campaign.add_type(RUNNER, FORWARD)
    assert campaign.fight('1')['result'] == service.WON        # the first win
    campaign.change_type('Runner', {'attack': 0})
    for _ in range(3):
        assert campaign.fight('1')['result'] == service.UNDECIDED
    campaign.change_type('Runner', {'attack': 3})
    assert campaign.fight('1')['result'] == service.WON
    tally = campaign.overview()['steps'][0]
    assert (tally['fought'], tally['wins']) == (5, 2)
    assert tally['kept'] == [service.FIRST_WIN, service.LATEST]
    assert campaign.store.fights(ACCOUNT) == ['f1', 'f5']
    games_kept = os.listdir(os.path.join(campaign.store.root(ACCOUNT),
                                         'games'))
    assert sorted(games_kept) == ['_f1', '_f5']
    for which in service.KEPT:
        kept = campaign.kept_fight('1', which)
        assert kept['result'] == service.WON
        assert kept['turns'][0] == 0 and len(kept['turns']) > 5
        assert campaign.kept_turn('1', which, kept['turns'][-1])['outcome'][
            'winner'] == 2


def test_the_first_win_and_the_latest_loss_are_both_watched(campaign):
    campaign.add_type(RUNNER, FORWARD)
    campaign.fight('1')
    campaign.change_type('Runner', {'attack': 0})
    for _ in range(3):
        campaign.fight('1')
    first = campaign.kept_fight('1', service.FIRST_WIN)
    latest = campaign.kept_fight('1', service.LATEST)
    assert (first['result'], latest['result']) == (service.WON,
                                                   service.UNDECIDED)
    assert first['score']['points'] == 17 and latest['score'] is None
    assert campaign.store.fights(ACCOUNT) == ['f1', 'f4']


def test_a_step_never_fought_keeps_no_fight(campaign):
    campaign.add_type(RUNNER, FORWARD)
    with pytest.raises(service.NoSuchFight, match='no latest is kept'):
        campaign.kept_fight('1', service.LATEST)
    campaign.fight('1')
    with pytest.raises(service.NoSuchFight, match='no fight called newest'):
        campaign.kept_fight('1', 'newest')
    with pytest.raises(service.NoSuchFight, match='has no turn 999'):
        campaign.kept_turn('1', service.LATEST, 999)


def test_a_kept_fight_does_not_follow_the_army(campaign):
    """A type changed after a fight: the kept fight replays with the program
    and the numbers the type had when it was fought."""
    campaign.add_type(RUNNER, FORWARD)
    campaign.fight('1')
    before = campaign.kept_program('1', service.LATEST, 'Runner')
    turn = campaign.kept_turn('1', service.LATEST, 3)
    having_won(campaign, 1)
    campaign.change_type('Runner', {'attack': 4, 'compute': 3},
                         [rule('energy_below', 'hold', 3)] + FORWARD)
    assert campaign.kept_program('1', service.LATEST, 'Runner') == before
    assert campaign.kept_turn('1', service.LATEST, 3) == turn
    assert before['compute'] == 1
    assert [listed['sentence'] for listed in before['rules']] == [
        'always, step forward, not onto my own']
    assert len(campaign.program('Runner')['rules']) == 2
    # and the step it won is still won
    assert campaign.overview()['steps'][0]['state'] == 'won'


def test_a_kept_turn_shows_what_a_seat_is_shown(campaign):
    """The whole board, the turn's events and the player's own traces, each
    with what the turn did with every rule. Nothing of the opponent's
    controllers."""
    win(campaign, '1')
    win(campaign, '2')
    kept = campaign.kept_fight('2', service.LATEST)
    seen = [campaign.kept_turn('2', service.LATEST, turn)
            for turn in kept['turns']]
    first = seen[1]
    assert sorted((unit['player'], unit['name']) for unit in first['units']
                  ) == [(1, 'keep1'), (2, 'bearer1'), (2, 'pike1'),
                        (2, 'pike2')]
    assert first['board']['rows'][0][7] == 'K'
    assert any(turn['events'] for turn in seen)
    traces = [trace for turn in seen for trace in turn['traces']]
    assert traces and {trace['player'] for trace in traces} == {2}
    assert {trace['unit'] for trace in traces} == {'bearer1', 'pike1',
                                                   'pike2'}
    for turn in seen:
        text = repr(turn)
        assert 'compute' not in text
        assert 'sleep(MAX_SLEEP)' not in text
    pikes = [trace for trace in traces if trace['unit'] == 'pike2']
    assert all(len(trace['rules']) == 2 for trace in pikes)
    assert [listed['sentence'] for listed in pikes[0]['rules']] == [
        'when my energy is below a step and a strike, sleep 1 turn',
        'always, step forward, not onto my own']
    states = {tuple(listed['status'] for listed in trace['rules'])
              for trace in pikes}
    # the second Pike walks, and waits behind the first, whose square is
    # the one it would step to
    walked = (rule_program.PASSED_OVER, rule_program.ACTED_ON)
    blocked = (rule_program.PASSED_OVER, rule_program.PASSED_ON)
    rested = (rule_program.ACTED_ON, rule_program.NOT_REACHED)
    assert {walked, blocked} <= states <= {walked, blocked, rested}
    # a turn slept through reached no rule: step three's Lances rest
    win(campaign, '3')
    slept = [trace
             for turn in campaign.kept_fight('3', service.LATEST)['turns']
             for trace in campaign.kept_turn('3', service.LATEST,
                                             turn)['traces']
             if trace['slept']]
    assert slept and all(
        set(listed['status'] for listed in trace['rules']) == {
            rule_program.NOT_REACHED}
        for trace in slept)


def test_the_statuses_of_a_kept_turn_agree_with_the_lines_that_ran(campaign):
    win(campaign, '1')
    program = campaign.kept_program('1', service.LATEST, 'Runner')
    acting = program['rules'][0]['act']
    for turn in campaign.kept_fight('1', service.LATEST)['turns']:
        for trace in campaign.kept_turn('1', service.LATEST, turn)['traces']:
            status = trace['rules'][0]['status']
            if acting in trace['ran'] and trace['order'] is not None:
                assert status == rule_program.ACTED_ON
            elif acting in trace['ran']:
                assert status == rule_program.PASSED_ON
    assert program['lines'][acting - 1]['text'].strip().startswith(
        'forward();')


# -------------------------------------------------- a fight is not a listed game

def test_fighting_adds_nothing_to_the_games_that_exist(tmp_path):
    base = str(tmp_path)
    registry.create('lobby', backend=DEFAULT_BACKEND, base_path=base)
    before = registry.games(DEFAULT_BACKEND, base)
    campaign = a_campaign(tmp_path)
    campaign.add_type(RUNNER, FORWARD)
    for _ in range(3):
        campaign.fight('1')
    assert registry.games(DEFAULT_BACKEND, base) == before
    assert registry.game_numbers(base) == ['lobby']
    # the fights are games, in a tree of the campaign's own
    assert campaign.store.fights(ACCOUNT) == ['f1', 'f3']
    assert os.path.isdir(tmp_path / 'campaigns' / str(ACCOUNT) / 'games'
                         / '_f1')
    assert not os.path.exists(tmp_path / 'games' / '_f1')
    for number in ('f1', 'f3', '_f1', '1', f'{ACCOUNT}'):
        assert not registry.exists(number, base)


def test_a_fight_asked_for_as_a_game_is_a_game_that_does_not_exist(tmp_path):
    from conftest import make_admin, make_player, token_for
    from board_game_concept.http.app import create_app

    base = str(tmp_path)
    app = create_app(base_path=base, backend=DEFAULT_BACKEND)
    registry.create('lobby', backend=DEFAULT_BACKEND, base_path=base)
    player = make_player(app, 'walker')
    campaign = a_campaign(tmp_path, account=player.account_id)
    campaign.add_type(RUNNER, FORWARD)
    for _ in range(3):
        campaign.fight('1')
    client = app.test_client()
    for account in (player, make_admin(app)):
        headers = {'Authorization': f'Bearer {token_for(app, account)}'}
        listed = client.get('/games', headers=headers).get_json()['games']
        assert [game['gameno'] for game in listed] == ['lobby']
        for number in ('f1', 'f3', '_f1', '1', str(player.account_id)):
            for path in ('/games/{}/players', '/games/{}/1000/turns',
                         '/games/{}/2/turns', '/games/{}/0/state',
                         '/games/{}/2/state', '/games/{}/2/turns/1'):
                asked = client.get(path.format(number), headers=headers)
                nothing = client.get(path.format('no-such-game'),
                                     headers=headers)
                # answered as a game that does not exist is answered
                assert asked.status_code == nothing.status_code, path
                assert asked.get_json() == nothing.get_json(), path
                assert 'runner1' not in asked.get_data(as_text=True)
    assert not os.path.exists(tmp_path / 'games' / '_f1')


# --------------------------------------------------- the steps that are shipped

def test_the_steps_shipped_are_numbered_from_one_in_order():
    numbers = [step.number for step in service.ladder()]
    assert numbers == list(range(1, len(numbers) + 1))
    assert content.step_numbers() == numbers


@pytest.mark.parametrize('number', content.step_numbers())
def test_a_step_allows_one_more_type_and_no_smaller_a_budget(number):
    steps = service.ladder()
    step = steps[number - 1]
    assert step.types == number
    assert step.name and step.lesson
    if number > 1:
        assert step.budget >= steps[number - 2].budget


def test_the_ladder_ends_at_the_stock_army_on_the_default_budget():
    """Eight steps, the last at the default budget against the sixteen units
    of the default deployment with the programs the catalogue gives them,
    and every entry of the vocabulary unlocked by one of them."""
    steps = service.ladder()
    assert len(steps) == 8
    last = steps[-1]
    assert last.budget == Player.DEFAULT_BUDGET == 320
    assert last.unlocks == ()
    setup = service.doctrine_setup(last.opponent, last.base, 1)
    assert sorted((unit['name'], unit['type'], unit['x'], unit['y'])
                  for unit in setup['units']) == sorted(
        (name, kind, 4 + x, depth) for depth, x, kind, name in army.ARRAY)
    assert setup['flag'] == 'keep1'
    stock = {design['name']: design for design in setup['types']}
    for name, symbol, attack, health, energy, compute, program in (
            army.CATALOGUE):
        assert (stock[name]['symbol'], stock[name]['attack'],
                stock[name]['health'], stock[name]['energy'],
                stock[name]['compute'], stock[name]['program']) == (
            symbol, attack, health, energy, compute, program)
    assert {entry.id for entry in rule_program.VOCABULARY} == {
        entry for step in steps for entry in step.unlocks}


@pytest.mark.parametrize('number', content.step_numbers())
def test_a_step_unlocks_what_the_vocabulary_says_it_does(number):
    step = service.ladder()[number - 1]
    assert list(step.unlocks) == [
        entry.id for entry in rule_program.entries_for(number)]


@pytest.mark.parametrize('number', content.step_numbers())
def test_an_opponent_costs_no_more_than_its_steps_budget(number):
    step = service.ladder()[number - 1]
    setup = service.doctrine_setup(step.opponent, step.base, 1)
    costs = {design['name']: service.cost_of(design)
             for design in setup['types']}
    assert sum(costs[unit['type']] for unit in setup['units']) <= step.budget
    assert setup['flag'] in {unit['name'] for unit in setup['units']}
    for unit in setup['units']:
        assert 4 <= unit['x'] < 12 and 0 <= unit['y'] < 8


@pytest.mark.parametrize('number', content.step_numbers())
def test_a_reference_army_uses_only_what_its_step_has_unlocked(number):
    step = service.ladder()[number - 1]
    setup = service.reference_setup(step)
    unlocked = rule_program.unlocked_by(number)
    costs = {}
    for design in setup['types']:
        rule_program.normalise(design['rules'], unlocked)
        costs[design['name']] = service.cost_of(design)
        if design['compute']:
            assert rule_program.price(design, design['rules'])['fits']
    assert len(costs) <= step.types
    assert sum(costs[unit['type']] for unit in setup['units']) <= step.budget
    assert setup['flag'] in {unit['name'] for unit in setup['units']}


@pytest.mark.parametrize('backend', BACKENDS)
def test_every_reference_army_wins_its_step(tmp_path, backend):
    """Each step in turn, with the army its file names, on each backend:
    the fight is decided for the reference army, and winning it is what
    opens the next."""
    campaign = a_campaign(tmp_path, backend)
    for step in service.ladder():
        assert campaign.overview()['steps'][step.number - 1]['state'] == (
            'open')
        result = win(campaign, step.key)
        assert result['outcome']['decided'] is True
        assert result['outcome']['winner'] == service.PLAYER_SEAT
        # within every target, so all three stars can be earned
        assert result['met'] == ['points', 'turns', 'ticks']
        assert result['score']['points'] == step.targets['points']
    assert campaign.overview()['finished'] is True


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_doctrine_is_fought_once_the_last_step_is_won(tmp_path, backend):
    """The doctrines of Freeplay are offered in their order once
    the last step is won, at the default budget with no limit on types, and
    a fight with one is kept and scored as a step's is."""
    campaign = a_campaign(tmp_path, backend)
    having_won(campaign, *range(1, service.last_step()))
    service.with_reference(campaign, str(service.last_step()))
    key = f'{service.DOCTRINE}garrison'
    assert campaign.overview()['doctrines'] == []
    with pytest.raises(GameError, match='offered once step 8 is won'):
        campaign.fight(key)
    with pytest.raises(GameError, match='offered once step 8 is won'):
        campaign.formation(key)

    having_won(campaign, service.last_step())
    offered = campaign.overview()['doctrines']
    assert [doctrine['key'] for doctrine in offered] == [
        f'{service.DOCTRINE}{name}' for name in service.OPEN_FIGHTS]
    assert {doctrine['budget'] for doctrine in offered} == {320}
    assert {doctrine['types'] for doctrine in offered} == {None}
    assert campaign.overview()['room'] is None
    formation = campaign.formation(key)
    assert formation['budget'] == 320
    result = campaign.fight(key)
    assert result['outcome']['decided'] in (True, False)
    tally = next(doctrine for doctrine in campaign.overview()['doctrines']
                 if doctrine['key'] == key)
    assert tally['fought'] == 1
    assert campaign.kept_fight(key, service.LATEST)['turns']


def test_the_two_backends_fight_a_step_the_same_way(tmp_path):
    scores = []
    for backend in BACKENDS:
        campaign = a_campaign(tmp_path / backend, backend)
        win(campaign, '1')
        scores.append((win(campaign, '2'),
                       campaign.kept_turn('2', service.LATEST, 4),
                       campaign.overview()))
    assert scores[0] == scores[1]


def test_the_opening_steps_each_ask_for_a_rule_the_step_before_did_not(
        tmp_path):
    """Steps two and three, fought with the formation the campaign proposes
    from the reference army that won the step before, unchanged, are not
    won: a lone Runner is worn down by a Keep that strikes back, and a unit
    that only walks forward never meets a flag in the corner. Later steps are not held to this -
    the last is the stock army, which an army good enough for step seven
    beats with the points step eight adds (see the design's ladder)."""
    campaign = a_campaign(tmp_path)
    for step in service.ladder()[:3]:
        if step.number > 1:
            assert campaign.fight(step.key)['result'] != service.WON, (
                step.number)
        win(campaign, step.key)


def test_the_first_steps_file_is_read_from_the_package():
    data = content.read_step(1)
    assert data['step'] == 1 and data['budget'] == 20
    assert os.path.isfile(content.STEPS / '1.yaml')
    assert copy.deepcopy(service.ladder()[0].opponent) == data['opponent']


# --- what a step asks, its targets and its stars


@pytest.mark.parametrize('wrong, said', [
    ({'asks': None}, 'one line'), ({'asks': 'x' * 61}, 'one line'),
    ({'targets': None}, 'a target for each'),
    ({'targets': {'points': 10, 'turns': 9}}, 'a target for each'),
    ({'targets': {'points': 20, 'turns': 9, 'ticks': 9}},
     'not less than its budget')])
def test_a_step_without_its_line_or_its_targets_is_not_loaded(wrong, said):
    with pytest.raises(ValueError, match=said):
        service.step_from(dict(content.read_step(1), **wrong))


def test_a_briefing_carries_the_line_and_the_targets_of_an_open_step(
        campaign):
    step = service.ladder()[0]
    brief = campaign.briefing('1')
    assert brief['asks'] == step.asks and len(brief['asks']) <= 60
    assert brief['lesson'] == step.lesson
    assert brief['targets'] == step.targets
    closed = campaign.briefing('2')
    assert 'targets' not in closed and 'asks' not in closed
    having_won(campaign, *range(1, service.last_step() + 1))
    doctrine = campaign.briefing('doctrine-garrison')
    assert 'targets' not in doctrine and 0 < len(doctrine['asks']) <= 60


def a_win(points, turns, ticks):
    return {'points': points, 'turns': turns, 'ticks': ticks}


def won_with(campaign, key, best):
    """Say a step has been won with these bests, without the fights."""
    document = campaign.read()
    document['steps'][key] = {'fought': 1, 'won': 1, 'best': best}
    campaign.store.write(campaign.account_id, document)


def stars(campaign, step=1):
    return campaign.overview()['steps'][step - 1]['stars']


def test_each_star_is_earned_from_the_best_of_its_own_measure(campaign):
    targets = service.ladder()[0].targets
    assert stars(campaign) == []
    # the document is one kept before there were stars: it holds bests alone
    won_with(campaign, '1', a_win(targets['points'] + 1, targets['turns'],
                                  targets['ticks'] + 1))
    assert stars(campaign) == ['turns']
    won_with(campaign, '1', dict(targets))
    assert stars(campaign) == ['points', 'turns', 'ticks']
    assert campaign.briefing('1')['stars'] == ['points', 'turns', 'ticks']


def test_a_fight_says_which_stars_it_earned_and_none_is_lost(
        campaign):
    service.with_reference(campaign, '1')
    # a point dearer than the reference, which is what the target is
    campaign.change_type('Runner', {'energy': 11})
    first = campaign.fight('1')
    assert first['result'] == service.WON
    assert first['met'] == first['new_stars'] == ['turns', 'ticks']
    campaign.change_type('Runner', {'energy': 10})
    second = campaign.fight('1')
    assert second['met'] == ['points', 'turns', 'ticks']
    assert second['new_stars'] == ['points']
    assert second['stars'] == ['points', 'turns', 'ticks']
    campaign.change_type('Runner', rules=[])
    lost = campaign.fight('1')
    assert lost['result'] != service.WON
    assert lost['met'] == [] and lost['new_stars'] == []
    assert lost['stars'] == ['points', 'turns', 'ticks']


def test_a_doctrine_has_no_stars(campaign):
    having_won(campaign, *range(1, service.last_step() + 1))
    won_with(campaign, 'doctrine-garrison', a_win(1, 1, 1))
    offered = {each['key']: each for each in campaign.overview()['doctrines']}
    assert offered['doctrine-garrison']['stars'] == []


# --- how far a fight is worth showing


def test_a_decided_fight_is_shown_to_its_end(campaign):
    result = win(campaign, '1')
    assert result['shown_until'] == result['outcome']['turn']
    assert campaign.kept_fight('1', 'latest')['shown_until'] == \
        result['shown_until']


def test_a_quiet_fight_is_shown_until_shortly_after_the_last_event(campaign):
    # it walks up to the post, and with no attack it does nothing there
    campaign.add_type(dict(RUNNER, attack=0, energy=3), [
        rule('energy_below', 'sleep', 'step_and_strike', 1),
        rule('always', 'forward')])
    result = campaign.fight('1')
    kept = campaign.kept_fight('1', 'latest')
    final = kept['turns'][-1]
    happened = [turn for turn in kept['turns']
                if any(entry['kind'] in service.HAPPENINGS for entry in
                       campaign.kept_turn('1', 'latest', turn)['events'])]
    assert result['result'] == service.UNDECIDED and happened
    assert result['shown_until'] == min(happened[-1] + 3, final) < final
    assert campaign.kept_turn('1', 'latest', final)['turn'] == final


def test_a_fight_kept_before_there_was_a_showing_has_it_worked_out(campaign):
    campaign.add_type(RUNNER, [])
    result = campaign.fight('1')
    assert result['result'] == service.UNDECIDED
    document = campaign.read()
    del document['steps']['1']['latest']['shown_until']
    campaign.store.write(campaign.account_id, document)
    assert campaign.kept_fight('1', 'latest')['shown_until'] == \
        result['shown_until']


class _Record:
    """A game's record, as far as a showing reads it: what happened when."""

    def __init__(self, *kinds):
        self.kinds = kinds

    def turn_numbers(self):
        return list(range(len(self.kinds)))

    def read_turn(self, turn):
        return {'events': [{'kind': self.kinds[turn]}]}


@pytest.mark.parametrize('kinds, outcome, shown', [
    # its state repeated while its units moved: shown to its end
    (['joined'] + ['moved'] * 9, {'decided': False, 'reason': 'repeated',
                                  'since': 2}, 9),
    # it repeated in stillness: cut short
    (['joined', 'moved'] + ['rested'] * 20,
     {'decided': False, 'reason': 'repeated', 'since': 2}, 4),
    (['joined'] + ['rested'] * 20, {'decided': False, 'reason': 'cap'}, 3),
    (['joined', 'moved', 'rested'], {'decided': False, 'reason': 'cap'}, 2)])
def test_what_counts_as_something_happening_is_the_rules_own(
        kinds, outcome, shown):
    assert service.Campaign._shown_until(  # pylint: disable=protected-access
        _Record(*kinds), outcome) == shown


# --- a type's sprite, the names it is given, and being renamed


def test_a_type_is_drawn_as_the_sprite_its_player_chose(campaign):
    campaign.add_type(dict(RUNNER, sprite='crab'), FORWARD)
    assert campaign.formation('1')['units'][0]['sprite'] == 'crab'
    campaign.fight('1')
    campaign.change_type('Runner', {'sprite': 'ghost'})
    # the fight is drawn as it was fought
    kept = campaign.kept_fight('1', 'latest')
    assert kept['types'][0]['sprite'] == 'crab'
    drawn = {unit['name']: unit['sprite'] for unit in campaign.kept_turn(
        '1', 'latest', 1)['units']}
    assert drawn['runner1'] == 'crab'
    assert campaign.army_view()['types'][0]['sprite'] == 'ghost'


def test_a_sprite_that_is_not_one_is_refused_and_nothing_changes(campaign):
    with pytest.raises(GameError, match='no sprite called unicorn'):
        campaign.add_type(dict(RUNNER, sprite='unicorn'))
    assert campaign.army() == []
    campaign.add_type(RUNNER, FORWARD)
    before = campaign.army()
    with pytest.raises(GameError, match='no sprite called unicorn'):
        campaign.change_type('Runner', {'sprite': 'unicorn', 'attack': 1})
    assert campaign.army() == before


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_campaign_from_before_sprites_is_drawn_as_it_was(tmp_path, backend):
    campaign = a_campaign(tmp_path, backend)
    campaign.add_type(RUNNER, FORWARD)
    campaign.fight('1')
    document = campaign.read()
    del document['types'][0]['sprite']
    del document['steps']['1']['latest']['types'][0]['sprite']
    campaign.store.write(campaign.account_id, document)
    assert campaign.army_view()['types'][0]['sprite'] == 'runner'
    assert campaign.kept_fight('1', 'latest')['types'][0]['sprite'] == 'runner'
    assert campaign.fight('1')['result'] == service.WON
    # renamed, it goes on being drawn as it was
    campaign.change_type('Runner', {'name': 'Dash'})
    assert campaign.army_view()['types'][0]['sprite'] == 'runner'


BARE = {'attack': 1, 'health': 2, 'energy': 4, 'compute': 1}


def test_a_type_given_only_a_sprite_is_given_a_name_and_a_symbol(campaign):
    having_won(campaign, *range(1, service.last_step() + 1))
    made = [campaign.add_type(dict(BARE, sprite='crab')) for _each in '1234']
    assert [each['name'] for each in made] == ['Crab', 'Crab2', 'Crab3',
                                               'Crab4']
    assert len({each['symbol'] for each in made}) == 4
    assert all(len(each['symbol']) == 1 for each in made)
    # with no sprite either it is named for the one it is given
    assert campaign.add_type(BARE)['name'] == 'Fighter'


def test_an_army_that_has_used_every_letter_is_given_one_again(campaign):
    having_won(campaign, *range(1, service.last_step() + 1))
    made = [campaign.add_type(dict(BARE, sprite='moth'))
            for _each in range(63)]
    assert len({each['symbol'] for each in made[:62]}) == 62
    assert made[62]['symbol'] == 'M'


def test_the_type_a_sprite_begins_as_is_lawful_and_wins_nothing(campaign):
    """What the interface adds when a sprite is chosen: it costs less than
    the first step gives, and with no rules it stands where it is."""
    held = campaign.add_type(dict(BARE, sprite='squid'))
    assert held['cost'] < service.ladder()[0].budget and held['rules'] == []
    assert campaign.fight('1')['result'] == service.UNDECIDED


def test_a_renamed_type_keeps_its_units_and_their_numbers(campaign):
    having_won(campaign, *range(1, service.last_step() + 1))
    campaign.add_type(LANCE, FORWARD)
    campaign.add_type(RUNNER, FORWARD)
    for column in range(8):
        campaign.place('8', 'Lance', column, 13)
        campaign.place('7', 'Lance', column, 13)
    taken = {(unit['x'], unit['y']) for unit in campaign.formation('8')['units']}
    free = [(x, y) for y in (12, 14, 15) for x in range(8)
            if (x, y) not in taken]
    while sum(unit['type'] == 'Lance' for unit in
              campaign.formation('8')['units']) < 11:
        campaign.place('8', 'Lance', *free.pop())
    carrier = campaign.formation('8')['units'][3]['name']
    campaign.set_flag('8', carrier)
    campaign.arrange('3', [{'type': 'Lance', 'x': 7, 'y': 15}], 'lance1')
    campaign.fight('3')

    def standing(key):
        return [(unit['name'], unit['x'], unit['y'], unit['number'],
                 unit['flag']) for unit in campaign.formation(key)['units']]
    before = {key: standing(key) for key in ('7', '8')}
    campaign.change_type('Lance', {'name': 'Crab'})
    assert {key: standing(key) for key in ('7', '8')} == before
    assert campaign.formation('8')['flag'] == carrier
    assert 'Lance' not in {unit['type'] for unit in
                           campaign.formation('8')['units']}
    assert [each['name'] for each in campaign.army()] == ['Crab', 'Runner']
    # and one placed now goes on from them, rather than before them all
    placed = campaign.place('8', 'Crab', *free.pop())['units'][-1]
    assert placed['name'].startswith('lance')
    # a fight already kept has the name it was fought with
    assert {held['name'] for held in
            campaign.kept_fight('3', 'latest')['types']} == {'Lance'}


def test_a_type_is_not_renamed_to_a_name_the_army_holds(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(LANCE, FORWARD)
    before = campaign.read()
    with pytest.raises(GameError, match='already has a type called Lance'):
        campaign.change_type('Runner', {'name': 'Lance', 'attack': 1})
    assert campaign.read() == before


def test_a_kept_fight_carries_the_army_it_was_fought_with(campaign):
    campaign.add_type(dict(RUNNER, sprite='crab'), FORWARD)
    campaign.fight('1')
    campaign.change_type('Runner', {'attack': 3}, RESTING[:1])
    kept = campaign.kept_fight('1', 'latest')
    assert kept['types'] == [{
        **RUNNER, 'family': 'Runner', 'sprite': 'crab', 'rules': FORWARD,
        'sentences': ['always, step forward, not onto my own']}]
    assert 'Post' not in str(kept)


def test_a_forced_move_names_the_move_it_is_the_twin_of(campaign):
    having_won(campaign, *range(1, service.last_step() + 1))
    vocabulary = campaign.vocabulary()
    twins = {entry['id']: entry['twin'] for entry in
             vocabulary['conditions'] + vocabulary['actions']}
    forced = {id_ for id_ in twins if id_.startswith('force_')}
    assert len(forced) == 9
    assert {id_ for id_, twin in twins.items() if twin} == forced
    assert all(twins[id_] == id_[len('force_'):] for id_ in forced)


# ------------------------------------------------------- versions of a type

def named(campaign):
    return [held['name'] for held in campaign.army()]


def the_type(campaign, name):
    return next(held for held in campaign.army_view()['types']
                if held['name'] == name)


def standing(campaign, key):
    """A formation's units without their type: which, where and with what."""
    return [(unit['name'], unit['x'], unit['y'], unit['number'], unit['flag'])
            for unit in campaign.formation(key)['units']]


def types_on(campaign, key):
    return sorted({unit['type'] for unit in campaign.formation(key)['units']})


@pytest.fixture(name='runners')
def _runners(campaign):
    """Four steps won, Runner standing on the first two and on the fourth in
    kept formations, and the third and fifth not arranged."""
    having_won(campaign, 1, 2, 3, 4)
    campaign.add_type(RUNNER, FORWARD)
    for key in ('1', '2', '4'):
        campaign.arrange(key, [{'type': 'Runner', 'x': x, 'y': 14}
                               for x in ((7,) if key == '1' else (7, 8))],
                         'runner1')
    return campaign


def test_an_edit_on_one_step_makes_a_version_and_leaves_the_others(runners):
    before = {key: runners.formation(key) for key in '12'}
    stood = standing(runners, '4')
    made = runners.change_type('Runner', {'health': 6}, step='4')
    assert made['name'] == 'Runner-II' and made['made_from'] == 'Runner'
    assert made['kept_by'] == ['1', '2']
    assert (made['health'], made['attack'], made['symbol']) == (6, 2, 'r')
    assert named(runners) == ['Runner', 'Runner-II']
    assert the_type(runners, 'Runner')['health'] == 4
    assert {key: runners.formation(key) for key in '12'} == before
    assert types_on(runners, '4') == ['Runner-II']
    assert standing(runners, '4') == stood
    # and going on with it makes no more
    again = runners.change_type('Runner-II', {'attack': 3}, RESTING, step='4')
    assert again['name'] == 'Runner-II' and 'kept_by' not in again
    assert (again['attack'], again['health']) == (3, 6)
    assert again['rules'] == RESTING
    assert named(runners) == ['Runner', 'Runner-II']


def test_a_type_no_other_step_uses_is_changed_itself(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.formation('1')               # proposed, which uses nothing
    made = campaign.change_type('Runner', {'health': 6}, step='2')
    assert made['name'] == 'Runner' and 'kept_by' not in made
    campaign.arrange('2', [{'type': 'Runner', 'x': 7, 'y': 15}], 'runner1')
    campaign.change_type('Runner', {'health': 7}, step='2')
    assert named(campaign) == ['Runner']


def test_an_edit_that_changes_nothing_or_is_refused_makes_no_version(runners):
    before = runners.read()
    runners.change_type('Runner', dict(RUNNER), FORWARD, step='4')
    assert runners.read() == before
    with pytest.raises(GameError, match='health must be a value'):
        runners.change_type('Runner', {'health': 40}, step='4')
    with pytest.raises(GameError, match='step 6 is not open'):
        runners.change_type('Runner', {'health': 5}, step='6')
    assert runners.read() == before


def test_a_change_with_no_step_named_is_for_every_step(runners):
    runners.change_type('Runner', {'health': 6})
    assert named(runners) == ['Runner']
    assert the_type(runners, 'Runner')['health'] == 6


def test_versions_are_numbered_in_roman_and_never_twice(runners):
    runners.change_type('Runner', {'health': 5}, step='4')
    # one of a version is a version of the type
    runners.arrange('5', [{'type': 'Runner-II', 'x': 7, 'y': 15}], None)
    assert runners.change_type('Runner-II', {'health': 6}, step='5')[
        'name'] == 'Runner-III'
    assert runners.change_type('Runner', {'health': 7}, step='2')[
        'name'] == 'Runner-IV'
    assert named(runners) == ['Runner', 'Runner-II', 'Runner-III',
                              'Runner-IV']
    assert [service.roman(number) for number in (4, 9, 14, 40, 99)] == [
        'IV', 'IX', 'XIV', 'XL', 'XCIX']


def test_a_version_passes_over_a_name_that_is_taken(runners):
    runners.add_type(dict(LANCE, name='Runner-II'), FORWARD)
    assert runners.change_type('Runner', {'health': 5}, step='4')[
        'name'] == 'Runner-III'
    # and the first of a family has its name while any of it is held
    with pytest.raises(GameError, match='already has a type called'):
        runners.add_type(dict(LANCE, name='Runner-III'))


def test_a_version_of_a_type_with_the_longest_name(campaign):
    having_won(campaign, 1)
    longest = 'R' * service.MAX_NAME
    campaign.add_type(dict(RUNNER, name=longest), FORWARD)
    campaign.arrange('1', [{'type': longest, 'x': 7, 'y': 15}], None)
    assert campaign.change_type(longest, {'health': 5}, step='2')[
        'name'] == f'{longest}-II'
    assert campaign.change_type(f'{longest}-II', {'health': 6}, step='2')[
        'health'] == 6


def test_a_name_a_symbol_and_a_sprite_are_every_versions(runners):
    runners.change_type('Runner', {'health': 5}, step='4')
    stood = {key: standing(runners, key) for key in '124'}
    runners.change_type('Runner-II', {'sprite': 'crab', 'symbol': '%'},
                        step='4')
    assert named(runners) == ['Runner', 'Runner-II']
    assert {(held['sprite'], held['symbol']) for held in runners.army()} == {
        ('crab', '%')}
    renamed = runners.change_type('Runner-II', {'name': 'Dasher'}, step='4')
    assert renamed['name'] == 'Dasher-II'
    assert named(runners) == ['Dasher', 'Dasher-II']
    assert types_on(runners, '2') == ['Dasher']
    assert types_on(runners, '4') == ['Dasher-II']
    assert {key: standing(runners, key) for key in '124'} == stood
    # it is still a version of it, and can be put everywhere
    assert runners.put_everywhere('Dasher-II')['name'] == 'Dasher'


def test_a_rename_that_would_give_a_version_a_taken_name_is_refused(runners):
    runners.change_type('Runner', {'health': 5}, step='4')
    runners.add_type(dict(LANCE, name='Pike-II'), FORWARD)
    before = runners.read()
    with pytest.raises(GameError, match='already has a type called Pike-II'):
        runners.change_type('Runner', {'name': 'Pike', 'attack': 1})
    assert runners.read() == before


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_step_that_was_won_fights_the_same_whatever_is_edited_since(
        tmp_path, backend):
    """What versions are for."""
    campaign = a_campaign(tmp_path, backend)
    win(campaign, '1')
    win(campaign, '2')

    def told(fight):
        assert fight['result'] == service.WON
        return fight['score'], [
            campaign.kept_turn('2', 'latest', turn) for turn in
            campaign.kept_fight('2', 'latest')['turns']]
    before = told(campaign.fight('2'))
    edits = ({'energy': 30}, {'health': 9}, {'attack': 6}, {'compute': 5})
    for name in named(campaign):
        on = name
        for edit in edits:
            on = campaign.change_type(on, edit, step='3')['name']
        campaign.change_type(on, rules=[rule('always', 'hold')], step='3')
        assert on == f'{name}-II'
    assert told(campaign.fight('2')) == before


def test_a_step_not_arranged_is_proposed_with_its_own_version(runners):
    """A dearer unit is fewer of them, and not a formation over budget."""
    budget = runners.formation('5')['budget']
    runners.arrange('4', [{'type': 'Runner', 'x': x, 'y': 14}
                          for x in range(budget // 17)], 'runner1')
    was = runners.formation('5')
    assert len(was['units']) == budget // 17
    made = runners.change_type('Runner', {'energy': 40}, step='5')
    now = runners.formation('5')
    assert made['name'] == 'Runner-II'
    assert not now['arranged'] and now['refusal'] is None
    assert types_on(runners, '5') == ['Runner-II']
    assert 0 < len(now['units']) < len(was['units'])
    assert now['cost'] <= now['budget'] < now['cost'] + made['cost']
    # and edited on, it is still the same version
    runners.change_type('Runner-II', {'energy': 12}, step='5')
    assert len(runners.formation('5')['units']) > len(now['units'])
    assert named(runners) == ['Runner', 'Runner-II']


def test_the_latest_work_goes_on_to_the_next_step(runners):
    runners.change_type('Runner', {'health': 5}, step='4')
    assert types_on(runners, '5') == ['Runner-II']


def test_a_version_made_on_an_earlier_step_is_not_proposed_later(runners):
    was = runners.formation('5')
    runners.change_type('Runner', {'health': 5}, step='2')
    assert runners.formation('5') == was
    assert types_on(runners, '3') == ['Runner-II']


def test_a_formation_put_back_keeps_the_steps_version(runners):
    runners.change_type('Runner', {'health': 5}, step='4')
    assert set(types_on(runners, '4')) == {'Runner-II'}
    runners.propose('4')
    assert types_on(runners, '4') == ['Runner-II']
    assert not runners.formation('4')['arranged']
    runners.change_type('Runner', {'health': 6}, step='1')
    runners.propose('1')
    assert types_on(runners, '1') == ['Runner-III']


def test_versions_take_no_room_and_are_each_a_type_of_a_formation(campaign):
    having_won(campaign, 1)
    campaign.add_type(RUNNER, FORWARD)
    campaign.add_type(WALL)
    campaign.arrange('1', [{'type': 'Runner', 'x': 7, 'y': 15}], 'runner1')
    assert campaign.overview()['types'] == campaign.overview()['room'] == 2
    campaign.change_type('Runner', {'health': 1, 'energy': 3}, step='2')
    assert named(campaign) == ['Runner', 'Runner-II', 'Wall']
    assert campaign.overview()['types'] == 2
    assert campaign.army_view()['next_room'] == 3
    with pytest.raises(GameError, match='holds 2 types'):
        campaign.add_type(LANCE)
    formation = campaign.arrange('2', [
        {'type': 'Runner', 'x': 7, 'y': 15}, {'type': 'Wall', 'x': 5, 'y': 15},
        {'type': 'Runner-II', 'x': 6, 'y': 15}], 'runner1')
    assert formation['refusal'] == (
        'the formation uses 3 types and step 2 allows 2')


def test_a_type_removed_on_a_step_is_kept_for_the_others(runners):
    runners.change_type('Runner', {'health': 5}, step='4')
    before = runners.formation('2')
    assert runners.remove_type('Runner-II', step='4') == ['4']
    assert runners.formation('4')['units'] == []
    assert runners.formation('4')['flag'] is None
    assert runners.formation('2') == before
    assert runners.formation('2')['refusal'] is None
    # the version nothing uses is gone, and the room is there for another
    held = runners.army_view()['types']
    assert [(each['name'], each['removed']) for each in held] == [
        ('Runner', True)]
    assert runners.overview()['types'] == 0
    assert runners.formation('5')['units'] == []
    # but its name is not, nor may it stand where it does not
    with pytest.raises(GameError, match='already has a type called Runner'):
        runners.add_type(RUNNER)
    for change in (lambda: runners.place('4', 'Runner', 5, 15),
                   lambda: runners.arrange('4', [
                       {'type': 'Runner', 'x': 5, 'y': 15}], None)):
        with pytest.raises(GameError, match='has been removed'):
            change()
    # where it stands it may be placed, moved and changed as ever
    runners.place('2', 'Runner', 5, 15)
    runners.change_type('Runner', {'health': 6}, step='2')
    assert types_on(runners, '1') == ['Runner']
    runners.add_type(LANCE, FORWARD)
    assert runners.formation('5')['units'] == []
    # and with the last of them it goes
    runners.remove_type('Runner', step='1')
    runners.remove_type('Runner-II', step='2')
    assert named(runners) == ['Lance']
    runners.add_type(RUNNER)


def test_a_type_removed_with_no_step_named_leaves_every_formation(runners):
    runners.change_type('Runner', {'health': 5}, step='4')
    assert runners.remove_type('Runner') == ['1', '2', '4']
    assert runners.army() == []
    assert all(not runners.formation(key)['units'] for key in '12345')


def test_a_version_is_put_everywhere(runners):
    runners.fight('1')
    fought = runners.kept_fight('1', 'latest')
    runners.change_type('Runner', {'health': 5}, step='4')
    runners.arrange('5', [{'type': 'Runner-II', 'x': 7, 'y': 15}], 'runner1')
    runners.change_type('Runner-II', {'health': 8}, step='5')
    # one edited since gives way to what is put into it
    runners.change_type('Runner', {'attack': 7})
    held = runners.put_everywhere('Runner-II')
    assert (held['name'], held['health'], held['attack']) == ('Runner', 5, 2)
    assert named(runners) == ['Runner', 'Runner-III']
    for key in '124':
        assert types_on(runners, key) == ['Runner']
    assert types_on(runners, '5') == ['Runner-III']
    # what was made of the one that is gone is of the one that is left
    runners.propose('5')
    assert types_on(runners, '5') == ['Runner-III']
    assert runners.put_everywhere('Runner-III')['health'] == 8
    assert types_on(runners, '5') == ['Runner']
    assert runners.kept_fight('1', 'latest') == fought
    with pytest.raises(GameError, match='was not made from a type'):
        runners.put_everywhere('Runner')


def test_a_stale_name_is_taken_for_the_steps_own_version(runners):
    """A second tab, which has not heard of the version the first made."""
    runners.change_type('Runner', {'health': 5}, step='4')
    assert runners.change_type('Runner', {'attack': 4}, step='4')[
        'name'] == 'Runner-II'
    assert named(runners) == ['Runner', 'Runner-II']
    # unless it is said to be the one that is meant, as when it is brought in
    third = runners.change_type('Runner', {'attack': 5}, step='4', exact=True)
    assert (third['name'], third['health']) == ('Runner-III', 4)
    assert types_on(runners, '4') == ['Runner-II']
    assert the_type(runners, 'Runner-III')['used_in'] == ['4']


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_campaign_from_before_versions_is_one_version_of_everything(
        tmp_path, backend):
    campaign = a_campaign(tmp_path, backend)
    campaign.add_type(RUNNER, FORWARD)
    campaign.fight('1')
    document = campaign.read()
    assert set(document) == {'version', 'won', 'types', 'formations', 'steps',
                             'fights'}
    assert not {'family', 'made_from', 'removed'} & set(document['types'][0])
    held = campaign.army_view()['types'][0]
    assert (held['family'], held['version'], held['made_from'],
            held['removed'], held['used_in']) == (
                'Runner', 1, None, False, ['1'])
    assert campaign.change_type('Runner', {'health': 5}, step='2')[
        'name'] == 'Runner-II'
    # and is as it was left under a new store
    assert named(a_campaign(tmp_path, backend)) == ['Runner', 'Runner-II']


@pytest.mark.parametrize('read', [
    'basics', 'ladder', 'command_levels', 'doctrines', 'harder_levels',
    'hacker_levels', 'levels'])
def test_requests_that_arrive_together_are_given_the_same_levels(read):
    """A server just started has read no level, and levels are told apart by
    which they are: two requests given one each would not find their own in
    the other's list. Asked of a process of its own, which has read none."""
    done = subprocess.run([sys.executable, '-c', f'''
import threading
from board_game_concept.service import campaign
begin, given = threading.Barrier(8), []
def ask():
    begin.wait()
    given.append(campaign.{read}())
asking = [threading.Thread(target=ask) for _ in range(8)]
for each in asking: each.start()
for each in asking: each.join()
assert len(given) == 8 and given[0]
for each in given[1:]:
    assert all(one is other for one, other in zip(given[0], each, strict=True))
'''], capture_output=True, text=True, timeout=60, check=False,
        env={**os.environ, 'PYTHONPATH': SOURCE})
    assert done.returncode == 0, done.stderr
