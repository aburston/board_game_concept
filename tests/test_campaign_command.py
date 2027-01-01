"""Command in the campaign: what opens its levels and Freeplay's harder half,
what each unlocks, cards that name a type which changes, saves from before
there was a Command, and a fight's orders read back (`campaign-command`,
`command-cards`, `campaign-progress`).
"""

import copy

import pytest

from board_game_concept.domain import compiler, rule_program
from board_game_concept.service import campaign as service
from board_game_concept.service.errors import GameError

from conftest import past_workshop
from test_campaign_service import (BACKENDS, RUNNER, a_new_campaign, rule,
                                   win)

ALWAYS = {'id': 'always'}
HOLD = rule('always', 'hold')
OBEY = rule('always', 'obey')
POST = {'name': 'Post', 'symbol': 'P', 'attack': 1, 'health': 5, 'energy': 5,
        'compute': 6}
LANCE = {'name': 'Lance', 'symbol': '!', 'attack': 5, 'health': 8,
         'energy': 14, 'compute': 8}


def order(squad, value, place=None, when=None):
    said = {'id': 'order', 'squad': squad, 'value': value}
    if place is not None:
        said['place'] = place
    return {'when': when or ALWAYS, 'do': said}


def formed_up(squad):
    return {'id': 'formed_up', 'squad': squad}


@pytest.fixture(name='campaign')
def _campaign(tmp_path):
    return past_workshop(a_new_campaign(tmp_path))


def states(campaign):
    return {level['key']: level['state']
            for chapter in campaign.overview()['chapters']
            for level in chapter['levels']}


def open_(campaign, prefix):
    return [key for key, state in states(campaign).items()
            if key.startswith(prefix) and state != 'not yet open']


# ------------------------------------------------------- what opens what

def test_a_campaign_is_five_chapters_in_order(campaign):
    chapters = campaign.overview()['chapters']
    assert [chapter['name'] for chapter in chapters] == [
        'Basics', 'Workshop', 'Command', 'Freeplay', 'Hacker']
    assert [[level['level'] for level in chapter['levels']]
            for chapter in chapters] == [
        list(range(1, 9))] * 3 + [list(range(1, 17)), list(range(1, 9))]
    keys = [level['key'] for chapter in chapters
            for level in chapter['levels']]
    assert len(set(keys)) == len(keys) == 48


def test_the_last_of_workshop_opens_command_and_half_of_freeplay(tmp_path):
    before = past_workshop(a_new_campaign(tmp_path))
    with before._changing() as document:
        document['won'].remove(service.last_step())
    assert not open_(before, 'command-') and not open_(before, 'doctrine-')
    result = win(before, '8')
    assert result['next'] == 'command-1'
    assert open_(before, 'command-') == ['command-1']
    assert len(open_(before, 'doctrine-')) == 8
    assert not open_(before, 'freeplay-')
    assert before.overview()['arrive'] == 'command-1'


def test_each_level_opens_the_next_and_no_other(tmp_path, easy_targets):
    campaign = past_workshop(a_new_campaign(tmp_path), command=2)
    assert win(campaign, 'command-3')['next'] == 'command-4'
    assert open_(campaign, 'command-') == [
        f'command-{number}' for number in range(1, 5)]
    assert campaign.overview()['arrive'] == 'command-4'
    entry = campaign.overview()['chapters'][2]['levels'][2]
    assert entry['stars'] == list(service.MEASURES)


def test_the_last_level_opens_the_harder_half_all_at_once(tmp_path):
    campaign = past_workshop(a_new_campaign(tmp_path), command=7)
    with pytest.raises(GameError, match='level 8 of Command must be won '
                                        'first'):
        campaign.fight('freeplay-9')
    # its own reference army does not win it until it is retuned, and what
    # winning it opens does not depend on who does
    service.with_reference(campaign, '5')
    army = service.reference_setup(campaign.challenge('5'))
    campaign.arrange('command-8', army['units'], army['flag'])
    result = campaign.fight('command-8')
    assert result['result'] == service.WON
    assert result['next'] is None
    assert open_(campaign, 'freeplay-') == [
        f'freeplay-{number}' for number in range(9, 17)]
    assert campaign.overview()['arrive'] is None


