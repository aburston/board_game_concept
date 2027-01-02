"""The cards that can never work are known, and no card that can is taken for
one: below a card that always comes first, a report that comes too late, a
question nobody answers and an order nobody carries out (`rule-programs`,
`command-cards`).
"""

import random

import pytest

from board_game_concept.domain import rule_program as rules_of
from board_game_concept.domain.rule_program import (EVERYONE, IGNORED, LATE,
                                                    NEVER, UNHEARD)
from board_game_concept.service import campaign as service

from conftest import past_workshop
from test_campaign_command import (ALWAYS, HOLD, LANCE, OBEY, POST, formed_up,
                                   order)
from test_campaign_service import BACKENDS, a_new_campaign, rule
from test_command_cards import LANCE as FIELD
from test_command_cards import think, told

REPORT = rule('always', 'report')
CARRIES = {'id': 'carry_flag'}
# nobody walks at a flag that has not been found, so below what they are told
# they go and look for it
LOOK = rule('flag_not_found', 'explore')
SOLDIER = [REPORT, OBEY, LOOK, HOLD]


def warned(listed, **squads):
    """What is wrong with a list, as `(card, kind, card above)` from 1."""
    held = {'Lance': [SOLDIER], 'Post': [listed]} | squads
    return [(each['rule'] + 1, each['kind'],
             None if each['above'] is None else each['above'] + 1)
            for each in rules_of.warnings(rules_of.normalise(listed), held)]


def fewer(squad, number):
    return {'id': 'fewer_left', 'squad': squad, 'value': number}


# ------------------------------------------------------ what can never act

@pytest.mark.parametrize('listed, found', [
    ([rule('carry_flag', 'hold'), HOLD, rule('always', 'forward')],
     [(3, NEVER, 2)]),
    ([rule('always', 'sleep', do_value=1), HOLD], [(2, NEVER, 1)]),
    ([rule('always', 'sleep_long'), HOLD, HOLD],
     [(2, NEVER, 1), (3, NEVER, 1)]),
    # the first order to a squad is the only one it is given
    ([order('Lance', 'line', 8), order('Lance', 'flag',
                                       when=formed_up('Lance')), HOLD],
     [(2, NEVER, 1)]),
    ([order('Lance', 'flag', when=formed_up('Lance')),
      order('Lance', 'line', 8), HOLD], []),
    ([order(EVERYONE, 'hold'), order('Lance', 'flag')], [(2, NEVER, 1)]),
    ([order('Lance', 'hold'), order(EVERYONE, 'flag')], []),
    ([order(EVERYONE, 'hold'), order(EVERYONE, 'flag')], [(2, NEVER, 1)]),
    # an order does not end the turn
    ([order('Lance', 'hold'), rule('always', 'forward')], []),
    # what cannot be done passes on
    ([rule('always', 'forward'), HOLD], []),
    # the very same condition, and no other
    ([rule('carry_flag', 'hold'), rule('carry_flag', 'sleep', do_value=1)],
     [(2, NEVER, 1)]),
    ([rule('energy_below', 'sleep', 5, 1), rule('energy_below', 'hold', 5)],
     [(2, NEVER, 1)]),
    ([rule('energy_below', 'sleep', 5, 1), rule('energy_below', 'hold', 6)],
     []),
])
def test_a_card_below_one_that_always_comes_first(listed, found):
    assert warned(listed) == found


# -------------------------------------------------- reports, and who obeys

ASKS = [order('Lance', 'flag', when=formed_up('Lance')),
        order('Lance', 'line', 16), HOLD]
COUNTS = [order('Lance', 'back', when=fewer('Lance', 2)),
          order('Lance', 'flag'), HOLD]


@pytest.mark.parametrize('soldier, found', [
    ([OBEY, HOLD], [(1, UNHEARD, None)]),
    ([REPORT, OBEY, HOLD], []),
    ([OBEY, HOLD, REPORT], [(1, UNHEARD, None)]),
])
@pytest.mark.parametrize('asks', [ASKS, COUNTS], ids=['formed up', 'left'])
def test_a_question_about_a_squad_that_does_not_report(asks, soldier, found):
    assert warned(asks, Lance=[soldier]) == found
    # one version of two that reports is heard
    assert not warned(asks, Lance=[soldier, SOLDIER])


