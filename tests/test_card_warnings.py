"""The cards that can never work are known, and no card that can is taken for
one: below a card that always comes first, a report that comes too late, a
question nobody answers and an order nobody carries out (`rule-programs`,
`command-cards`).
"""

import random

import pytest

from board_game_concept.domain import rule_program as rules_of
from board_game_concept.domain.board import Board
from board_game_concept.domain.rule_program import (EVERYONE, IGNORED, LATE,
                                                    NEVER, UNHEARD, UNMET)
from board_game_concept.service import campaign as service

from conftest import past_workshop
from test_campaign_command import (ALWAYS, HOLD, LANCE, OBEY, POST, formed_up,
                                   order)
from test_campaign_service import BACKENDS, a_new_campaign, rule
from test_command_cards import LANCE as FIELD
from test_command_cards import think, told

REPORT = rule('always', 'report')
CARRIES = {'id': 'carry_flag'}
SOLDIER = [REPORT, OBEY, HOLD]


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


# every condition with a number that can be compared, and two numbers for it:
# the one that holds more often, and the one that holds only when it does
WIDER = [
    ({'id': 'energy_below'}, 5, 3),
    ({'id': 'health_below'}, 5, 3),
    ({'id': 'enemy_within'}, 6, 2),
    ({'id': 'flag_within'}, 6, 2),
    ({'id': 'flag_threatened'}, 6, 2),
    ({'id': 'fewer_left', 'squad': 'Lance'}, 4, 2),
    ({'id': 'turn'}, 5, 9),
    ({'id': 'silence'}, 2, 4),
]


@pytest.mark.parametrize('asks, wide, narrow', WIDER)
def test_a_card_below_a_wider_condition(asks, wide, narrow):
    def card(value, act):
        return {'when': {**asks, 'value': value}, 'do': act}

    hold, sleep = {'id': 'hold'}, {'id': 'sleep', 'value': 1}
    assert warned([card(wide, hold), card(narrow, sleep)]) == [(2, NEVER, 1)]
    assert warned([card(narrow, hold), card(wide, sleep)]) == []
    assert warned([card(wide, hold), card(wide, sleep)]) == [(2, NEVER, 1)]
    # a step may not be one that can be taken, and passes on
    assert warned([card(wide, {'id': 'forward'}), card(narrow, sleep)]) == []
    # a report below obeying, on the same terms
    obey, report = {'id': 'obey'}, {'id': 'report'}
    assert warned([card(wide, obey), card(narrow, report)]) == [(2, LATE, 1)]
    assert warned([card(narrow, obey), card(wide, report)]) == []


def test_every_condition_that_can_be_compared_is_tried():
    assert {asks['id'] for asks, _wide, _narrow in WIDER} == {
        entry.id for entry in rules_of.CONDITIONS.values() if entry.widens}


@pytest.mark.parametrize('above, below', [
    # a number that is a name, and not a measure
    ({'id': 'number_of_type', 'value': 3}, {'id': 'number_of_type', 'value': 2}),
    # two things, and two squads
    ({'id': 'energy_below', 'value': 5}, {'id': 'health_below', 'value': 3}),
    (fewer('Lance', 4), fewer('Spear', 2)),
    # an amount worked out from a type that is not given
    ({'id': 'energy_below', 'value': 50},
     {'id': 'energy_below', 'value': rules_of.STEP}),
    ({'id': 'energy_below', 'value': rules_of.STEP_AND_STRIKE},
     {'id': 'energy_below', 'value': 1}),
])
def test_what_cannot_be_compared_is_not(above, below):
    listed = [{'when': above, 'do': {'id': 'hold'}},
              {'when': below, 'do': {'id': 'sleep', 'value': 1}}]
    for each in (listed, [dict(listed[0], when=below),
                          dict(listed[1], when=above)]):
        assert warned(each, Spear=[SOLDIER]) == []


# --------------------------------------------- what a type's figures settle

FIGURES = {'attack': 2, 'health': 5, 'energy': 8, 'compute': 10}


def judged(listed, **figures):
    design = FIGURES | figures
    return [(each['rule'] + 1, each['kind'], each.get('least'))
            for each in rules_of.warnings(rules_of.normalise(listed), {},
                                          design)]


@pytest.mark.parametrize('when, value, figures, said', [
    # energy is 2 at the least, or all there is
    ('energy_below', 2, {}, [(1, UNMET, 2)]),
    ('energy_below', 3, {}, []),
    ('energy_below', 1, {'energy': 1}, [(1, UNMET, 1)]),
    ('health_below', 1, {}, [(1, UNMET, 1)]),
    ('health_below', 2, {}, []),
    # a step is 2 for this one, and 1 for a unit of 4 health
    ('energy_below', rules_of.STEP, {}, [(1, UNMET, 2)]),
    ('energy_below', rules_of.STEP, {'health': 9}, []),
    ('energy_below', rules_of.STEP_AND_STRIKE, {}, []),
    ('energy_below', rules_of.STEP_AND_STRIKE, {'health': 4, 'attack': 1},
     [(1, UNMET, 2)]),
    # so on every turn, and the card under it is never reached
    ('energy_below', 8, {}, []),
    ('energy_below', 9, {}, [(2, NEVER, None)]),
    ('health_below', 5, {}, []),
    ('health_below', 6, {}, [(2, NEVER, None)]),
    ('turn', 1, {}, [(2, NEVER, None)]),
    ('silence', 1, {}, [(2, NEVER, None)]),
    ('silence', 2, {}, []),
])
def test_what_the_figures_of_a_type_settle(when, value, figures, said):
    assert judged([{'when': {'id': when, 'value': value},
                    'do': {'id': 'hold'}}, rule('always', 'forward')],
                  **figures) == said