def test_a_level_too_soon_says_what_opens_it(campaign):
    with pytest.raises(GameError, match='level 2 of Command is not open: '
                                        'level 1 of Command must be won'):
        campaign.fight('command-2')
    closed = campaign.briefing('command-2')
    assert closed['opened_by'] == {
        'key': 'command-1', 'chapter': 'Command', 'level': 1}
    assert 'opponent' not in closed
    assert campaign.briefing('freeplay-9')['opened_by']['key'] == 'command-8'


def test_a_harder_level_may_be_fought_without_a_command_card(tmp_path):
    campaign = past_workshop(a_new_campaign(tmp_path), command=8)
    campaign.add_type(RUNNER, [rule('always', 'forward')])
    fought = campaign.fight('freeplay-9')
    assert fought['result'] != service.WON and fought['next'] is None


# -------------------------------------------------------- what is unlocked

def test_a_card_too_soon_is_refused_naming_its_level(tmp_path):
    campaign = past_workshop(a_new_campaign(tmp_path), command=1)
    with pytest.raises(GameError, match='`a squad has formed up` is not unlocked '
                                        'yet; level 4 of Command'):
        campaign.add_type(POST, [dict(HOLD, when=formed_up('Lance'))])
    with pytest.raises(GameError, match='form a line on a row` is not '
                                        'unlocked yet; level 3 of Command'):
        campaign.add_type(POST, [order('Lance', 'line', 3)])


def test_the_first_level_offers_two_orders_and_the_last_all(tmp_path):
    def orders_of(campaign):
        entry = next(each for each in campaign.vocabulary()['actions']
                     if each['id'] == 'order')
        assert entry['squad'] and entry['everyone']
        return [choice['id'] for choice in entry['asks']['choices']]

    campaign = past_workshop(a_new_campaign(tmp_path))
    assert orders_of(campaign) == ['flag', 'hold']
    past_workshop(campaign, command=7)
    assert orders_of(campaign) == list(rule_program.ORDERS)


def test_a_level_shows_the_cards_and_orders_it_brings(campaign):
    brought = campaign.briefing('command-1')['unlocks']
    assert [(each['kind'], each['id']) for each in brought] == [
        ('action', 'order'), ('action', 'obey'),
        ('order', 'flag'), ('order', 'hold')]


def test_before_command_none_of_its_cards_is_unlocked(tmp_path):
    campaign = past_workshop(a_new_campaign(tmp_path))
    with campaign._changing() as document:
        document['won'].remove(service.last_step())
    ids = {entry.id for entry in rule_program.COMMAND}
    assert not ids & set(campaign.overview()['unlocked'])
    assert {entry.id for entry in rule_program.VOCABULARY} == set(
        campaign.overview()['unlocked'])


def test_a_command_card_may_be_used_on_a_level_of_workshop(campaign):
    campaign.add_type(POST, [order('Lance', 'flag'), HOLD])
    campaign.add_type(LANCE, [OBEY, HOLD])
    campaign.arrange('1', [{'type': 'Post', 'x': 7, 'y': 14}], 'post1')
    assert campaign.fight('1')['result'] != service.WON


def test_a_step_keeps_a_type_that_command_changes(campaign):
    campaign.add_type(dict(RUNNER, compute=8), [rule('always', 'forward')])
    campaign.arrange('1', [{'type': 'Runner', 'x': 7, 'y': 15}], 'runner1')
    campaign.arrange('command-1', [{'type': 'Runner', 'x': 7, 'y': 15}],
                     'runner1')
    made = campaign.change_type('Runner', rules=[OBEY], step='command-1')
    assert made['name'] == 'Runner-II' and made['kept_by'] == ['1']


# ------------------------------------------------- the ready made pair

