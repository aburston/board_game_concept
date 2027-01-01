"""Hacker: the steps of Workshop again, fought in C (`campaign-hacker`)."""

import copy

import pytest

from board_game_concept import campaign as content
from board_game_concept.domain import rule_program
from board_game_concept.service import campaign as service
from board_game_concept.service.errors import GameError

from conftest import past_hacker, past_workshop, retuning
from test_campaign_service import a_new_campaign

LEVELS = service.hacker_levels()
FIRST, SECOND, THIRD = (level.key for level in LEVELS[:3])
BROKEN = '#include <unit.h>\n\nint main(void) {\n    move(NORTH)\n}\n'
WALK = BROKEN.replace(')\n}', ');\n}')
DESIGN = {'attack': 1, 'health': 2, 'energy': 3, 'compute': 1}


def name_of(level):
    return level.key


@pytest.fixture(name='campaign')
def _campaign(tmp_path):
    return a_new_campaign(tmp_path)


def held(campaign, key):
    return {each['name']: each for each in campaign.own_types(key)['types']}


def boards(campaign, key, which=service.LATEST):
    """Where every unit stood and what it had left, turn by turn."""
    return [campaign.kept_turn(key, which, turn)['units']
            for turn in campaign.kept_fight(key, which)['turns']]


# ------------------------------------------------------------- the levels

@pytest.mark.parametrize('level', LEVELS, ids=name_of)
def test_a_level_is_its_step_in_all_but_its_ticks(level):
    step = service.ladder()[level.number - 1]
    for part in ('opponent', 'base', 'budget', 'types'):
        assert getattr(level, part) == getattr(step, part)
    assert {**level.targets, 'ticks': 0} == {**step.targets, 'ticks': 0}
    assert level.targets['ticks'] * 2 < step.targets['ticks']
    assert level.asks and level.lesson and level.asks != step.asks
    assert not level.unlocks


def test_there_are_eight_in_order():
    assert [level.key for level in LEVELS] == [
        f'hacker-{number}' for number in range(1, 9)]


@pytest.mark.parametrize('targets', [None, {}, {'ticks': 0}, {'ticks': 350}])
def test_a_level_with_no_target_or_too_easy_a_one_is_refused(targets):
    data = dict(content.read_hacker(1), targets=targets)
    with pytest.raises(ValueError, match='level 1 of Hacker needs a target'):
        service.hacker_level_from(data)


@retuning
@pytest.mark.backend('sqlite')
@pytest.mark.parametrize('level', LEVELS, ids=name_of)
def test_a_shipped_solution_wins_every_star(tmp_path, level):
    campaign = past_hacker(a_new_campaign(tmp_path), level.number - 1)
    service.with_reference(campaign, level.key)
    fight = campaign.fight(level.key)
    assert fight['result'] == service.WON
    assert fight['stars'] == list(service.MEASURES)
    for turn in campaign.kept_fight(level.key, service.LATEST)['turns']:
        assert not [trace for trace in campaign.kept_turn(
            level.key, service.LATEST, turn)['traces'] if trace['halted']]


@pytest.mark.backend('sqlite')
@pytest.mark.parametrize('level', LEVELS, ids=name_of)
def test_a_steps_cards_as_c_win_as_the_step_does(tmp_path, monkeypatch,
                                                 level):
    """Turn for turn, and with no star for ticks: a player's own code has to
    think more cheaply than cards do."""
    # the turns a level asks for are not yet retuned for the larger board
    monkeypatch.setattr(level, 'targets', dict(level.targets, turns=999))
    campaign = past_hacker(past_workshop(a_new_campaign(tmp_path)),
                           level.number - 1)
    step = str(level.number)
    service.with_reference(campaign, step)
    assert campaign.fight(step)['result'] == service.WON
    for name in held(campaign, level.key):
        campaign.remove_own_type(level.key, name)
    for each in campaign.army():
        campaign.bring_in(level.key, each['name'])
    formation = campaign.formation(step)
    campaign.arrange(level.key, formation['units'], formation['flag'])
    fight = campaign.fight(level.key)
    assert boards(campaign, level.key) == boards(campaign, step)
    assert fight['stars'] == ['points', 'turns']


