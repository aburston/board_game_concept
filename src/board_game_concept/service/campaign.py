"""The campaign: three chapters of fights, and an army built through them.

**Basics** is eight levels fought with units the game gives, whose rules can
be read and not changed. **Workshop** is the ladder of eight steps, fought
with an army its account designs a type at a time. **Freeplay** is eight
doctrines, open together once the last step is won. A level opens when the
one before it is won, and no other way.

A campaign is one account's, which has up to three of them, its saves, and
plays one at a time. Each is whole and apart from the others. It holds an
army - unit types, each with a rule program - a formation of that army for
each step of the ladder, and what has been won. Fighting a step makes an ordinary two-seat game on the default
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

    won         the steps won, in order. A level of Basics is won when
                `steps` counts a win of it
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
    hacker      by the key of a level of Hacker that has been opened: `types`,
                each a design with the text of its `program`, and once it has
                been arranged a `formation`. Absent until one is opened
    steps       by step key: how often fought and won, the best points,
                turns and ticks of any win, and the two kept fights. A step's
                stars are worked out from its bests and kept nowhere
    fights      how many fights have been fought, which names the next
"""

import collections
import contextlib
import copy
import functools
import io
import re
import string
import threading

from .. import campaign as content
from ..storage import deployment
from ..domain import Player, UnitType, army, placement, rule_program
from ..domain.board import HEAL_REACH, REFILL, SUPPLY
from ..domain.unit import type_cost
from ..domain.compiler import compile as compile_program
from ..domain.events import players_in
from ..domain.program import DIRECTIONS, ProgramError, cap
from ..domain.sprites import SPRITES, numbers_among_types, sprite_for
from . import commands, games, orders, replay
from .errors import (GameDataError, GameError, NoSuchGame, NotAuthorised,
                     SaveChanged)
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
# every army that is shipped is written in columns 0 to 7, which are these
# eight of the board from here on
FIRST_COLUMN = army.first_column(SIZE_X)

# the doctrine the last step is fought against; the others are the open
# fights after the ladder
LAST_OPPONENT = 'flag_hunt'
DOCTRINE = 'doctrine-'

# the four chapters, in order, and what a level of the first is keyed by
BASICS = 'basics'
WORKSHOP = 'workshop'
COMMAND = 'command'
FREEPLAY = 'freeplay'
HACKER = 'hacker'
CHAPTERS = {BASICS: 'Basics', WORKSHOP: 'Workshop', COMMAND: 'Command',
            FREEPLAY: 'Freeplay',
            HACKER: 'Hacker'}
GIVEN = 'basics-'

# the first half of Freeplay, the easiest first. Each was fought by seven
# armies - the reference armies of steps 5 to 8 and of Basics 7 and 8, and the
# stock army with its rules as cards - and by the 200 formations the last
# level of Basics is measured with. The order is by how many of the seven
# beat it, and then by the share of the sample that did:
#
#   Runners 3, 32%      Advance 2, 41%      Heavies 2, 36%
#   Lancers 1, 32%      Executioner 0, 28.5%
#   Fugitive 0, 28%     Garrison 0, 12%     Bulwark 0, 2.5%
#
# The last two send nobody for a flag, so to beat them is to find theirs.
# Screen is not among them: it plays as Advance does with two units moved
OPEN_FIGHTS = ('runners', 'advance', 'heavies', 'lancers', 'executioner',
               'fugitive', 'garrison', 'bulwark')

# how a fight ended, for the player
WON = 'won'
LOST = 'lost'
DRAWN = 'drawn'
UNDECIDED = 'undecided'

# the two fights kept whole for a step
FIRST_WIN = 'first_win'
LATEST = 'latest'
KEPT = (FIRST_WIN, LATEST)

# how many campaigns an account may have, each under a number from 1
SAVES = 3

# what a save is: a campaign is kept in it, none is, or it cannot be read
SAVED = 'kept'
EMPTY = 'empty'
UNREADABLE = 'unreadable'

# what a level of Basics may have explained while it is fought
FIRST_ATTACK = 'first attack'
HEALING = 'healing'
EXPLAINED = (FIRST_ATTACK, HEALING, 'sight')

MAX_NAME = 24

# the longest a program may be, working or not: it bounds both what a save
# holds and what checking it costs
MAX_PROGRAM = 65536

# what a type added on a level of Hacker begins with
NEW_PROGRAM = '''#include <unit.h>

int main(void) {
    hold();             /* stay where I am */
}
'''

DESIGN = ('attack', 'health', 'energy', 'compute', 'sight')

# the step from which an army is not told where its enemy's flag is but has to
# find it, on the levels of Workshop and of Hacker; every level of Command and
# Freeplay comes after it, and every level of Basics before. It is also the
# step that lets a type of the army be given more sight than it is born with
SEARCHING = 6
SIGHT = 'sight'

# what a win is scored by, and a step's three targets are set for
MEASURES = ('points', 'turns', 'ticks')

# the longest a step's one line of what it asks may be
MAX_ASKS = 60

# how many turns after the last on which something happened an undecided
# fight is still worth showing
SHOWN_AFTER = 3


class NoSuchFight(NoSuchGame):
    """There is no such step, or no such kept fight of it."""


class NoSuchSave(NoSuchGame):
    """An account has no save of this number."""


# ------------------------------------------------------------- the ladder

class Challenge:
    """Something a campaign may fight: a level of one of the chapters.
    `number` is its place in its chapter, from 1, and says nothing without
    `chapter`: ask `is_step` before taking it for a step's;
    `types` is how many types a formation for it may use, None for no limit;
    `base` is where the opponent's program files are named from; `asks` is
    one line of what it asks; `targets` is the points, turns and ticks its
    stars are earned within, None for a doctrine, which has none; `given`
    is the types a level of Basics is fought with, None where they are the
    army's; `opens_with` is the formation such a level opens with; and
    `exact` is whether its units may be neither added to nor taken from; and
    `ready` is types an account may take ready made, with a formation; and
    `begins` is the types a level of Hacker gives to start from, None for one
    that starts from those of the level before. `explains` is what is explained
    while it is fought, one of `EXPLAINED`, or None."""

    def __init__(self, key, number, name, lesson, budget, types, unlocks,
                 opponent, base, reference=None, asks='', targets=None,
                 chapter=WORKSHOP, given=None, opens_with=None, exact=False,
                 ready=None, begins=None, explains=None):
        self.key = key
        self.explains = explains
        self.begins = begins
        self.ready = ready
        self.chapter = chapter
        self.given = given
        self.opens_with = opens_with
        self.exact = exact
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

    @property
    def is_step(self):
        return self.chapter == WORKSHOP

    @property
    def in_code(self):
        """Whether its types are its own and run C a player wrote."""
        return self.chapter == HACKER

    @property
    def hides_flags(self):
        """Whether each army has to find the other's flag."""
        if self.chapter in (WORKSHOP, HACKER):
            return self.number >= SEARCHING
        return self.chapter != BASICS

    @property
    def step(self):
        """The step's number, or None for a level that is no step."""
        return self.number if self.is_step else None

    @property
    def title(self):
        """What a refusal calls it."""
        if self.chapter == BASICS:
            return f'level {self.number} of Basics'
        if self.chapter in (COMMAND, HACKER):
            return f'level {self.number} of {CHAPTERS[self.chapter]}'
        return f'step {self.number}' if self.is_step else self.name


def _opponent_of(data):
    """A step's opponent: a doctrine written in the step, or one named."""
    opponent = data['opponent']
    if isinstance(opponent, str):
        return content.read_doctrine(opponent)
    return opponent


def _called(data):
    if 'step' in data and 'level' not in data:
        return f"step {data['step']}"
    chapter = ('Hacker' if 'solution' in data
               else 'Command' if 'types' in data else 'Basics')
    return f"level {data['level']} of {chapter}"


def _targets_of(data, budget, measures=MEASURES):
    """A level's targets, refused if any is missing or the one for points is
    one that every win would meet. A level whose formations all cost the same
    has none for points."""
    targets = data.get('targets') or {}
    if set(targets) != set(measures):
        raise ValueError(f"{_called(data)} needs a target for each of "
                         f"{', '.join(measures)}")
    targets = {measure: int(targets[measure]) for measure in measures}
    if targets.get('points', 0) >= budget:
        raise ValueError(f"{_called(data)}'s target for points is not "
                         f"less than its budget")
    return targets


def _asks_of(data):
    asks = str(data.get('asks') or '')
    if not asks or len(asks) > MAX_ASKS or '\n' in asks:
        raise ValueError(f"{_called(data)} needs one line of at most "
                         f"{MAX_ASKS} characters saying what it asks")
    return asks


def _explains_of(data):
    """What a level of Basics has explained. An attack is explained between the
    only two units there are, and sight by a unit that has more of it than
    the rest."""
    explains = data.get('explains')
    if explains is None:
        return None
    if explains not in EXPLAINED:
        raise ValueError(f"{_called(data)} explains {explains!r}, which is "
                         f"none of {', '.join(EXPLAINED)}")
    if explains == SIGHT and not any(
            sight > UnitType.MIN_SIGHT and unit[0] == name
            for name, *_, sight, _program in army.CATALOGUE
            for unit in data['reference']['units']):
        raise ValueError(f"{_called(data)} explains sight, and gives "
                         f"nothing that sees far")
    if explains == FIRST_ATTACK and (data.get('budget') is not None or any(
            len(side['units']) != 1
            for side in (data['opens_with'], _opponent_of(data)))):
        raise ValueError(f"{_called(data)} explains an attack, and is not "
                         f"one unit against one")
    return explains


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


def _step_of(command_level):
    """Where a level of Command stands in the count of what is unlocked,
    which goes on from the steps."""
    return rule_program.LAST_STEP + command_level


