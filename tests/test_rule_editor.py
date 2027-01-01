"""The rule editor's pure functions, held to the server's own words.

`rules.js` turns a rule into its sentence in the browser, from the
vocabulary the server serves; `rule_program.sentence` does it on the server.
A rule must read the same in both, so every sentence here is asked of both
and compared. The functions that move, remove and replace rules are run on
a list and looked at. Run in Node, with no browser; skipped without it.
"""

import json
import os
import shutil
import subprocess

import pytest

from board_game_concept.domain import rule_program
from board_game_concept.service import campaign as service
from board_game_concept.storage.campaign_store import make_campaign_store

from conftest import past_basics

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, os.pardir, 'src', 'board_game_concept', 'http',
                     'static', 'rules.js')
SCRIPT = os.path.join(HERE, 'browser', 'rule_functions.cjs')
NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='needs Node')


def rule(when, do, when_value=None, do_value=None):
    made = {'when': {'id': when}, 'do': {'id': do}}
    if when_value is not None:
        made['when']['value'] = when_value
    if do_value is not None:
        made['do']['value'] = do_value
    return made


def every_rule():
    """Rules that between them use every entry of the vocabulary, and every
    way an argument can be given."""
    rules = [
        rule('energy_below', 'hold', 3),
        rule('always', 'forward'),
        rule('energy_below', 'sleep', 'step', 1),
        rule('energy_below', 'sleep', 'step_and_strike', 4),
        rule('number_of_type', 'back', 16),
        rule('heard', 'tell', 'alarm', 'rally'),
        rule('enemy_within', 'to_enemy', 1),
        rule('flag_within', 'from_enemy', 18),
        rule('health_below', 'to_my_flag', 2),
    ]
    used = {part['id'] for made in rules for part in made.values()}
    for entry in rule_program.VOCABULARY:
        if entry.id in used or entry.argument is not None:
            continue
        rules.append(rule('always', entry.id)
                     if entry.kind == rule_program.ACTION
                     else rule(entry.id, 'hold'))
        used.add(entry.id)
    assert used == {entry.id for entry in rule_program.VOCABULARY}
    # one at a time: together they are more than a program may hold
    return [rule_program.normalise([made])[0] for made in rules]


def commands():
    """A rule for every order, and for each condition about a squad."""
    rules = [{'when': {'id': 'always'},
              'do': {'id': 'order', 'squad': squad, 'value': order.id,
                     **({'place': [3, 5][-len(order.place):]
                         if len(order.place) > 1 else 5}
                        if order.place else {})}}
             for order in rule_program.ORDERS.values()
             for squad in ('Lance', 'everyone')]
    rules += [{'when': {'id': 'formed_up', 'squad': 'Lance'},
               'do': {'id': 'obey'}},
              {'when': {'id': 'fewer_left', 'squad': 'Moth', 'value': 3},
               'do': {'id': 'report'}}]
    return [rule_program.normalise([made])[0] for made in rules]


# an entry chosen in the place of a part, and what it keeps of it
PARTS = [
    ['do', 'order', {'id': 'hold'}],
    ['do', 'order', {'id': 'order', 'squad': 'Moth', 'value': 'line',
                     'place': 7}],
    ['do', 'order', {'id': 'order', 'squad': 'everyone', 'value': 'goto'}],
    ['when', 'formed_up', {'id': 'fewer_left', 'squad': 'Moth', 'value': 2}],
    ['when', 'formed_up', {'id': 'always'}],
]


def _order(squad, when=None):
    return {'when': when or {'id': 'always'},
            'do': {'id': 'order', 'squad': squad, 'value': 'flag'}}


FORMED = {'id': 'formed_up', 'squad': 'Lance'}

# lists of cards, each with what the server says is wrong with them
WARNED = [
    [[_order('Lance'), _order('Lance', FORMED)],
     [{'rule': 1, 'kind': 'never', 'above': 0}]],
    [[_order('everyone', FORMED), _order('Lance', FORMED)],
     [{'rule': 1, 'kind': 'never', 'above': 0}]],
    [[rule('always', 'hold'), rule('always', 'forward')],
     [{'rule': 1, 'kind': 'never', 'above': 0}]],
    [[rule('always', 'obey'), rule('always', 'report')],
     [{'rule': 1, 'kind': 'late', 'above': 0}]],
    [[_order('Lance', FORMED)],
     [{'rule': 0, 'kind': 'unheard', 'above': None}]],
    [[_order('Lance'), _order('everyone')],
     [{'rule': 0, 'kind': 'ignored', 'above': None},
      {'rule': 1, 'kind': 'ignored', 'above': None}]],
    # a step, on a type that is never moved
    [[rule('always', 'forward'), rule('always', 'hold')],
     [{'rule': 0, 'kind': 'unmoved', 'above': None}]],
    # one this page does not know is not drawn
    [[rule('always', 'hold')], [{'rule': 0, 'kind': 'new', 'above': None}]],
]