def test_a_solution_is_not_shown(campaign):
    past_hacker(campaign, 7)
    for level in LEVELS:
        told = repr((campaign.briefing(level.key),
                     campaign.own_types(level.key),
                     campaign.formation(level.key)))
        for each in level.reference['types']:
            assert not each['program'] or repr(each['program']) not in told
        assert 'solution' not in told and 'reference' not in told


# ----------------------------------------------------------- what opens it

def states(campaign, chapter):
    return [level['state'] for part in campaign.overview()['chapters']
            if part['key'] == chapter for level in part['levels']]


def test_the_first_level_is_open_from_the_start(campaign):
    view = campaign.overview()
    assert [part['name'] for part in view['chapters']] == [
        'Basics', 'Workshop', 'Command', 'Freeplay', 'Hacker']
    assert states(campaign, 'hacker') == ['open'] + ['not yet open'] * 7
    assert view['arrive'] == 'basics-1'


def test_a_win_opens_the_next_and_nothing_else(campaign):
    others = ('basics', 'workshop', 'command', 'freeplay')
    before = [states(campaign, chapter) for chapter in others]
    fight = campaign.fight(FIRST)
    assert (fight['result'], fight['next']) == (service.WON, SECOND)
    assert states(campaign, 'hacker') == (
        ['won', 'open'] + ['not yet open'] * 6)
    assert [states(campaign, chapter) for chapter in others] == before
    assert campaign.overview()['arrive'] == 'basics-1'
    with pytest.raises(GameError, match='level 2 of Hacker must be won'):
        campaign.fight(THIRD)
    with pytest.raises(GameError, match='begun in Workshop'):
        campaign.add_type(dict(DESIGN, name='Runner', symbol='r'))


def test_winning_workshop_opens_none_of_it(campaign):
    past_workshop(campaign, command=8)
    assert states(campaign, 'hacker') == ['open'] + ['not yet open'] * 7
    assert campaign.overview()['arrive'] is None


def test_after_the_last_comes_the_map(campaign):
    past_hacker(campaign, 7)
    service.with_reference(campaign, LEVELS[-1].key)
    fight = campaign.fight(LEVELS[-1].key)
    assert (fight['result'], fight['next']) == (service.WON, None)


def test_a_win_of_one_number_is_not_a_steps(campaign):
    past_workshop(campaign)
    before = campaign.overview()['steps'][2]
    past_hacker(campaign, 3)
    assert campaign.overview()['steps'][2] == before


# ------------------------------------------------- the types a level keeps

def test_the_first_level_gives_one_that_runs(campaign):
    types = campaign.own_types(FIRST)
    assert [each['name'] for each in types['types']] == ['Runner']
    assert '/*' in types['types'][0]['program']
    formation = campaign.formation(FIRST)
    assert (len(formation['units']), formation['refusal']) == (1, None)
    assert formation['flag'] == formation['units'][0]['name']
    assert campaign.fight(FIRST)['result'] == service.WON


def test_a_level_begins_with_copies_of_the_level_befores(campaign):
    campaign.change_own_type(FIRST, 'Runner', program=WALK)
    campaign.fight(FIRST)
    assert held(campaign, SECOND) == held(campaign, FIRST)
    # from when it is opened, neither follows the other
    campaign.change_own_type(FIRST, 'Runner', {'health': 3})
    campaign.change_own_type(SECOND, 'Runner', program=BROKEN)
    assert held(campaign, SECOND)['Runner']['health'] == 4
    assert held(campaign, FIRST)['Runner']['program'] == WALK


def test_an_old_win_can_be_repeated(campaign):
    past_hacker(campaign, 1)
    service.with_reference(campaign, SECOND)
    campaign.fight(SECOND)
    before = boards(campaign, SECOND)
    campaign.change_own_type(THIRD, 'Pike', {'attack': 1}, program=WALK)
    campaign.fight(SECOND)
    assert boards(campaign, SECOND) == before


def test_a_level_holds_as_many_types_as_it_allows(campaign):
    with pytest.raises(GameError, match='level 1 of Hacker allows 1 type,'):
        campaign.add_own_type(FIRST, DESIGN)
    past_hacker(campaign, 1)
    added = campaign.add_own_type(SECOND, DESIGN)
    assert added['name'] and added['symbol'] and added['cost'] == 7
    assert 'int main(void)' in added['program']
    with pytest.raises(GameError, match='level 2 of Hacker allows 2 types'):
        campaign.add_own_type(SECOND, DESIGN)


