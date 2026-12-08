"""Small C programs the tests give their units.

A unit's program is C, as `program-language` defines it, and most of what a
test wants a unit to do is one statement: hold, step one way, sleep, say
three words. These build such programs so that the tests read as what the
unit does rather than as C boilerplate, and give the one-liners the names
the tests used when programs were a word or two.
"""

INCLUDE = '#include <unit.h>\n'


def program(body, declarations=''):
    """A program whose `main` runs `body`, after any global `declarations`;
    both are C text, one or more lines."""
    text = INCLUDE
    if declarations:
        text += '\n' + declarations.rstrip('\n') + '\n'
    lines = '\n'.join('    ' + line if line else ''
                      for line in body.strip('\n').splitlines())
    return text + '\nint main(void) {\n' + lines + '\n}\n'


def walk(direction):
    """A program that steps the same way every turn: `direction` is one of
    the names `unit.h` gives, such as `SOUTH`."""
    return program(f'move({direction});')


def rest(turns):
    """A program that sleeps for `turns` every time it runs."""
    return program(f'sleep({turns});')


def say(recipient, a, b, c, then='hold();'):
    """A program that says three words to `recipient` and then does
    `then`, holding by default."""
    return program(f'say("{recipient}", {a}, {b}, {c});\n{then}')


HOLD = program('hold();')
HALT = program('halt();')                 # a controller that gives no order
WALK_NORTH = walk('NORTH')
WALK_EAST = walk('EAST')
WALK_SOUTH = walk('SOUTH')
WALK_WEST = walk('WEST')

# a counter: its first cell counts the turns it has thought on, and it holds
COUNT = program('count++;\nhold();', 'int count;')
# a counter that only counts: nothing is ordered
COUNT_ONLY = program('count++;', 'int count;')
# a mark in the first cell, which says the controller ran this turn
MARK = program('mark = 1;', 'int mark;')


def mark_then(body):
    """A program that marks its first cell and then runs `body`, so a test
    can see whether the controller ran on a turn."""
    return program(f'mark = 1;\n{body}', 'int mark;')