def command_level_from(data, base=content.DOCTRINES):
    """A level of Command from its file's content: a step's, in a chapter of
    its own."""
    number = int(data['level'])
    return Challenge(
        key=f'{COMMAND}-{number}', chapter=COMMAND, number=number,
        name=str(data['name']), lesson=str(data.get('lesson') or ''),
        budget=int(data['budget']), types=int(data['types']),
        unlocks=sorted(rule_program.unlocked_by(_step_of(number))
                       - rule_program.unlocked_by(_step_of(number) - 1)),
        opponent=_opponent_of(data), base=base,
        reference=data.get('reference'), asks=_asks_of(data),
        targets=_targets_of(data, int(data['budget'])),
        ready=data.get('ready'))


# one at a time, whichever list is being read: some are read for others
_reading = threading.RLock()


def _read_once(read):
    """A list of levels read the first time it is asked for, and the same
    list ever after. Levels are told apart by which they are, so two requests
    that arrive together on a server just started must not each be given one
    of their own, as `functools.lru_cache` alone would."""
    kept = []

    @functools.wraps(read)
    def once():
        if not kept:
            with _reading:
                if not kept:
                    kept.append(read())
        return kept[0]
    return once


@_read_once
def command_levels():
    """The levels of Command the game ships, in order."""
    return tuple(command_level_from(content.read_command(number))
                 for number in content.command_numbers())


def _given_type(new):
    """A stock type as a level gives it: the catalogue's statistics, and one
    of the rule language's own doctrines for its rules."""
    for (name, symbol, attack, health, energy, compute, sight,
         _program_text) in army.CATALOGUE:
        if name == new['type']:
            break
    else:
        raise ValueError(f"there is no stock type called {new['type']}")
    rules = rule_program.doctrine(new['rules']) if new.get('rules') else []
    return {'name': name, 'symbol': symbol, 'attack': attack,
            'health': health, 'energy': energy, 'compute': compute,
            'sight': sight, 'sprite': sprite_for(name, attack, energy),
            'rules': rule_program.normalise(rules)}


def _given_formation(data, which, given):
    """One of a level's two formations, in the player's seat."""
    written = data.get(which) or {}
    units = [{'type': type_name, 'name': name, 'x': FIRST_COLUMN + int(x),
              'y': _depth_row(PLAYER_SEAT, int(depth))}
             for type_name, name, x, depth in written.get('units') or []]
    names = [unit['name'] for unit in units]
    if (written.get('flag') not in names or len(set(names)) < len(names)
            or len({(unit['x'], unit['y']) for unit in units}) < len(units)):
        raise ValueError(f"{_called(data)}'s {which} needs units of names and "
                         f"squares of their own, one carrying the flag")
    for unit in units:
        if unit['type'] not in {held['name'] for held in given}:
            raise ValueError(f"{_called(data)}'s {which} has a "
                             f"{unit['type']}, which it does not give")
    return {'units': units, 'flag': written['flag']}


def _counted(units):
    """How many units there are of each type."""
    return collections.Counter(unit['type'] for unit in units)


def basics_from(data, before=(), base=content.DOCTRINES):
    """A level of Basics from its file's content and the types the level
    before gave."""
    number = int(data['level'])
    new = _given_type(data['new'])
    if new['name'] in {held['name'] for held in before}:
        raise ValueError(f"{_called(data)} gives {new['name']}, which the "
                         f"level before gave")
    given = tuple(before) + (new,)
    costs = {held['name']: cost_of(held) for held in given}
    opens_with = _given_formation(data, 'opens_with', given)
    reference = _given_formation(data, 'reference', given)
    exact = data.get('budget') is None
    if exact and (_counted(opens_with['units'])
                  != _counted(reference['units'])):
        raise ValueError(f"{_called(data)}'s reference has other units than "
                         f"the level gives")
    spent = [sum(costs[unit['type']] for unit in formation['units'])
             for formation in (opens_with, reference)]
    budget = spent[0] if exact else int(data['budget'])
    if max(spent) > budget:
        raise ValueError(f"{_called(data)} is over its own budget")
    return Challenge(
        key=f'{GIVEN}{number}', number=number, name=str(data['name']),
        lesson=str(data.get('lesson') or ''), budget=budget,
        types=len(given), unlocks=(), opponent=_opponent_of(data), base=base,
        reference=reference, asks=_asks_of(data),
        targets=_targets_of(data, budget, tuple(
            measure for measure in MEASURES
            if not (exact and measure == 'points'))),
        chapter=BASICS, given=given, opens_with=opens_with, exact=exact,
        explains=_explains_of(data))


@_read_once
def basics():
    """The levels of Basics the game ships, in order, each giving the types
    of the one before and one more."""
    levels = []
    for number in content.basics_numbers():
        levels.append(basics_from(content.read_basics(number),
                                  levels[-1].given if levels else ()))
    return tuple(levels)


@_read_once
def ladder():
    """The steps the game ships, in order."""
    return tuple(step_from(content.read_step(number))
                 for number in content.step_numbers())


@_read_once
def doctrines():
    """The doctrines offered after the ladder, from the easiest, at the
    default budget with no limit on types."""
    offered = []
    for number, name in enumerate(OPEN_FIGHTS, 1):
        data = content.read_doctrine(name)
        offered.append(Challenge(
            key=f'{DOCTRINE}{name}', number=number, name=str(data['name']),
            chapter=FREEPLAY,
            lesson=str(data.get('doctrine') or ''),
            budget=Player.DEFAULT_BUDGET, types=None, unlocks=(),
            opponent=data, base=content.DOCTRINES,
            asks=f"Beat the {data['name']} doctrine."))
    return tuple(offered)


def harder_level_from(data, kept=None, base=content.DOCTRINES):
    """One of Freeplay's harder levels from its file's content. What it is
    `kept` under is the number of its file, which stays as it is when the
    order changes: a save holds what was won by it."""
    number = int(data['level'])
    return Challenge(
        key=f'{FREEPLAY}-{kept or number}', chapter=FREEPLAY, number=number,
        name=str(data['name']), lesson=str(data['opponent']['doctrine']),
        budget=Player.DEFAULT_BUDGET, types=None, unlocks=(),
        opponent=_opponent_of(data), base=base,
        reference=data['reference'], asks=_asks_of(data))


@_read_once
def harder_levels():
    """The second half of Freeplay, from the easiest. No reference army of a
    step beats any. Eight armies that command were fought against each from ten
    formations, and the order is by how many of the eighty fights they won,
    and then by how many of forty the same units won with a stock doctrine or
    one order to charge:

      The Sortie 72, 16      The Captain 50, 9       The Headhunters 28, 2
      The Home Guard 25, 4   The Long Watch 11, 4    The Marshal 9, 0
      The Breakout 4, 10     The Reserve 4, 3
    """
    return tuple(sorted(
        (harder_level_from(content.read_freeplay(number), number)
         for number in content.freeplay_numbers()),
        key=lambda level: level.number))


def _coded(types, base):
    """The types a level of Hacker is written with, each with its program's
    text, as a level holds them."""
    return [_held_in_code(
        dict(design, symbol=str(design['symbol'])),
        content.read_program(design['program'], base)
        if design.get('program') else '') for design in types]


def hacker_level_from(data, base=content.HACKER):
    """A level of Hacker from its file's content: the step it names, with a
    target for ticks of its own."""
    number = int(data['level'])
    step = ladder()[int(data['step']) - 1]
    ticks = int((data.get('targets') or {}).get('ticks') or 0)
    if not 0 < ticks * 2 < step.targets['ticks']:
        raise ValueError(f"level {number} of Hacker needs a target for ticks "
                         f"of less than half its step's")
    solution = data['solution']
    begins = data.get('begins')
    return Challenge(
        key=f'{HACKER}-{number}', chapter=HACKER, number=number,
        name=str(data['name']), lesson=str(data.get('lesson') or ''),
        budget=step.budget, types=step.types, unlocks=(),
        opponent=step.opponent, base=step.base, asks=_asks_of(data),
        reference=dict(solution, types=_coded(solution['types'], base)),
        targets=dict(step.targets, ticks=ticks),
        begins=None if begins is None else _coded(begins, base))


@_read_once
def hacker_levels():
    """The levels of Hacker the game ships, in order."""
    return tuple(hacker_level_from(content.read_hacker(number))
                 for number in content.hacker_numbers())


def levels():
    """Everything a campaign may fight, in order."""
    return (basics() + ladder() + command_levels() + doctrines()
            + harder_levels() + hacker_levels())


def played_in_order():
    """The levels each of which opens the next."""
    return basics() + ladder() + command_levels()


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
        for (name, symbol, attack, health, energy, compute, sight,
             program) in army.CATALOGUE:
            types[name] = {'name': name, 'symbol': symbol, 'attack': attack,
                           'health': health, 'energy': energy,
                           'compute': compute, 'sight': sight,
                           'program': program}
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
            'sight': int(design.get('sight', UnitType.MIN_SIGHT)),
            'program': _program(design, base)}
    for type_name, name, x, depth in doctrine.get('units') or []:
        units.append({'type': type_name, 'name': name, 'x': FIRST_COLUMN + int(x),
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
            sight=design['sight'],
            program=design.get('program'), sprite=design.get('sprite')))
    for unit in setup['units']:
        games.deploy_unit(session, commands.AddUnit(
            type_name=unit['type'], name=unit['name'],
            x=unit['x'], y=unit['y']))
    if setup.get('flag'):
        games.set_flag(session, commands.SetFlag(unit=setup['flag']))


def reference_setup(challenge, written=None):
    """A step's reference army as the campaign holds an army: types with
    their rules, and a formation in the player's seat. `written` is another
    army written as a reference is."""
    reference = written or challenge.reference or {}
    if challenge.given is not None:
        return dict(copy.deepcopy(reference),
                    types=copy.deepcopy(list(challenge.given)))
    types = [{'name': design['name'], 'symbol': str(design['symbol']),
              'attack': int(design['attack']), 'health': int(design['health']),
              'energy': int(design['energy']),
              'compute': int(design.get('compute', 0)),
              'sight': int(design.get('sight', UnitType.MIN_SIGHT)),
              **({'program': design['program']} if challenge.in_code
                 else {'rules': list(design.get('rules') or [])})}
             for design in reference.get('types') or []]
    units = [{'type': type_name, 'name': name, 'x': FIRST_COLUMN + int(x),
              'y': _depth_row(PLAYER_SEAT, int(depth))}
             for type_name, name, x, depth in reference.get('units') or []]
    return {'types': types, 'units': units, 'flag': reference.get('flag')}


