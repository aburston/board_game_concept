"""`RULE_LANGUAGE.md` is held to the rule language it describes.

The guide is what a campaign player reads to learn what a condition or an
action does, so it must not drift from `domain/rule_program.py`: every entry
of the vocabulary stands in the guide's table with its kind, the step that
unlocks it and its price, and the examples it gives are the doctrines the
module ships.
"""
import pathlib
import re

from board_game_concept.domain import rule_program as rules_of


GUIDE = pathlib.Path(__file__).resolve().parent.parent / 'RULE_LANGUAGE.md'

# a type with enough compute for any one rule; an entry's price does not
# depend on the type, only whether the program fits under its cap does
DESIGN = {'attack': 2, 'health': 4, 'energy': 10, 'compute': 5}

PLACEHOLDER = {rules_of.NUMBER: '*N*', rules_of.AMOUNT: '*amount*',
               rules_of.SIGNAL: '*signal*'}


def guide():
    return GUIDE.read_text()


def table():
    """The vocabulary table's rows: (kind, entry, step, price, meaning), with
    the icon beside each entry left to a test of its own."""
    rows = []
    for line in guide().splitlines():
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) == 6 and cells[0] in (rules_of.CONDITION,
                                            rules_of.ACTION):
            rows.append((cells[0], cells[2], int(cells[3]), int(cells[4]),
                         cells[5]))
    return rows


def as_written(entry):
    """An entry as the guide's table writes it."""
    if entry.argument is None:
        return entry.words
    if entry.id == 'sleep':
        return 'sleep *N* turns'
    return entry.words.format(PLACEHOLDER[entry.argument.kind])


def a_value(entry):
    argument = entry.argument
    if argument is None:
        return None
    return (rules_of.SIGNALS[0] if argument.kind == rules_of.SIGNAL
            else argument.high)


def priced(entry):
    """What one use of an entry costs: its test, or the most its act can."""
    when, do = {'id': 'always'}, {'id': 'hold'}
    part = when if entry.kind == rules_of.CONDITION else do
    part['id'] = entry.id
    if a_value(entry) is not None:
        part['value'] = a_value(entry)
    rule = rules_of.price(DESIGN, [{'when': when, 'do': do}])['rules'][0]
    return rule['test' if entry.kind == rules_of.CONDITION else 'act']


def test_the_table_is_the_vocabulary_entry_for_entry_in_order():
    assert [(kind, entry, step) for kind, entry, step, _, _ in table()] == [
        (entry.kind, as_written(entry), entry.step)
        for entry in rules_of.VOCABULARY]


def test_every_entry_stands_beside_its_icon():
    """A move even onto a unit's own is the move it is the twin of with the
    push on, in the guide as on a card."""
    shown = [line.split('|')[2].strip() for line in guide().splitlines()
             if re.match(r'\| (condition|action) \|', line)]
    assert shown == [
        f'![](art/rules/{twin or entry.id}.svg)' + (' PUSH' if twin else '')
        for entry, twin in ((entry, rules_of.twin(entry))
                            for entry in rules_of.VOCABULARY)]


def test_every_price_in_the_table_is_what_the_game_charges():
    assert [price for _, _, _, price, _ in table()] == [
        priced(entry) for entry in rules_of.VOCABULARY]


def test_every_entry_is_said_in_words():
    for kind, entry, _, _, meaning in table():
        assert len(meaning.split()) >= 3, entry


def test_the_price_of_listening_is_the_games():
    heard = {'when': {'id': 'heard', 'value': rules_of.SIGNALS[0]},
             'do': {'id': 'hold'}}
    price = rules_of.price(DESIGN, [heard])
    assert price['before'] > 0
    assert f"{price['before']} ticks at most" in guide()
    silent = rules_of.price(DESIGN, [{'when': {'id': 'always'},
                                      'do': {'id': 'hold'}}])
    assert silent['before'] == 0


def test_the_signals_named_are_the_games():
    named = ', '.join(f'*{signal}*' for signal in rules_of.SIGNALS)
    assert named in guide()
    assert 'four words' in guide() and len(rules_of.SIGNALS) == 4


def test_the_limits_stated_are_the_modules():
    text = ' '.join(guide().split())
    assert 'A list holds sixteen rules at most' in text
    assert rules_of.MAX_RULES == 16
    assert 'the first eight messages' in text
    assert rules_of.HEARS == 8


def test_the_three_things_a_rule_can_do_are_told():
    text = guide()
    for told in ('It passes the rule over', 'It tries the rule and passes on',
                 'It acts on the rule'):
        assert told in text
    for status in (rules_of.PASSED_OVER, rules_of.PASSED_ON,
                   rules_of.ACTED_ON, rules_of.NOT_REACHED,
                   rules_of.HALTED_HERE):
        assert f'*{status}*' in text


def test_the_examples_are_the_doctrines_shipped():
    text = guide()
    for name, _, rules in rules_of.DOCTRINES:
        heading = re.search(rf'^\*\*{name.capitalize()}\*\*', text, re.M)
        assert heading, name
        listed = re.findall(r'^\d+\. (.+)$',
                            text[heading.end():].split('\n**')[0], re.M)
        assert listed[:len(rules)] == [rules_of.sentence(rule)
                                       for rule in rules], name


# --- the cards of Command

def rows_with(icons, columns):
    """The rows of a table that begin with one of these icons."""
    rows = [[cell.strip() for cell in line.strip().strip('|').split('|')]
            for line in guide().splitlines() if line.startswith('| ![](art')]
    return [row[1:] for row in rows if len(row) == columns
            and row[0] in {f'![](art/rules/{icon}.svg)' for icon in icons}]


def test_every_card_of_command_stands_beside_its_icon_with_its_level():
    cards = [entry.id for entry in rules_of.COMMAND]
    told = rows_with(cards, 5)
    assert [(kind, int(level)) for _, kind, level, _ in told] == [
        (entry.kind, entry.step - rules_of.LAST_STEP)
        for entry in rules_of.COMMAND]
    for (card, _, _, meaning), entry in zip(told, rules_of.COMMAND):
        assert re.sub(r'\*[^*]+\*', '{}', card) == entry.words
        assert len(meaning.split()) >= 3, card


def test_every_order_is_told_with_its_level():
    orders = rules_of.ORDERS.values()
    told = rows_with([f'order_{order.id}' for order in orders], 4)
    assert [(re.sub(r'\*[^*]+\*', '{}', said), int(level))
            for said, level, _ in told] == [
        (order.words, order.step - rules_of.LAST_STEP) for order in orders]
    assert '1 to 16' in guide() and rules_of.ROW == (1, 16)


def test_the_limits_of_command_are_the_modules():
    text = ' '.join(guide().split())
    assert 'the first sixteen' in text and rules_of.ASKER_HEARS == 16
    assert 'as much as 20 points of compute' in text
    assert rules_of.MAX_COMPUTE == 20