def test_named_amounts_are_compared_as_what_they_come_to():
    def below(value):
        return {'when': {'id': 'energy_below', 'value': value},
                'do': {'id': 'hold'}}
    # four
    both = rules_of.STEP_AND_STRIKE
    assert judged([below(both), below(3)]) == [(2, NEVER, None)]
    assert judged([below(both), below(5)]) == []
    assert judged([below(both), below(5)], attack=3) == [(2, NEVER, None)]


@pytest.mark.parametrize('when', ['turn', 'silence'])
def test_the_first_turn_is_always_so(when):
    """On the first turn, and on the very turn an order is heard."""
    listed = [{'when': {'id': when, 'value': 1}, 'do': {'id': 'hold'}},
              rule('always', 'forward')]
    for turn in (1, 2, 9):
        for heard in ([], [told('flag')]):
            assert think(listed, list(heard), field=FIELD, turn=turn,
                         memory={}).order == 'hold'


@pytest.mark.parametrize('backend', BACKENDS)
def test_a_warning_follows_the_figures(tmp_path, backend):
    campaign = past_workshop(a_new_campaign(tmp_path, backend))
    figures = dict(FIGURES, name='Lance', health=9, attack=1)
    cards = [{'when': {'id': 'energy_below', 'value': 9},
              'do': {'id': 'hold'}}, rule('always', 'forward')]
    campaign.add_type(dict(figures, sprite='tank'), cards)

    def kept():
        held, = campaign.army_view()['types']
        return [(each['rule'], each['kind'])
                for each in held['price']['warnings']]

    assert kept() == [(1, NEVER)]
    campaign.change_type('Lance', {'energy': 9})
    assert kept() == []
    # asked about before it is kept, with other figures than it has
    for energy, said in ((8, [(1, NEVER)]), (9, [])):
        assert [(each['rule'], each['kind']) for each in campaign.check_rules(
            dict(figures, energy=energy), cards)['warnings']] == said


def test_a_report_its_figures_never_let_it_send_is_none():
    never = {'when': {'id': 'energy_below', 'value': 1},
             'do': {'id': 'report'}}
    asks = [{'when': formed_up('Lance'), 'do': {'id': 'hold'}}]
    squads = {'Lance': [rules_of.as_it_is([never, OBEY], FIGURES)]}
    assert [each['kind'] for each in rules_of.warnings(
        asks, squads, FIGURES)] == [UNHEARD]


@pytest.mark.parametrize('level', ['basics-2', 'basics-8', '5'])
def test_no_unit_thinks_with_less_than_it_is_said_to(tmp_path, monkeypatch,
                                                     level):
    """Fought out: whatever a unit paid for the turn before, it begins one
    with the figures that the warnings take it to have."""
    begun = []
    asked = Board._contact

    def watched(board, unit):
        begun.append((unit.energy, unit.type_energy,
                      unit.health, unit.type_health))
        return asked(board, unit)

    monkeypatch.setattr(Board, '_contact', watched)
    campaign = past_workshop(a_new_campaign(tmp_path, 'yaml'))
    service.with_reference(campaign, level)
    campaign.fight(level)
    assert len(begun) > 20
    assert any(energy < most for energy, most, _, _ in begun)
    for energy, most, health, whole in begun:
        assert min(2, most) <= energy <= most and 1 <= health <= whole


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
            found = rules_of.warnings(held['rules'], squads, held)
            # a unit given in Basics has one card its figures never meet.
            # Nobody can change it, and the page says nothing of it
            if level.given is not None:
                found = [each for each in found if each['kind'] != UNMET]
            assert not found, (level.key, held['name'])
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


def test_a_card_a_wider_condition_hides_changes_nothing_by_being_there():
    """As above, of lists whose conditions are numbers: every one of them that
    can be compared has cards it hides, and none of those is missed."""
    draw = random.Random(7)
    dos = [{'id': 'hold'}, {'id': 'sleep', 'value': 2}, {'id': 'sleep_long'},
           {'id': 'forward'},
           {'id': 'order', 'squad': 'Lance', 'value': 'flag'}]
    for asks in {asks['id']: asks for asks, _, _ in WIDER}.values():
        tried = 0
        for _ in range(12):
            listed = [{'when': {**asks, 'value': draw.randint(1, 10)},
                       'do': draw.choice(dos)} for _card in range(4)]
            for each in rules_of.warnings(listed, {'Lance': [SOLDIER]}):
                if each['kind'] != NEVER:
                    continue
                card = each['rule']
                less = listed[:card] + listed[card + 1:]
                for turn, energy in ((1, 2), (3, 8), (6, 30)):
                    whole, short = (think(held, [told('flag')], field=FIELD,
                                          turn=turn, energy=energy, memory={})
                                    for held in (listed, less))
                    assert (whole.order, whole.sleep, whole.said) == (
                        short.order, short.sleep, short.said), listed
                tried += 1
        assert tried, asks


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
    ('Lance', [OBEY, HOLD], {'Post': [(1, UNHEARD)], 'Lance': []}),
    ('Lance', [OBEY, REPORT, HOLD],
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