def test_a_report_below_obeying_comes_too_late():
    late = [OBEY, REPORT, HOLD]
    assert warned(late) == [(2, LATE, 1)]
    assert not warned([REPORT, OBEY, HOLD])
    assert warned(ASKS, Lance=[late]) == [(1, UNHEARD, None)]
    # one that is still on its way may be counted by it, so it is no "never"
    assert not warned(COUNTS, Lance=[late])
    carrier = [{'when': CARRIES, 'do': {'id': 'obey'}}, REPORT]
    assert not warned(carrier)


def test_an_order_to_a_squad_that_does_not_obey():
    orders = [order('Lance', 'flag'), HOLD]
    assert warned(orders, Lance=[[REPORT, HOLD]]) == [(1, IGNORED, None)]
    assert warned(orders, Lance=[[]]) == [(1, IGNORED, None)]
    assert warned(orders, Lance=[[HOLD, OBEY]]) == [(1, IGNORED, None)]
    assert not warned(orders, Lance=[[HOLD], SOLDIER])
    # one whose cards ask what it has heard does go by it
    for asks in ({'id': 'no_orders'}, {'id': 'silence', 'value': 3}):
        assert not warned(orders, Lance=[[{'when': asks,
                                           'do': {'id': 'forward'}}]])


def test_an_order_to_everyone_needs_one_squad_that_obeys():
    orders = [order(EVERYONE, 'flag'), HOLD]
    assert warned(orders, Lance=[[HOLD]]) == [(1, IGNORED, None)]
    assert not warned(orders, Lance=[[HOLD]], Spear=[[OBEY]])


def test_a_squad_that_is_not_here_is_only_that():
    assert not rules_of.warnings(
        ASKS[:1] + [order('Moth', 'flag'), order('Moth', 'hold'), HOLD],
        {'Post': [ASKS]})


# ------------------------------------------------------- no false warnings

def test_nothing_the_game_ships_is_warned_of():
    lists = 0
    for level in service.levels():
        if level.in_code:
            continue
        setup = service.reference_setup(level)
        types = setup['types']
        squads = service.squads_for(types, setup['units'])
        for held in types:
            assert not rules_of.warnings(held['rules'], squads), (
                level.key, held['name'])
            lists += 1
    for offered in rules_of.doctrines():
        assert not rules_of.warnings(offered['rules'], {})
        lists += 1
    assert lists > 60


def test_a_card_that_can_never_act_changes_nothing_by_being_there():
    """Lists drawn at random, thought through with and without each card that
    is said never to act: the unit does and says the same."""
    draw = random.Random(20)
    whens = [ALWAYS, ALWAYS, CARRIES, formed_up('Lance'),
             {'id': 'energy_below', 'value': 12}, {'id': 'turn', 'value': 5},
             {'id': 'no_orders'}, fewer('Lance', 2)]
    dos = [{'id': 'hold'}, {'id': 'sleep', 'value': 2}, {'id': 'sleep_long'},
           {'id': 'forward'}, {'id': 'obey'}, {'id': 'report'},
           {'id': 'order', 'squad': 'Lance', 'value': 'flag'},
           {'id': 'order', 'squad': 'Post', 'value': 'hold'},
           {'id': 'order', 'squad': EVERYONE, 'value': 'back'}]
    tried = 0
    for _ in range(400):
        listed = [{'when': draw.choice(whens), 'do': draw.choice(dos)}
                  for _card in range(draw.randint(2, 6))]
        dead = [each['rule'] for each in rules_of.warnings(
            listed, {'Lance': [SOLDIER], 'Post': [SOLDIER]})
            if each['kind'] == NEVER]
        for card in dead:
            less = listed[:card] + listed[card + 1:]
            inbox = [told(draw.choice(['flag', 'hold']))
                     for _said in range(draw.randint(0, 2))]
            did = [think(each, list(inbox), field=FIELD, turn=turn, energy=energy,
                         memory={})
                   for turn, energy in ((3, 8), (6, 30))
                   for each in (listed, less)]
            for whole, short in (did[:2], did[2:]):
                assert (whole.order, whole.sleep, whole.said) == (
                    short.order, short.sleep, short.said), listed
            tried += 1
    assert tried > 200


