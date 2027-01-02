"""The controller a unit runs: its program, and the machine that runs it.

A unit type carries a program; every unit of the type runs it, once a turn,
against what its army knows. The machine is a small Forth: a data stack of
thirty-two cells, a return stack of sixteen, a memory of 1024 cells that
lasts from turn to turn, and a word set of fifty-odd words - stack and
arithmetic words, `if ... then` and `begin ... until`, sensors that push what
they read of the unit and the army's map, actuators that take the unit's
order, its words on the radio or its sleep from the stack. A program is text
of words; `: name ... ;` makes a word of the program's own, `variable` names
a cell of memory and `constant` a number. Every word has one tick cost,
stated in `TICKS` and nowhere else; a definition costs the sum of its words;
and a unit pays for its ticks in energy through a meter sized by its compute
statistic.

Three things make this safe for the invariant that a turn is a pure function
of the board and the orders (R1.2). Nothing here reads anything but the
snapshot it is handed, the unit's own memory and inbox: no clock, no random
number, no object identity. Every "nearest" is settled by distance, then the
row nearer the seat's own edge, then the lower x - the same rule read from
either end of the board, so that a mirror comes out a mirror. And the ticks
a word costs never depend on what it returns, so a program's bill is the
same on every board.
"""

import re
from collections import namedtuple

# the longest a unit may sleep in one order. Without a bound a program could
# switch a unit off for the whole game for the price of one tick; with it a
# unit looks at the board at least this often, paying another tick to sleep
# again, which is what "no free compute" means for a unit that would rather
# not think. `sleep` clamps what it is given to this
MAX_SLEEP = 100

# ticks of thinking one energy buys, per point of compute; also the cap on
# ticks in one turn, per point of compute, so a turn's thinking never costs
# more than one energy
TICKS_PER_COMPUTE = 100

# a cell: a 32-bit two's-complement integer. Arithmetic wraps within it, and
# a number in a program's text that does not fit is refused when it is set
CELL_BITS = 32
CELL_MIN = -(1 << (CELL_BITS - 1))
CELL_MAX = (1 << (CELL_BITS - 1)) - 1
_CELL_MASK = (1 << CELL_BITS) - 1

# the memory a unit keeps from turn to turn, addressed 0 to MEMORY_CELLS - 1;
# an address outside it is a fault. `variable` and `create ... allot` hand
# out cells from 0 upwards, so a listing says where every name lives
MEMORY_CELLS = 1024

# the stacks, both empty when a run begins. Pushing onto a full one or taking
# from an empty one is a fault that halts the controller where it stands, as
# the cap does: a runaway loop is stopped in a few ticks rather than left to
# run to the cap
DATA_DEPTH = 32
RETURN_DEPTH = 16

# how deep calls may nest: the return stack, which `>r` shares
CALL_DEPTH = RETURN_DEPTH

DIRECTIONS = {'north': 1, 'east': 2, 'south': 3, 'west': 4}

# what `map` answers for a square
MAP_UNKNOWN, MAP_EMPTY, MAP_FRIEND, MAP_ENEMY, MAP_OFF = 0, 1, 2, 3, 4

# the names built into the machine for the numbers programs pass about:
# the directions `move` takes, the kinds `map` answers, and the flags. Each
# costs what a number costs
CONSTANTS = {
    'north': 1, 'east': 2, 'south': 3, 'west': 4,
    'unknown': MAP_UNKNOWN, 'empty': MAP_EMPTY, 'friend': MAP_FRIEND,
    'enemy': MAP_ENEMY, 'off-board': MAP_OFF,
    'true': -1, 'false': 0,
}

# what pushing a number costs - a number written out, a constant's name or a
# variable's name - and what using a word the program defines costs: the
# call, with the body priced on top as it runs
NUMBER_TICKS = 1
CALL_TICKS = 1