def _first_sprite(challenge):
    """What a step is pictured by: the first type its opponent fields."""
    setup = doctrine_setup(challenge.opponent, challenge.base, OPPONENT_SEAT)
    return _sprite_of(setup['types'][0])


# ------------------------------------------------------------- an army type

def _as_fought(held):
    """A type to be read and not changed: its design, and its rules with
    their sentences, or its program where it is C a player wrote."""
    design = {**{key: held[key] for key in ('name', 'symbol') + DESIGN},
              'family': _family(held), 'sprite': _sprite_of(held)}
    if 'program' in held:
        return dict(design, program=held['program'])
    return {**design,
            'rules': copy.deepcopy(held['rules']),
            'sentences': [rule_program.sentence(rule)
                          for rule in held['rules']]}


def _entries(wanted):
    """The conditions and the actions of these ids, each with its words and
    whatever number or signal it asks for: what a card is read with."""
    def asks(entry):
        argument = entry.argument
        if argument is None:
            return None
        if argument.kind == rule_program.SIGNAL:
            return {'kind': argument.kind,
                    'choices': list(rule_program.SIGNALS)}
        if argument.kind == rule_program.ORDER:
            return {'kind': argument.kind, 'choices': [
                {'id': order.id, 'words': order.words, 'label': order.label,
                 'place': [list(each) for each in order.place]}
                for order in rule_program.ORDERS.values()
                if rule_program.order_id(order.id) in wanted]}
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
                 'asks': asks(entry), 'twin': rule_program.twin(entry),
                 'squad': entry.squad,
                 'everyone': entry.squad and kind == rule_program.ACTION}
                for entry in rule_program.EVERY
                if entry.kind == kind and entry.id in wanted]

    return {'conditions': described(rule_program.CONDITION),
            'actions': described(rule_program.ACTION)}


def _brought(challenge):
    """What a level unlocks, each with what a player calls it: its cards and
    then its orders."""
    return [{'id': entry.id, 'kind': entry.kind,
             'words': rule_program.label(entry)}
            for entry in rule_program.EVERY
            if entry.id in challenge.unlocks] + ([
        {'id': SIGHT, 'kind': 'statistic', 'words': 'sight'}]
        if challenge.step == SEARCHING else []) + [
        {'id': order.id, 'kind': rule_program.ORDER,
         'words': order.label}
        for order in rule_program.ORDERS.values()
        if rule_program.order_id(order.id) in challenge.unlocks]


def field_for(name, types, units):
    """Who stands in a formation, for the cards of one of its types that name
    them. A squad is a type whichever version of it stands here."""
    return rule_program.field_of(
        {held['name']: _family(held) for held in types}, units,
        {held['name']: held['rules'] for held in types}, name)


def squads_for(types, units):
    """The rule lists of each squad in a formation, by its name: one for
    every version of its type that stands there."""
    held = {each['name']: each for each in types}
    squads = {}
    for name in sorted({unit['type'] for unit in units}):
        squads.setdefault(_family(held[name]), []).append(
            held[name]['rules'])
    return squads


def cost_of(design):
    return type_cost(*(int(design[stat]) for stat in DESIGN))


def _flag_in(record):
    """The player's flag as a turn left it, with its supply, or None."""
    return next((flag for flag in record.get('flags') or []
                 if int(flag['player']) == PLAYER_SEAT), None)


def healing_of(before, record):
    """What a turn did, or did not do, for the player's hurt units: the flag
    that heals, one unit that is hurt and what became of it, how many are, and
    the supply. None where nobody is hurt but the unit with the flag, which
    never heals itself, or where nobody carries one. Without `before` there is
    only what the turn itself says."""
    mine = {unit['name']: unit for unit in record['units']
            if int(unit['player']) == PLAYER_SEAT and not unit['destroyed']}
    carried = _flag_in(record)
    flag = next((unit for unit in mine.values() if carried
                 and (unit['x'], unit['y']) == (carried['x'], carried['y'])),
                None)
    if flag is None:
        return None

    def told(kind):
        return [event['detail'] for event in record.get('events') or []
                if event['kind'] == kind
                and PLAYER_SEAT in players_in(event['detail'])]

    healed = {detail['unit'] for detail in told('healed')}
    hurt = [unit for unit in mine.values()
            if unit is not flag and (unit['name'] in healed
                                     or unit['health'] < unit['type_health'])]
    if not hurt:
        return None

    def away(unit):
        return max(abs(unit['x'] - flag['x']), abs(unit['y'] - flag['y']))

    near = [unit for unit in hurt if away(unit) <= HEAL_REACH]
    unit = min(hurt, key=lambda each: (each['name'] not in healed,
                                       away(each), each['name']))
    stopped = told('heal_stopped')
    why = ('healed' if healed else 'far' if not near
           else stopped[0]['reason'] if stopped else 'far')
    was = next((each['health'] for each in (before or record)['units']
                if int(each['player']) == PLAYER_SEAT
                and each['name'] == unit['name']), unit['health'])
    return {'healing': True, 'why': why, 'reach': HEAL_REACH,
            'flag': {'player': PLAYER_SEAT, 'unit': flag['name'],
                     'type': flag['type']},
            'hurt': {'player': PLAYER_SEAT, 'unit': unit['name'],
                     'type': unit['type'], 'away': away(unit),
                     'before': was, 'after': unit['health'],
                     'most': unit['type_health'],
                     'gained': int(unit['name'] in healed),
                     'blows': [int(blow['damage'])
                               for blow in _struck(record)
                               if blow['target'] == unit['name']
                               and PLAYER_SEAT in players_in(blow)]},
            'count': len(healed) or len(near),
            'supply': {'before': int((_flag_in(before or record)
                                       or carried)['supply']),
                       'after': int(carried['supply']),
                       'most': SUPPLY, 'refill': REFILL}}


def sight_of(record):
    """Who of the player's sees further than a square, and the nearest of
    the opponent's it has found from further off than that. None where nobody
    has."""
    standing = [unit for unit in record['units'] if not unit['destroyed']]
    found = [
        (away, unit['name'], other['name'], unit, other)
        for unit in standing if int(unit['player']) == PLAYER_SEAT
        for other in standing if int(other['player']) != PLAYER_SEAT
        for away in [max(abs(unit['x'] - other['x']),
                         abs(unit['y'] - other['y']))]
        if UnitType.MIN_SIGHT < away <= int(unit.get('type_sight') or UnitType.MIN_SIGHT)]
    if not found:
        return None
    away, _name, _other, unit, other = min(found, key=lambda each: each[:3])
    return {'sight': int(unit['type_sight']), 'away': away,
            'usual': UnitType.MIN_SIGHT,
            'seer': {'player': PLAYER_SEAT, 'unit': unit['name'],
                     'type': unit['type']},
            'seen': {'player': OPPONENT_SEAT, 'unit': other['name'],
                     'type': other['type']}}


def _struck(record):
    """The blows of a turn, in no order that means anything."""
    return [event['detail'] for event in record.get('events') or []
            if event.get('kind') == 'attacked']


def account_of(before, record):
    """What the turn of an attack did to the compute and energy of the
    player's only unit and to the health of both, from the records of the turn
    before and of the turn itself: each value as it was, all that was added
    and taken, and as it is. Of the opponent's unit nothing is told but its
    type, its attack and its health."""
    was, now = ({unit['player']: unit for unit in each['units']}
                for each in (before, record))
    mine = now[PLAYER_SEAT]
    held = was[PLAYER_SEAT]
    blows = _struck(record)

    def told(kind):
        return [event['detail'] for event in record['events']
                if event['kind'] == kind
                and event['detail'].get('unit') == mine['name']
                and PLAYER_SEAT in players_in(event['detail'])]

    thought = (told('thought') or [{}])[0]
    limit = cap(mine['type_compute'])
    fare = UnitType(mine['type'], mine['symbol'], mine['type_attack'],
                    mine['type_health'], mine['type_energy'],
                    mine['type_compute']).move_cost
    ordered = thought.get('order') in DIRECTIONS.values()
    stepped = ordered and not told('refused')
    struck = any(blow['unit'] == mine['name'] for blow in blows)
    charged = int(thought.get('energy') or 0)
    left = (held['energy'] - charged - (fare if stepped else 0)
            - (mine['attack'] if struck else 0))

    def health(seat):
        unit = now[seat]
        return {'player': seat, 'unit': unit['name'], 'type': unit['type'],
                'before': was[seat]['health'], 'after': unit['health'],
                'most': unit['type_health'],
                'blows': [{'type': other['type'], 'damage': blow['damage']}
                          for blow in blows if blow['target'] == unit['name']
                          for other in now.values()
                          if other['name'] == blow['unit']]}

    return {
        'compute': {'compute': mine['type_compute'],
                    'before': int(held.get('meter') or 0),
                    'ticks': int(thought.get('ticks') or 0),
                    'cap': limit, 'charged': charged,
                    'after': int(mine.get('meter') or 0)},
        'energy': {'before': held['energy'], 'thinking': charged,
                   'step': {'fare': fare, 'ordered': ordered,
                            'paid': stepped},
                   'strike': {'cost': mine['attack'], 'paid': struck},
                   'left': left, 'rest': mine['energy'] - left,
                   'rest_most': UnitType.REST_GAIN,
                   'after': mine['energy'], 'most': mine['type_energy']},
        'health': [health(PLAYER_SEAT), health(OPPONENT_SEAT)],
    }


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


def _army_formations(document):
    """The kept formations of the army's own units, by step key. Those of
    Basics are of units the game gives, though a type may share a name."""
    return {key: formation
            for key, formation in document['formations'].items()
            if not key.startswith(GIVEN)}


