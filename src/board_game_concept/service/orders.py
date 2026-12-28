"""The orders of a fight, read back off its record.

A command card becomes messages, and a turn's record keeps what each unit
said. What the record does not say is which order a unit is following on a
turn: that is in the unit's memory, and goes back to the last order that
reached it. This follows the messages as the game delivered them and says it.

Only the player's own units are followed: what an opponent said is not read.
"""

from ..domain import rule_program

# the cards that make a unit read its orders
_READS = {'obey', 'report', 'formed_up', 'fewer_left', 'silence', 'no_orders'}


def _used(held):
    return {rule[side]['id'] for rule in held['rules']
            for side in ('when', 'do')}


def commands(types):
    """Whether any of these types has a command card."""
    cards = {entry.id for entry in rule_program.COMMAND}
    return any(_used(held) & cards for held in types)


def squads_of(types, family):
    """The number each squad of a fight goes by, as its programs had it.
    `types` are the types that were fielded."""
    return {squad: number for number, squad in
            enumerate(sorted({family(held) for held in types}), 1)}


def followed(records, types, units, squads, family, player):
    """What each unit is told as a fight goes, by its name: a list of
    `{'turn', 'id', 'order', 'given', 'by'}`, one for each time its order
    changed - the turn it heard the order, which it is and in words, the turn
    it was given and the unit that gave it. An order given again is still the one it was."""
    held_by = {unit['name']: next(held for held in types
                                  if held['name'] == unit['type'])
               for unit in units}
    reads = {name: (rule_program.ASKER_HEARS
                    if rule_program.asks_of_squads(held['rules'])
                    else rule_program.HEARS)
             for name, held in held_by.items() if _used(held) & _READS}
    waiting = {name: [] for name in reads}
    told = {name: [] for name in reads}
    for record in records:
        said = []
        for trace in record.get('traces') or []:
            name = trace.get('unit')
            if int(trace.get('player')) != player or trace.get('slept'):
                continue
            if name in waiting:
                for given, by, order in waiting[name][:reads[name]]:
                    if order is None or order[0] != family(held_by[name]):
                        continue
                    _hear(told[name], record['turn'], given, by, order[1:])
                waiting[name] = []
            for number, (to, *words) in enumerate(trace.get('said') or []):
                said.append((name, number, to, words))
        for by, _number, to, words in sorted(said):
            order = rule_program.message(words, squads)
            if order is not None and order[1] is None:
                order = None            # a report takes a place in the inbox
            for name, inbox in waiting.items():
                if name != by if to == 'all' else name == to:
                    inbox.append((record['turn'], by, order))
    return {name: [{'turn': each['turn'], 'id': each['order'][0],
                    'order': rule_program.order_said(*each['order']),
                    'given': each['given'], 'by': each['by']}
                   for each in changes]
            for name, changes in told.items() if changes}


def _hear(changes, turn, given, by, order):
    if changes and changes[-1]['order'] == order:
        return
    if changes and changes[-1]['turn'] == turn:
        # of several that waited, the last given stands
        changes.pop()
        if changes and changes[-1]['order'] == order:
            return
    changes.append({'turn': turn, 'order': order, 'given': given, 'by': by})


def standing(changes, turn):
    """The order that stood on a turn, or None."""
    return next((each for each in reversed(changes or [])
                 if each['turn'] <= turn), None)


def sent(said, squads):
    """The orders and reports among what a unit said on a turn, in words, and
    whatever else it said as it was. A report is one however many it was told
    to."""
    words, rest = [], []
    for each in said:
        meant = rule_program.message(each[1:], squads)
        if meant is None:
            rest.append(each)
            continue
        squad, order, place = meant
        line = (f'ordered the {squad} squad to '
                f'{rule_program.order_said(order, place)}'
                if order is not None else
                f"reported {'in place' if place else 'not yet in place'}")
        if line not in words:
            words.append(line)
    return words, rest