# every word, and what it costs. One row each: this table is the tariff, and
# a player reads their program's price off it word by word. `then` and
# `begin` mark places and execute nothing; `:`, `constant`, `variable`,
# `create` and `allot` act when the program is set, not when it runs
TICKS = {
    # the stack
    'dup': 1, 'drop': 1, 'swap': 1, 'over': 1, 'rot': 1, 'nip': 1, 'tuck': 1,
    '2dup': 1, '2drop': 1, '2swap': 1, '>r': 1, 'r>': 1,
    # arithmetic and logic
    '+': 1, '-': 1, '1+': 1, '1-': 1, 'negate': 1, 'abs': 1, 'sign': 1,
    'min': 1, 'max': 1, '*': 2, '/': 2, 'mod': 2,
    'and': 1, 'or': 1, 'xor': 1, 'invert': 1,
    # comparison
    '=': 1, '<>': 1, '<': 1, '>': 1, '0=': 1, '0<': 1,
    # memory
    '@': 1, '!': 1,
    # control
    'if': 1, 'else': 1, 'then': 0, 'begin': 0, 'until': 1, 'again': 1,
    'while': 1, 'repeat': 1, 'exit': 1, 'halt': 0,
    # defining
    ':': 0, ';': 1, 'constant': 0, 'variable': 0, 'create': 0, 'allot': 0,
    # the sensors
    'pos': 1, 'health': 1, 'energy': 1, 'flag?': 1, 'me': 1, 'turn': 1,
    'extent': 1, 'dist': 1, 'my-flag': 2, 'enemy-flag': 2, 'contact': 2,
    'flag-supply': 1, 'flags-left': 1,
    # the map
    'map': 3, 'enemy-at': 3,
    'nearest-friend': 4, 'nearest-enemy': 4, 'nearest-unknown': 4,
    # the radio
    'say': 5, 'recv': 2, 'flush': 1,
    # the actuators
    'move': 1, 'hold': 1, 'sleep': 1,
}

# each word's stack effect, in the notation Forth programmers read: what it
# takes, then what it leaves. For the reference a player reads beside the
# tariff; the machine does not consult it
STACK_EFFECTS = {
    'dup': '( a -- a a )', 'drop': '( a -- )', 'swap': '( a b -- b a )',
    'over': '( a b -- a b a )', 'rot': '( a b c -- b c a )',
    'nip': '( a b -- b )', 'tuck': '( a b -- b a b )',
    '2dup': '( a b -- a b a b )', '2drop': '( a b -- )',
    '2swap': '( a b c d -- c d a b )',
    '>r': '( a -- ) R: ( -- a )', 'r>': '( -- a ) R: ( a -- )',
    '+': '( a b -- a+b )', '-': '( a b -- a-b )', '1+': '( a -- a+1 )',
    '1-': '( a -- a-1 )', 'negate': '( a -- -a )', 'abs': '( a -- |a| )',
    'sign': '( a -- -1|0|1 )', 'min': '( a b -- lesser )',
    'max': '( a b -- greater )', '*': '( a b -- a*b )',
    '/': '( a b -- a/b )', 'mod': '( a b -- a mod b )',
    'and': '( a b -- a&b )', 'or': '( a b -- a|b )', 'xor': '( a b -- a^b )',
    'invert': '( a -- ~a )',
    '=': '( a b -- flag )', '<>': '( a b -- flag )', '<': '( a b -- flag )',
    '>': '( a b -- flag )', '0=': '( a -- flag )', '0<': '( a -- flag )',
    '@': '( addr -- value )', '!': '( value addr -- )',
    'if': '( flag -- )', 'else': '( -- )', 'then': '( -- )',
    'begin': '( -- )', 'until': '( flag -- )', 'again': '( -- )',
    'while': '( flag -- )', 'repeat': '( -- )', 'exit': '( -- )',
    'halt': '( -- )',
    ':': ': name ... ;', ';': '( -- )', 'constant': 'n constant name',
    'variable': 'variable name', 'create': 'create name n allot',
    'allot': 'create name n allot',
    'pos': '( -- x y )', 'health': '( -- n )', 'energy': '( -- n )',
    'flag?': '( -- flag )', 'me': '( -- n )', 'turn': '( -- n )',
    'extent': '( -- w h )', 'dist': '( x y -- n )', 'my-flag': '( -- x y )',
    'flag-supply': '( -- n )', 'flags-left': '( -- n )',
    'enemy-flag': '( -- x y )', 'contact': '( -- x y attack health )',
    'map': '( x y -- kind turn )', 'enemy-at': '( x y -- attack health )',
    'nearest-friend': '( -- x y d )', 'nearest-enemy': '( -- x y d )',
    'nearest-unknown': '( -- x y d )',
    'say': '( w1 w2 w3 -- ) say name', 'recv': '( -- w1 w2 w3 flag )',
    'flush': '( -- )',
    'move': '( dir -- )', 'hold': '( -- )', 'sleep': '( n -- )',
}

