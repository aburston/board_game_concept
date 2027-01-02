"""What a new game and a newly registered player start with.

A game used to start empty: no board, no unit types, no units. Everything had
to be invented before anything could be played, and invented well, because the
cost of a type and the reach of a unit are not obvious until you have played a
few games. This module holds what a game starts with instead - a board size, a
catalogue of eight types, and an array of twenty-two units built from that
catalogue.

Everything here is a **starting point rather than a fixture**. It is made of
ordinary setup decisions, so a player edits it with the commands they already
have: redefine a type, take a unit back, deploy it somewhere better. Nothing
in it is something a player could not have typed themselves, and nothing here
bypasses a rule - the catalogue is run through `UnitType` and the array is
deployed by `deploy_unit`, so a mistake in these tables is caught by the same
assertions a mistake at the prompt is.

The array is described by **depth from a player's own edge** rather than by
row. Depth 0 is the row at the player's edge, depth 1 the row in front of it
and depth 2 the row in front of that, so one table describes both players and neither the board's size nor which
half a seat holds has to appear in it. Columns are the array's own, from 0 to
7, and `first_column` stands them in the middle of the board. They are not
mirrored, as in chess: the two arrays are reflections and each player faces
their own layout.

Both players hold units of the same names, which the rules allow - a name has
only to be unique within one player's own units - and which nothing above this
needs to tell apart, because an event says whose units it names.

Slow units stand at depth 1 and fast ones at depth 0, which inverts chess. A
unit's reach is its energy divided by its move fare, and a Heavy has five
moves in it while a strike costs five more: deployed at the back of a half it
arrives at the fighting line unable to strike. A Runner has ten moves and
strikes for two. The units that can afford to travel are the ones that can
start further back.
"""

from . import placement
from .sprites import CATALOGUE_SPRITES
from .unit import UnitType, type_cost


# the board a created game is given. The administrator can resize it, and
# resize it again, until setup is committed - this is where a board starts,
# not where it has to stay
DEFAULT_SIZE_X = 16
DEFAULT_SIZE_Y = 16


# the eight types every registered player is given, as (name, symbol, attack,
# health, energy, compute, sight, program). Defining a type spends nothing, so the
# whole catalogue costs a player nothing until they deploy a unit of one of
# its types.
#
# The Wall and the Scout are here on purpose. Both are designs the rules allow
# and nobody builds - attack 0 with no energy, and attack 0 with energy - and
# a default catalogue is the cheapest way to teach that they exist.
#
# Every type with a controller carries a default program, so that a player
# who changes nothing fields an army that plays. Each is written to fit its
# type's per-turn cap - `TICKS_PER_COMPUTE` ticks a point of compute - on
# every turn, which `tests/test_default_army.py` holds it to

# Every default program is C, as `program-language` defines it: what a unit
# remembers is a global with a telling name, each decision is a short
# function whose name says what it decides and whose comment says why, and
# the one number that differs between the types that share a program is a
# `#define` the function that builds the program fills in - `#define NEED 3`
# - as a line the player can read and edit. Directions and map answers are
# the names `unit.h` gives them, never the numbers behind them.

def _fill(text, **values):
    """A program's text with each `@name@` marker filled in."""
    for name, value in values.items():
        text = text.replace(f'@{name}@', str(value))
    return text


