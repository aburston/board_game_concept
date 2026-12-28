"""Which sprite a type is drawn with, by name.

A sprite is decoration. What is here is the names a type may give and the rule
for a type that gives none; the pictures themselves are the web interface's,
in `http/static/sprites.js`, and `tests/test_sprites.py` holds the two lists
to one another. Nothing that prices a type or resolves a turn reads any of
this, and no program can.

A name is never taken out of the set once a game may have been saved with it:
a stored type naming a sprite that is not here cannot be read.
"""


# what a type is given when it has an attack and nothing better is known
GENERAL = 'fighter'

# the default catalogue's types, each with a sprite of its own
CATALOGUE_SPRITES = {
    'Wall': 'wall',
    'Scout': 'scout',
    'Pawn': 'pawn',
    'Runner': 'runner',
    'Line': 'line',
    'Lance': 'lance',
    'Keep': 'keep',
    'Heavy': 'heavy',
}

# every sprite there is: the catalogue's, then the ones drawn for the types a
# player designs, as creatures, machines and characters after the first few
SPRITES = tuple(CATALOGUE_SPRITES.values()) + (
    GENERAL, 'crab', 'squid', 'saucer', 'beetle', 'moth', 'tank', 'ghost',
    'spider', 'scorpion', 'snake', 'bat', 'bee', 'snail', 'jellyfish',
    'mantis', 'shark', 'turtle', 'frog', 'owl', 'wolf', 'bull', 'dragon',
    'raven',
    'rocket', 'drone', 'mech', 'cannon', 'jeep', 'submarine', 'helicopter',
    'satellite', 'crane', 'train', 'bomber', 'glider', 'digger', 'mortar',
    'radar', 'robot',
    'knight', 'archer', 'wizard', 'ninja', 'viking', 'pirate', 'monk',
    'giant', 'ogre', 'mummy', 'imp', 'golem', 'alien', 'astronaut', 'samurai',
    'jester')


def sprite_for(name, attack, energy):
    """The sprite of a type that names none.

    A type under a catalogue name has the catalogue's. Any other is judged by
    its shape: a wall, a scout, or something that fights.

    There is no compute in this, on purpose. A session is never told an
    enemy's compute, and a sprite that turned on it would be telling them.
    """
    if name in CATALOGUE_SPRITES:
        return CATALOGUE_SPRITES[name]
    if attack:
        return GENERAL
    return 'scout' if energy else 'wall'


def drawn_as(unit):
    """The sprite of a unit read back as a stored record.

    A record from before there were sprites names none, and its unit is given
    what a type that names none is given - judged by the design it carries
    rather than by what play has left of it, so a scout that has walked itself
    out of energy is not drawn as a wall.
    """
    if unit.get('sprite'):
        return unit['sprite']
    attack = unit.get('type_attack')
    energy = unit.get('type_energy')
    return sprite_for(
        unit.get('type_name') or unit.get('type'),
        int((unit.get('attack') if attack is None else attack) or 0),
        int((unit.get('energy') if energy is None else energy) or 0))


def numbers_among_types(units):
    """Each unit's number among its type's, from (player, type, name) triples.

    Answers `{(player, name): number}`, counting from 1 in name order. It is
    the number a program reads from `me()`, one higher, because a player
    counts from one: so the units given have to be every one of the type the
    player has had, destroyed or not, or a number would change as they fall.
    """
    names = {}
    for player, type_name, name in units:
        names.setdefault((player, type_name), []).append(name)
    return {(player, name): place
            for (player, _type), held in names.items()
            for place, name in enumerate(sorted(held), start=1)}