# the words that act when the program is set and take what follows them in
# the text: a listing prices none of them
DEFINING = (':', 'constant', 'variable', 'create', 'allot')

_NUMBER = re.compile(r'^-?\d+$')


class ProgramError(ValueError):
    """A program the machine will not accept, naming the line."""

    def __init__(self, line, message):
        self.line = line
        self.message = message
        super().__init__(f"line {line}: {message}")


# one step of a compiled program. `op` is a word of the machine, or `lit`
# (push `arg`), `call` (`arg` is the address of a definition), `branch` and
# `0branch` (`arg` is where to), `exit`, or `say` (`arg` is the recipient).
# `cost` is the ticks it is charged, `line` the source line it came from and
# `word` the word as the player wrote it, which is what a halt is traced by
Item = namedtuple('Item', 'op arg cost line word')

# an open control structure while a program is compiled: which word opened
# it, the address it marks or will patch, and the line, for the refusal if
# it is never closed
_Frame = namedtuple('_Frame', 'kind address line word')


def _tokens(text):
    """The words of a program's text as `(word, line)` pairs, comments gone.

    A `\\` word runs a comment to the end of its line; a `(` word opens one
    that `)` closes, on that line or a later one. Words are whatever
    whitespace separates.
    """
    tokens = []
    opened = None     # the line a `(` comment opened on, while it is open
    for number, line in enumerate(text.splitlines(), 1):
        at, end = 0, len(line)
        while at < end:
            if opened is not None:
                close = line.find(')', at)
                if close < 0:
                    break
                opened = None
                at = close + 1
                continue
            if line[at].isspace():
                at += 1
                continue
            stop = at
            while stop < end and not line[stop].isspace():
                stop += 1
            word = line[at:stop]
            at = stop
            if word == '\\':
                break
            if word == '(':
                opened = number
                continue
            tokens.append((word, number))
    if opened is not None:
        raise ProgramError(opened, "a ( comment is never closed with )")
    return tokens


