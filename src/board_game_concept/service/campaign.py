"""The campaign: an army built a type at a time, up a ladder of fights.

A campaign is one account's. It holds an army - unit types, each with a rule
program - a formation of that army for each step of the ladder, and what has
been won. Fighting a step makes an ordinary two-seat game on the default
board, the player's formation in seat 2 and the step's opponent in seat 1,
and resolves it to its end with the code that resolves any game. Nothing
here knows a rule of play: a fight is refused for what the campaign sets -
the step's budget, its number of types, a step not yet open - and for
everything else the game is asked.

What is kept is one document for each account, behind a `CampaignStore`,
and beside it the games of the fights worth watching again: for each step
the win that opened the next and the latest fight, each with the rule lists
it was fought with, since the game itself holds only the C they became.

The document:

    won         the steps won, in order
    types       the army, in the order its types were added: name, symbol,
                sprite, attack, health, energy, compute and rules. One kept
                from before sprites could be chosen names none. A version
                of a type is a type of its own that also says its `family`,
                its `version` and the one it was `made_from`; one that is
                `removed` is kept only for the steps that use it
    formations  by step key: units (type, name, x, y) and the flag carrier.
                A step with none here has not been arranged, and is proposed
    swaps       by step key: which version takes the place of which on a
                step it was made on. Absent until a version is made
    steps       by step key: how often fought and won, the best points,
                turns and ticks of any win, and the two kept fights. A step's
                stars are worked out from its bests and kept nowhere
    fights      how many fights have been fought, which names the next
"""

import contextlib
import copy
import functools
import io
import re
import string

from .. import campaign as content
from ..cli import session as session_module
from ..domain import Player, UnitType, army, placement, rule_program
from ..domain.events import players_in
from ..domain.program import ProgramError
from ..domain.sprites import SPRITES, numbers_among_types, sprite_for
from . import commands, games, replay
from .errors import GameError, NoSuchGame, NotAuthorised
from .game import Game
from .turn import HAPPENINGS


# the seats of a fight. The lower number deploys in the rows nearer row 0,
# so the player, in the higher, has their army at the bottom of the board as
# it is drawn and advances up the screen
OPPONENT_SEAT = 1
PLAYER_SEAT = 2
SEATS = (OPPONENT_SEAT, PLAYER_SEAT)

SIZE_X = army.DEFAULT_SIZE_X
SIZE_Y = army.DEFAULT_SIZE_Y

# the doctrine the last step is fought against; the others are the open
# fights after the ladder
LAST_OPPONENT = 'flag_hunt'
DOCTRINE = 'doctrine-'

# how a fight ended, for the player
WON = 'won'
LOST = 'lost'
DRAWN = 'drawn'
UNDECIDED = 'undecided'

# the two fights kept whole for a step
FIRST_WIN = 'first_win'
LATEST = 'latest'
KEPT = (FIRST_WIN, LATEST)

MAX_NAME = 24
DESIGN = ('attack', 'health', 'energy', 'compute')

# what a win is scored by, and a step's three targets are set for
MEASURES = ('points', 'turns', 'ticks')

# the longest a step's one line of what it asks may be
MAX_ASKS = 60

# how many turns after the last on which something happened an undecided
# fight is still worth showing
SHOWN_AFTER = 3


class NoSuchFight(NoSuchGame):
    """There is no such step, or no such kept fight of it."""


# ------------------------------------------------------------- the ladder

class Challenge:
    """Something a campaign may fight: a step of the ladder, or a doctrine
    offered after it. `number` is the step's and None for a doctrine;
    `types` is how many types a formation for it may use, None for no limit;
    `base` is where the opponent's program files are named from; `asks` is
    one line of what it asks; `targets` is the points, turns and ticks its
    stars are earned within, None for a doctrine, which has none."""

    def __init__(self, key, number, name, lesson, budget, types, unlocks,
                 opponent, base, reference=None, asks='', targets=None):
        self.key = key
        self.number = number
        self.name = name
        self.lesson = lesson
        self.budget = budget
        self.types = types
        self.unlocks = tuple(unlocks)
        self.opponent = opponent
        self.base = base
        self.reference = reference
        self.asks = asks
        self.targets = targets


def _opponent_of(data):
    """A step's opponent: a doctrine written in the step, or one named."""
    opponent = data['opponent']
    if isinstance(opponent, str):
        return content.read_doctrine(opponent)
    return opponent


def _targets_of(data, budget):
    """A step's three targets, refused if any is missing or the one for
    points is one that every win would meet."""
    targets = data.get('targets') or {}
    if set(targets) != set(MEASURES):
        raise ValueError(f"step {data['step']} needs a target for each of "
                         f"{', '.join(MEASURES)}")
    targets = {measure: int(targets[measure]) for measure in MEASURES}
    if targets['points'] >= budget:
        raise ValueError(f"step {data['step']}'s target for points is not "
                         f"less than its budget")
    return targets


def _asks_of(data):
    asks = str(data.get('asks') or '')
    if not asks or len(asks) > MAX_ASKS or '\n' in asks:
        raise ValueError(f"step {data['step']} needs one line of at most "
                         f"{MAX_ASKS} characters saying what it asks")
    return asks


def step_from(data, base=content.DOCTRINES):
    """A step from its file's content."""
    number = int(data['step'])
    return Challenge(
        key=str(number), number=number, name=str(data['name']),
        lesson=str(data.get('lesson') or ''), budget=int(data['budget']),
        types=int(data['types']), unlocks=list(data.get('unlocks') or []),
        opponent=_opponent_of(data), base=base,
        reference=data.get('reference'), asks=_asks_of(data),
        targets=_targets_of(data, int(data['budget'])))


@functools.lru_cache(maxsize=None)
def ladder():
    """The steps the game ships, in order."""
    return tuple(step_from(content.read_step(number))
                 for number in content.step_numbers())


@functools.lru_cache(maxsize=None)
def doctrines():
    """The doctrines offered after the ladder: every shipped doctrine but
    the last step's opponent, at the default budget with no limit on
    types."""
    offered = []
    for name in content.doctrine_names():
        if name == LAST_OPPONENT:
            continue
        data = content.read_doctrine(name)
        offered.append(Challenge(
            key=f'{DOCTRINE}{name}', number=None, name=str(data['name']),
            lesson=str(data.get('doctrine') or ''),
            budget=Player.DEFAULT_BUDGET, types=None, unlocks=(),
            opponent=data, base=content.DOCTRINES,
            asks=f"Beat the {data['name']} doctrine."))
    return tuple(offered)


def last_step():
    return ladder()[-1].number


# ---------------------------------------------------- an opponent, loaded

def _program(design, base):
    if not design.get('program'):
        return None
    return content.read_program(design['program'], base)


def _depth_row(seat, depth):
    """The row at this depth from the seat's own edge of the default board."""
    rows = placement.rows(seat, SEATS, SIZE_Y)
    return rows[0] + depth if rows[0] == 0 else rows[-1] - depth