@pytest.mark.parametrize('change, match', [
    ({'attack': 11}, 'attack'), ({'name': 'a b'}, 'no space'),
    ({'sprite': 'nobody'}, 'no sprite'), ({'compute': 'x'}, 'numbers')])
def test_a_design_is_held_to_what_any_types_is(campaign, change, match):
    before = held(campaign, FIRST)
    with pytest.raises(GameError, match=match):
        campaign.change_own_type(FIRST, 'Runner', change)
    assert held(campaign, FIRST) == before


def test_a_type_is_renamed_with_its_units(campaign):
    past_hacker(campaign, 1)
    before = campaign.formation(SECOND)
    campaign.change_own_type(SECOND, 'Runner', {'name': 'Dash'})
    after = campaign.formation(SECOND)
    assert [unit['name'] for unit in after['units']] == [
        unit['name'] for unit in before['units']]
    assert {unit['type'] for unit in after['units']} == {'Dash'}
    campaign.add_own_type(SECOND, dict(DESIGN, name='Other', symbol='o'))
    with pytest.raises(GameError, match='already has a type called Other'):
        campaign.change_own_type(SECOND, 'Dash', {'name': 'Other'})


def test_removing_a_type_takes_its_units(campaign):
    campaign.remove_own_type(FIRST, 'Runner')
    formation = campaign.formation(FIRST)
    assert (formation['units'], formation['flag']) == ([], None)
    with pytest.raises(GameError, match='no type called Runner'):
        campaign.place(FIRST, 'Runner', 4, 15)
    # and a level can be begun again from none
    campaign.add_own_type(FIRST, dict(DESIGN, name='Runner', symbol='r'))
    campaign.place(FIRST, 'Runner', 4, 15)


def test_the_army_and_a_levels_types_are_apart(campaign):
    past_workshop(campaign)
    service.with_reference(campaign, '1')
    army = campaign.army()
    campaign.change_own_type(FIRST, 'Runner', {'health': 9})
    campaign.remove_own_type(FIRST, 'Runner')
    assert campaign.army() == army
    with pytest.raises(GameError, match='types of its own'):
        campaign.change_type('Runner', {'health': 9}, step=FIRST)
    with pytest.raises(GameError, match='step 1 has no types of its own'):
        campaign.own_types('1')


# --------------------------------------------------- bringing in a type

def test_a_type_is_brought_in_as_the_c_its_cards_became(campaign):
    past_workshop(campaign)
    service.with_reference(campaign, '3')
    past_hacker(campaign, 2)
    offered = {each['name'] for each in campaign.own_types(THIRD)['workshop']}
    assert offered == {'Runner', 'Lance'}
    brought = campaign.bring_in(THIRD, 'Lance')
    lance = next(each for each in campaign.army() if each['name'] == 'Lance')
    assert {key: brought[key] for key in service.DESIGN} == {
        key: lance[key] for key in service.DESIGN}
    assert brought['sprite'] == 'lance'
    for rule in lance['rules']:
        when, do = (rule_program.sentence(rule).split(',', 1) + [''])[:2]
        assert when.strip().lower() in brought['program'].lower()
        assert do.strip().rstrip('.') in brought['program']
    # a copy, that does not follow the cards
    campaign.change_type('Lance', rules=[], step=None)
    assert held(campaign, THIRD)['Lance']['program'] == brought['program']
    # and one whose name is taken is given another
    assert campaign.bring_in(THIRD, 'Runner')['name'] == 'Runner2'


def test_what_cannot_be_brought_in(campaign):
    assert campaign.own_types(FIRST)['workshop'] == []
    with pytest.raises(GameError, match='no type called Lance'):
        campaign.bring_in(FIRST, 'Lance')
    past_workshop(campaign)
    service.with_reference(campaign, '1')
    with pytest.raises(GameError, match='allows 1 type,'):
        campaign.bring_in(FIRST, 'Runner')


# ---------------------------------------------------------- what is typed

@pytest.mark.parametrize('text', [
    BROKEN, '', 'half a li', 'tabs\tand  spaces  \n\n\n', 'é ☃ \x07 "\'\\',
    '# yaml: [not\n- a', 'x' * service.MAX_PROGRAM])