def _compile(text, line_map=None):
    """A program's text as the machine runs it.

    Returns the code, the address its top level starts at, the names it
    defines, its definitions by name as `(line, total ticks)`, the memory
    cells its variables take, the total of each definition by address and
    the total of a straight run through the top level.

    Definitions compile where they stand; the top level is collected and
    placed after them, so that a definition's address never moves. A name
    must be defined before it is used, so no definition can call itself or
    anything after it, and every total is a finite sum.
    """
    code = []            # every definition, then the top level
    main = []            # the top level, until it is placed
    words = {}           # name -> ('call', address) | ('lit', value)
    definitions = {}     # name -> (line of the `:`, total ticks)
    totals = {}          # address of a definition -> its total ticks
    allocated = 0        # memory cells variables have taken
    tokens = _tokens(text)
    if line_map is not None:
        # machine code compiled from a source in another language: every
        # word is attributed to the source line it came from, so that a
        # listing, a refusal and a halt all name what the player wrote
        tokens = [(word, line_map[line - 1]
                   if 0 < line <= len(line_map) and line_map[line - 1]
                   else line) for word, line in tokens]
    position = 0
    out = main           # where items go now
    control = []         # the open if/begin frames of the scope being compiled
    defining = None      # (name, line, address) inside `: name`

    def take(line, what):
        nonlocal position
        if position >= len(tokens):
            raise ProgramError(line, f"{what} needs a name after it")
        token, _ = tokens[position]
        position += 1
        return token

    def new_name(token, line):
        name = token.lower()
        if name in TICKS or name in CONSTANTS:
            raise ProgramError(
                line, f"{token} is a word of the machine and cannot be "
                      f"redefined")
        if _NUMBER.match(name):
            raise ProgramError(line, f"{token} is a number, not a name")
        if name in words or (defining is not None and defining[0] == name):
            raise ProgramError(line, f"{token} is already defined")
        return name

    def total_of(items):
        return sum(item.cost + (totals[item.arg] if item.op == 'call' else 0)
                   for item in items)

    def close(line, token, *kinds):
        """Pop the open frame a closing word matches, or refuse."""
        if not control or control[-1].kind not in kinds:
            opener = ' or '.join(kinds)
            raise ProgramError(line, f"{token} without {'an' if opener[0] in 'aeiou' else 'a'} {opener} to close")
        return control.pop()

    while position < len(tokens):
        token, line = tokens[position]
        position += 1
        word = token.lower()
        if word == ':':
            if defining is not None:
                raise ProgramError(
                    line, "a definition cannot hold another: `:` before "
                          "the last `;`")
            if control:
                raise ProgramError(
                    line, f"a definition cannot start inside "
                          f"{control[-1].word} on line {control[-1].line}")
            name = new_name(take(line, ':'), line)
            defining = (name, line, len(code))
            out = code
        elif word == ';':
            if defining is None:
                raise ProgramError(line, "; without a : to end")
            if control:
                raise ProgramError(control[0].line,
                                   f"{control[0].word} is never closed")
            out.append(Item('exit', None, TICKS[';'], line, token))
            name, opened, address = defining
            totals[address] = total_of(code[address:])
            words[name] = ('call', address)
            definitions[name] = (opened, totals[address])
            defining = None
            out = main
        elif word in ('constant', 'variable', 'create'):
            if defining is not None:
                raise ProgramError(line, f"{token} cannot be used inside "
                                         f"a definition")
            if control:
                raise ProgramError(line, f"{token} cannot be used inside "
                                         f"{control[-1].word}")
            if word == 'constant':
                if not out or out[-1].op != 'lit':
                    raise ProgramError(line, "constant takes a number "
                                             "before it")
                value = out.pop().arg
                words[new_name(take(line, token), line)] = ('lit', value)
                continue
            name = new_name(take(line, token), line)
            cells = 1
            if word == 'create':
                count = take(line, 'create name')
                if not _NUMBER.match(count) or int(count) < 1:
                    raise ProgramError(line, "create takes a name, then a "
                                             "number of cells and allot")
                cells = int(count)
                if take(line, 'create name n').lower() != 'allot':
                    raise ProgramError(line, "create takes a name, then a "
                                             "number of cells and allot")
            if allocated + cells > MEMORY_CELLS:
                raise ProgramError(
                    line, f"no memory left for {token}: the "
                          f"{MEMORY_CELLS} cells are taken")
            words[name] = ('lit', allocated)
            allocated += cells
        elif word == 'allot':
            raise ProgramError(line, "allot goes after create, a name and "
                                     "a number of cells")
        elif word == 'say':
            if position >= len(tokens):
                raise ProgramError(line, "say needs the name of a unit, or "
                                         "all, after it")
            recipient, _ = tokens[position]
            position += 1
            out.append(Item('say', recipient, TICKS['say'], line, token))
        elif word == 'if':
            out.append(Item('0branch', None, TICKS['if'], line, token))
            control.append(_Frame('if', len(out) - 1, line, token))
        elif word == 'else':
            frame = close(line, token, 'if')
            out.append(Item('branch', None, TICKS['else'], line, token))
            out[frame.address] = out[frame.address]._replace(arg=len(out))
            control.append(_Frame('else', len(out) - 1, line, token))
        elif word == 'then':
            frame = close(line, token, 'if', 'else')
            out[frame.address] = out[frame.address]._replace(arg=len(out))
        elif word == 'begin':
            control.append(_Frame('begin', len(out), line, token))
        elif word in ('until', 'again'):
            frame = close(line, token, 'begin')
            op = '0branch' if word == 'until' else 'branch'
            out.append(Item(op, frame.address, TICKS[word], line, token))
        elif word == 'while':
            if not control or control[-1].kind != 'begin':
                raise ProgramError(line, "while without a begin to close")
            out.append(Item('0branch', None, TICKS['while'], line, token))
            control.append(_Frame('while', len(out) - 1, line, token))
        elif word == 'repeat':
            frame = close(line, token, 'while')
            begin = close(line, token, 'begin')
            out.append(Item('branch', begin.address, TICKS['repeat'], line,
                            token))
            out[frame.address] = out[frame.address]._replace(arg=len(out))
        elif word == 'exit':
            out.append(Item('exit', None, TICKS['exit'], line, token))
        elif word in TICKS:
            out.append(Item(word, None, TICKS[word], line, token))
        elif word in CONSTANTS:
            out.append(Item('lit', CONSTANTS[word], NUMBER_TICKS, line,
                            token))
        elif _NUMBER.match(word):
            value = int(word)
            if not CELL_MIN <= value <= CELL_MAX:
                raise ProgramError(line, f"{token} does not fit a cell "
                                         f"({CELL_MIN} to {CELL_MAX})")
            out.append(Item('lit', value, NUMBER_TICKS, line, token))
        elif word in words:
            kind, value = words[word]
            if kind == 'call':
                out.append(Item('call', value, CALL_TICKS, line, token))
            else:
                out.append(Item('lit', value, NUMBER_TICKS, line, token))
        elif defining is not None and word == defining[0]:
            raise ProgramError(line, f"{token} cannot use itself")
        else:
            raise ProgramError(line, f"{token} is not a word")

    if defining is not None:
        raise ProgramError(defining[1],
                           f": {defining[0]} is never closed with ;")
    if control:
        raise ProgramError(control[0].line,
                           f"{control[0].word} is never closed")
    start = len(code)
    for item in main:
        if item.op in ('branch', '0branch'):
            item = item._replace(arg=item.arg + start)
        code.append(item)
    return (code, start, words, definitions, allocated, totals,
            total_of(main))


