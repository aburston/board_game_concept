"""What the campaign is made of: the steps of the ladder and the doctrines.

Content and no rules. A step is a file under `steps/` and a doctrine a file
under `doctrines/`, with the programs a doctrine's types run beside it under
`doctrines/programs/`; all of it is package data, so an installed game has
the same ladder a checkout has. `service/campaign.py` is what fights them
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
turns and ticks a win is held to for its three stars; `budget` and `types`, what the player fights it with; `unlocks`, the
vocabulary it opens; `opponent`, a doctrine written in place or the name of
a doctrine file; and `reference`, an army of rule-programmed types with a
formation, which wins the step within all three targets and is the proof that it
can be.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
STEPS = ROOT / 'steps'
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


def step_numbers():
    """The numbers of the steps the game ships, in order."""
    return sorted(int(path.stem) for path in STEPS.glob('*.yaml'))


def read_step(number):
    """A step as its file's content."""
    return _read(STEPS / f'{int(number)}.yaml')