def doctrine_setup(doctrine, base, seat):
    """What a doctrine fields in this seat, as plain data: the types it
    defines, each with its program's text, the units on their squares and
    the flag carrier.

    A doctrine that does not `rebuild` describes changes to the stock army,
    and a campaign fight's seats are given no stock army to change. So it
    begins from the catalogue and the default array as the game would have
    seeded them, and the doctrine's changes are made to that.
    """
    types = {}
    units = []
    flag = None
    if not doctrine.get('rebuild'):
        for name, symbol, attack, health, energy, compute, program in \
                army.CATALOGUE:
            types[name] = {'name': name, 'symbol': symbol, 'attack': attack,
                           'health': health, 'energy': energy,
                           'compute': compute, 'program': program}
        for type_name, name, x, y in army.placements(
                seat, SEATS, SIZE_X, SIZE_Y):
            units.append({'type': type_name, 'name': name, 'x': x, 'y': y})
        flag = army.FLAG_UNIT
    for design in doctrine.get('types') or []:
        types[design['name']] = {
            'name': design['name'], 'symbol': str(design['symbol']),
            'attack': int(design['attack']), 'health': int(design['health']),
            'energy': int(design['energy']),
            'compute': int(design.get('compute', 0)),
            'program': _program(design, base)}
    for type_name, name, x, depth in doctrine.get('units') or []:
        units.append({'type': type_name, 'name': name, 'x': int(x),
                      'y': _depth_row(seat, int(depth))})
    if doctrine.get('flag'):
        flag = doctrine['flag']
    for type_name, program in sorted((doctrine.get('programs') or {}).items()):
        types[type_name] = dict(types[type_name],
                                program=content.read_program(program, base))
    return {'types': list(types.values()), 'units': units, 'flag': flag}


def field(session, setup):
    """Field a setup in a seat with the calls a player's own commands make:
    define each type, deploy each unit, name the flag carrier."""
    for design in setup['types']:
        games.define_type(session, commands.AddType(
            name=design['name'], symbol=design['symbol'],
            attack=design['attack'], health=design['health'],
            energy=design['energy'], compute=design['compute'],
            program=design.get('program'), sprite=design.get('sprite')))
    for unit in setup['units']:
        games.deploy_unit(session, commands.AddUnit(
            type_name=unit['type'], name=unit['name'],
            x=unit['x'], y=unit['y']))
    if setup.get('flag'):
        games.set_flag(session, commands.SetFlag(unit=setup['flag']))


def reference_setup(challenge):
    """A step's reference army as the campaign holds an army: types with
    their rules, and a formation in the player's seat."""
    reference = challenge.reference or {}
    types = [{'name': design['name'], 'symbol': str(design['symbol']),
              'attack': int(design['attack']), 'health': int(design['health']),
              'energy': int(design['energy']),
              'compute': int(design.get('compute', 0)),
              'rules': list(design.get('rules') or [])}
             for design in reference.get('types') or []]
    units = [{'type': type_name, 'name': name, 'x': int(x),
              'y': _depth_row(PLAYER_SEAT, int(depth))}
             for type_name, name, x, depth in reference.get('units') or []]
    return {'types': types, 'units': units, 'flag': reference.get('flag')}


def _first_sprite(challenge):
    """What a step is pictured by: the first type its opponent fields."""
    setup = doctrine_setup(challenge.opponent, challenge.base, OPPONENT_SEAT)
    return _sprite_of(setup['types'][0])


# ------------------------------------------------------------- an army type

def cost_of(design):
    return sum(int(design[stat]) for stat in DESIGN)


def _sprite_of(design):
    """The sprite a campaign type is drawn as: the one it names, and for one
    that names none what the same type is given when it is fielded in a
    fight."""
    return design.get('sprite') or sprite_for(
        design['name'], design['attack'], design['energy'])


def _checked_sprite(sprite):
    if sprite not in SPRITES:
        raise GameError(f'there is no sprite called {sprite}')
    return sprite


def _name_for(sprite, types):
    """A name for a type that was given none: its sprite's, with a number
    after it where the army has a type of that name."""
    stem = sprite.capitalize()
    taken = _names_taken({'types': types})
    number = 1
    while (name := stem if number == 1 else f'{stem}{number}') in taken:
        number += 1
    return name


def _symbol_for(name, types):
    """A symbol for a type that was given none: a letter of its name that no
    other type has, or else any letter or digit that none has. An army that
    has used them all is given one again."""
    taken = {held['symbol'] for held in types}
    letters = [letter for letter in name if letter.isalnum()]
    for letter in (letters + [letter.swapcase() for letter in letters]
                   + list(string.ascii_letters + string.digits)):
        if letter not in taken:
            return letter
    return letters[0]


def _stem(held, units):
    """What a new unit of this type is named from: what the type's units in
    the formation already are, which is not the type's own name once it has
    been renamed, so that their order - and a program's number is a place in
    it - goes on as it was."""
    plain = _family(held).lower()
    for unit in units:
        if unit['type'] == held['name']:
            return re.sub(r'\d+$', '', unit['name']) or plain
    return plain


# ------------------------------------------------------- versions of a type

def _family(held):
    """The name of the type this one is a version of: its own, for the
    first."""
    return held.get('family') or held['name']


def _version(held):
    return int(held.get('version') or 1)