class Program:
    """A compiled program: what a type carries and every unit of it runs."""

    def __init__(self, text, line_map=None):
        """`text` is the machine's own language. `line_map`, when given,
        maps each of its lines (by index, from line 1) to the line of the
        source it was compiled from, which is then what every item, listing
        and halt names."""
        self.text = text if text is not None else ''
        self.line_map = list(line_map) if line_map is not None else None
        (self.code, self.start, self.words, self.definitions,
         self.allocated, self._totals, self._ticks) = _compile(
             self.text, self.line_map)

    def __len__(self):
        return len(self.code)

    def __eq__(self, other):
        return isinstance(other, Program) and other.text == self.text

    def __hash__(self):
        return hash(self.text)

    @property
    def ticks(self):
        """What a straight run through the top level costs, every use of a
        definition priced at its total."""
        return self._ticks

    def listing(self):
        """Each source line with the ticks of the words on it, for a player
        to read: `(number, raw, ticks, definition)`.

        `ticks` is the sum of the line's words, a use of a definition
        counting the tick of its call, or None for a line with nothing to
        charge; `definition` is `(name, total)` on the line a `:` opens a
        definition, with the total of its body, and None elsewhere.
        """
        by_line = {}
        for item in self.code:
            by_line[item.line] = by_line.get(item.line, 0) + item.cost
        opened = {}
        for name, (line, total) in self.definitions.items():
            opened.setdefault(line, (name, total))
        return [(number, raw, by_line.get(number), opened.get(number))
                for number, raw in enumerate(self.text.splitlines(), 1)]


def cap(compute):
    """The ticks a turn's thinking may spend, and the meter's capacity."""
    return TICKS_PER_COMPUTE * compute