def test_a_text_is_kept_as_typed(tmp_path, text):
    a_new_campaign(tmp_path).change_own_type(FIRST, 'Runner', program=text)
    # by another reading of the same save
    assert held(a_new_campaign(tmp_path), FIRST)['Runner']['program'] == text


@pytest.mark.parametrize('text, match', [
    ('x' * 70000, '65,536 characters long, and this is 70,000'),
    ('\ud800', 'is text'), (7, 'is text')])
def test_a_text_that_cannot_be_kept_is_refused(campaign, text, match):
    before = held(campaign, FIRST)
    with pytest.raises(GameError, match=match):
        campaign.change_own_type(FIRST, 'Runner', program=text)
    assert held(campaign, FIRST) == before


# -------------------------------------------------------------- the fight

def test_a_broken_program_is_not_fought(campaign):
    campaign.change_own_type(FIRST, 'Runner', program=BROKEN)
    refusal = campaign.formation(FIRST)['refusal']
    assert refusal == "Runner: line 4: expected ';'"
    with pytest.raises(GameError, match='Runner: line 4'):
        campaign.fight(FIRST)
    assert campaign.briefing(FIRST)['fought'] == 0


def test_a_broken_program_nobody_runs_is_no_matter(campaign):
    past_hacker(campaign, 1)
    campaign.add_own_type(SECOND, dict(DESIGN, name='Idle', symbol='i'),
                          BROKEN)
    formation = campaign.formation(SECOND)
    campaign.arrange(SECOND, [unit for unit in formation['units']
                              if unit['type'] == 'Runner'],
                     formation['flag'])
    assert campaign.formation(SECOND)['refusal'] is None
    campaign.fight(SECOND)
    # nor is one its type has no compute to run
    campaign.change_own_type(SECOND, 'Runner', {'compute': 0},
                             program=BROKEN)
    assert campaign.formation(SECOND)['refusal'] is None
    campaign.fight(SECOND)


def test_the_radio_may_be_used_on_the_first_level(campaign):
    campaign.change_own_type(FIRST, 'Runner', program=WALK.replace(
        '    move', '    say("all", 1, 2, 3);\n    move'))
    assert campaign.fight(FIRST)['result'] == service.WON


def test_a_kept_fight_carries_the_code_it_was_fought_with(campaign):
    campaign.change_own_type(FIRST, 'Runner', program=WALK)
    campaign.fight(FIRST)
    campaign.change_own_type(FIRST, 'Runner', {'health': 9}, program=BROKEN)
    fight = campaign.kept_fight(FIRST, service.LATEST)
    assert [(each['program'], each['health'])
            for each in fight['types']] == [(WALK, 4)]
    trace = campaign.kept_turn(FIRST, service.LATEST, 2)['traces'][0]
    assert (trace['type'], trace['ran']) == ('Runner', [4])
    listing = campaign.kept_program(FIRST, service.LATEST, 'Runner')
    assert listing['program'] == WALK
    assert 'Post' not in {each['name'] for each in fight['types']}


# --------------------------------------------------------------- the save

def test_a_save_from_before_hacker_is_as_it_was(tmp_path):
    campaign = past_workshop(a_new_campaign(tmp_path))
    service.with_reference(campaign, '1')
    campaign.fight('1')
    document = campaign.read()
    assert 'hacker' not in document
    before = copy.deepcopy(document)
    view = campaign.overview()
    assert view['steps'][0]['stars'] and view['chapters'][-1]['open']
    campaign.fight(FIRST)
    after = campaign.read()
    assert after['hacker'].keys() == {FIRST}
    for part in ('won', 'types', 'formations'):
        assert after[part] == before[part]
    assert after['steps']['1'] == before['steps']['1']
    assert campaign.kept_fight('1', service.FIRST_WIN)['turns']


def test_clearing_a_save_clears_hacker(campaign):
    campaign.change_own_type(FIRST, 'Runner', program=WALK)
    campaign.fight(FIRST)
    campaign.clear(1)
    assert states(campaign, 'hacker') == ['open'] + ['not yet open'] * 7
    assert held(campaign, FIRST)['Runner']['program'] != WALK
    assert campaign.briefing(FIRST)['fought'] == 0