def _uses(document, name):
    """The steps that use this version: whose kept formation holds a unit of
    it, or that it was made on. A step merely proposed uses nothing."""
    return ({key for key, formation in _army_formations(document).items()
             if any(unit['type'] == name for unit in formation['units'])}
            | {key for key, swaps in (document.get('swaps') or {}).items()
               if name in swaps.values()})


def _family_uses(document, family):
    return set().union(*(_uses(document, held['name'])
                         for held in _versions(document, family)))


def _change_names(document, names):
    """Call versions by other names wherever a formation, a swap or another
    version names them: `names` maps the old to the new."""
    for formation in _army_formations(document).values():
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


def _change_squads(document, old, new):
    """Call a type by another name on every card that names it as a
    squad."""
    for held in document['types']:
        held['rules'] = rule_program.about_squads(held['rules'], {old: new})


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
                **{stat: int(given[stat]) for stat in DESIGN[:-1]},
                SIGHT: int(given.get(SIGHT, UnitType.MIN_SIGHT))}
    except KeyError as missing:
        raise GameError(f'a type needs {missing.args[0]}') from missing
    except (TypeError, ValueError) as error:
        raise GameError('attack, health, energy, compute and sight must be '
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
    the campaign has unlocked, and so is its sight. A type with compute carries a rule program,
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
    if (design[SIGHT] > UnitType.MIN_SIGHT and unlocked is not None
            and SIGHT not in unlocked):
        raise GameError(
            f'a type sees {UnitType.MIN_SIGHT} square until '
            f'{rule_program.unlocked_at(SEARCHING)} brings sight')
    source = None
    try:
        if design['compute'] > 0:
            checked = rule_program.normalise(rules, unlocked)
            source = rule_program.generate(design, checked).source
            rules = checked
        UnitType(design['name'], design['symbol'], design['attack'],
                 design['health'], design['energy'], design['compute'],
                 source, sight=design[SIGHT])
    except rule_program.RuleError as error:
        raise GameError(str(error)) from error
    except ProgramError as error:         # pragma: no cover - generator bug
        raise GameError(f'the program is refused at {error}') from error
    except AssertionError as error:
        raise GameError(f'error adding unit type: {error}') from error
    return dict(design, sprite=sprite,
                rules=[copy.deepcopy(rule) for rule in rules])


def _checked_text(program):
    """The text of a program as it is kept, which need not compile."""
    if not isinstance(program, str):
        raise GameError('a program is text')
    if len(program) > MAX_PROGRAM:
        raise GameError(f'a program may be {MAX_PROGRAM:,} characters long, '
                        f'and this is {len(program):,}')
    try:
        program.encode('utf-8')
    except UnicodeEncodeError as error:
        raise GameError('a program is text') from error
    return program


def _held_in_code(design, program):
    """A type as a level of Hacker holds it, its design held to what any
    type's is and its program kept as it was written."""
    held = checked_type(design, [], None)
    del held['rules']
    return dict(held, program=_checked_text(program))


@functools.lru_cache(maxsize=256)
def _compiler_refuses(program):
    """What the compiler says of a program it refuses, or None."""
    try:
        compile_program(program)
    except ProgramError as error:
        return str(error)
    return None


def priced(design, rules, unlocked=None, field=rule_program.NOBODY):
    """What a rule list would cost a type: each rule's sentence and price,
    the most a turn can cost, and the cap the type's compute buys. `field` is
    who stands in the formation it is for."""
    design = _design(dict(design, name=design.get('name') or 'type',
                          symbol=design.get('symbol') or '?'))
    try:
        checked = rule_program.normalise(list(rules or []), unlocked)
        return rule_program.price(design, checked, field)
    except rule_program.RuleError as error:
        raise GameError(str(error)) from error


# -------------------------------------------------------------- a campaign

def _fresh():
    return {'version': 1, 'won': [], 'types': [], 'formations': {},
            'steps': {}, 'fights': 0}


def _with_sight(document):
    """A document with a sight for every type it holds: one kept from before
    types had any sees what every unit did."""
    if document is not None:
        for held in (document.get('types') or []) + [
                each for level in (document.get('hacker') or {}).values()
                for each in level.get('types') or []] + [
                each for level in (document.get('steps') or {}).values()
                for which in KEPT
                for each in (level.get(which) or {}).get('types') or []]:
            held.setdefault(SIGHT, UnitType.MIN_SIGHT)
    return document


def for_account(store, account, backend=None, save=None):
    """The campaign this account is playing, or a refusal: the observer is
    shared between people and has none. Where `save` is given it is the id of
    the save that is meant, and every request is refused if another is being
    played."""
    if account.is_observer():
        raise NotAuthorised('the observer has no campaign')
    return Campaign(store, account.account_id, backend=backend, save=save)


class Campaign:
    """The campaign an account is playing, read and changed through its store.

    Which of its saves that is, is looked up each time the document is read,
    inside the hold: `store` is of the account, and `_played` of the save that
    was being played when the document in hand was read.

    Every method that changes the campaign holds it for the whole of the
    change, reading inside the hold, so two requests changing one campaign
    are applied one after the other.
    """

    def __init__(self, store, account_id, backend=None, save=None):
        self.store = store
        self.account_id = account_id
        self.save = save
        self._number = 1
        self._hardcore = False
        self._played = store
        self.backend = backend or store.backend

    # --- the document

    def _find(self):
        """Find the save being played, and answer its document or None."""
        index = self.store.read_index(self.account_id)
        playing = index['saves'][str(index['playing'])]
        if self.save is not None and self.save != playing:
            raise SaveChanged('another save is being played now')
        self._number = index['playing']
        self._hardcore = self._is_hardcore(index, playing)
        self._played = self.store.at(playing)
        return _with_sight(self._played.read(self.account_id))

    def _load(self):
        document = self._find()
        if document is None:
            document = _fresh()
        return document

    def read(self):
        """The campaign's document, begun if this is the first asking."""
        with self.store.held(self.account_id):
            document = self._find()
            if document is None:
                document = _fresh()
                self._played.write(self.account_id, document)
            return document

    @contextlib.contextmanager
    def _changing(self):
        """The document, held; written back when the change is made and left
        as it was when the change is refused."""
        with self.store.held(self.account_id):
            document = self._load()
            yield document
            self._played.write(self.account_id, document)

    # --- the saves

    def saves(self):
        """The account's saves, each with whether it is empty and whether it
        is the one being played, how far it has got and the stars it has.
        Nothing is begun or changed by asking."""
        with self.store.held(self.account_id):
            return self._saves(self.store.read_index(self.account_id))

    def _saves(self, index):
        told = [{'number': number, 'playing': number == index['playing'],
                 **self._told_of(index['saves'].get(str(number)))}
                for number in range(1, SAVES + 1)]
        # an empty one is neither until it is begun
        return [save if save['state'] == EMPTY else dict(
            save, hardcore=self._is_hardcore(index, save['id']))
                for save in told]

    @staticmethod
    def _is_hardcore(index, save):
        """Whether the save with this id is hardcore. The index says, so that
        one write begins a save and says what it is."""
        return save in (index.get('hardcore') or [])

    @staticmethod
    def _set_hardcore(index, save, hardcore):
        kept = [each for each in index.get('hardcore') or [] if each != save]
        index['hardcore'] = kept + [save] if hardcore else kept

    def _told_of(self, save):
        """What is told of the save with this id, or of none."""
        if save is None:
            return {'state': EMPTY}
        try:
            document = self.store.at(save).read(self.account_id)
            if document is None:
                return {'state': EMPTY}
            return {'state': SAVED, 'id': save, **self._progress(document)}
        except (GameDataError, ArithmeticError, AttributeError, LookupError,
                TypeError, ValueError):
            # whatever is wrong with it, the others are still to be played
            # and this one to be cleared
            return {'state': UNREADABLE, 'id': save}

    def _progress(self, document):
        """How far a campaign has got, and its stars out of those there are,
        by chapter and in all."""
        chapters = [{'key': key, 'name': name, 'won': 0, 'levels': 0,
                     'stars': 0, 'of': 0} for key, name in CHAPTERS.items()]
        by_key = {chapter['key']: chapter for chapter in chapters}
        for level in levels():
            chapter = by_key[level.chapter]
            chapter['levels'] += 1
            chapter['of'] += len(level.targets or ())
            chapter['won'] += self._is_won(document, level)
            chapter['stars'] += len(self._tally(document, level.key)['stars'])
        arrive = self._arrive(document)
        reached = {'chapter': CHAPTERS[FREEPLAY], 'level': None, 'key': None}
        if arrive is not None:
            level = self.challenge(arrive)
            reached = {'chapter': CHAPTERS[level.chapter],
                       'level': level.number, 'key': arrive}
        return {'reached': reached, 'chapters': chapters,
                **{total: sum(chapter[total] for chapter in chapters)
                   for total in ('won', 'levels', 'stars', 'of')}}

    @staticmethod
    def _numbered(number):
        if number not in range(1, SAVES + 1):
            raise NoSuchSave(f'there is no save {number}: they are numbered '
                             f'1 to {SAVES}')
        return str(number)

    @staticmethod
    def _begin(index, slot):
        """Give a save's number to a campaign nobody has played."""
        index['saves'][slot] = index['next']
        index['next'] += 1

    def play(self, number, hardcore=None):
        """Play this save from now on, begun if it is empty: as a hardcore
        one if `hardcore` says so. What a save already begun is cannot be
        changed, and asking for it to be the other is refused."""
        slot = self._numbered(number)
        with self.store.held(self.account_id):
            index = self.store.read_index(self.account_id)
            before = copy.deepcopy(index)
            if slot not in index['saves']:
                self._begin(index, slot)
            save = index['saves'][slot]
            store = self.store.at(save)
            empty = self._told_of(save)['state'] == EMPTY
            index['playing'] = number
            if empty:
                if bool(hardcore) != self._is_hardcore(index, save):
                    self._set_hardcore(index, save, bool(hardcore))
            elif hardcore not in (None, self._is_hardcore(index, save)):
                raise GameError(f'save {number} is already begun, and what it '
                                f'is cannot be changed')
            if index != before:
                self.store.write_index(self.account_id, index)
            if empty:
                store.write(self.account_id, _fresh())
            self.store.sweep(self.account_id)
            return self._saves(index)

    def clear(self, number, save=None):
        """Empty this save, for good. Where `save` is given it is the id the
        caller saw in it, and nothing is cleared if another is there now.

        It is cleared by the one write of the index, which names it no more;
        what it held is deleted after that. The save being played has to have
        a campaign to be played, and is given one nobody has begun, hardcore
        if this one was."""
        slot = self._numbered(number)
        with self.store.held(self.account_id):
            index = self.store.read_index(self.account_id)
            held = index['saves'].get(slot)
            if save is not None and save != held:
                raise SaveChanged('that save has changed since it was read')
            if held is not None:
                hardcore = self._is_hardcore(index, held)
                del index['saves'][slot]
                if hardcore:
                    self._set_hardcore(index, held, False)
                if number == index['playing']:
                    self._begin(index, slot)
                    if hardcore:
                        self._set_hardcore(index, index['saves'][slot], True)
                self.store.write_index(self.account_id, index)
                self.store.sweep(self.account_id)
            return self._saves(index)

    # --- what is open

    @staticmethod
    def _won(document):
        return sorted(int(step) for step in document.get('won') or [])

    @staticmethod
    def _wins(document, key):
        kept = (document.get('steps') or {}).get(key) or {}
        return int(kept.get('won') or 0)

    def _in_workshop(self, document):
        """Whether Workshop is open: once the last of Basics is won."""
        return self._wins(document, basics()[-1].key) > 0

    def _furthest(self, document):
        """The furthest step this campaign may fight, or 0 for none."""
        if not self._in_workshop(document):
            return 0
        won = set(self._won(document))
        furthest = 1
        for step in ladder():
            if step.number in won and step.number < last_step():
                furthest = step.number + 1
        return furthest

    def _finished(self, document):
        """Whether the last step is won, which opens Command and the first
        half of Freeplay."""
        return (self._in_workshop(document)
                and last_step() in self._won(document))

    def _furthest_command(self, document):
        """The furthest level of Command this campaign may fight, or 0."""
        return max((level.number for level in command_levels()
                    if self._is_open(document, level)), default=0)

    def _is_open(self, document, challenge):
        if challenge.chapter in (BASICS, HACKER):
            before = self._opened_by(challenge)
            return before is None or self._wins(document, before.key) > 0
        if challenge.is_step:
            return challenge.number <= self._furthest(document)
        before = self._opened_by(challenge)
        return (self._finished(document)
                and (before.is_step or self._wins(document, before.key) > 0))

    @staticmethod
    def _opened_by(challenge):
        """The level whose win opens this one, or None for the first."""
        if challenge.chapter == FREEPLAY:
            return (ladder() if challenge in doctrines()
                    else command_levels())[-1]
        ordered = hacker_levels() if challenge.in_code else levels()
        before = ordered.index(challenge) - 1
        return ordered[before] if before >= 0 else None

    def _is_won(self, document, challenge):
        if challenge.is_step:
            return (self._is_open(document, challenge)
                    and challenge.number in self._won(document))
        return self._wins(document, challenge.key) > 0

    def _state(self, document, challenge):
        """A level's state, and what opens it where it is not open."""
        if not self._is_open(document, challenge):
            opener = self._opened_by(challenge)
            if challenge.is_step and not self._in_workshop(document):
                opener = basics()[-1]
            return {'state': 'not yet open', 'opened_by': {
                'key': opener.key, 'chapter': CHAPTERS[opener.chapter],
                'level': opener.number}}
        return {'state': 'won' if self._is_won(document, challenge)
                else 'open'}

    def _arrive(self, document):
        """The key of the furthest level open before Freeplay, which is where
        a player is sent; or None once the last of Command is won."""
        if self._is_won(document, command_levels()[-1]):
            return None
        return [level.key for level in played_in_order()
                if self._is_open(document, level)][-1]

    def unlocked(self, document=None):
        """The vocabulary this campaign may use: what the levels it may fight
        unlock, which is everything the levels before them did too."""
        document = self._load() if document is None else document
        commanding = self._furthest_command(document)
        furthest = self._furthest(document)
        return (rule_program.unlocked_by(
            _step_of(commanding) if commanding else furthest)
            | ({SIGHT} if furthest >= SEARCHING else set()))

    def room(self, document):
        """How many types the army may hold, or None for no limit."""
        if self._finished(document):
            return None
        if not self._in_workshop(document):
            return 0
        return ladder()[self._furthest(document) - 1].types

    @staticmethod
    def _holds(document):
        """How many types the army holds: the versions of one are one, and
        one kept only for the steps that use it is none."""
        return len({_family(held) for held in document['types']
                    if not held.get('removed')})

    def challenge(self, key, document=None):
        """A level of any chapter by its key, or a refusal."""
        key = str(key)
        for candidate in levels():
            if candidate.key == key:
                return candidate
        raise NoSuchFight(f'there is no step {key}')

    def _open_challenge(self, document, key):
        challenge = self.challenge(key)
        if self._is_open(document, challenge):
            return challenge
        if challenge in doctrines():
            raise GameError(
                f'{challenge.name} is offered once step {last_step()} is '
                f'won')
        opener = self.challenge(
            self._state(document, challenge)['opened_by']['key'])
        raise GameError(
            f'{challenge.title} is not open: {opener.title} must be won '
            f'first')

    def _army_step(self, document, key):
        """An open level that is fought with the army, or a refusal: the
        units of Basics are the game's, and are not changed."""
        challenge = self._open_challenge(document, key)
        if challenge.given is not None:
            raise GameError(f'the types of {challenge.title} are given, and '
                            f'cannot be changed')
        if challenge.in_code:
            raise GameError(f'{challenge.title} is not fought with the army, '
                            f'but with types of its own')
        return challenge

    # --- the overview

    def overview(self):
        """The campaign as its account reads it: every level with whether it
        is won, open or not yet open and what has been scored on it, what is
        unlocked, and how many types the army holds and may hold."""
        document = self.read()
        entries = {chapter: [] for chapter in CHAPTERS}
        for level in levels():
            entry = {'key': level.key, 'level': level.number,
                     'name': level.name, 'lesson': level.lesson,
                     'measures': list(level.targets or ()),
                     **self._state(document, level)}
            if level.is_step:
                entry['step'] = level.number
            if self._is_open(document, level):
                if not self._hardcore:
                    entry['sprite'] = _first_sprite(level)
                entry.update(budget=level.budget, types=level.types,
                             unlocks=list(level.unlocks),
                             **self._tally(document, level.key))
            entries[level.chapter].append(entry)
        chapters = []
        for chapter, name in CHAPTERS.items():
            first = entries[chapter][0]
            chapters.append({'key': chapter, 'name': name,
                             'open': first['state'] != 'not yet open',
                             'opened_by': first.get('opened_by'),
                             'levels': entries[chapter]})
        room = self.room(document)
        return {
            'save': {'number': self._number, 'id': self._played.save},
            'hardcore': self._hardcore,
            'chapters': chapters,
            'arrive': self._arrive(document),
            'basics': entries[BASICS],
            'steps': entries[WORKSHOP],
            'doctrines': (entries[FREEPLAY][:len(OPEN_FIGHTS)]
                          if self._finished(document) else []),
            'furthest': self._furthest(document),
            'finished': self._finished(document),
            'unlocked': [entry.id for entry in rule_program.EVERY
                         if entry.id in self.unlocked(document)],
            'most_sight': self._most_sight(document),
            'types': self._holds(document),
            'room': room,
            'next_room': self._next_room(document),
        }

    def _most_sight(self, document):
        """The most sight a type of the army may be given yet."""
        return (UnitType.MAX_SIGHT if SIGHT in self.unlocked(document)
                else UnitType.MIN_SIGHT)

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
        level of Freeplay has no targets and so no stars."""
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

    def _standing(self, document, types, key=None):
        """The units a type's cards are priced and checked among: those in
        the formation of the level named, or one of every type of the army
        where none is."""
        if key is None:
            units = [{'type': held['name'], 'name': f'{held["name"]}1'}
                     for held in types]
        else:
            units = self._formation(
                document, self._open_challenge(document, key))['units']
        held = {each['name'] for each in types}
        return [unit for unit in units if unit['type'] in held]

    def _field(self, document, name, key=None):
        """Who stands with a type of the army, for what its cards cost."""
        return field_for(name, document['types'], self._standing(
            document, document['types'], key))

    def check_rules(self, design, rules, key=None):
        """What a rule list would cost a type in the formation of the level
        named, and which of its rules cannot work. A type of the army is known
        by its name, and its cards are taken for the ones given here."""
        document = self.read()
        unlocked = self.unlocked(document)
        name = str(design.get('name') or 'type')
        try:
            checked = rule_program.normalise(list(rules or []), unlocked)
        except rule_program.RuleError as error:
            raise GameError(str(error)) from error
        types = [held for held in document['types'] if held['name'] != name]
        was = next((held for held in document['types']
                    if held['name'] == name), {'name': name})
        types.append(dict(was, rules=checked))
        units = self._standing(document, types, key)
        return dict(
            priced(design, checked, unlocked, field_for(name, types, units)),
            warnings=rule_program.warnings(checked, squads_for(types, units)))

    def army_view(self, key=None):
        """The army as its account designs it, priced for the formation of
        the level named: every type with what it
        costs, the steps that use it, which version it is and of what, and
        what its rule program costs, with a warning of each rule that cannot
        work; how many types the army may hold; and
        the step that makes room for another when it is full. No C and no
        machine word: those are asked for by name."""
        document = self.read()
        units = self._standing(document, document['types'], key)
        squads = squads_for(document['types'], units)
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
                dict(rule_program.price(held, held['rules'], field_for(
                    held['name'], document['types'], units)),
                     warnings=rule_program.warnings(held['rules'], squads))
                if int(held['compute']) > 0 else None)
            types.append(described)
        return {'types': types, 'room': self.room(document),
                'next_room': self._next_room(document),
                'most_sight': self._most_sight(document)}

    def vocabulary(self):
        """What a rule may be built from in this campaign: the conditions
        and actions it has unlocked, each with its words and whatever number
        or signal it asks for, and the stock doctrines whose every entry is
        unlocked, as rule lists to start from."""
        document = self.read()
        unlocked = self.unlocked(document)

        return {
            **_entries(unlocked),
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
            if not self._in_workshop(document):
                raise GameError(
                    f'an army is begun in Workshop, which winning '
                    f'{basics()[-1].title} opens')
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

    @staticmethod
    def _offers_ready(document):
        """Whether a headquarters is still to be had ready made: until the
        army has a type that gives an order."""
        return not any(rule['do']['id'] == 'order'
                       for held in document['types']
                       if not held.get('removed') for rule in held['rules'])

    @staticmethod
    def _ready_types(document, challenge):
        """The types a level offers ready made, by names and symbols the army
        has not taken, and what each was called."""
        made, called = [], {}
        for design in reference_setup(challenge, challenge.ready)['types']:
            named = design['name']
            others = document['types'] + made
            design['sprite'] = _sprite_of(design)
            taken = _names_taken({'types': others})
            number = 2
            while design['name'] in taken:
                design['name'] = f'{named}{number}'
                number += 1
            if design['symbol'] in {held['symbol'] for held in others}:
                design['symbol'] = _symbol_for(design['name'], others)
            called[named] = design['name']
            made.append(design)
        for design in made:
            design['rules'] = rule_program.normalise(
                rule_program.about_squads(design['rules'], called))
        return made, called

    def take_ready(self, key):
        """Add the types a level offers ready made to the army, and arrange
        its formation with them."""
        with self._changing() as document:
            challenge = self._army_step(document, key)
            if not challenge.ready:
                raise GameError(f'{challenge.title} offers no types')
            if not self._offers_ready(document):
                raise GameError('the army already has a type that gives '
                                'orders')
            made, called = self._ready_types(document, challenge)
            unlocked = self.unlocked(document)
            document['types'] += [checked_type(held, held['rules'], unlocked)
                                  for held in made]
            setup = reference_setup(challenge, challenge.ready)
            (document.get('swaps') or {}).pop(challenge.key, None)
            document['formations'][challenge.key] = {
                'units': [dict(unit, type=called[unit['type']])
                          for unit in setup['units']],
                'flag': setup['flag']}
            return [dict(held, cost=cost_of(held)) for held in made]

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
            if step is not None:
                step = self._army_step(document, step).key
            held = self._type(document, name)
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
        if names:
            _change_squads(document, family, changed['name'])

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
            if step is not None:
                step = self._army_step(document, step).key
            family = _family(self._type(document, name))
            versions = {held['name'] for held in _versions(document, family)}
            left = []
            for key, formation in _army_formations(document).items():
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
        return sorted(key for key, formation
                      in _army_formations(document).items()
                      if any(unit['type'] == name
                             for unit in formation['units']))

    def program(self, name, key=None):
        """A type's rule list as the C its units would run in the formation
        of the level named, priced as any listing is, with the lines each
        rule stands on."""
        document = self.read()
        held = self._type(document, name)
        if int(held['compute']) <= 0:
            raise GameError(
                f'{name} has compute 0, so it has no controller and no '
                f'program')
        generated = rule_program.generate(
            held, held['rules'], self._field(document, name, key=key))
        view = replay.program_view(dict(held, program=generated.source))
        view['rules'] = generated.lines
        view['end'] = generated.end
        return view

    # --- the types of a level of Hacker

    def _begun(self, document, challenge):
        """What this save keeps of a level of Hacker. One not opened before
        is begun with copies of the types the level before it now holds, or
        with those the first is given."""
        kept = document.setdefault('hacker', {})
        if challenge.key not in kept:
            types = challenge.begins
            if types is None:
                types = self._types_for(document, self._opened_by(challenge))
            kept[challenge.key] = {'types': copy.deepcopy(types)}
        return kept[challenge.key]

    @contextlib.contextmanager
    def _opening(self, key):
        """The document and an open level of it, to be read: written back
        only where reading it is what begins it."""
        with self.store.held(self.account_id):
            document = self._load()
            challenge = self._open_challenge(document, key)
            begins = (challenge.in_code and challenge.key
                      not in (document.get('hacker') or {}))
            yield document, challenge
            if begins:
                self._begun(document, challenge)
                self._played.write(self.account_id, document)

    def _in_code(self, document, key):
        """An open level of Hacker, or a refusal: any other's types are the
        army's or the game's."""
        challenge = self._open_challenge(document, key)
        if not challenge.in_code:
            raise GameError(f'{challenge.title} has no types of its own')
        return challenge

    def _own_type(self, document, challenge, name):
        for held in self._types_for(document, challenge):
            if held['name'] == name:
                return held
        raise GameError(f'{challenge.title} has no type called {name}')

    @staticmethod
    def _told(held):
        """A type of a level of Hacker as its account reads it."""
        return dict(held, cost=cost_of(held))

    def own_types(self, key):
        """The types a level of Hacker holds with their programs, how many it
        may, and the types of the army that can be brought in."""
        with self._opening(key) as (document, challenge):
            challenge = self._in_code(document, key)
            return {
                'types': [self._told(held) for held
                          in self._types_for(document, challenge)],
                'room': challenge.types,
                'most': MAX_PROGRAM,
                'workshop': [
                    {'name': held['name'], 'sprite': _sprite_of(held),
                     'cost': cost_of(held)}
                    for held in document['types'] if not held.get('removed')]}

    def _add_own(self, document, challenge, design, program):
        types = self._types_for(document, challenge)
        if len(types) >= challenge.types:
            raise GameError(
                f'{challenge.title} allows {challenge.types} '
                f"type{'' if challenge.types == 1 else 's'}, and holds as "
                f'many')
        if design.get('symbol') is None:
            design['symbol'] = _symbol_for(str(design['name']) or '?', types)
        if design['name'] in _names_taken({'types': types}):
            raise GameError(
                f"{challenge.title} already has a type called "
                f"{design['name']}")
        types.append(_held_in_code(design, program))
        return self._told(types[-1])

    def add_own_type(self, key, design, program=None):
        """Add a type to a level of Hacker, if it has room. A name or a
        symbol left out is given, and so is a program."""
        with self._changing() as document:
            challenge = self._in_code(document, key)
            design = dict(design)
            if design.get('sprite') is not None:
                _checked_sprite(design['sprite'])
            if design.get('name') is None:
                stats = _design(dict(design, name='', symbol=''))
                design['name'] = _name_for(
                    design.get('sprite') or _sprite_of(stats),
                    self._types_for(document, challenge))
            design['name'] = str(design['name'])
            return self._add_own(document, challenge, design,
                                 NEW_PROGRAM if program is None else program)

    def bring_in(self, key, name):
        """Add a copy of a type of the army to a level of Hacker, with the C
        its cards become as its program."""
        with self._changing() as document:
            challenge = self._in_code(document, key)
            held = self._type(document, name)
            if held.get('removed'):
                raise GameError(f'the army has no type called {name}')
            program = ''
            if int(held['compute']) > 0:
                program = rule_program.generate(
                    held, held['rules'], self._field(document, name)).source
            types = self._types_for(document, challenge)
            design = {stat: held[stat] for stat in DESIGN}
            design.update(name=name, sprite=_sprite_of(held))
            number = 2
            while design['name'] in _names_taken({'types': types}):
                design['name'] = f'{name}{number}'
                number += 1
            if held['symbol'] not in {each['symbol'] for each in types}:
                design['symbol'] = held['symbol']
            return self._add_own(document, challenge, design, program)

    def change_own_type(self, key, name, design=None, program=None):
        """Change a type of a level of Hacker, on that level alone. What is
        not named is left as it was. A program is kept as it is written,
        whether or not it compiles."""
        with self._changing() as document:
            challenge = self._in_code(document, key)
            held = self._own_type(document, challenge, name)
            wanted = dict(held, sprite=_sprite_of(held))
            for part in ('name', 'symbol', 'sprite') + DESIGN:
                if (design or {}).get(part) is not None:
                    wanted[part] = design[part]
            changed = _held_in_code(
                wanted, held['program'] if program is None else program)
            if changed['name'] != name:
                types = self._types_for(document, challenge)
                if changed['name'] in _names_taken({'types': types}):
                    raise GameError(
                        f"{challenge.title} already has a type called "
                        f"{changed['name']}")
                # its units keep the names they have, arranged or proposed
                formation = self._formation(document, challenge)
                for unit in formation['units']:
                    if unit['type'] == name:
                        unit['type'] = changed['name']
                self._begun(document, challenge)['formation'] = formation
            held.clear()
            held.update(changed)
            return self._told(held)

    def remove_own_type(self, key, name):
        """Take a type out of a level of Hacker, and its units with it."""
        with self._changing() as document:
            challenge = self._in_code(document, key)
            held = self._own_type(document, challenge, name)
            formation = self._formation(document, challenge)
            gone = {unit['name'] for unit in formation['units']
                    if unit['type'] == name}
            formation['units'] = [unit for unit in formation['units']
                                  if unit['name'] not in gone]
            if formation.get('flag') in gone:
                formation['flag'] = None
            kept = self._begun(document, challenge)
            kept['formation'] = formation
            kept['types'].remove(held)

    # --- formations

    @staticmethod
    def _unit_name(held, units):
        stem = _stem(held, units)
        taken = {unit['name'] for unit in units}
        number = 1
        while f'{stem}{number}' in taken:
            number += 1
        return f'{stem}{number}'

    def _types_for(self, document, challenge):
        """The types a level is fought with: those it gives, its own, or the
        army's."""
        if challenge.in_code:
            return self._begun(document, challenge)['types']
        return (document['types'] if challenge.given is None
                else challenge.given)

    def _arranged(self, document, challenge):
        """Where a level's formation is kept once it is arranged, and by what
        key."""
        if challenge.in_code:
            return self._begun(document, challenge), 'formation'
        return document['formations'], challenge.key

    def _cost(self, document, challenge, units):
        costs = {held['name']: cost_of(held)
                 for held in self._types_for(document, challenge)}
        return sum(costs.get(unit['type'], 0) for unit in units)

    @staticmethod
    def _fill_squares():
        """The squares of the default array's ranks in the player's
        seat: the array's own columns first and then the flanks, and in
        either the front rank first, each rank from the middle columns
        outward."""
        columns = sorted(range(SIZE_X),
                         key=lambda x: (abs(2 * x - (SIZE_X - 1)), x))
        depths = sorted({depth for depth, _x, _type, _name in army.ARRAY},
                        reverse=True)
        written = {x for _depth, x, _type, _name in army.ARRAY}
        return [(x, _depth_row(PLAYER_SEAT, depth))
                for middle in (True, False) for depth in depths
                for x in columns if (x - FIRST_COLUMN in written) == middle]

    @staticmethod
    def _flag_square():
        """The square the default array's flag carrier stands on."""
        for depth, x, _type, name in army.ARRAY:
            if name == army.FLAG_UNIT:
                return FIRST_COLUMN + x, _depth_row(PLAYER_SEAT, depth)
        raise AssertionError('the default array has no flag carrier')

    def _proposal(self, document, challenge):
        """A formation for a step its account has not arranged.

        The formation of the step before, in the versions this step has been
        given, then units of the type most recently added on the free
        squares of the default array's ranks
        for as long as the step's budget pays for another. The first step's
        is one unit on the default array's flag square, carrying the flag.
        Never over the step's budget or its types. A level of Basics is
        proposed as it opens.
        """
        if challenge.given is not None:
            return copy.deepcopy(challenge.opens_with)
        # one that is kept only for the steps that use it is not proposed
        offered = [held for held in self._types_for(document, challenge)
                   if not held.get('removed')]
        types = {held['name']: held for held in offered}
        if not types:
            return {'units': [], 'flag': None}
        swaps = (document.get('swaps') or {}).get(challenge.key) or {}
        if challenge.number == 1 and (challenge.is_step or challenge.in_code):
            x, y = self._flag_square()
            first = offered[0]
            first = types.get(swaps.get(first['name']), first)
            if cost_of(first) > challenge.budget:
                return {'units': [], 'flag': None}
            name = self._unit_name(first, ())
            return {'units': [{'type': first['name'], 'name': name,
                               'x': x, 'y': y}], 'flag': name}
        before = self._formation(document, self._opened_by(challenge))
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
        place, key = self._arranged(document, challenge)
        kept = place.get(key)
        if kept is not None:
            return copy.deepcopy(kept)
        return self._proposal(document, challenge)

    def _described(self, document, challenge, formation, arranged):
        types = {held['name']: held
                 for held in self._types_for(document, challenge)}
        used = sorted({unit['type'] for unit in formation['units']})
        numbers = numbers_among_types(
            (PLAYER_SEAT, unit['type'], unit['name'])
            for unit in formation['units'])
        return {
            'key': challenge.key,
            'step': challenge.step,
            'exact': challenge.exact,
            'units': [dict(unit, cost=cost_of(types[unit['type']]),
                           symbol=types[unit['type']]['symbol'],
                           sprite=_sprite_of(types[unit['type']]),
                           number=numbers[(PLAYER_SEAT, unit['name'])],
                           flag=unit['name'] == formation.get('flag'))
                      for unit in formation['units']],
            'flag': formation.get('flag'),
            'arranged': arranged,
            'cost': self._cost(document, challenge, formation['units']),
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
        with self._opening(key) as (document, challenge):
            place, kept = self._arranged(document, challenge)
            return self._described(
                document, challenge, self._formation(document, challenge),
                kept in place)

    @contextlib.contextmanager
    def _arranging(self, key):
        """A step's formation, to be changed and kept. A proposal that is
        changed becomes the formation its account arranged."""
        with self._changing() as document:
            challenge = self._open_challenge(document, key)
            formation = self._formation(document, challenge)
            given = _counted(formation['units'])
            result = {}
            yield document, formation, result
            if challenge.exact and _counted(formation['units']) != given:
                raise GameError(f'{challenge.title} gives exactly these '
                                f'units, and every unit is fought with')
            place, kept = self._arranged(document, challenge)
            place[kept] = formation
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
        challenge = self.challenge(key)
        if challenge.given is not None:
            for held in challenge.given:
                if held['name'] == name:
                    return held
            raise GameError(f'{challenge.title} gives no type called {name}')
        if challenge.in_code:
            return self._own_type(document, challenge, name)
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
        """Place a unit of one of the level's types on a free square of the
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
            place, kept = self._arranged(document, challenge)
            place.pop(kept, None)
            return self._described(
                document, challenge, self._proposal(document, challenge),
                False)

    # --- the briefing

    def briefing(self, key):
        """What an account may read of a step before fighting it: its
        budget, its types, what it unlocks, and the opponent - where each
        unit stands and each opposing type's symbol, attack, health, energy
        and sight, and which unit carries the flag unless the level hides
        flags. Never an opposing type's compute or program. A level of Basics says as well what types it gives, with
        their rules and the words those are read with. A level not yet open
        is its number, its name and what opens it alone. In a hardcore save
        the opponent is its name alone."""
        document = self.read()
        challenge = self.challenge(key)
        brief = {'key': challenge.key, 'step': challenge.step,
                 'chapter': CHAPTERS[challenge.chapter],
                 'level': challenge.number, 'name': challenge.name,
                 **self._state(document, challenge)}
        if not self._is_open(document, challenge):
            return brief
        setup = doctrine_setup(challenge.opponent, challenge.base,
                               OPPONENT_SEAT)
        fielded = {unit['type'] for unit in setup['units']}
        brief.update({
            'asks': challenge.asks,
            'lesson': challenge.lesson,
            'budget': challenge.budget,
            'types': challenge.types,
            'unlocks': _brought(challenge),
            'opponent': {
                'name': challenge.opponent.get('name'),
                'types': [{'name': design['name'], 'symbol': design['symbol'],
                           'attack': design['attack'],
                           'health': design['health'],
                           'energy': design['energy'],
                           'sight': design['sight'],
                           'sprite': _sprite_of(design)}
                          for design in setup['types']
                          if design['name'] in fielded],
                'units': [dict(unit) if challenge.hides_flags else
                          dict(unit, flag=unit['name'] == setup['flag'])
                          for unit in setup['units']],
            },
            'flags_hidden': challenge.hides_flags,
            'hardcore': self._hardcore,
            'size_x': SIZE_X,
            'size_y': SIZE_Y,
            **self._tally(document, challenge.key),
        })
        if self._hardcore:
            # where flags are shown the square is, and not what carries it
            brief['opponent'] = {'name': challenge.opponent.get('name')}
            if not challenge.hides_flags:
                carrier = next(unit for unit in setup['units']
                               if unit['name'] == setup['flag'])
                brief['opponent']['flag'] = {'x': carrier['x'],
                                             'y': carrier['y']}
        if challenge.ready and self._offers_ready(document):
            brief['ready'] = [
                dict(_as_fought(held), cost=cost_of(held))
                for held in self._ready_types(document, challenge)[0]]
        if challenge.targets:
            brief['targets'] = dict(challenge.targets)
        if challenge.given is not None:
            brief['exact'] = challenge.exact
            brief['given'] = [
                dict(_as_fought(held), cost=cost_of(held))
                for held in challenge.given]
            # what the cards are read with, whether or not it is unlocked
            brief['vocabulary'] = _entries({
                rule[side]['id'] for held in challenge.given
                for rule in held['rules'] for side in ('when', 'do')})
        return brief

    # --- fighting

    def _fight_refusal(self, document, challenge, formation):
        """Why this formation cannot be fought at this step, or None."""
        types = {held['name']: held
                 for held in self._types_for(document, challenge)}
        cost = self._cost(document, challenge, formation['units'])
        if cost > challenge.budget:
            return (f'the formation costs {cost} points, '
                    f'{cost - challenge.budget} more than the '
                    f'{challenge.budget} this fight allows')
        used = {unit['type'] for unit in formation['units']}
        if challenge.types is not None and len(used) > challenge.types:
            return (f'the formation uses {len(used)} types and '
                    f'{challenge.title} allows {challenge.types}')
        names = {unit['name'] for unit in formation['units']}
        if formation.get('flag') not in names:
            return 'a unit must carry the flag'
        if challenge.in_code:
            for name in sorted(used):
                if int(types[name]['compute']) > 0:
                    refused = _compiler_refuses(types[name]['program'])
                    if refused is not None:
                        return f'{name}: {refused}'
            return None
        # what is given may use what is still locked
        unlocked = (self.unlocked(document) if challenge.given is None
                    else None)
        for name in sorted(used):
            try:
                rule_program.normalise(types[name]['rules'], unlocked)
            except rule_program.RuleError as error:
                return f'{name}: {error}'
        return None

    def _repository(self, fight):
        return deployment.make_repository(
            fight, backend=self.backend,
            base_path=self._played.root(self.account_id))

    def _player_setup(self, document, challenge, formation):
        """The player's formation as a setup: the types it uses, each with
        the C its rules become, and the lines each rule stands on; or the C
        that was written for it."""
        used = {unit['type'] for unit in formation['units']}
        types = []
        fought = []
        for held in self._types_for(document, challenge):
            if held['name'] not in used:
                continue
            design = {key: held[key] for key in ('name', 'symbol') + DESIGN}
            design['sprite'] = _sprite_of(held)
            snapshot = dict(copy.deepcopy(held), sprite=design['sprite'])
            if int(held['compute']) > 0 and challenge.in_code:
                design['program'] = held['program']
            elif int(held['compute']) > 0:
                generated = rule_program.generate(
                    held, held['rules'], field_for(
                        held['name'], self._types_for(document, challenge),
                        formation['units']))
                design['program'] = generated.source
                snapshot.update(lines=generated.lines, end=generated.end,
                                before=generated.before)
            types.append(design)
            fought.append(snapshot)
        return {'types': types, 'units': copy.deepcopy(formation['units']),
                'flag': formation['flag']}, fought

    def _resolve(self, fight, budget, setups, hide_flags=False):
        """Make a two-seat game on the default board, in which flags may have
        to be found, field a setup in each seat, commit them and resolve the game to its end. Every step is a
        call a person's commands make."""
        self._played.remove_fight(self.account_id, fight)
        repository = self._repository(fight)
        repository.ensure()
        repository.write_board(SIZE_X, SIZE_Y)
        repository.mark_campaign()
        if hide_flags:
            repository.hide_flags()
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
    def _flag_fell(repository, outcome, seat=PLAYER_SEAT):
        """Whether a seat's flag carrier was gone when the fight ended,
        which is how a fight is lost unless an army could not play at all."""
        record = repository.read_turn(int(outcome.get('turn') or 0)) or {}
        return not any(
            int(unit.get('player')) == seat and unit.get('flag')
            and int(unit.get('health') or 0) > 0
            for unit in record.get('units') or [])

    def _theirs_fell(self, repository, result, outcome):
        """Whether a fight was won by the opponent's flag falling."""
        return result == WON and self._flag_fell(repository, outcome,
                                                 OPPONENT_SEAT)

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

    def _fought(self, document, challenge, formation, fight):
        """Resolve a level with a formation, as the game named `fight`: the
        game, how it ended, and what a win of it scores."""
        mine, fought = self._player_setup(document, challenge, formation)
        theirs = doctrine_setup(challenge.opponent, challenge.base,
                                OPPONENT_SEAT)
        repository = self._resolve(
            fight, challenge.budget,
            {OPPONENT_SEAT: theirs, PLAYER_SEAT: mine},
            hide_flags=challenge.hides_flags)
        outcome = (repository.read_progress() or {}).get('outcome')
        score = None
        if self._result(outcome) == WON:
            score = {'points': self._cost(document, challenge,
                                          formation['units']),
                     'turns': int(outcome.get('turn') or 0),
                     'ticks': self._ticks(repository)}
        return repository, outcome, score, fought

    def trial(self, challenge, formation):
        """Fight a level with a formation and keep nothing of it: what a win
        scores, or None for a fight not won. For measuring a level, whether
        or not it is one the game ships."""
        with self._changing() as document:
            _game, _outcome, score, _types = self._fought(
                document, challenge, formation, 'trial')
            self._played.remove_fight(self.account_id, 'trial')
            return score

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
            place, held_at = self._arranged(document, challenge)
            place[held_at] = formation

            number = int(document.get('fights') or 0) + 1
            fight = f'f{number}'
            repository, outcome, score, fought = self._fought(
                document, challenge, formation, fight)
            result = self._result(outcome)

            document['fights'] = number
            kept = document['steps'].setdefault(challenge.key, {})
            kept['fought'] = int(kept.get('fought') or 0) + 1
            flag_fell = (result == LOST
                         and self._flag_fell(repository, outcome))
            entry = {'fight': fight, 'result': result, 'outcome': outcome,
                     'flag_fell': flag_fell, 'score': score, 'types': fought,
                     'their_flag_fell': self._theirs_fell(
                         repository, result, outcome),
                     'shown_until': self._shown_until(repository, outcome)}
            if not challenge.in_code and orders.commands(fought):
                entry['orders'] = orders.followed(
                    (repository.read_turn(turn) or {}
                     for turn in repository.turn_numbers()),
                    fought, formation['units'],
                    orders.squads_of(fought, _family), _family, PLAYER_SEAT)
            had = self._stars(challenge.key, kept.get('best') or {})
            opened = None
            in_workshop = self._in_workshop(document)
            if result == WON:
                kept['won'] = int(kept.get('won') or 0) + 1
                best = kept.setdefault('best', {})
                for measure, value in score.items():
                    if measure not in best or value < best[measure]:
                        best[measure] = value
                if not kept.get(FIRST_WIN):
                    kept[FIRST_WIN] = entry
                if not in_workshop and self._in_workshop(document):
                    opened = ladder()[0].number
                if (challenge.is_step
                        and challenge.number not in self._won(document)):
                    document['won'] = self._won(document) + [challenge.number]
                    if challenge.number < last_step():
                        opened = challenge.number + 1
            replaced = kept.get(LATEST)
            kept[LATEST] = entry
            if replaced and replaced['fight'] not in (
                    kept[which]['fight'] for which in KEPT if kept.get(which)):
                self._played.remove_fight(self.account_id, replaced['fight'])
            return {
                'key': challenge.key,
                'step': challenge.step,
                'name': challenge.name,
                'next': (self._next(challenge) if result == WON else None),
                'result': result,
                'outcome': outcome,
                'flag_fell': flag_fell,
                'their_flag_fell': entry['their_flag_fell'],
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

    @staticmethod
    def _next(challenge):
        """The key of the level that follows this one, or None where the map
        does: after the last of Command or of Hacker, and any of Freeplay."""
        ordered = (hacker_levels() if challenge.in_code
                   else played_in_order())
        if challenge not in ordered[:-1]:
            return None
        return ordered[ordered.index(challenge) + 1].key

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
        it is worth showing, and each of the player's types as it fought. In a
        hardcore save it has as well the enemies `met`, and all that meeting
        them disclosed on any of its turns."""
        entry = self._kept(key, which)
        repository = self._repository(entry['fight'])
        turns = list(repository.turn_numbers())
        met = {'met': replay.enemies_met(
            (repository.read_turn(turn) for turn in turns),
            PLAYER_SEAT)} if self._hardcore else {}
        return {'key': str(key), 'fight': which, 'result': entry['result'],
                'outcome': entry['outcome'],
                'flag_fell': bool(entry.get('flag_fell')),
                # one kept before this was asked is asked it now
                'their_flag_fell': entry['their_flag_fell']
                if 'their_flag_fell' in entry else self._theirs_fell(
                    repository, entry['result'], entry['outcome']),
                'score': entry['score'],
                'turns': turns, **met,
                'shown_until': (
                    entry.get('shown_until')
                    or self._shown_until(repository, entry['outcome'])),
                'types': [_as_fought(held)
                          for held in entry.get('types') or []],
                'player': PLAYER_SEAT}

    def kept_turn(self, key, which, turn, known=False):
        """One turn of a kept fight, as the seat that played it is shown a
        resolved game: the whole board, what the turn did, and the player's
        own units' traces - each with what the turn did with every rule of
        the program the unit ran. Nothing of the opponent's controllers. Where
        the level has something explained, the turn it is seen on has an
        `account` of it. In a hardcore save it is the board as the player's army knew it
        and what its own units took part in, whatever `known` asks for."""
        entry = self._kept(key, which)
        repository = self._repository(entry['fight'])
        record = repository.read_turn(int(turn))
        if not record:
            raise NoSuchFight(f'that fight has no turn {turn}')
        if self._hardcore:
            view = replay.seat_view(record, PLAYER_SEAT)
        else:
            view = replay.turn_view(record, PLAYER_SEAT, False, known=known)
            view['events'] = self._seen(record)
        view['hardcore'] = self._hardcore
        explains = self.challenge(key).explains
        if explains:
            account = {FIRST_ATTACK: self._first_attack,
                       HEALING: self._first_healing,
                       SIGHT: self._first_sight}[explains](repository, record)
            if account:
                view['account'] = account
        fought = {held['name']: held for held in entry.get('types') or []}
        types = {unit.get('name'): unit.get('type')
                 for unit in record.get('units') or []
                 if int(unit.get('player')) == PLAYER_SEAT}
        squads = orders.squads_of(fought.values(), _family)
        for trace in view['traces']:
            if 'orders' in entry:
                trace['told'] = orders.standing(
                    entry['orders'].get(trace.get('unit')), int(turn))
                trace['sent'], trace['said'] = orders.sent(
                    trace.get('said') or [], squads)
            held = fought.get(types.get(trace.get('unit')))
            if held and 'program' in held:
                trace['type'] = held['name']
            if not held or 'lines' not in held:
                continue
            trace['type'] = held['name']
            trace['rules'] = self._statuses(held, trace)
        return view

    @staticmethod
    def _first_attack(repository, record):
        """The account of a turn, if it is the first a blow was struck on."""
        if not _struck(record):
            return None
        earlier = Campaign._earlier(repository, record)
        if any(_struck(each) for each in earlier):
            return None
        return account_of(earlier[-1], record)

    @staticmethod
    def _earlier(repository, record):
        """The records of every turn before one, in order."""
        return [repository.read_turn(turn)
                for turn in repository.turn_numbers()
                if turn < int(record['turn'])]

    @staticmethod
    def _first_healing(repository, record):
        """The account of a turn, if it is the first that leaves one of the
        player's units hurt, or the first that heals one."""
        account = healing_of(None, record)
        if account is None:
            return None
        earlier = Campaign._earlier(repository, record)
        before = [healing_of(None, each) for each in earlier]
        met = any(before)
        if met and (account['why'] != 'healed'
                    or any(each and each['why'] == 'healed'
                           for each in before)):
            return None
        return dict(healing_of(earlier[-1], record), again=met)

    @staticmethod
    def _first_sight(repository, record):
        """The account of a turn, if it is the first on which one of the
        player's units sees further than a square and finds somebody."""
        account = sight_of(record)
        if account is None or any(
                sight_of(each)
                for each in Campaign._earlier(repository, record)):
            return None
        return account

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
        units ran, line by line, and the rule list it was made from, or none
        where the C was written."""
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
        if 'program' in held:
            return view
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
    if challenge.given is not None:
        return campaign.arrange(key, setup['units'], setup['flag'])
    if challenge.in_code:
        for held in campaign.own_types(key)['types']:
            campaign.remove_own_type(key, held['name'])
        for held in setup['types']:
            campaign.add_own_type(key, held, held['program'])
        return campaign.arrange(key, setup['units'], setup['flag'])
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