class Snapshot:
    """What every controller of one army reads: the turn as it began.

    Built once per army per turn by the board, before any controller runs, so
    that no controller sees another's order, message or move from the same
    turn. `friends` maps each standing friendly unit's name to its square;
    `flags` maps each player with a standing carrier to its square, and
    `known_flags` the enemies whose flag this army knows the square of, which
    is every one of them where it is left out; `supply` is what the army's own
    flag has left to heal with; `army_map` is the army's shared knowledge of
    the board; `edge` is the row of the
    seat's own edge of the board - 0 for the player placed nearer row 0, the
    last row for the other - which is what a tie for the nearest square is
    settled towards, so that the two seats of a mirror make mirrored choices.
    """

    def __init__(self, turn, size_x, size_y, player, friends, flags,
                 army_map, edge=0, known_flags=None, supply=0):
        self.turn = turn
        self.size_x = size_x
        self.size_y = size_y
        self.player = player
        self.friends = dict(friends)
        self.flags = dict(flags)
        enemies = {number: square for number, square in self.flags.items()
                   if number != player}
        self.flags_left = len(enemies)
        self.known_flags = dict(enemies if known_flags is None
                                else known_flags)
        self.supply = supply
        self.army_map = army_map
        self.edge = edge
        self.friend_squares = set(self.friends.values())

    def on_board(self, x, y):
        return 0 <= x < self.size_x and 0 <= y < self.size_y

    def flag_mine(self):
        return self.flags.get(self.player)

    def flag_enemy(self, origin):
        """The nearest enemy flag this army knows the square of, or None."""
        return nearest_of(self.known_flags.values(), origin, self.edge)

    def map_at(self, x, y):
        """`(kind, turn, attack, health)` for a square."""
        if not self.on_board(x, y):
            return (MAP_OFF, -1, -1, -1)
        if (x, y) in self.friend_squares:
            return (MAP_FRIEND, self.turn, -1, -1)
        return self.army_map.at(x, y, self.turn)

    def nearest(self, kind, origin):
        """`(x, y, distance)` of the nearest square of a kind, or None."""
        if kind == 'friend':
            squares = [square for square in self.friend_squares
                       if square != origin]
            found = nearest_of(squares, origin, self.edge)
            return found and (found[0], found[1], distance(found, origin))
        if kind == 'enemy':
            found = nearest_of(self.army_map.enemy_squares(), origin,
                               self.edge)
            return found and (found[0], found[1], distance(found, origin))
        # unknown: every square the army has nothing on, settled by the
        # same tie-break as everywhere else
        squares = [(x, y) for y in range(self.size_y)
                   for x in range(self.size_x)
                   if (x, y) not in self.friend_squares
                   and self.army_map.at(x, y, self.turn)[0] == MAP_UNKNOWN]
        found = nearest_of(squares, origin, self.edge)
        return found and (found[0], found[1], distance(found, origin))


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def nearest_of(squares, origin, edge=0):
    """The nearest square to an origin, ties going to the row nearer the
    seat's own edge of the board, then the lower x."""
    best = None
    for square in squares:
        key = (distance(square, origin), abs(square[1] - edge), square[0])
        if best is None or key < best[0]:
            best = (key, square)
    return None if best is None else best[1]


class Result:
    """What one run of a controller did, for the turn and for the trace."""

    def __init__(self):
        self.order = None          # None, 'hold', or a direction 1..4
        self.said = []             # (to, w1, w2, w3)
        self.sleep = None          # turns to sleep, or None
        self.ticks = 0
        self.halted = None         # the line it stopped at, or None
        self.halted_word = None    # the word it stopped at, or None
        self.charged = 0           # energy the meter took
        self.meter = 0             # the meter after the run
        self.ran = set()           # the source lines whose words were run


class _Fault(Exception):
    """A stack or memory fault: the controller halts where it stands."""


def wrap(value):
    """A number as a cell: wrapped into 32-bit two's complement."""
    return ((value + (1 << (CELL_BITS - 1))) & _CELL_MASK) - (1 << (CELL_BITS - 1))


def _quotient(a, b):
    """`a / b` rounded toward zero; 0 for a divisor of 0."""
    if b == 0:
        return 0
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def _remainder(a, b):
    """What `a / b` leaves, so that `a b / b * a b mod +` is `a`."""
    if b == 0:
        return 0
    return a - _quotient(a, b) * b