def test_the_ready_made_pair_is_offered_taken_and_does_as_it_is_told(
        campaign):
    offered = campaign.briefing('command-1')['ready']
    assert [held['name'] for held in offered] == ['Post', 'Lance']
    assert campaign.army() == []
    assert 'ready' not in campaign.briefing('basics-1')
    # a name that is taken is given another, and the order follows it
    campaign.add_type(dict(LANCE, symbol='L'), [HOLD])
    taken = campaign.take_ready('command-1')
    assert [held['name'] for held in taken] == ['Post', 'Lance2']
    assert taken[0]['rules'][0]['do']['squad'] == 'Lance2'
    assert 'ready' not in campaign.briefing('command-1')
    with pytest.raises(GameError, match='already has a type that gives'):
        campaign.take_ready('command-1')
    assert campaign.formation('command-1')['refusal'] is None
    fought = campaign.fight('command-1')
    assert fought['result'] == service.WON
    heard = campaign.kept_turn('command-1', service.LATEST, 3)
    assert {trace['told']['order'] for trace in heard['traces']
            if trace['type'] == 'Lance2'} == {'take their flag'}
    first, later = (
        {unit['name']: unit['y'] for unit in campaign.kept_turn(
            'command-1', service.LATEST, turn)['units']
         if unit['type'] == 'Lance2'} for turn in (1, 4))
    assert all(later[name] < first[name] for name in later)


def test_no_other_level_offers_types(campaign):
    with pytest.raises(GameError, match='offers no types'):
        campaign.take_ready('8')


# ------------------------------------------------- a squad that changes

def squads_named(campaign):
    return [rule_['do']['squad'] for held in campaign.army()
            for rule_ in held['rules'] if rule_['do']['id'] == 'order']


def test_a_card_follows_the_type_it_names_when_it_is_renamed(campaign):
    campaign.add_type(POST, [order('Lance', 'flag'),
                             order(rule_program.EVERYONE, 'hold')])
    campaign.add_type(LANCE, [OBEY])
    campaign.change_type('Lance', {'name': 'Spear'})
    assert squads_named(campaign) == ['Spear', 'everyone']
    # a refused rename leaves it
    with pytest.raises(GameError):
        campaign.change_type('Spear', {'name': 'Post'})
    assert squads_named(campaign) == ['Spear', 'everyone']


def test_a_card_whose_squad_is_removed_orders_nobody(campaign):
    campaign.add_type(POST, [order('Lance', 'flag'), HOLD])
    campaign.add_type(LANCE, [OBEY])
    campaign.remove_type('Lance')
    assert squads_named(campaign) == ['Lance']
    assert 'nobody();' in campaign.program('Post')['program']


def test_a_version_is_of_the_squad_its_type_is(campaign):
    campaign.add_type(POST, [order('Lance', 'flag'), HOLD])
    campaign.add_type(LANCE, [OBEY, HOLD])
    for key in ('8', 'command-1'):
        campaign.arrange(key, [{'type': 'Post', 'x': 7, 'y': 15},
                               {'type': 'Lance', 'x': 7, 'y': 14}], 'post1')
    campaign.change_type('Lance', {'energy': 16}, step='command-1')
    assert campaign.formation('command-1')['types_used'] == [
        'Lance-II', 'Post']
    campaign.fight('command-1')
    told = [trace['told'] for trace in campaign.kept_turn(
        'command-1', service.LATEST, 3)['traces']
            if trace['type'] == 'Lance-II']
    assert [each['order'] for each in told] == ['take their flag']


# ------------------------------------------------------------ what it costs

def test_cards_are_priced_for_the_formation_shown(campaign):
    campaign.add_type(POST, [order(rule_program.EVERYONE, 'flag'), HOLD])
    campaign.add_type(LANCE, [OBEY, HOLD])
    campaign.arrange('command-1', [{'type': 'Post', 'x': 7, 'y': 15}], 'post1')

    def cost(key):
        return campaign.army_view(key)['types'][0]['price']['most']

    alone = cost('command-1')
    campaign.place('command-1', 'Lance', 7, 14)
    assert cost('command-1') > alone
    assert cost(None) == cost('command-1')
    held = campaign.army()[0]
    assert campaign.check_rules(
        held, held['rules'], 'command-1')['most'] == cost('command-1')