# a controller that goes for the nearest enemy flag its army knows of by the
# shorter axis first and round its own units - a square one of its own stands
# on is never stepped onto, because a contest is fought with whoever is in the
# square - and sleeps a turn when it cannot afford both the step and the strike
# it may have to land on arriving. A hunter blocked both ways has run most of
# the program to find out, and sleeps a turn rather than pay to hold - a rest
# costs nothing, and the way may be clear next turn.
#
# Where flags are hidden there may be none it knows of. It then crosses the
# board in its own column, so that an army abreast looks everywhere at once
# rather than crowding after one square, and once it is across - or has stood
# behind one of its own for too long - goes wherever its army has not looked
HUNTER = """\
#include <unit.h>

/* hunter: walk at the nearest enemy flag my army knows of, round my own
 * units, and fight whatever I walk into. While none has been found I look for
 * one: across the board down my own column, then wherever nobody has looked.
 * I set out only when I can afford a step and the strike that may follow it,
 * so that I arrive able to fight; when I cannot, or when my own units stand
 * both ways round, I rest a turn.
 *
 * NEED is a step's fare plus my attack; target() is what I walk at. */

#define NEED @need@
#define PATIENCE 4      /* turns I wait behind my own before I go round */

int way_x;      /* -1 west, 0 level, 1 east: towards the flag */
int way_y;      /* -1 north, 0 level, 1 south */
int row_gap;    /* how far along the row the flag is */
int col_gap;    /* how far down the column */
int ahead;      /* -1 north, 1 south: the way to their edge */
int waited;     /* turns I have stood behind my own while looking */
bool crossed;   /* have I looked down my own column? */

/* what I walk at: a square, or x below 0 when I know of none */
struct point target(void) { return @target@; }

/* a turn's rest: it costs nothing, and the way may be clear next turn */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* is one of my own on the square? */
bool mine(int x, int y) { return map(x, y).kind == FRIEND; }

/* which way, and how far, is the flag from me? */
void aim(struct point flag) {
    struct point me = pos();
    row_gap = flag.x - me.x;
    col_gap = flag.y - me.y;
    way_x = sign(row_gap);
    way_y = sign(col_gap);
}

/* where I look while no flag has been found: the far end of my own column,
 * then the nearest square my army knows nothing of */
struct point search(void) {
    struct point goal = pos();
    int far = extent().h - 1;
    if (ahead == 0) ahead = goal.y * 2 < far ? 1 : -1;
    int edge = ahead > 0 ? far : 0;
    if (goal.y == edge || waited > PATIENCE) crossed = true;
    if (crossed) {
        struct sighting unknown = nearest_unknown();
        goal.x = unknown.x;
        goal.y = unknown.y;
    } else {
        goal.y = edge;
        waited++;                           /* forgotten when I step */
    }
    return goal;
}

/* step along the row towards the flag, unless one of mine is there. On a
 * level row the square looked at is my own, which is mine, so the other
 * axis is tried instead. */
void try_row(void) {
    struct point me = pos();
    if (!mine(me.x + way_x, me.y)) step(way_x > 0 ? EAST : WEST);
}

/* step down the column towards the flag, unless one of mine is there */
void try_col(void) {
    struct point me = pos();
    if (!mine(me.x, me.y + way_y)) {
        waited = 0;
        step(way_y > 0 ? SOUTH : NORTH);
    }
}

int main(void) {
    if (energy() < NEED) rest();
    struct point flag = target();
    if (flag.x < 0) {
        if (flags_left() == 0) rest();      /* nothing left to hunt */
        flag = search();
        if (flag.x < 0) rest();             /* nowhere left to look */
    }
    aim(flag);
    if (abs(row_gap) < abs(col_gap)) {      /* the shorter axis first */
        try_col();
        try_row();
    } else {
        try_row();
        try_col();
    }
    rest();                                 /* my own stand both ways: wait */
}
"""


def hunter(need, target='enemy_flag()'):
    """The hunter for a type whose step and strike cost `need`, walking at
    `target` - a C expression for a `struct point`, with x below 0 for none
    - or the nearest enemy flag its army knows of."""
    return _fill(HUNTER, need=need, target=target)


# the Scout's controller. A Scout strikes nothing, so a step onto an enemy
# is a contest it cannot win and a fare for nothing. The explorer walks at
# the nearest square its army does not know, trying four steps in turn -
# down the column towards it, along the row towards it, and a step aside
# each way - and takes the first onto a square its map calls unknown or
# empty, never onto one of its own, an enemy it knows of, or off the board.
# It remembers how near it has got to what it is looking for: twenty turns
# without getting nearer means the unknown is behind something it cannot
# pass, and it sleeps a hundred turns rather than pace for ever, which is
# what kept a game alive to the cap. Nothing left to find, it sleeps too
EXPLORER = """\
#include <unit.h>

/* explorer: walk at the nearest square my army knows nothing of. I strike
 * nothing, so I step only onto squares my map calls unknown or empty -
 * never onto one of my own, an enemy I know of, or off the board - trying
 * the column towards it, then the row, then a step aside each way. I
 * remember how near I have got: twenty turns without getting nearer means
 * what I am looking for is behind something I cannot pass, and I sleep a
 * hundred turns rather than pace. Nothing left to find, I sleep too.
 *
 * NEED is a step's fare: I have no strike to pay for. */

#define NEED @need@
#define PATIENCE 20     /* turns I will go without getting nearer */

int nearest_yet;    /* how near I have ever been to an unknown square */
int stalled;        /* turns running I have failed to get nearer */
int way_x;          /* -1 west, 0 level, 1 east: towards the unknown */
int way_y;          /* -1 north, 0 level, 1 south */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* the long sleep, for when there is nothing I can reach */
_Noreturn void give_up(void) { sleep(MAX_SLEEP); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* am I nearer than I have ever been? always, before I have seen one */
bool nearer(int d) { return nearest_yet == 0 || d < nearest_yet; }

/* may I step onto the square? yes for one my map calls unknown or empty */
bool may_step(int x, int y) {
    int kind = map(x, y).kind;
    return kind == UNKNOWN || kind == EMPTY;
}

/* which way is the unknown from me? */
void aim(struct sighting unknown) {
    struct point me = pos();
    way_x = sign(unknown.x - me.x);
    way_y = sign(unknown.y - me.y);
}

/* the step down the column towards it, if I may */
void try_col(void) {
    struct point me = pos();
    if (may_step(me.x, me.y + way_y)) step(way_y > 0 ? SOUTH : NORTH);
}

/* the step along the row towards it, if I may */
void try_row(void) {
    struct point me = pos();
    if (may_step(me.x + way_x, me.y)) step(way_x > 0 ? EAST : WEST);
}

/* a step aside to the east, if I may */
void try_east(void) {
    struct point me = pos();
    if (may_step(me.x + 1, me.y)) step(EAST);
}

/* a step aside to the west, if I may */
void try_west(void) {
    struct point me = pos();
    if (may_step(me.x - 1, me.y)) step(WEST);
}

int main(void) {
    if (energy() < NEED) rest();
    struct sighting unknown = nearest_unknown();
    if (unknown.d < 0) give_up();           /* nothing left to find */
    if (nearer(unknown.d)) {
        nearest_yet = unknown.d;
        stalled = 0;
    } else {
        stalled++;
        if (stalled > PATIENCE) give_up();  /* too long: out of my reach */
    }
    aim(unknown);
    try_col();                              /* the first that may, steps */
    try_row();
    try_east();
    try_west();
    rest();                                 /* nowhere to step this turn */
}
"""


