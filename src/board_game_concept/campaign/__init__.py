"""What the campaign is made of: Basics, the steps and the doctrines.

Content and no rules. A level of Basics is a file under `basics/`, a step -
a level of Workshop - a file under `steps/` and a doctrine a file
under `doctrines/`, with the programs a doctrine's types run beside it under
`doctrines/programs/`; all of it is package data, so an installed game has
the same levels a checkout has. `service/campaign.py` is what fights them
and `matches/arena.py` what plays one doctrine against another.

**A doctrine** is what a seat fields: `name` and `doctrine` for a reader;
`rebuild`, true for a whole setup and absent for changes to the stock army;
`types`, each a mapping of name, symbol, attack, health, energy, compute and
an optional `program` file; `units`, each `[type, name, column, depth]` with
depth counted from the seat's own edge; `flag`, the carrier; and `programs`,
a mapping of type name to program file for types the seat keeps. Program
files are named relative to the doctrine file.

**A step** adds what the ladder needs: `step`, its number; `asks`, one line
saying what it asks, and `lesson`, what it teaches; `targets`, the points,
turns and ticks a win is held to for its three stars; `budget` and `types`,
what the player fights it with; `unlocks`, the vocabulary it opens;
`opponent`, a doctrine written in place or the name of a doctrine file; and
`reference`, an army of rule-programmed types with a formation, which wins the
step within all three targets and is the proof that it can be.

**A level of Command** is written as a step is, with `level` for its number in
place of `step`. The cards it unlocks are the ones `rule_program` marks with it.
The first has `ready` besides: a headquarters and a soldier an account may take
as they are, `types` as a reference's, with the `units` and `flag` they open
the level in.

**A level of Freeplay's harder half** is written as one of Command, under
`freeplay/`, with no budget, types or targets: it is fought at the default
budget with any number of types. The first half is the doctrines.

**A level of Hacker** is a step fought in C, under `hacker/` with its programs
under `hacker/programs/`. It has a `level`, `name`, `asks` and `lesson`, and
names the `step` it repeats, which gives it its opponent, budget, number of
types and targets for points and turns; `targets` is of `ticks` alone.
`solution` is written as a reference is, with a `program` file for each type
that thinks in place of its rules, and wins every star. The first level has
`begins`: the types a player is given to start from.

**A level of Basics** is fought with units the game gives. It has a step's
name, `asks`, `lesson`, `targets` and `opponent`, and: `level`, its number;
`new`, the stock `type` it adds to those of the level before and the `rules`
that type runs, by the name of a doctrine of `rule_program` or null for a type
that does not think; `opens_with`, the `units` and `flag` it opens with;
`reference`, the units and flag that win every star; and `budget`, for a
level whose units are chosen from its types. A level with no budget gives the
units it opens with, no more and no fewer, and has no target for points. One
of a single unit against another may have `explains: first attack`, and then
the turn of the first blow is served with an account of what it did.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
BASICS = ROOT / 'basics'
STEPS = ROOT / 'steps'
COMMAND = ROOT / 'command'
FREEPLAY = ROOT / 'freeplay'
HACKER = ROOT / 'hacker'
DOCTRINES = ROOT / 'doctrines'


def _read(path):
    with open(path, encoding='utf-8') as file:
        return yaml.safe_load(file)


def doctrine_names():
    """The doctrines the game ships, by file name, in order."""
    return sorted(path.stem for path in DOCTRINES.glob('*.yaml'))


def doctrine_path(name):
    """The file of a shipped doctrine."""
    return DOCTRINES / f'{name}.yaml'


def read_doctrine(name):
    """A shipped doctrine as its file's content."""
    return _read(doctrine_path(name))


def read_program(name, base=DOCTRINES):
    """The text of a program file a doctrine names, relative to `base`."""
    return (Path(base) / name).read_text(encoding='utf-8')


def basics_numbers():
    """The numbers of the levels of Basics the game ships, in order."""
    return sorted(int(path.stem) for path in BASICS.glob('*.yaml'))


def read_basics(number):
    """A level of Basics as its file's content."""
    return _read(BASICS / f'{int(number)}.yaml')


def step_numbers():
    """The numbers of the steps the game ships, in order."""
    return sorted(int(path.stem) for path in STEPS.glob('*.yaml'))


def read_step(number):
    """A step as its file's content."""
    return _read(STEPS / f'{int(number)}.yaml')


def command_numbers():
    """The numbers of the levels of Command the game ships, in order."""
    return sorted(int(path.stem) for path in COMMAND.glob('*.yaml'))


def read_command(number):
    """A level of Command as its file's content."""
    return _read(COMMAND / f'{int(number)}.yaml')


def freeplay_numbers():
    """The numbers of Freeplay's harder levels, in order."""
    return sorted(int(path.stem) for path in FREEPLAY.glob('*.yaml'))


def read_freeplay(number):
    """One of Freeplay's harder levels as its file's content."""
    return _read(FREEPLAY / f'{int(number)}.yaml')


def hacker_numbers():
    """The numbers of the levels of Hacker the game ships, in order."""
    return sorted(int(path.stem) for path in HACKER.glob('*.yaml'))


def read_hacker(number):
    """A level of Hacker as its file's content."""
    return _read(HACKER / f'{int(number)}.yaml')