# ------------------------------------------------- saves from before Command

@pytest.mark.parametrize('backend', BACKENDS)
def test_a_save_from_before_command_keeps_everything(tmp_path, backend):
    campaign = past_workshop(a_new_campaign(tmp_path, backend))
    with campaign._changing() as document:
        document['won'].remove(service.last_step())
    win(campaign, '8')
    campaign.fight('doctrine-advance')
    with campaign._changing() as document:
        document['steps']['doctrine-advance']['won'] = 1
    was = copy.deepcopy(campaign.read())
    tally = {key: campaign.briefing(key)['stars'] for key in ('7', '8')}
    # nothing of Command is in it
    assert not [key for key in was['steps'] if key.startswith('command')]

    again = a_new_campaign(tmp_path, backend)
    assert again.saves()[0]['reached']['key'] == 'command-1'
    assert states(again)['doctrine-advance'] == 'won'
    assert tally == {key: again.briefing(key)['stars'] for key in tally}
    assert again.kept_fight('8', service.FIRST_WIN)['result'] == service.WON
    assert 'told' not in again.kept_turn(
        '8', service.FIRST_WIN, 2)['traces'][0]
    assert again.read() == was


# ------------------------------------------------------ orders read back

@pytest.mark.parametrize('number', range(1, 9))
def test_the_order_told_is_the_one_in_the_units_memory(tmp_path, number):
    campaign = past_workshop(a_new_campaign(tmp_path, 'sqlite'),
                             command=number - 1)
    key = f'command-{number}'
    # whoever wins it: the orders are what is looked at
    service.with_reference(campaign, key)
    campaign.fight(key)
    entry = campaign.read()['steps'][key][service.LATEST]
    repository = campaign._repository(entry['fight'])
    seen = 0
    for turn in campaign.kept_fight(key, service.LATEST)['turns']:
        kept = campaign.kept_turn(key, service.LATEST, turn)
        raw = repository.read_turn(turn)
        for trace in kept['traces']:
            if trace.get('slept') or 'told' not in trace:
                continue
            held = standing_in(raw, trace['unit'], repository)
            if held is None:
                continue
            told = trace['told'] and trace['told']['order']
            assert told == held or (told is None and not held), (
                turn, trace['unit'])
            seen += told is not None
    assert seen


def standing_in(record, name, repository):
    """The order in a unit's memory, in words; '' for none, and None for a
    unit that keeps none."""
    unit = next(each for each in record['units'] if each['name'] == name
                and int(each['player']) == service.PLAYER_SEAT)
    program = repository.read_player(service.PLAYER_SEAT)['types'][
        unit['type']]['program']
    if 'int standing;' not in program:
        return None
    cells = dict(unit.get('memory') or [])
    kept = compiler.compile(program).symbols
    number, place = (cells.get(kept[name_], 0)
                     for name_ in ('standing', 'place'))
    if not number:
        return ''
    said = next(each for each in rule_program.ORDERS.values()
                if each.number == number)
    if len(said.place) == 2:
        place = list(divmod(place, rule_program.ACROSS))
    return rule_program.order_said(said.id, place if said.place else None)


def test_a_unit_studied_says_who_ordered_it_when_and_what_it_sent(tmp_path):
    campaign = past_workshop(a_new_campaign(tmp_path), command=3)
    win(campaign, 'command-4')
    turns = [campaign.kept_turn('command-4', service.LATEST, turn)
             for turn in campaign.kept_fight(
                 'command-4', service.LATEST)['turns']]
    sent = [line for turn in turns for trace in turn['traces']
            for line in trace['sent']]
    assert any(line.startswith('ordered the ') for line in sent)
    assert 'reported in place' in sent
    changed = {(trace['told']['order'], trace['told']['given'],
                trace['told']['by'])
               for turn in turns for trace in turn['traces'] if trace['told']}
    assert {by for _order, _given, by in changed} == {'post1'}
    assert len({words for words, _given, _by in changed}) == 2
    # nothing of the opponent's
    assert {int(trace['player']) for turn in turns
            for trace in turn['traces']} == {service.PLAYER_SEAT}