@pytest.fixture(name='asked', scope='module')
def _asked(tmp_path_factory):
    """What Node made of every rule, with the vocabulary of a campaign that
    has the whole of it unlocked."""
    base = tmp_path_factory.mktemp('campaign')
    campaign = past_basics(
        service.Campaign(make_campaign_store('sqlite', str(base)), 1))
    document = campaign.read()
    document['won'] = [step.number for step in service.ladder()]
    for level in service.command_levels():
        document['steps'][level.key] = {'fought': 1, 'won': 1}
    campaign.store.write(1, document)
    vocabulary = campaign.vocabulary()
    vocabulary['squads'] = [
        {'name': 'Post', 'sprite': 'crab', 'here': True, 'own': True},
        {'name': 'Moth', 'sprite': 'moth', 'here': False, 'own': False},
        {'name': 'Lance', 'sprite': 'tank', 'here': True, 'own': False}]
    rules = every_rule()
    known = {entry['id'] for side in ('conditions', 'actions')
             for entry in vocabulary[side]}
    rules = [made for made in rules
             if made['when']['id'] in known and made['do']['id'] in known]
    given = {
        'vocabulary': vocabulary, 'rules': rules,
        'suits': [['when', 'energy_below', 1], ['when', 'energy_below', 0],
                  ['when', 'energy_below', 'step'],
                  ['when', 'energy_below', 'a lot'],
                  ['when', 'energy_below', 2.5], ['do', 'sleep', 1],
                  ['do', 'sleep', 10 ** 6], ['do', 'hold', 1],
                  ['when', 'always', None]],
        'kept': [['do', 'sleep', 3], ['do', 'sleep', 'step'],
                 ['when', 'energy_below', 'step_and_strike'],
                 ['do', 'hold', 3]],
        'commands': commands(),
        'parts': PARTS,
        'gone': [{'squad': 'Lance'}, {'squad': 'Moth'}, {'squad': 'Crab'},
                 {'squad': 'everyone'}, {'id': 'hold'}],
        'warned': WARNED,
        'statuses': [rule_program.NOT_REACHED, rule_program.PASSED_OVER,
                     rule_program.PASSED_ON, rule_program.ACTED_ON,
                     rule_program.HALTED_HERE, 'something else'],
    }
    done = subprocess.run([NODE, SCRIPT, RULES], input=json.dumps(given),
                          capture_output=True, text=True, timeout=60,
                          check=False)
    assert done.returncode == 0, done.stderr
    return given, json.loads(done.stdout)


def test_a_rule_reads_the_same_in_the_browser_as_on_the_server(asked):
    given, answer = asked
    assert len(given['rules']) >= 5
    assert answer['sentences'] == [rule_program.sentence(made)
                                   for made in given['rules']]
    assert 'when my energy is below 3, hold' in answer['sentences']
    assert 'always, step forward, not onto my own' in answer['sentences']
    assert ('when my energy is below a step, sleep 1 turn'
            in answer['sentences'])
    assert ('when my energy is below a step and a strike, sleep 4 turns'
            in answer['sentences'])


def test_every_entry_reads_as_the_server_reads_it_when_first_chosen(asked):
    given, answer = asked
    vocabulary = given['vocabulary']
    entries = vocabulary['conditions'] + vocabulary['actions']
    assert len(answer['words']) == len(entries) >= 4
    for entry, part, said in zip(entries, answer['defaults'],
                                 answer['words']):
        assert part['id'] == entry['id']
        assert ('value' in part) == (entry['asks'] is not None)
        # what a chooser starts an entry at is something the server accepts
        side = ('when' if entry in vocabulary['conditions'] else 'do')
        other = ({'do': {'id': 'forward'}} if side == 'when'
                 else {'when': {'id': 'always'}})
        made = rule_program.normalise([{side: part, **other}])[0]
        assert said == rule_program.words(made[side])
        assert '{}' not in said