def explorer(need=1):
    return _fill(EXPLORER, need=need)


# a controller for the front rank: step towards the enemy's edge whenever a
# step and the strike that may follow are affordable, never onto one of my
# own, and fight whatever the step meets
VANGUARD = """\
#include <unit.h>

/* vanguard: step towards the enemy's edge of the board whenever I can afford
 * the step and the strike that may follow it, never onto a square one of my
 * own stands on, and fight whatever the step meets. Otherwise I rest a turn.
 *
 * NEED is a step's fare plus my attack. */

#define NEED @need@

int ahead;      /* -1 north, 1 south: the way to their edge */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

int main(void) {
    if (energy() < NEED) rest();
    struct point me = pos();
    if (ahead == 0)                         /* I start in my own half */
        ahead = me.y * 2 < extent().h ? 1 : -1;
    int kind = map(me.x, me.y + ahead).kind;
    if (kind == OFF_BOARD) rest();          /* I am at their edge already */
    if (kind == FRIEND) rest();             /* one of mine: wait for it */
    step(ahead > 0 ? SOUTH : NORTH);
}
"""


def vanguard(need):
    return _fill(VANGUARD, need=need)


# a controller that holds its square and sleeps as long as it may, waking
# to strike back when struck, which is combat's doing and not its own
WARDEN = """\
#include <unit.h>

/* warden: hold the square and sleep as long as I may. A blow wakes me, and
 * I strike back - which is combat's doing and not mine. */

int main(void) {
    sleep(MAX_SLEEP);
}
"""


CATALOGUE = (
    # not `#`: that is the glyph an empty square is drawn with, and a wall
    # drawn as one is a wall a player cannot see on their own board
    ('Wall',   'W', 0, 10,  0, 0, 1, None),
    ('Scout',  'o', 0,  2, 12, 6, 6, explorer()),
    ('Pawn',   'p', 1,  4,  2, 3, 1, vanguard(2)),
    ('Runner', 'r', 2,  4, 10, 5, 1, hunter(3)),
    ('Line',   'L', 3,  6, 12, 4, 1, hunter(5)),
    ('Lance',  '!', 8,  2, 10, 4, 1, hunter(9)),
    ('Keep',   'K', 1, 10,  5, 8, 1, WARDEN),
    ('Heavy',  'H', 5, 10, 15, 4, 1, hunter(8)),
)


# the twenty-two units, as (depth, column, type name, unit name). Depth 2 is
# the row nearest the enemy and takes six that go looking for the flag: two
# Runners outside two Lances outside two Lines, with the corners left open.
# Depth 1 is the row in front of the player's own edge and takes the units whose programs
# leave it - the Pawns, the Lines and the Heavies - so that nothing in the
# row behind stands behind a unit that never moves; depth 0 is the edge
# itself and takes the Runners and Scouts, which follow the front rank out,
# the Keeps, one of which carries the flag, and the Walls beside them, where
# what a wall cannot do - move - is what a flag's flanks want. The first
# array had the Walls in front and the Lines behind, and the programmed
# series showed what that fields: the two Heavies walk out alone and twelve
# units stand boxed in for the rest of the game.
#
# Every row is **symmetric about the middle of the board**: what stands in
# column x stands in column 7 - x as well. A lopsided army reads as a mistake,
# and there is no reason for one flank to be stronger than the other before
# anybody has moved. That is what puts a pair of Keeps in the middle - eight
# columns leave no middle square for one
ARRAY = (
    (2, 1, 'Runner', 'runner3'),
    (2, 2, 'Lance', 'lance1'),
    (2, 3, 'Line', 'line3'),
    (2, 4, 'Line', 'line4'),
    (2, 5, 'Lance', 'lance2'),
    (2, 6, 'Runner', 'runner4'),
    (1, 0, 'Pawn', 'pawn1'),
    (1, 1, 'Pawn', 'pawn2'),
    (1, 2, 'Line', 'line1'),
    (1, 3, 'Heavy', 'heavy1'),
    (1, 4, 'Heavy', 'heavy2'),
    (1, 5, 'Line', 'line2'),
    (1, 6, 'Pawn', 'pawn3'),
    (1, 7, 'Pawn', 'pawn4'),
    (0, 0, 'Runner', 'runner1'),
    (0, 1, 'Scout', 'scout1'),
    (0, 2, 'Wall', 'wall1'),
    (0, 3, 'Keep', 'keep1'),
    (0, 4, 'Keep', 'keep2'),
    (0, 5, 'Wall', 'wall2'),
    (0, 6, 'Scout', 'scout2'),
    (0, 7, 'Runner', 'runner2'),
)


