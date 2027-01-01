"""Building the plain-data documents storage holds.

Documents are what the port takes now. The YAML backend still writes today's
bytes; anything that used to compose those bytes here composes the document
here and lets the backend turn it into bytes.
"""

from ..service.commands import as_record, from_record


def _visible_to(unit, player):
    """Whether this player is entitled to be told about this unit."""
    if player is None or unit.player == player:
        return True
    # a unit seen by several of the player's units is still one unit, so it
    # is listed once
    return any(player.number == seen.player.number for seen in unit.seen_by)


def serialise_draft(commands, turn):
    """A session's uncommitted commands, as the document a draft is kept as.

    The turn is written with them because a draft belongs to one turn. A draft
    found under a turn the game has moved past is work left behind by a session
    that ended while the turn was being resolved, and is discarded rather than
    replayed into a turn it was never meant for.

    The sprites chosen are kept beside the commands rather than in them. A
    version from before there were any refuses a command with a field it does
    not know, and with it the whole draft; a key it does not know it ignores.
    """
    records = [as_record(command) for command in commands]
    sprites = []
    for index, record in enumerate(records):
        sprite = record.pop('sprite', None)
        if sprite is not None:
            sprites.append({'command': index, 'name': record['name'],
                            'sprite': sprite})
    document = {'turn': turn, 'commands': records}
    if sprites:
        document['sprites'] = sprites
    return document


def restore_draft(draft, turn):
    """The commands a draft holds, or none if it is not for this turn.

    Reading a draft that is absent, empty, or stamped with another turn is
    ordinary rather than an error: all three mean there is no work to restore.
    """
    if not draft or draft.get('turn') != turn:
        return []
    records = [dict(record) if isinstance(record, dict) else record
               for record in draft.get('commands') or []]
    for chosen in draft.get('sprites') or []:
        # held to the name as well as the place: an older version may have
        # rewritten the commands and left the sprites as they were
        index = chosen['command']
        if (index < len(records) and records[index].get('kind') == 'add_type'
                and records[index].get('name') == chosen['name']):
            records[index]['sprite'] = chosen['sprite']
    return [from_record(record) for record in records]


def units_document(board, player=None, in_play_only=False, turn=None):
    """The plain-data document a units file holds.

    Same shape as the file, and what `serialise_units` was implicitly encoding
    as text: `{board, turn, player, units}`. Returned so the port can take
    data and the backend can serialise it however it likes - the YAML backend
    still emits the current bytes, and a database backend can insert rows.
    """
    return {
        'board': {'size_x': board.size_x, 'size_y': board.size_y},
        'turn': turn,
        'player': None if player is None else player.number,
        'units': [
            {'id': index,
             **_unit_record(unit, private=(player is None
                                           or unit.player == player))}
            for index, unit in enumerate(board.units)
            if not (in_play_only and unit.destroyed)
            and _visible_to(unit, player)
        ],
    }


def controller_record(unit):
    """A unit's controller state as plain data: what its owner may know of
    how it thinks, and what nobody else may."""
    return {
        'type_compute': unit.type_compute,
        'meter': unit.meter,
        'asleep': unit.asleep,
        'memory': [[key, value] for key, value in sorted(unit.memory.items())],
        'inbox': [list(words) for words in unit.inbox],
    }


def restore_controller(unit, record):
    """Put a unit's controller state back from its record."""
    unit.meter = int(record.get('meter') or 0)
    unit.asleep = int(record.get('asleep') or 0)
    unit.memory = {int(key): int(value)
                   for key, value in (record.get('memory') or [])}
    unit.inbox = [tuple(int(word) for word in words)
                  for words in (record.get('inbox') or [])]


def _unit_record(unit, private=True):
    """One unit as its record fields, less the `id`. Same fields the emitter
    puts in `unit_fields`, in the same order.

    `private` is whether the reader is entitled to the unit's controller:
    its compute, its meter, its sleep, its memory and its inbox. A seat is
    shown its own units' and nobody else's, because contact discloses a
    type's attack, health and energy and nothing of how it thinks.
    """
    record = {
        'player': unit.player.number,
        'type': unit.type_name,
        'name': unit.name,
        'symbol': unit.symbol,
        'sprite': unit.sprite,
        'attack': unit.attack,
        'health': unit.health,
        'energy': unit.energy,
        'type_attack': unit.type_attack,
        'type_health': unit.type_health,
        'type_energy': unit.type_energy,
        'x': unit.x, 'y': unit.y,
        'state': unit.state, 'direction': unit.direction,
        'destroyed': unit.destroyed, 'on_board': unit.on_board,
        # whether this unit carries its player's flag. A record written before
        # flags existed has no such field and reads back as carrying nothing,
        # which is what keeps an older game playing under the rules it was set
        # up under
        'flag': unit.flag,
    }
    if unit.type_sight:
        # the sight its type was designed with, which contact discloses with
        # the attack, health and energy beside it. Written only where there
        # is some, so that a unit with none is recorded as it always was
        record['type_sight'] = unit.type_sight
    if private:
        record.update(controller_record(unit))
    return record