_BINARY = {
    '+': lambda a, b: a + b, '-': lambda a, b: a - b,
    '*': lambda a, b: a * b, '/': _quotient, 'mod': _remainder,
    'and': lambda a, b: a & b, 'or': lambda a, b: a | b,
    'xor': lambda a, b: a ^ b, 'min': min, 'max': max,
    '=': lambda a, b: -1 if a == b else 0,
    '<>': lambda a, b: -1 if a != b else 0,
    '<': lambda a, b: -1 if a < b else 0,
    '>': lambda a, b: -1 if a > b else 0,
}

_UNARY = {
    '1+': lambda a: a + 1, '1-': lambda a: a - 1, 'negate': lambda a: -a,
    'abs': abs, 'sign': lambda a: (a > 0) - (a < 0), 'invert': lambda a: ~a,
    '0=': lambda a: -1 if a == 0 else 0, '0<': lambda a: -1 if a < 0 else 0,
}


def run(program, snapshot, me, contact, memory, inbox, compute, energy,
        meter, record=True):
    """Run a unit's program once, against a snapshot. Returns a `Result`.

    `me` is the unit's own state as a dict (x, y, health, energy, flag,
    number); `contact` is the enemy this unit fought last turn as (x, y,
    attack, health) or None; `memory` is the unit's own cells as a dict of
    address to value, written in place; `inbox` is its list of (w1, w2, w3)
    and is consumed in place. The meter is advanced and the energy it
    charges returned; the caller deducts it.

    Both stacks begin empty and are gone when the run ends. A word is
    charged before it runs, and a word the cap, the meter or a fault stops
    is not charged: the controller halts at it, the unit gives no order,
    and the trace names the word and its line.

    The source line of every word that is charged is kept on the result,
    which is how a replay says what a program did. Keeping them reads
    nothing and decides nothing: `record=False` runs the same run without
    them, and a test holds the two to the same result.
    """
    result = Result()
    limit = cap(compute)
    if limit <= 0 or program is None or not program.code:
        result.meter = meter
        return result
    code = program.code
    end = len(code)
    pc = program.start
    stack = []
    rstack = []    # ('r', address) for a call to return to, ('v', cell)
    origin = (me['x'], me['y'])

    def push(value):
        if len(stack) >= DATA_DEPTH:
            raise _Fault
        stack.append(value)

    def pop():
        if not stack:
            raise _Fault
        return stack.pop()

    def rpush(entry):
        if len(rstack) >= RETURN_DEPTH:
            raise _Fault
        rstack.append(entry)

    def address():
        at = pop()
        if not 0 <= at < MEMORY_CELLS:
            raise _Fault
        return at

    def none(count):
        for _ in range(count):
            push(-1)

    while pc < end:
        item = code[pc]
        cost = item.cost
        if result.ticks + cost > limit:
            result.halted, result.halted_word = item.line, item.word
            break
        if (meter + result.ticks + cost) // limit > energy:
            result.halted, result.halted_word = item.line, item.word
            break
        result.ticks += cost
        if record and item.line is not None:
            result.ran.add(item.line)
        pc += 1
        op = item.op
        try:
            if op == 'lit':
                push(item.arg)
            elif op in _BINARY:
                b = pop()
                a = pop()
                push(wrap(_BINARY[op](a, b)))
            elif op in _UNARY:
                push(wrap(_UNARY[op](pop())))
            elif op == 'dup':
                a = pop()
                push(a)
                push(a)
            elif op == 'drop':
                pop()
            elif op == 'swap':
                b = pop()
                a = pop()
                push(b)
                push(a)
            elif op == 'over':
                b = pop()
                a = pop()
                push(a)
                push(b)
                push(a)
            elif op == 'rot':
                c = pop()
                b = pop()
                a = pop()
                push(b)
                push(c)
                push(a)
            elif op == 'nip':
                b = pop()
                pop()
                push(b)
            elif op == 'tuck':
                b = pop()
                a = pop()
                push(b)
                push(a)
                push(b)
            elif op == '2dup':
                b = pop()
                a = pop()
                for value in (a, b, a, b):
                    push(value)
            elif op == '2drop':
                pop()
                pop()
            elif op == '2swap':
                d = pop()
                c = pop()
                b = pop()
                a = pop()
                for value in (c, d, a, b):
                    push(value)
            elif op == '>r':
                rpush(('v', pop()))
            elif op == 'r>':
                if not rstack or rstack[-1][0] != 'v':
                    raise _Fault
                push(rstack.pop()[1])
            elif op == '@':
                push(memory.get(address(), 0))
            elif op == '!':
                at = address()
                memory[at] = pop()
            elif op == 'call':
                rpush(('r', pc))
                pc = item.arg
            elif op == 'exit':
                if not rstack:
                    # nothing to return to: the run is over, as at halt
                    break
                kind, value = rstack.pop()
                if kind != 'r':
                    # a cell left on the return stack where the return
                    # address should be: there is nowhere sane to go
                    raise _Fault
                pc = value
            elif op == 'branch':
                pc = item.arg
            elif op == '0branch':
                if pop() == 0:
                    pc = item.arg
            elif op == 'halt':
                break
            # the sensors
            elif op == 'pos':
                push(me['x'])
                push(me['y'])
            elif op == 'health':
                push(me['health'])
            elif op == 'energy':
                push(me['energy'])
            elif op == 'flag?':
                push(-1 if me['flag'] else 0)
            elif op == 'me':
                push(me['number'])
            elif op == 'turn':
                push(snapshot.turn)
            elif op == 'extent':
                push(snapshot.size_x)
                push(snapshot.size_y)
            elif op == 'dist':
                y = pop()
                x = pop()
                push(wrap(distance((x, y), origin)))
            elif op in ('my-flag', 'enemy-flag'):
                square = (snapshot.flag_mine() if op == 'my-flag'
                          else snapshot.flag_enemy(origin))
                if square is None:
                    none(2)
                else:
                    push(square[0])
                    push(square[1])
            elif op == 'flag-supply':
                push(snapshot.supply)
            elif op == 'flags-left':
                push(snapshot.flags_left)
            elif op == 'contact':
                if contact is None:
                    none(4)
                else:
                    for value in contact:
                        push(value)
            # the map
            elif op == 'map':
                y = pop()
                x = pop()
                kind, seen, _attack, _health = snapshot.map_at(x, y)
                push(kind)
                push(seen)
            elif op == 'enemy-at':
                y = pop()
                x = pop()
                kind, _seen, attack, health = snapshot.map_at(x, y)
                if kind == MAP_ENEMY:
                    push(attack)
                    push(health)
                else:
                    none(2)
            elif op in ('nearest-friend', 'nearest-enemy',
                        'nearest-unknown'):
                found = snapshot.nearest(op[len('nearest-'):], origin)
                if found is None:
                    none(3)
                else:
                    for value in found:
                        push(value)
            # the radio
            elif op == 'say':
                w3 = pop()
                w2 = pop()
                w1 = pop()
                result.said.append((item.arg, w1, w2, w3))
            elif op == 'recv':
                if inbox:
                    for value in inbox.pop(0):
                        push(wrap(value))
                    push(-1)
                else:
                    for _ in range(4):
                        push(0)
            elif op == 'flush':
                del inbox[:]
            # the actuators
            elif op == 'move':
                direction = pop()
                if direction in DIRECTIONS.values():
                    result.order = direction
            elif op == 'hold':
                result.order = 'hold'
            elif op == 'sleep':
                result.sleep = max(1, min(MAX_SLEEP, pop()))
                break
            else:   # pragma: no cover - every op the compiler emits is above
                raise AssertionError(f"the machine has no word {op}")
        except _Fault:
            # stopped where it faulted, as at the cap, and the word itself
            # is not charged
            result.ticks -= cost
            result.halted, result.halted_word = item.line, item.word
            break

    if result.halted is not None:
        # a controller that was stopped gives no order: whatever it had
        # decided before the stop was a thought it did not finish
        result.order = None
    total = meter + result.ticks
    result.charged = total // limit
    result.meter = total % limit
    return result