def test_a_new_rule_starts_as_the_first_of_each_chooser(asked):
    given, answer = asked
    vocabulary = given['vocabulary']
    assert answer['first'] == {
        'when': {'id': vocabulary['conditions'][0]['id']},
        'do': {'id': vocabulary['actions'][0]['id']}}
    assert answer['first'] == rule('always', 'forward')


def test_rules_are_moved_removed_and_replaced_without_touching_the_list(
        asked):
    given, answer = asked
    rules = given['rules']
    assert answer['up'] == [rules[1], rules[0]] + rules[2:]
    assert answer['down'] == [rules[1], rules[0]] + rules[2:]
    # the first cannot go up and the last cannot go down
    assert answer['offTheTop'] == rules
    assert answer['offTheEnd'] == rules
    assert answer['without'] == rules[1:]
    assert answer['replaced'] == \
        [dict(rules[0], do={'id': 'hold'})] + rules[1:]
    # each answered a new list and left the one it was given alone
    assert answer['untouched'] == rules


def test_an_argument_is_held_to_what_its_entry_may_hold(asked):
    _given, answer = asked
    assert answer['suits'] == [True, False, True, False, False, True, False,
                               False, False]
    # a value is kept across a change of entry where it still suits, and
    # replaced by the entry's first where it does not
    assert answer['kept'] == [
        {'id': 'sleep', 'value': 3}, {'id': 'sleep', 'value': 1},
        {'id': 'energy_below', 'value': 'step_and_strike'}, {'id': 'hold'}]


def test_each_status_has_a_sign_of_its_own(asked):
    _given, answer = asked
    signs = [mark['sign'] for mark in answer['statuses']]
    assert len(set(signs[:5])) == 5
    assert signs[5] == '?'
    assert [mark['css'] for mark in answer['statuses'][:5]] == [
        'not-reached', 'passed-over', 'passed-on', 'acted-on', 'halted-here']


def test_an_entry_the_vocabulary_does_not_offer_is_named_not_lost(asked):
    _given, answer = asked
    assert answer['unknown'] == 'always, not-in-the-vocabulary'


# --- the cards of Command

def test_a_command_reads_the_same_in_the_browser_as_on_the_server(asked):
    given, answer = asked
    assert answer['commands'] == [rule_program.sentence(made)
                                  for made in given['commands']]
    assert ('always, order everyone to go to column 3, row 5'
            in answer['commands'])


def test_a_command_card_starts_with_a_squad_that_is_there(asked):
    _given, answer = asked
    assert answer['parts'] == [
        {'id': 'order', 'squad': 'Lance', 'value': 'flag'},
        {'id': 'order', 'squad': 'Moth', 'value': 'line', 'place': 7},
        {'id': 'order', 'squad': 'everyone', 'value': 'goto',
         'place': [4, 4]},
        {'id': 'formed_up', 'squad': 'Moth'},
        {'id': 'formed_up', 'squad': 'Lance'}]


def test_a_squad_with_nobody_to_hear_it_is_said_to_be_gone(asked):
    _given, answer = asked
    assert answer['gone'] == [None, 'no Moth is on the board',
                              'there is no Crab in the army', None, None]


def test_a_renamed_squad_is_named_so_by_every_card(asked):
    given, answer = asked
    assert answer['renamed'] == [
        rule_program.about_squads([made], {'Lance': 'Spear'})[0]
        for made in given['commands']]


def test_a_card_that_cannot_work_says_why_and_what_would_mend_it(asked):
    _given, answer = asked
    assert answer['warned'] == [
        [None, 'never: card 1 always orders the Lance squad first, so this '
               'order is never given. Move this above card 1.'],
        [None, 'never: card 1 orders everyone first, so this order is never '
               'given. Move this above card 1.'],
        [None, 'never: card 1 always ends the turn first, so this is never '
               'reached. Move this above card 1.'],
        [None, 'too late: a unit in its place stops at card 1, so '
               'headquarters never hears that it is there. Move this above '
               'card 1.'],
        ['unheard: no Lance reports, so this is never so. Give the Lance '
         '"always, report to headquarters" as its first card.'],
        ['ignored: no Lance does as it was told, so nobody carries this out. '
         'Give the Lance "always, do as I was told".',
         'ignored: no squad does as it was told, so nobody carries this out. '
         'Give a squad "always, do as I was told".'],
        ['never: a unit that sees, strikes and thinks is never moved, so '
         'this step is never taken. Take this card away, or give the type '
         'no sight.', None],
        [None]]