# the unit the flag is set on. The Keeps are the least mobile things in the
# array and stand behind the Heavies, which is where a flag wants to be. There
# are two because the array is symmetric and an eight-wide row has no middle
# square for a single one; the left of the pair carries it, so which does is
# the rules' to say rather than an accident of how a list is held
FLAG_UNIT = 'keep1'


def types():
    """The catalogue, as the records a player's types are held in.

    Built through `UnitType` like any type a player defines, so a statistic
    mistyped in the table above fails here rather than reaching a game that
    cannot be read.
    """
    return {
        name: {
            'name': name,
            'symbol': symbol,
            'attack': attack,
            'health': health,
            'energy': energy,
            'compute': compute,
            'sight': sight,
            'program': program,
            'sprite': CATALOGUE_SPRITES[name],
            'obj': UnitType(name, symbol, attack, health, energy, compute,
                            program, sprite=CATALOGUE_SPRITES[name],
                            sight=sight),
        }
        for name, symbol, attack, health, energy, compute, sight, program
        in CATALOGUE
    }


def cost():
    """What the array costs to deploy.

    Derived from the tables rather than written down as a number, so the two
    cannot come apart: a type made dearer or a unit added is charged here at
    once.
    """
    designs = {name: type_cost(attack, health, energy, compute, sight)
               for name, _symbol, attack, health, energy, compute, sight,
               _program in CATALOGUE}
    return sum(designs[type_name] for _depth, _x, type_name, _name in ARRAY)


def _depths():
    """How deep the array reaches, in rows."""
    return max(depth for depth, _x, _type, _name in ARRAY) + 1


def _columns():
    """How wide the array reaches, in columns."""
    return max(x for _depth, x, _type, _name in ARRAY) + 1


def first_column(size_x):
    """The column of the board an army's own column 0 stands in.

    An army is written in eight columns, the default array and every army the
    campaign ships alike, and stands in the middle of the board. Where an odd
    column is left over it is on the right.
    """
    return max(0, (int(size_x) - _columns()) // 2)


def rows_for(player_number, player_numbers, size_y):
    """The rows this player's array stands in, nearest their edge first.

    Depth is turned into a row here and nowhere else. The lower-numbered of
    the two players takes the top half, which `placement` also says, so their
    depth 0 is row 0; the other player's depth 0 is the last row.

    Answers None where there is no array to place - any player count but two,
    or a session that is not one of the two placing players.
    """
    placing = placement._placing(player_numbers)
    if placing is None or int(player_number) not in placing:
        return None
    if int(player_number) == placing[0]:
        return [depth for depth in range(_depths())]
    return [int(size_y) - 1 - depth for depth in range(_depths())]


def fits(player_number, player_numbers, size_x, size_y):
    """Whether this player's array can stand where it is meant to.

    Every square of it must be on the board and inside the area `placement`
    allows this player, because an array that cannot be committed as it stands
    is worse than no array: it hands a player twenty-two units and a refusal.
    """
    rows = rows_for(player_number, player_numbers, size_y)
    if rows is None:
        return False
    if int(size_x) < _columns():
        return False
    allowed = placement.rows(player_number, player_numbers, size_y)
    return all(row in allowed for row in rows)


def placements(player_number, player_numbers, size_x, size_y):
    """Where this player's array stands, as (type name, unit name, x, y).

    Empty where the array does not fit, so a caller that deploys what this
    returns deploys nothing rather than part of an army.
    """
    if not fits(player_number, player_numbers, size_x, size_y):
        return []
    rows = rows_for(player_number, player_numbers, size_y)
    first = first_column(size_x)
    return [(type_name, name, first + x, rows[depth])
            for depth, x, type_name, name in ARRAY]