def roman(number):
    """A number of 1 or more in Roman numerals."""
    written = ''
    for value, letters in ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
                           (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
                           (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'),
                           (1, 'I')):
        while number >= value:
            written += letters
            number -= value
    return written


def _version_name(family, version):
    return family if version == 1 else f'{family}-{roman(version)}'


def _versions(document, family):
    """Every version of a type the army holds, in the order they were
    made."""
    return [held for held in document['types'] if _family(held) == family]


def _names_taken(document, but=None):
    """Every name that is a type's, or was the first of versions still
    held, leaving out one family."""
    return {name for held in document['types'] if _family(held) != but
            for name in (held['name'], _family(held))}


def _uses(document, name):
    """The steps that use this version: whose kept formation holds a unit of
    it, or that it was made on. A step merely proposed uses nothing."""
    return ({key for key, formation in document['formations'].items()
             if any(unit['type'] == name for unit in formation['units'])}
            | {key for key, swaps in (document.get('swaps') or {}).items()
               if name in swaps.values()})


def _family_uses(document, family):
    return set().union(*(_uses(document, held['name'])
                         for held in _versions(document, family)))


def _change_names(document, names):
    """Call versions by other names wherever a formation, a swap or another
    version names them: `names` maps the old to the new."""
    for formation in document['formations'].values():
        for unit in formation['units']:
            unit['type'] = names.get(unit['type'], unit['type'])
    for swaps in (document.get('swaps') or {}).values():
        # where two come to one name, the later version's is what the step
        # was last given
        renamed = {names.get(old, old): names.get(new, new)
                   for old, new in swaps.items()}
        swaps.clear()
        swaps.update(renamed)
    for held in document['types']:
        if held.get('made_from') in names:
            held['made_from'] = names[held['made_from']]


def _make_version(document, step, held, changed):
    """Give a step a version of its own of a type, with a changed design,
    and answer it. Its units of the old one become units of the new."""
    family = _family(held)
    versions = _versions(document, family)
    number = max(_version(each) for each in versions) + 1
    taken = _names_taken(document, but=family)
    while _version_name(family, number) in taken:
        number += 1
    name = _version_name(family, number)
    made = dict(copy.deepcopy(held), **{
        key: changed[key] for key in DESIGN + ('sprite', 'rules')},
        name=name, family=family, version=number, made_from=held['name'])
    # beside the others of its family, so that the last type of the army is
    # still of the family most recently added
    document['types'].insert(
        document['types'].index(versions[-1]) + 1, made)

    swaps = document.setdefault('swaps', {}).setdefault(step, {})
    formation = document['formations'].get(step) or {'units': []}
    standing = [unit for unit in formation['units']
                if unit['type'] == held['name']]
    # a version brought in from another step and never stood here takes
    # nobody's place: it is only said to have been made here
    if standing or held['name'] in swaps.values() or held['name'] not in swaps:
        swaps.update({old: name for old, new in swaps.items()
                      if new == held['name']})
        swaps[held['name']] = name
    else:
        swaps[name] = name
    for unit in standing:
        unit['type'] = name
    return made


def _design(given):
    """A type's design as plain numbers, from whatever a caller sent."""
    try:
        return {'name': str(given['name']), 'symbol': str(given['symbol']),
                **{stat: int(given[stat]) for stat in DESIGN}}
    except KeyError as missing:
        raise GameError(f'a type needs {missing.args[0]}') from missing
    except (TypeError, ValueError) as error:
        raise GameError('attack, health, energy and compute must be '
                        'numbers') from error


def _checked_name(name):
    if not name or len(name) > MAX_NAME or any(
            char.isspace() or char == '/' for char in name):
        raise GameError(
            f'a type is named in 1 to {MAX_NAME} characters with no space '
            f'and no slash')


def checked_type(design, rules, unlocked):
    """A type as the army holds it, or the refusal any setup would give.

    The statistics are held to the rules any type is held to by building the
    type, which is how `define_type` holds them. The rules are held to what
    the campaign has unlocked. A type with compute carries a rule program,
    which may be empty; a type with none has no controller to run one.
    """
    sprite = design.get('sprite')
    design = _design(design)
    _checked_name(design['name'])
    sprite = (_sprite_of(design) if sprite is None
              else _checked_sprite(sprite))
    rules = list(rules or [])
    if design['compute'] <= 0 and rules:
        raise GameError(
            f"{design['name']} has compute 0, so it has no controller to "
            f"run a program")
    source = None
    try:
        if design['compute'] > 0:
            checked = rule_program.normalise(rules, unlocked)
            source = rule_program.generate(design, checked).source
            rules = checked
        UnitType(design['name'], design['symbol'], design['attack'],
                 design['health'], design['energy'], design['compute'],
                 source)
    except rule_program.RuleError as error:
        raise GameError(str(error)) from error
    except ProgramError as error:         # pragma: no cover - generator bug
        raise GameError(f'the program is refused at {error}') from error
    except AssertionError as error:
        raise GameError(f'error adding unit type: {error}') from error
    return dict(design, sprite=sprite,
                rules=[copy.deepcopy(rule) for rule in rules])


def priced(design, rules, unlocked=None):
    """What a rule list would cost a type: each rule's sentence and price,
    the most a turn can cost, and the cap the type's compute buys."""
    design = _design(dict(design, name=design.get('name') or 'type',
                          symbol=design.get('symbol') or '?'))
    try:
        checked = rule_program.normalise(list(rules or []), unlocked)
        return rule_program.price(design, checked)
    except rule_program.RuleError as error:
        raise GameError(str(error)) from error


# -------------------------------------------------------------- a campaign

def _fresh():
    return {'version': 1, 'won': [], 'types': [], 'formations': {},
            'steps': {}, 'fights': 0}


def for_account(store, account, backend=None):
    """The campaign of this account, or a refusal: the observer is shared
    between people and has none."""
    if account.is_observer():
        raise NotAuthorised('the observer has no campaign')
    return Campaign(store, account.account_id, backend=backend)


class Campaign:
    """One account's campaign, read and changed through its store.

    Every method that changes the campaign holds it for the whole of the
    change, reading inside the hold, so two requests changing one campaign
    are applied one after the other.
    """

    def __init__(self, store, account_id, backend=None):
        self.store = store
        self.account_id = account_id
        self.backend = backend or store.backend

    # --- the document

    def _load(self):
        document = self.store.read(self.account_id)
        if document is None:
            document = _fresh()
        return document

    def read(self):
        """The campaign's document, begun if this is the first asking."""
        with self.store.held(self.account_id):
            document = self.store.read(self.account_id)
            if document is None:
                document = _fresh()
                self.store.write(self.account_id, document)
            return document

    @contextlib.contextmanager
    def _changing(self):
        """The document, held; written back when the change is made and left
        as it was when the change is refused."""
        with self.store.held(self.account_id):
            document = self._load()
            yield document
            self.store.write(self.account_id, document)

    # --- what is open

    @staticmethod
    def _won(document):
        return sorted(int(step) for step in document.get('won') or [])

    def _furthest(self, document):
        """The furthest step this campaign may fight."""
        won = set(self._won(document))
        furthest = 1
        for step in ladder():
            if step.number in won and step.number < last_step():
                furthest = step.number + 1
        return furthest

    def _finished(self, document):
        return last_step() in self._won(document)

    def _is_open(self, document, challenge):
        if challenge.number is None:
            return self._finished(document)
        return challenge.number <= self._furthest(document)

    def unlocked(self, document=None):
        """The vocabulary this campaign may use: what the steps it may fight
        unlock, which is everything the steps before them did too."""
        document = self._load() if document is None else document
        return rule_program.unlocked_by(self._furthest(document))

    def room(self, document):
        """How many types the army may hold, or None for no limit."""
        if self._finished(document):
            return None
        return ladder()[self._furthest(document) - 1].types

    @staticmethod
    def _holds(document):
        """How many types the army holds: the versions of one are one, and
        one kept only for the steps that use it is none."""
        return len({_family(held) for held in document['types']
                    if not held.get('removed')})

    def challenge(self, key, document=None):
        """A step or an offered doctrine by its key, or a refusal."""
        key = str(key)
        for candidate in ladder() + doctrines():
            if candidate.key == key:
                return candidate
        raise NoSuchFight(f'there is no step {key}')

    def _open_challenge(self, document, key):
        challenge = self.challenge(key)
        if self._is_open(document, challenge):
            return challenge
        if challenge.number is None:
            raise GameError(
                f'{challenge.name} is offered once step {last_step()} is '
                f'won')
        raise GameError(
            f'step {challenge.number} is not open: step '
            f'{challenge.number - 1} must be won first')

    # --- the overview

    def overview(self):
        """The campaign as its account reads it: every step with whether it
        is won, open or not yet open and what has been scored on it, what is
        unlocked, and how many types the army holds and may hold."""
        document = self.read()
        won = set(self._won(document))
        steps = []
        for step in ladder():
            is_open = self._is_open(document, step)
            entry = {'step': step.number, 'key': step.key, 'name': step.name,
                     'lesson': step.lesson,
                     'state': ('won' if step.number in won else
                               'open' if is_open else 'not yet open')}
            if is_open:
                entry.update(budget=step.budget, types=step.types,
                             sprite=_first_sprite(step),
                             unlocks=list(step.unlocks),
                             **self._tally(document, step.key))
            steps.append(entry)
        offered = []
        if self._finished(document):
            for doctrine in doctrines():
                offered.append({
                    'key': doctrine.key, 'name': doctrine.name,
                    'lesson': doctrine.lesson, 'budget': doctrine.budget,
                    'types': None, 'sprite': _first_sprite(doctrine),
                    **self._tally(document, doctrine.key)})
        room = self.room(document)
        return {
            'steps': steps,
            'doctrines': offered,
            'furthest': self._furthest(document),
            'finished': self._finished(document),
            'unlocked': [entry.id for entry in rule_program.VOCABULARY
                         if entry.id in self.unlocked(document)],
            'types': self._holds(document),
            'room': room,
            'next_room': self._next_room(document),
        }

    def _next_room(self, document):
        """The step that makes room for another type, which the win of the
        step before it opens; or None when the army has room now or the
        ladder is done."""
        room = self.room(document)
        if room is None or self._holds(document) < room:
            return None
        return self._furthest(document) + 1

    def _stars(self, key, best):
        """The measures whose star these bests earn, of the step's three. A
        doctrine has no targets and so no stars."""
        targets = self.challenge(key).targets or {}
        return [measure for measure in MEASURES
                if measure in targets and measure in best
                and best[measure] <= targets[measure]]

    def _tally(self, document, key):
        kept = (document.get('steps') or {}).get(key) or {}
        return {
            'fought': int(kept.get('fought') or 0),
            'wins': int(kept.get('won') or 0),
            'best': dict(kept.get('best') or {}),
            'stars': self._stars(key, kept.get('best') or {}),
            'kept': [which for which in KEPT if kept.get(which)],
        }

    # --- the army

    @staticmethod
    def _type(document, name):
        for held in document['types']:
            if held['name'] == name:
                return held
        raise GameError(f'the army has no type called {name}')

    def army(self):
        """The army: every type with what it costs."""
        document = self.read()
        return [dict(copy.deepcopy(held), cost=cost_of(held))
                for held in document['types']]

    def army_view(self):
        """The army as its account designs it: every type with what it
        costs, the steps that use it, which version it is and of what, and
        what its rule program costs; how many types the army may hold; and
        the step that makes room for another when it is full. No C and no
        machine word: those are asked for by name."""
        document = self.read()
        types = []
        for held in document['types']:
            described = dict(copy.deepcopy(held), cost=cost_of(held),
                             sprite=_sprite_of(held))
            described.update(
                family=_family(held), version=_version(held),
                made_from=held.get('made_from'),
                removed=bool(held.get('removed')),
                used_in=sorted(_uses(document, held['name'])))
            described['price'] = (
                rule_program.price(held, held['rules'])
                if int(held['compute']) > 0 else None)
            types.append(described)
        return {'types': types, 'room': self.room(document),
                'next_room': self._next_room(document)}

    def vocabulary(self):
        """What a rule may be built from in this campaign: the conditions
        and actions it has unlocked, each with its words and whatever number
        or signal it asks for, and the stock doctrines whose every entry is
        unlocked, as rule lists to start from."""
        document = self.read()
        unlocked = self.unlocked(document)

        def asks(entry):
            argument = entry.argument
            if argument is None:
                return None
            if argument.kind == rule_program.SIGNAL:
                return {'kind': argument.kind,
                        'choices': list(rule_program.SIGNALS)}
            asked = {'kind': argument.kind, 'low': argument.low,
                     'high': argument.high}
            if entry.id == 'sleep':
                # what the number counts, where the sentence says so
                asked['counts'] = 'turn'
            if argument.kind == rule_program.AMOUNT:
                asked['named'] = [
                    {'value': rule_program.STEP, 'words': 'a step'},
                    {'value': rule_program.STEP_AND_STRIKE,
                     'words': 'a step and a strike'}]
            return asked

        def described(kind):
            return [{'id': entry.id, 'words': entry.words,
                     'label': rule_program.label(entry), 'step': entry.step,
                     'asks': asks(entry), 'twin': rule_program.twin(entry)}
                    for entry in rule_program.VOCABULARY
                    if entry.kind == kind and entry.id in unlocked]

        return {
            'conditions': described(rule_program.CONDITION),
            'actions': described(rule_program.ACTION),
            'doctrines': [
                dict(offered, sentences=[rule_program.sentence(rule)
                                         for rule in offered['rules']])
                for offered in rule_program.doctrines(unlocked)],
            'most_rules': rule_program.MAX_RULES,
        }

    def add_type(self, design, rules=None):
        """Add a type to the army, if there is room and any setup would take
        it. A name or a symbol left out is given: the name from the sprite."""
        with self._changing() as document:
            design = dict(design)
            if design.get('sprite') is not None:
                _checked_sprite(design['sprite'])
            if design.get('name') is None:
                stats = _design(dict(design, name='', symbol=''))
                design['name'] = _name_for(
                    design.get('sprite') or _sprite_of(stats),
                    document['types'])
            name = str(design['name'])
            if design.get('symbol') is None:
                design['symbol'] = _symbol_for(name or '?', document['types'])
            if name in _names_taken(document):
                raise GameError(f'the army already has a type called {name}')
            room = self.room(document)
            if room is not None and self._holds(document) >= room:
                furthest = self._furthest(document)
                raise GameError(
                    f'the army holds {room} '
                    f"type{'' if room == 1 else 's'}, which is all it may "
                    f'yet: step {furthest + 1} makes room for another, and '
                    f'winning step {furthest} opens it')
            held = checked_type(design, rules, self.unlocked(document))
            document['types'].append(held)
            return dict(held, cost=cost_of(held))

    def change_type(self, name, design=None, rules=None, step=None,
                    exact=False):
        """Change a type's name, symbol, sprite, statistics or program. What
        is not named is left as it was, and nothing is changed if any of it
        is refused.

        With no `step` the change is made to the type wherever it is used.
        Made on a step, a change to its statistics or its program is that
        step's alone: where another step uses the type, this one is given a
        version of its own with the change, and the answer says which steps
        keep the old one, `kept_by`. A name the step has a version in place
        of means that version, unless `exact` says the one named is meant.

        A name, a symbol and a sprite are every version's. A type that is
        renamed keeps its units in every formation, under the names they
        have: the number a program knows its unit by is a place in the order
        of those names.
        """
        with self._changing() as document:
            held = self._type(document, name)
            if step is not None:
                step = self._open_challenge(document, step).key
                swaps = (document.get('swaps') or {}).get(step) or {}
                if (not exact and name in swaps
                        and step not in _uses(document, name)):
                    held = self._type(document, swaps[name])
            family = _family(held)
            given = dict(design or {})
            called = given.pop('name', None)
            called = (family if called in (None, held['name'])
                      else str(called))
            wanted = dict(held, name=called, sprite=_sprite_of(held))
            for key in ('symbol', 'sprite') + DESIGN:
                if given.get(key) is not None:
                    wanted[key] = given[key]
            wanted_rules = held['rules'] if rules is None else rules
            if int(wanted['compute']) <= 0 and rules is None:
                # a type that loses its controller loses its program with it
                wanted_rules = []
            changed = checked_type(wanted, wanted_rules,
                                   self.unlocked(document))
            self._dress(document, family, changed)

            differs = any(changed[key] != held[key]
                          for key in DESIGN + ('rules',))
            others = (_uses(document, held['name']) - {step}
                      if step is not None else set())
            if differs and others:
                made = _make_version(document, step, held, changed)
                return dict(made, cost=cost_of(made), kept_by=sorted(others))
            held.update({key: changed[key] for key in DESIGN + ('rules',)})
            return dict(held, cost=cost_of(held))

    @staticmethod
    def _dress(document, family, changed):
        """Give every version of a type this name, symbol and sprite, each
        keeping its numeral, or refuse a name that is another type's."""
        versions = _versions(document, family)
        names = {}
        if changed['name'] != family:
            names = {held['name']: _version_name(changed['name'],
                                                 _version(held))
                     for held in versions}
            taken = _names_taken(document, but=family)
            clash = sorted(({changed['name']} | set(names.values())) & taken)
            if clash:
                raise GameError(
                    f'the army already has a type called {clash[0]}')
            _change_names(document, names)
        for held in versions:
            held.update(symbol=changed['symbol'], sprite=changed['sprite'])
            if names:
                held['name'] = names[held['name']]
                if 'family' in held:
                    held['family'] = changed['name']

    def put_everywhere(self, name):
        """Put a version's design into the one it was made from, which takes
        its place wherever it is used. The version is then no longer held."""
        with self._changing() as document:
            made = self._type(document, name)
            source = next((held for held in document['types']
                           if held['name'] == made.get('made_from')), None)
            if source is None:
                raise GameError(
                    f'{name} was not made from a type the army still has')
            source.update({key: copy.deepcopy(made[key])
                           for key in DESIGN + ('rules',)})
            document['types'].remove(made)
            for swaps in (document.get('swaps') or {}).values():
                # what stood for either stands for the one that is left
                if made['name'] in swaps:
                    swaps[source['name']] = swaps.pop(made['name'])
            _change_names(document, {made['name']: source['name']})
            for swaps in (document.get('swaps') or {}).values():
                if swaps.get(source['name']) == source['name']:
                    del swaps[source['name']]
            return dict(source, cost=cost_of(source))

    def remove_type(self, name, step=None):
        """Take a type out of the army in every version, and answer the steps
        whose formations its units left. A formation whose flag carrier goes
        is left with none.

        With no `step` its units leave every formation. Removed on a step
        they leave that one's, and where others use the type it is kept for
        them alone, taking no room and proposed for no other step.
        """
        with self._changing() as document:
            family = _family(self._type(document, name))
            versions = {held['name'] for held in _versions(document, family)}
            if step is not None:
                step = self._open_challenge(document, step).key
            left = []
            for key, formation in document['formations'].items():
                if step not in (None, key):
                    continue
                gone = {unit['name'] for unit in formation['units']
                        if unit['type'] in versions}
                if gone:
                    left.append(key)
                formation['units'] = [unit for unit in formation['units']
                                      if unit['name'] not in gone]
                if formation.get('flag') in gone:
                    formation['flag'] = None
            for key, swaps in (document.get('swaps') or {}).items():
                if step in (None, key):
                    for old in [old for old, new in swaps.items()
                                if old in versions or new in versions]:
                        del swaps[old]
            for held in _versions(document, family):
                if _uses(document, held['name']):
                    held['removed'] = True
                else:
                    document['types'].remove(held)
            return sorted(left)

    def formations_using(self, name):
        """The steps whose arranged formation holds a unit of this type."""
        document = self.read()
        return sorted(key for key, formation in document['formations'].items()
                      if any(unit['type'] == name
                             for unit in formation['units']))

    def program(self, name):
        """A type's rule list as the C its units would run, priced as any
        listing is, with the lines each rule stands on."""
        document = self.read()
        held = self._type(document, name)
        if int(held['compute']) <= 0:
            raise GameError(
                f'{name} has compute 0, so it has no controller and no '
                f'program')
        generated = rule_program.generate(held, held['rules'])
        view = replay.program_view(dict(held, program=generated.source))
        view['rules'] = generated.lines
        view['end'] = generated.end
        return view

    # --- formations

    @staticmethod
    def _unit_name(held, units):
        stem = _stem(held, units)
        taken = {unit['name'] for unit in units}
        number = 1
        while f'{stem}{number}' in taken:
            number += 1
        return f'{stem}{number}'

    @staticmethod
    def _cost(document, units):
        costs = {held['name']: cost_of(held) for held in document['types']}
        return sum(costs.get(unit['type'], 0) for unit in units)

    @staticmethod
    def _fill_squares():
        """The squares of the default array's two ranks in the player's
        seat: the front rank first, each rank from the middle columns
        outward."""
        columns = sorted(range(SIZE_X),
                         key=lambda x: (abs(2 * x - (SIZE_X - 1)), x))
        depths = sorted({depth for depth, _x, _type, _name in army.ARRAY},
                        reverse=True)
        return [(x, _depth_row(PLAYER_SEAT, depth))
                for depth in depths for x in columns]

    @staticmethod
    def _flag_square():
        """The square the default array's flag carrier stands on."""
        for depth, x, _type, name in army.ARRAY:
            if name == army.FLAG_UNIT:
                return x, _depth_row(PLAYER_SEAT, depth)
        raise AssertionError('the default array has no flag carrier')

    def _proposal(self, document, challenge):
        """A formation for a step its account has not arranged.

        The formation of the step before, in the versions this step has been
        given, then units of the type most recently added on the free
        squares of the default array's two ranks
        for as long as the step's budget pays for another. The first step's
        is one unit on the default array's flag square, carrying the flag.
        Never over the step's budget or its types.
        """
        # one that is kept only for the steps that use it is not proposed
        offered = [held for held in document['types']
                   if not held.get('removed')]
        types = {held['name']: held for held in offered}
        if not types:
            return {'units': [], 'flag': None}
        swaps = (document.get('swaps') or {}).get(challenge.key) or {}
        if challenge.number == 1:
            x, y = self._flag_square()
            first = offered[0]
            first = types.get(swaps.get(first['name']), first)
            if cost_of(first) > challenge.budget:
                return {'units': [], 'flag': None}
            name = self._unit_name(first, ())
            return {'units': [{'type': first['name'], 'name': name,
                               'x': x, 'y': y}], 'flag': name}
        if challenge.number is None:
            before = self._formation(document, ladder()[-1])
        else:
            before = self._formation(document, ladder()[challenge.number - 2])
        units = []
        used = set()
        spent = 0

        def fits(type_name):
            if type_name not in types:
                return False
            if (challenge.types is not None and type_name not in used
                    and len(used) >= challenge.types):
                return False
            return spent + cost_of(types[type_name]) <= challenge.budget

        for unit in before['units']:
            type_name = swaps.get(unit['type'], unit['type'])
            if fits(type_name):
                units.append(dict(unit, type=type_name))
                used.add(type_name)
                spent += cost_of(types[type_name])
        newest = self._newest(offered, swaps, before)
        taken = {(unit['x'], unit['y']) for unit in units}
        for x, y in self._fill_squares():
            if (x, y) in taken:
                continue
            if not fits(newest['name']):
                break
            name = self._unit_name(newest, units)
            units.append({'type': newest['name'], 'name': name,
                          'x': x, 'y': y})
            taken.add((x, y))
            used.add(newest['name'])
            spent += cost_of(newest)
        flag = before.get('flag')
        if flag not in {unit['name'] for unit in units}:
            flag = None
        return {'units': units, 'flag': flag}

    @staticmethod
    def _newest(offered, swaps, before):
        """What a step's proposal is filled in with: the type most recently
        added, in the version made on this step, or else the one the step
        before uses, or else the first the army holds."""
        family = _family(offered[-1])
        versions = {held['name']: held for held in offered
                    if _family(held) == family}
        for name in (list(reversed(swaps.values()))
                     + [unit['type'] for unit in reversed(before['units'])]):
            if name in versions:
                return versions[name]
        return next(iter(versions.values()))

    def _formation(self, document, challenge):
        """A step's formation: as arranged, or proposed."""
        kept = document['formations'].get(challenge.key)
        if kept is not None:
            return copy.deepcopy(kept)
        return self._proposal(document, challenge)

    def _described(self, document, challenge, formation, arranged):
        types = {held['name']: held for held in document['types']}
        used = sorted({unit['type'] for unit in formation['units']})
        numbers = numbers_among_types(
            (PLAYER_SEAT, unit['type'], unit['name'])
            for unit in formation['units'])
        return {
            'key': challenge.key,
            'step': challenge.number,
            'units': [dict(unit, cost=cost_of(types[unit['type']]),
                           symbol=types[unit['type']]['symbol'],
                           sprite=_sprite_of(types[unit['type']]),
                           number=numbers[(PLAYER_SEAT, unit['name'])],
                           flag=unit['name'] == formation.get('flag'))
                      for unit in formation['units']],
            'flag': formation.get('flag'),
            'arranged': arranged,
            'cost': self._cost(document, formation['units']),
            'budget': challenge.budget,
            'types_used': used,
            'types_allowed': challenge.types,
            'rows': placement.rows(PLAYER_SEAT, SEATS, SIZE_Y),
            'size_x': SIZE_X,
            'size_y': SIZE_Y,
            'refusal': self._fight_refusal(document, challenge, formation),
        }

    def formation(self, key):
        """A step's formation, with what it costs against the step's budget
        and why it could not be fought as it stands, if it could not."""
        document = self.read()
        challenge = self._open_challenge(document, key)
        return self._described(
            document, challenge, self._formation(document, challenge),
            challenge.key in document['formations'])

    @contextlib.contextmanager
    def _arranging(self, key):
        """A step's formation, to be changed and kept. A proposal that is
        changed becomes the formation its account arranged."""
        with self._changing() as document:
            challenge = self._open_challenge(document, key)
            formation = self._formation(document, challenge)
            result = {}
            yield document, formation, result
            document['formations'][challenge.key] = formation
            result.update(self._described(document, challenge, formation,
                                          True))

    @staticmethod
    def _unit(formation, name):
        for unit in formation['units']:
            if unit['name'] == name:
                return unit
        raise GameError(f'the formation has no unit called {name}')

    def _placeable(self, document, key, name):
        """A type to place on this step, or a refusal: one that was removed
        is kept only for the steps that use it."""
        held = self._type(document, name)
        if held.get('removed') and str(key) not in _uses(document, name):
            raise GameError(f'{name} has been removed from the army, and is '
                            f'kept only for the steps that use it')
        return held

    @staticmethod
    def _square_refusal(formation, x, y, moving=None):
        try:
            x, y = int(x), int(y)
        except (TypeError, ValueError) as error:
            raise GameError('a square is two numbers') from error
        if not (0 <= x < SIZE_X and 0 <= y < SIZE_Y):
            raise GameError(f'({x}, {y}) is not on the board')
        refusal = placement.refusal(PLAYER_SEAT, SEATS, x, y, SIZE_X, SIZE_Y)
        if refusal is not None:
            raise GameError(refusal)
        for unit in formation['units']:
            if unit is not moving and (unit['x'], unit['y']) == (x, y):
                raise GameError(
                    f"({x}, {y}) is taken: {unit['name']} stands there")
        return x, y

    def place(self, key, type_name, x, y):
        """Place a unit of one of the army's types on a free square of the
        player's half."""
        with self._arranging(key) as (document, formation, result):
            held = self._placeable(document, key, type_name)
            x, y = self._square_refusal(formation, x, y)
            name = self._unit_name(held, formation['units'])
            formation['units'].append({'type': type_name, 'name': name,
                                       'x': x, 'y': y})
        return result

    def move(self, key, unit_name, x, y):
        """Move a unit of a formation to another free square of the half."""
        with self._arranging(key) as (_document, formation, result):
            unit = self._unit(formation, unit_name)
            unit['x'], unit['y'] = self._square_refusal(formation, x, y, unit)
        return result

    def take_back(self, key, unit_name):
        """Take a unit out of a formation. Taking back the flag carrier
        leaves the formation with none."""
        with self._arranging(key) as (_document, formation, result):
            unit = self._unit(formation, unit_name)
            formation['units'].remove(unit)
            if formation.get('flag') == unit_name:
                formation['flag'] = None
        return result

    def set_flag(self, key, unit_name):
        """Choose which unit of a formation carries the flag."""
        with self._arranging(key) as (_document, formation, result):
            self._unit(formation, unit_name)
            formation['flag'] = unit_name
        return result

    def arrange(self, key, units, flag):
        """Replace a step's formation whole: units as (type, x, y) or as
        mappings with a name, and the name of the flag carrier."""
        with self._arranging(key) as (document, formation, result):
            formation['units'] = []
            formation['flag'] = None
            for unit in units:
                held = self._placeable(document, key, unit['type'])
                x, y = self._square_refusal(formation, unit['x'], unit['y'])
                taken = {held['name'] for held in formation['units']}
                name = unit.get('name') or self._unit_name(
                    held, formation['units'])
                if name in taken:
                    raise GameError(f'two units are called {name}')
                formation['units'].append({'type': unit['type'],
                                           'name': str(name), 'x': x, 'y': y})
            if flag is not None:
                self._unit(formation, flag)
                formation['flag'] = flag
        return result

    def propose(self, key):
        """Put a step's formation back to what the campaign proposes."""
        with self._changing() as document:
            challenge = self._open_challenge(document, key)
            document['formations'].pop(challenge.key, None)
            return self._described(
                document, challenge, self._proposal(document, challenge),
                False)

    # --- the briefing

    def briefing(self, key):
        """What an account may read of a step before fighting it: its
        budget, its types, what it unlocks, and the opponent - where each
        unit stands, which carries the flag, and each opposing type's
        symbol, attack, health and energy. Never an opposing type's compute
        or program. A step not yet open is its number and name alone."""
        document = self.read()
        challenge = self.challenge(key)
        brief = {'key': challenge.key, 'step': challenge.number,
                 'name': challenge.name}
        if not self._is_open(document, challenge):
            brief['state'] = 'not yet open'
            return brief
        setup = doctrine_setup(challenge.opponent, challenge.base,
                               OPPONENT_SEAT)
        fielded = {unit['type'] for unit in setup['units']}
        won = challenge.number in self._won(document)
        brief.update({
            'state': 'won' if won else 'open',
            'asks': challenge.asks,
            'lesson': challenge.lesson,
            'budget': challenge.budget,
            'types': challenge.types,
            'unlocks': [
                {'id': entry.id, 'kind': entry.kind,
                 'words': rule_program.label(entry)}
                for entry in rule_program.VOCABULARY
                if entry.id in challenge.unlocks],
            'opponent': {
                'name': challenge.opponent.get('name'),
                'types': [{'name': design['name'], 'symbol': design['symbol'],
                           'attack': design['attack'],
                           'health': design['health'],
                           'energy': design['energy'],
                           'sprite': _sprite_of(design)}
                          for design in setup['types']
                          if design['name'] in fielded],
                'units': [dict(unit, flag=unit['name'] == setup['flag'])
                          for unit in setup['units']],
            },
            'size_x': SIZE_X,
            'size_y': SIZE_Y,
            **self._tally(document, challenge.key),
        })
        if challenge.targets:
            brief['targets'] = dict(challenge.targets)
        return brief

    # --- fighting

    def _fight_refusal(self, document, challenge, formation):
        """Why this formation cannot be fought at this step, or None."""
        types = {held['name']: held for held in document['types']}
        cost = self._cost(document, formation['units'])
        if cost > challenge.budget:
            return (f'the formation costs {cost} points, '
                    f'{cost - challenge.budget} more than the '
                    f'{challenge.budget} this fight allows')
        used = {unit['type'] for unit in formation['units']}
        if challenge.types is not None and len(used) > challenge.types:
            return (f'the formation uses {len(used)} types and step '
                    f'{challenge.number} allows {challenge.types}')
        names = {unit['name'] for unit in formation['units']}
        if formation.get('flag') not in names:
            return 'a unit must carry the flag'
        unlocked = self.unlocked(document)
        for name in sorted(used):
            try:
                rule_program.normalise(types[name]['rules'], unlocked)
            except rule_program.RuleError as error:
                return f'{name}: {error}'
        return None

    def _repository(self, fight):
        return session_module.make_repository(
            fight, backend=self.backend,
            base_path=self.store.root(self.account_id))

    def _player_setup(self, document, formation):
        """The player's formation as a setup: the types it uses, each with
        the C its rules become, and the lines each rule stands on."""
        used = {unit['type'] for unit in formation['units']}
        types = []
        fought = []
        for held in document['types']:
            if held['name'] not in used:
                continue
            design = {key: held[key] for key in ('name', 'symbol') + DESIGN}
            design['sprite'] = _sprite_of(held)
            snapshot = dict(copy.deepcopy(held), sprite=design['sprite'])
            if int(held['compute']) > 0:
                generated = rule_program.generate(held, held['rules'])
                design['program'] = generated.source
                snapshot.update(lines=generated.lines, end=generated.end,
                                before=generated.before)
            types.append(design)
            fought.append(snapshot)
        return {'types': types, 'units': copy.deepcopy(formation['units']),
                'flag': formation['flag']}, fought

    def _resolve(self, fight, budget, setups):
        """Make a two-seat game on the default board, field a setup in each
        seat, commit them and resolve the game to its end. Every step is a
        call a person's commands make."""
        self.store.remove_fight(self.account_id, fight)
        repository = self._repository(fight)
        repository.ensure()
        repository.write_board(SIZE_X, SIZE_Y)
        repository.mark_campaign()
        server = Game(repository, 0)
        server.load()
        for seat in SEATS:
            games.add_player(server, commands.AddPlayer(number=seat,
                                                        budget=budget))
        if not server.serverSave():
            raise GameError('the fight could not be set up')
        for seat in SEATS:
            session = Game(self._repository(fight), seat)
            session.load()
            field(session, setups[seat])
            session.clientSave()
        # resolution reports the orders it refuses on the standard error,
        # which is a person at a terminal's to read and a server's log's to
        # be spared
        with contextlib.redirect_stderr(io.StringIO()):
            resolved = Game(self._repository(fight), 0).resolveWhenReady()
        if not resolved:
            raise GameError('the fight could not be resolved')
        return self._repository(fight)

    @staticmethod
    def _result(outcome):
        if not outcome or not outcome.get('decided', True):
            return UNDECIDED
        if outcome.get('winner') == PLAYER_SEAT:
            return WON
        if outcome.get('winner') == OPPONENT_SEAT:
            return LOST
        return DRAWN

    @staticmethod
    def _ticks(repository):
        """The ticks the player's units thought over the whole game."""
        total = 0
        for turn in repository.turn_numbers():
            record = repository.read_turn(turn) or {}
            for trace in record.get('traces') or []:
                if int(trace.get('player')) == PLAYER_SEAT:
                    total += int(trace.get('ticks') or 0)
        return total

    @staticmethod
    def _flag_fell(repository, outcome):
        """Whether the player's flag carrier was gone when the fight ended,
        which is how a fight is lost unless an army could not play at all."""
        record = repository.read_turn(int(outcome.get('turn') or 0)) or {}
        return not any(
            int(unit.get('player')) == PLAYER_SEAT and unit.get('flag')
            and int(unit.get('health') or 0) > 0
            for unit in record.get('units') or [])

    @staticmethod
    def _shown_until(repository, outcome):
        """The last turn of a fight worth showing: its final turn if it was
        decided, and otherwise a few after the last on which anything
        happened, as the rules that stop a game count things happening."""
        turns = list(repository.turn_numbers())
        final = turns[-1]
        if outcome and outcome.get('decided', True):
            return final
        # a quiet game's outcome says since when; any other is looked at from
        # its end, where what happened last is near
        last = (outcome or {}).get('since') if (
            outcome or {}).get('reason') == 'quiet' else None
        if last is None:
            last = next(
                (turn for turn in reversed(turns)
                 if any(entry.get('kind') in HAPPENINGS for entry in
                        (repository.read_turn(turn) or {}).get('events')
                        or [])), turns[0])
        return min(int(last) + SHOWN_AFTER, final)

    def fight(self, key):
        """Fight a step with its formation as it stands.

        Refused, with nothing fought, for a step not open and for a
        formation the step does not accept. Otherwise the game is resolved
        before this returns, and the answer says how it ended, what it
        scored and what it opened.
        """
        with self._changing() as document:
            challenge = self._open_challenge(document, key)
            formation = self._formation(document, challenge)
            refusal = self._fight_refusal(document, challenge, formation)
            if refusal is not None:
                raise GameError(refusal)
            # a formation that is fought is the formation of its step from
            # here on, whether it was arranged or proposed
            document['formations'][challenge.key] = formation

            mine, fought = self._player_setup(document, formation)
            theirs = doctrine_setup(challenge.opponent, challenge.base,
                                    OPPONENT_SEAT)
            number = int(document.get('fights') or 0) + 1
            fight = f'f{number}'
            repository = self._resolve(
                fight, challenge.budget,
                {OPPONENT_SEAT: theirs, PLAYER_SEAT: mine})
            outcome = (repository.read_progress() or {}).get('outcome')
            result = self._result(outcome)
            score = None
            if result == WON:
                score = {'points': self._cost(document, formation['units']),
                         'turns': int(outcome.get('turn') or 0),
                         'ticks': self._ticks(repository)}

            document['fights'] = number
            kept = document['steps'].setdefault(challenge.key, {})
            kept['fought'] = int(kept.get('fought') or 0) + 1
            flag_fell = (result == LOST
                         and self._flag_fell(repository, outcome))
            entry = {'fight': fight, 'result': result, 'outcome': outcome,
                     'flag_fell': flag_fell, 'score': score, 'types': fought,
                     'shown_until': self._shown_until(repository, outcome)}
            had = self._stars(challenge.key, kept.get('best') or {})
            opened = None
            if result == WON:
                kept['won'] = int(kept.get('won') or 0) + 1
                best = kept.setdefault('best', {})
                for measure, value in score.items():
                    if measure not in best or value < best[measure]:
                        best[measure] = value
                if not kept.get(FIRST_WIN):
                    kept[FIRST_WIN] = entry
                if (challenge.number is not None
                        and challenge.number not in self._won(document)):
                    document['won'] = self._won(document) + [challenge.number]
                    if challenge.number < last_step():
                        opened = challenge.number + 1
            replaced = kept.get(LATEST)
            kept[LATEST] = entry
            if replaced and replaced['fight'] not in (
                    kept[which]['fight'] for which in KEPT if kept.get(which)):
                self.store.remove_fight(self.account_id, replaced['fight'])
            return {
                'key': challenge.key,
                'step': challenge.number,
                'name': challenge.name,
                'result': result,
                'outcome': outcome,
                'flag_fell': flag_fell,
                'score': score,
                'met': self._stars(challenge.key, score or {}),
                'new_stars': [star for star in self._stars(
                    challenge.key, kept.get('best') or {})
                              if star not in had],
                'opened': opened,
                'finished': self._finished(document),
                'fight': LATEST,
                'shown_until': entry['shown_until'],
                **self._tally(document, challenge.key),
            }

    # --- a kept fight, watched again

    def _kept(self, key, which):
        document = self.read()
        challenge = self.challenge(key)
        if which not in KEPT:
            raise NoSuchFight(f'there is no fight called {which}')
        entry = ((document.get('steps') or {}).get(challenge.key)
                 or {}).get(which)
        if not entry:
            raise NoSuchFight(
                f'no {which.replace("_", " ")} is kept for {challenge.name}')
        return entry

    def kept_fight(self, key, which):
        """A kept fight: how it ended, what it scored, its turns and how far
        it is worth showing, and each of the player's types as it fought."""
        entry = self._kept(key, which)
        repository = self._repository(entry['fight'])
        return {'key': str(key), 'fight': which, 'result': entry['result'],
                'outcome': entry['outcome'],
                'flag_fell': bool(entry.get('flag_fell')),
                'score': entry['score'],
                'turns': list(repository.turn_numbers()),
                'shown_until': (
                    entry.get('shown_until')
                    or self._shown_until(repository, entry['outcome'])),
                'types': [{
                    **{key: held[key] for key in ('name', 'symbol') + DESIGN},
                    'sprite': _sprite_of(held),
                    'rules': copy.deepcopy(held['rules']),
                    'sentences': [rule_program.sentence(rule)
                                  for rule in held['rules']]}
                          for held in entry.get('types') or []],
                'player': PLAYER_SEAT}

    def kept_turn(self, key, which, turn, known=False):
        """One turn of a kept fight, as the seat that played it is shown a
        resolved game: the whole board, what the turn did, and the player's
        own units' traces - each with what the turn did with every rule of
        the program the unit ran. Nothing of the opponent's controllers."""
        entry = self._kept(key, which)
        record = self._repository(entry['fight']).read_turn(int(turn))
        if not record:
            raise NoSuchFight(f'that fight has no turn {turn}')
        view = replay.turn_view(record, PLAYER_SEAT, False, known=known)
        view['events'] = self._seen(record)
        fought = {held['name']: held for held in entry.get('types') or []}
        types = {unit.get('name'): unit.get('type')
                 for unit in record.get('units') or []
                 if int(unit.get('player')) == PLAYER_SEAT}
        for trace in view['traces']:
            held = fought.get(types.get(trace.get('unit')))
            if not held or 'lines' not in held:
                continue
            trace['type'] = held['name']
            trace['rules'] = self._statuses(held, trace)
        return view

    @staticmethod
    def _seen(record):
        """Everything a kept fight's turn did that could be watched: where
        every unit of both sides was placed, moved, struck, rested and fell.
        A game between players tells each seat only what its own units took
        part in; a campaign fight has one player, and the opponent's army is
        there to be studied. What the opponent's controllers thought - their
        ticks, their decisions, what they said - is not shown."""
        turn = record.get('turn')
        return [{'turn': turn, **entry}
                for entry in record.get('events') or []
                if entry.get('kind') != 'thought'
                or PLAYER_SEAT in players_in(entry.get('detail'))]

    @staticmethod
    def _statuses(held, trace):
        """What a turn did with each rule of the list a unit ran: the rule
        as a sentence, and one of the five statuses. A unit that slept
        through the turn reached none of them."""
        ran = trace.get('ran')
        if trace.get('slept') or not isinstance(ran, list):
            states = [rule_program.NOT_REACHED] * len(held['rules'])
        else:
            halted = trace.get('halted')
            states = rule_program.statuses(held['lines'], held['end'], ran,
                                           halted)
        return [{'sentence': rule_program.sentence(rule), 'status': state}
                for rule, state in zip(held['rules'], states)]

    def kept_program(self, key, which, type_name):
        """A type's program as a kept fight was fought with it: the C its
        units ran, line by line, and the rule list it was made from."""
        entry = self._kept(key, which)
        for held in entry.get('types') or []:
            if held['name'] == type_name:
                break
        else:
            raise GameError(f'there is no type of yours called {type_name}')
        player = self._repository(entry['fight']).read_player(PLAYER_SEAT)
        record = ((player or {}).get('types') or {}).get(type_name)
        if record is None:
            raise GameError(f'there is no type of yours called {type_name}')
        view = replay.program_view(record)
        view['rules'] = [{'sentence': rule_program.sentence(rule),
                          **lines}
                         for rule, lines in zip(held['rules'],
                                                held.get('lines') or [])]
        view['end'] = held.get('end')
        return view


def with_reference(campaign, key):
    """Make a campaign's army a step's reference army: every other type
    removed, the types the reference names added or changed, and the step's
    formation arranged as the reference has it. For the tests that prove a
    step can be won, and for anything else that wants to see one fought."""
    challenge = campaign.challenge(key)
    setup = reference_setup(challenge)
    wanted = {design['name'] for design in setup['types']}
    held = set()
    for design in campaign.army():
        if design['name'] in wanted:
            held.add(design['name'])
        else:
            campaign.remove_type(design['name'])
    for design in setup['types']:
        if design['name'] in held:
            campaign.change_type(design['name'], design, design['rules'])
        else:
            campaign.add_type(design, design['rules'])
    return campaign.arrange(key, setup['units'], setup['flag'])