# -------------------------------------------------------- in the campaign

def of(campaign, name, key='command-6'):
    price = next(held for held in campaign.army_view(key)['types']
                 if held['name'] == name)['price']
    return [(each['rule'] + 1, each['kind']) for each in price['warnings']]


@pytest.fixture(name='sixth', params=BACKENDS)
def _sixth(tmp_path, request):
    """Level six as a player got stuck on it: four Lances, lined up on the
    row of the flag by a headquarters."""
    campaign = past_workshop(a_new_campaign(tmp_path, request.param),
                             command=7)
    campaign.add_type(dict(POST, compute=10), ASKS)
    campaign.add_type(LANCE, SOLDIER)
    campaign.arrange('command-6', [
        {'type': 'Post', 'x': 7, 'y': 15}] + [
        {'type': 'Lance', 'x': x, 'y': 12} for x in (4, 5, 10, 11)], 'post1')
    return campaign


def won(campaign):
    return campaign.fight('command-6')['outcome'].get('winner') == 2


@pytest.mark.parametrize('name, listed, found', [
    ('Post', [ASKS[1], ASKS[0], HOLD], {'Post': [(2, NEVER)], 'Lance': []}),
    ('Lance', [OBEY, LOOK, HOLD], {'Post': [(1, UNHEARD)], 'Lance': []}),
    ('Lance', [OBEY, REPORT, LOOK, HOLD],
     {'Post': [(1, UNHEARD)], 'Lance': [(2, LATE)]}),
    ('Lance', [REPORT, HOLD],
     {'Post': [(1, IGNORED), (2, IGNORED)], 'Lance': []}),
], ids=['line first', 'no report', 'late report', 'nobody obeys'])
def test_each_way_to_stall_on_level_six_is_warned_of(sixth, name, listed,
                                                     found):
    assert of(sixth, 'Post') == of(sixth, 'Lance') == []
    assert won(sixth)
    right = ASKS if name == 'Post' else SOLDIER
    sixth.change_type(name, {}, listed)
    assert {each: of(sixth, each) for each in found} == found
    assert not won(sixth)
    # it is only a warning, and it goes when the cards are mended
    sixth.change_type(name, {}, right)
    assert of(sixth, 'Post') == of(sixth, 'Lance') == []


def test_a_warning_follows_the_formation_and_what_is_checked(sixth):
    sixth.change_type('Lance', {}, [OBEY, HOLD])
    held = next(each for each in sixth.army() if each['name'] == 'Post')
    assert sixth.check_rules(held, ASKS, 'command-6')['warnings'] == [
        {'rule': 0, 'kind': UNHEARD, 'above': None}]
    # with nobody of the squad here, that is what is to be said
    sixth.arrange('command-6', [{'type': 'Post', 'x': 7, 'y': 15}], 'post1')
    assert of(sixth, 'Post') == []
    # a type with no compute has no cards, and carries out nothing
    sixth.arrange('command-6', [{'type': 'Post', 'x': 7, 'y': 15},
                                {'type': 'Lance', 'x': 7, 'y': 14}], 'post1')
    sixth.change_type('Lance', {'compute': 0}, [])
    assert of(sixth, 'Post') == [(1, UNHEARD), (2, IGNORED)]


def test_nothing_of_a_warning_is_kept(sixth):
    sixth.change_type('Lance', {}, [OBEY, HOLD])
    sixth.army_view('command-6')
    sixth.fight('command-6')
    assert 'warnings' not in repr(sixth.read())
