"""Rule programs: a type's controller as an ordered list of rules.

A campaign player programs a type by choosing, not by typing: a program is a
list of rules, each one condition and one action from a fixed vocabulary.
Each turn the rules are tried in order. A rule whose condition does not hold
is passed over; an action that settles the turn - a step, a hold, a sleep -
ends the thinking; and an action that cannot be carried out, or that never
settles a turn, passes on to the next rule.

Nothing below this module knows that rules exist. A rule list is turned
into C against `unit.h`, and from there it is a program like any other: the
game's own compiler checks it and prices it, the machine runs it, and the
record says which of its lines ran. This module is where the two meet - the
vocabulary, the C each entry becomes, what a rule costs, and what a turn's
run did with each rule, read back off the lines.

Three properties of the C are relied on and tested:

- it is a pure function of the type's statistics and the rule list, so the
  same rules always become the same text;
- every rule is two lines of `main` of its own, the line that tests and the
  line that acts, which is all that pricing and the reading of a run need;
- it holds no loop, so the most a turn can cost is the longest path through
  the compiled code and can be worked out rather than guessed.
"""

import re
from collections import namedtuple

from . import compiler
from .army import DEFAULT_SIZE_X
from .board import SUPPLY
from .program import MAX_SLEEP, TICKS_PER_COMPUTE, ProgramError, cap

# how many rules a program may hold
MAX_RULES = 16

# the most compute a type may have
MAX_COMPUTE = 20

# the last step of the ladder: every entry is unlocked by it or before it
LAST_STEP = 8

# the signals units may send each other, by name. A signal is sent as the
# first word of a message to `all`, as a bit, so that what a unit heard in a
# turn is the bits of every signal among its messages
SIGNALS = ('alarm', 'advance', 'retreat', 'rally')

# how many waiting messages a unit reads before it empties its inbox. A
# program holds no loop, so the reads are written out, and this is how many
# there are: a unit hears the signals among the first eight messages that
# were waiting, which is every message when no more than eight friends told
HEARS = 8

# the amounts `my energy is below` takes by name, worked out from the type
STEP = 'step'
STEP_AND_STRIKE = 'step_and_strike'

CONDITION = 'condition'
ACTION = 'action'

# an argument: its kind, and for a number the range it is held to
Argument = namedtuple('Argument', 'kind low high')
NUMBER = 'number'
AMOUNT = 'amount'       # a number, or a named amount worked out from the type
SIGNAL = 'signal'
ORDER = 'order'         # one of ORDERS, with the place it needs if any

# one entry of the vocabulary. `words` is how it reads, with `{}` where its
# argument goes; `step` is the step of the ladder that unlocks it; `code`
# is the C it becomes, with `{}` where the argument goes; `needs` names the
# helper functions that C calls; `settles` says whether the action may end
# the turn's thinking (every action but telling, ordering and reporting may);
# and `squad` whether it names a squad, which its words
# and its code take before the argument
Entry = namedtuple('Entry', 'kind id words step argument code needs settles '
                            'squad', defaults=(False,))


def _condition(id_, words, step, code, argument=None, needs=()):
    return Entry(CONDITION, id_, words, step, argument, code, tuple(needs),
                 False)


def _action(id_, words, step, code, argument=None, needs=(), settles=True):
    return Entry(ACTION, id_, words, step, argument, code, tuple(needs),
                 settles)


# a move: what it does said in words, and the helper it is. Every move comes
# twice: as itself, which never steps onto a square one of my own stands
# on and says so, and as its forced twin, which may, and says that. The
# twin is the same helper written with `_forced` after every name it uses,
# and the steps it takes allowed a friend's square as well as the others,
# so that the two do the same thing everywhere but there. A twin is
# unlocked with its move, and not before step 2, when there is first more
# than one unit to tread on
FORCED = '_forced'


def _moves(id_, words, step, helper):
    return (
        _action(id_, f'{words}, not onto my own', step, f'{helper}();',
                needs=[helper]),
        _action(f'force_{id_}', f'{words}, even onto my own', max(step, 2),
                f'{helper}{FORCED}();', needs=[helper + FORCED]),
    )


_FORWARD, _FORCE_FORWARD = _moves('forward', 'step forward', 1, 'forward')

VOCABULARY = (
    # --- step 1: four numbers, walking, and waiting for energy
    _condition('always', 'always', 1, 'true'),
    _FORWARD,
    _condition('energy_below', 'my energy is below {}', 1, 'energy() < {}',
               Argument(AMOUNT, 1, 100)),
    _action('sleep', 'sleep {}', 1, 'sleep({});',
            Argument(NUMBER, 1, MAX_SLEEP)),
    # --- step 2: a second type, and a unit that stands its ground
    _action('hold', 'hold', 2, 'stay();', needs=['stay']),
    _FORCE_FORWARD,
    # --- step 3: going at a flag that is shown, and going round
    *_moves('to_enemy_flag', 'step towards the enemy flag', 3,
            'to_enemy_flag'),
    *_moves('left', 'step left', 3, 'left'),
    *_moves('right', 'step right', 3, 'right'),
    _condition('no_enemy_flag', 'no enemy flag is left', 3,
               'flags_left() == 0'),
    # --- step 4: a flag carrier that stays home
    _condition('carry_flag', 'I carry the flag', 4, 'has_flag()'),
    _condition('fought', 'I fought last turn', 4, 'contact().x >= 0'),
    _action('sleep_long', 'sleep as long as I may', 4, 'sleep(MAX_SLEEP);'),
    *_moves('to_my_flag', 'step towards my flag', 4, 'to_my_flag'),
    _condition('supply_below', "my flag's supply is below {}", 4,
               'flag_supply() < {}', Argument(NUMBER, 1, SUPPLY)),
    # --- step 5: several units and their roles
    _condition('friend_ahead', 'one of my own is ahead of me', 5,
               'friend_ahead()', needs=['friend_ahead']),
    _condition('number_of_type', 'I am number {} of my type', 5,
               'me() == {} - 1', Argument(NUMBER, 1, 16)),
    _condition('health_below', 'my health is below {}', 5, 'health() < {}',
               Argument(NUMBER, 1, 10)),
    *_moves('back', 'step back', 5, 'back'),
    # --- step 6: a flag that has to be found, the map, and scouting
    _condition('flag_not_found', 'no enemy flag has been found', 6,
               'flag_not_found()', needs=['flag_not_found']),
    *_moves('explore', 'explore', 6, 'explore'),
    _condition('nothing_unknown', 'nothing unknown is left', 6,
               'nearest_unknown().d < 0'),
    _condition('enemy_within', 'an enemy is known within {} squares', 6,
               'enemy_within({})', Argument(NUMBER, 1, 18),
               needs=['enemy_within']),
    _condition('flag_within', 'the enemy flag is within {} squares', 6,
               'flag_within({})', Argument(NUMBER, 1, 18),
               needs=['flag_within']),
    *_moves('to_enemy', 'step towards the nearest known enemy', 6,
            'to_enemy'),
    *_moves('from_enemy', 'step away from the nearest known enemy', 6,
            'from_enemy'),
    # --- step 7: the radio
    _action('tell', 'tell everyone {}', 7, 'say("all", {}, 0, 0);',
            Argument(SIGNAL, None, None), settles=False),
    _condition('heard', 'I heard {}', 7, '(heard & {}) != 0',
               Argument(SIGNAL, None, None), needs=['listen']),
)

# ------------------------------------------------------------- command

# the cards by which one unit commands others. They are unlocked by the levels
# of Command, which count on from the steps: level 1 is 9 here.
#
# An order is a message whose second number holds the squad it is for and what
# it says, and whose third is the place it names. A report is one whose second
# is above every order's and holds the squad it is from, and whose third says
# whether the unit is where its order leads. Either has 0 for its first number,
# which is where a signal is, and a signal has 0 for its second: neither is
# taken for the other
EVERYONE = 'everyone'

# one order: its number in a message, how it reads, the step that unlocks it
# the ranges of the place it asks for - none, a row, or a column and a row - and
# what it is called where it is listed.
# A row is counted from the army's own edge and a column from the left
Order = namedtuple('Order', 'id number words step place label')

# the campaign's board, which is square
ROW = (1, DEFAULT_SIZE_X)
# a place is one number in a message: its column this many times over, and its
# row. It is more than there are rows, so that the last row is not lost
ACROSS = 32

ORDERS = {order.id: order for order in (
    Order('flag', 1, 'take their flag', 9, (), 'take their flag'),
    Order('hold', 2, 'hold', 9, (), 'hold'),
    Order('guard', 3, 'guard my flag', 10, (), 'guard my flag'),
    Order('line', 4, 'form a line on row {}', 11, (ROW,),
          'form a line on a row'),
    Order('back', 5, 'fall back', 13, (), 'fall back'),
    Order('goto', 6, 'go to column {}, row {}', 14, (ROW, ROW),
          'go to a square'),
    Order('meet', 7, 'meet the nearest enemy', 15, (),
          'meet the nearest enemy'),
)}
WORDS = 16              # each squad's orders are this many numbers apart
REPORT = 1000           # and its reports, this and the number of the squad

# how many messages a unit whose cards ask how a squad is reads: its soldiers
# all report to it, so it hears more than the rest
ASKER_HEARS = 16

COMMAND = (
    # --- level 1: nobody moves until told
    Entry(ACTION, 'order', 'order {} to {}', 9, Argument(ORDER, None, None),
          'order({}, {}, {});', ('order',), False, True),
    _action('obey', 'do as I was told', 9, 'obey();', needs=['obey']),
    # --- level 3: together, by the clock
    _condition('turn', 'it is turn {} or later', 11, 'turn() >= {}',
               Argument(NUMBER, 1, 100)),
    # --- level 4: together, when they are ready
    _action('report', 'report to headquarters', 12, 'report();',
            needs=['report'], settles=False),
    Entry(CONDITION, 'formed_up', '{} has formed up', 12, None,
          'formed_up({})', ('formed_up',), False, True),
    # --- level 5: again, when the first of them are spent
    Entry(CONDITION, 'fewer_left', '{} has fewer than {} left', 13,
          Argument(NUMBER, 1, 16), 'fewer_left({}, {})', ('fewer_left',),
          False, True),
    # --- level 7: home, when it is home that is attacked
    _condition('flag_threatened',
               'the nearest enemy is within {} squares of my flag', 15,
               'flag_threatened({})', Argument(NUMBER, 1, 20),
               needs=['flag_threatened']),
    # --- level 8: what to do when nobody says
    _condition('silence', 'I have heard no order for {} turns', 16,
               'turn() - told_at >= {}', Argument(NUMBER, 1, 100),
               needs=['hear']),
    _condition('no_orders', 'I have no orders', 16, 'standing == 0',
               needs=['hear']),
)

EVERY = VOCABULARY + COMMAND
CONDITIONS = {entry.id: entry for entry in EVERY if entry.kind == CONDITION}
ACTIONS = {entry.id: entry for entry in EVERY if entry.kind == ACTION}

# who stands in a formation, for the cards that name them: `squads` is the
# number each squad goes by in a message, from 1, by the name of its type;
# `mine` the squad of the type whose program this is; `askers` the names of
# the units whose cards ask how a squad is, which are who a report is for; and
# `orders` the numbers of the orders somebody here may give that squad, or None
# where any may come. The last changes nothing the program does, only what it
# is said to cost
Field = namedtuple('Field', 'squads mine askers orders', defaults=(None,))
NOBODY = Field({}, None, ())


def asks_of_squads(rules):
    """Whether a rule list asks how a squad is, so that reports are for it."""
    return any(CONDITIONS[rule['when']['id']].squad for rule in rules)


def field_of(squad_of, units, rules_of, name):
    """The field a type's program is made for: `squad_of` is each type's squad
    by its name, `units` the formation, `rules_of` each type's rules by its
    name, and `name` the type."""
    standing = sorted({squad_of[unit['type']] for unit in units})
    numbers = {squad: number for number, squad in enumerate(standing, 1)}
    askers = tuple(sorted(
        unit['name'] for unit in units
        if asks_of_squads(rules_of[unit['type']])))
    given = {ORDERS[rule['do']['value']].number for unit in units
             for rule in rules_of[unit['type']]
             if rule['do']['id'] == 'order'
             and rule['do']['squad'] in (squad_of[name], EVERYONE)}
    return Field(numbers, squad_of[name], askers, tuple(sorted(given)))


def about_squads(rules, renamed):
    """A rule list with the squads its cards name called by other names:
    `renamed` maps the old to the new."""
    return [{side: (dict(part, squad=renamed[part['squad']])
                    if part.get('squad') in renamed else part)
             for side, part in rule.items()} for rule in rules]


def message(words, squads):
    """What the three numbers of a message say, as `(squad, order, place)`
    for an order, `(squad, None, in place)` for a report, or None for a
    signal. `squads` is the number each squad goes by, as a `Field` has it."""
    _signal, what, where = words
    called = {number: squad for squad, number in squads.items()}
    if what > REPORT:
        squad = called.get(what - REPORT)
        return None if squad is None else (squad, None, where > 100)
    squad = called.get(what // WORDS)
    order = next((order for order in ORDERS.values()
                  if order.number == what % WORDS), None)
    if squad is None or order is None:
        return None
    if order.id == 'back':
        where = None
    elif len(order.place) == 2:
        where = [where // ACROSS, where % ACROSS]
    return squad, order.id, where if order.place else None


def order_said(order, place=None):
    """An order in words, with its place: `form a line on row 5`."""
    return ORDERS[order].words.format(
        *(place if isinstance(place, list) else [place]))


def twin(entry):
    """The move a forced move is the twin of, or None for any other entry."""
    move = entry.id.removeprefix('force_')
    return move if move != entry.id and move in ACTIONS else None


# ------------------------------------------------------------- the helpers

# every helper function a rule's C may call: the globals it keeps, the
# helpers it calls in turn, and its text. A program is given only the ones
# its rules use, in the order they stand here, which is an order in which
# everything a helper calls stands above it.
#
# Three of them keep memory the player does not see. `facing` remembers
# which way the enemy's edge is, looked at once from the square the unit was
# deployed on, which is always in its own half. `explore` remembers how near
# it has got to the unknown square it is after, with the stock explorer's
# patience of twenty turns; unlike the stock explorer it starts counting
# afresh each time it steps onto an unknown square, so that an explorer
# that is finding things goes on and only one that is shut out gives up.
# `listen` keeps what the unit heard this turn.
_Helper = namedtuple('_Helper', 'name globals needs text')

_HELPERS = (
    _Helper('stay', (), (), """\
/* hold this square: the order that ends my turn */
_Noreturn void stay(void) { hold(); halt(); }
"""),
    _Helper('facing', ('int ahead;        /* -1 north, 1 south: the way to '
                       'the enemy\'s edge */',), (), """\
/* which way is the enemy's edge? I look once, from the square I was
 * deployed on, which is in my own half, and remember */
int facing(void) {
    if (ahead == 0) ahead = pos().y * 2 < extent().h ? 1 : -1;
    return ahead;
}
"""),
    _Helper('fight_step', (), (), """\
/* step onto a square and end my turn, unless one of my own stands on it or
 * it is off the board. An enemy's square is stepped onto: that is a fight */
void fight_step(int x, int y, int direction) {
    int kind = map(x, y).kind;
    if (kind != FRIEND && kind != OFF_BOARD) { move(direction); halt(); }
}
"""),
    _Helper('careful_step', (), (), """\
/* step onto a square and end my turn, if my army's map calls it unknown or
 * empty: never onto an enemy I know of, one of my own, or off the board */
void careful_step(int x, int y, int direction) {
    int kind = map(x, y).kind;
    if (kind == UNKNOWN || kind == EMPTY) { move(direction); halt(); }
}
"""),
    _Helper('walk_at', (), ('fight_step',), """\
/* a step towards a square: the direction of the longer gap first, then the
 * other. On a level axis the square looked at is my own, which is mine, so
 * that way is not taken */
void walk_at(int x, int y) {
    struct point me = pos();
    int gap_x = x - me.x;
    int gap_y = y - me.y;
    if (abs(gap_x) < abs(gap_y)) {
        fight_step(me.x, me.y + sign(gap_y), gap_y > 0 ? SOUTH : NORTH);
        fight_step(me.x + sign(gap_x), me.y, gap_x > 0 ? EAST : WEST);
    } else {
        fight_step(me.x + sign(gap_x), me.y, gap_x > 0 ? EAST : WEST);
        fight_step(me.x, me.y + sign(gap_y), gap_y > 0 ? SOUTH : NORTH);
    }
}
"""),
    _Helper('forward', (), ('facing', 'fight_step'), """\
/* a step towards the enemy's edge */
void forward(void) {
    struct point me = pos();
    int way = facing();
    fight_step(me.x, me.y + way, way > 0 ? SOUTH : NORTH);
}
"""),
    _Helper('back', (), ('facing', 'fight_step'), """\
/* a step towards my own edge */
void back(void) {
    struct point me = pos();
    int way = 0 - facing();
    fight_step(me.x, me.y + way, way > 0 ? SOUTH : NORTH);
}
"""),
    _Helper('left', (), ('facing', 'fight_step'), """\
/* a step to my left, as I face the enemy's edge */
void left(void) {
    struct point me = pos();
    int way = facing();
    fight_step(me.x + way, me.y, way > 0 ? EAST : WEST);
}
"""),
    _Helper('right', (), ('facing', 'fight_step'), """\
/* a step to my right, as I face the enemy's edge */
void right(void) {
    struct point me = pos();
    int way = facing();
    fight_step(me.x - way, me.y, way > 0 ? WEST : EAST);
}
"""),
    _Helper('friend_ahead', (), ('facing',), """\
/* is one of my own on the next square towards the enemy's edge? */
bool friend_ahead(void) {
    struct point me = pos();
    return map(me.x, me.y + facing()).kind == FRIEND;
}
"""),
    _Helper('to_enemy_flag', (), ('walk_at',), """\
/* a step towards the nearest enemy flag my army knows of, if any */
void to_enemy_flag(void) {
    struct point flag = enemy_flag();
    if (flag.x >= 0) walk_at(flag.x, flag.y);
}
"""),
    _Helper('to_my_flag', (), ('walk_at',), """\
/* a step towards my own flag */
void to_my_flag(void) {
    struct point flag = my_flag();
    if (flag.x >= 0) walk_at(flag.x, flag.y);
}
"""),
    _Helper('to_enemy', (), ('walk_at',), """\
/* a step towards the nearest enemy my army knows of, if it knows of one */
void to_enemy(void) {
    struct sighting enemy = nearest_enemy();
    if (enemy.d >= 0) walk_at(enemy.x, enemy.y);
}
"""),
    _Helper('from_enemy', (), ('careful_step',), """\
/* a careful step away from the nearest enemy my army knows of: directly
 * away along the longer gap first, then along the other */
void from_enemy(void) {
    struct sighting enemy = nearest_enemy();
    if (enemy.d < 0) return;
    struct point me = pos();
    int gap_x = me.x - enemy.x;
    int gap_y = me.y - enemy.y;
    if (abs(gap_x) < abs(gap_y)) {
        careful_step(me.x, me.y + sign(gap_y), gap_y > 0 ? SOUTH : NORTH);
        careful_step(me.x + sign(gap_x), me.y, gap_x > 0 ? EAST : WEST);
    } else {
        careful_step(me.x + sign(gap_x), me.y, gap_x > 0 ? EAST : WEST);
        careful_step(me.x, me.y + sign(gap_y), gap_y > 0 ? SOUTH : NORTH);
    }
}
"""),
    _Helper('enemy_within', (), (), """\
/* does my army know of an enemy within this many steps of me? */
bool enemy_within(int steps) {
    struct sighting enemy = nearest_enemy();
    return enemy.d >= 0 && enemy.d <= steps;
}
"""),
    _Helper('flag_not_found', (), (), """\
/* does an enemy flag still stand, and my army know where none is? */
bool flag_not_found(void) {
    return enemy_flag().x < 0 && flags_left() > 0;
}
"""),
    _Helper('flag_within', (), (), """\
/* is an enemy flag my army knows of within this many steps of me? */
bool flag_within(int steps) {
    struct point flag = enemy_flag();
    return flag.x >= 0 && dist(flag.x, flag.y) <= steps;
}
"""),
    _Helper('explore_memory', (
        'int nearest_yet;  /* how near I have been to the unknown square I '
        'am after */',
        'int stalled;      /* turns running I have failed to get nearer */',
    ), (), ''),
    _Helper('scout_step', (), ('explore_memory',), """\
/* a careful step for an explorer, which ends my turn. Stepping onto a
 * square my army knows nothing of is what I am for: it will be known next
 * turn, so I forget how near I had got and start after the next one */
void scout_step(int x, int y, int direction) {
    int kind = map(x, y).kind;
    if (kind == UNKNOWN) nearest_yet = 0;
    if (kind == UNKNOWN || kind == EMPTY) { move(direction); halt(); }
}
"""),
    _Helper('explore', (), ('explore_memory', 'scout_step'), """\
/* a careful step towards the nearest square my army knows nothing of: down
 * the column towards it, along the row, then a step aside each way. I
 * remember how near I have got; twenty turns no nearer and it is behind
 * something I cannot pass, so I sleep as long as I may rather than pace.
 * Nothing left to find, I sleep too */
void explore(void) {
    struct sighting unknown = nearest_unknown();
    if (unknown.d < 0) sleep(MAX_SLEEP);
    if (nearest_yet == 0 || unknown.d < nearest_yet) {
        nearest_yet = unknown.d;
        stalled = 0;
    } else {
        stalled++;
        if (stalled > 20) sleep(MAX_SLEEP);
    }
    struct point me = pos();
    int way_x = sign(unknown.x - me.x);
    int way_y = sign(unknown.y - me.y);
    scout_step(me.x, me.y + way_y, way_y > 0 ? SOUTH : NORTH);
    scout_step(me.x + way_x, me.y, way_x > 0 ? EAST : WEST);
    scout_step(me.x + 1, me.y, EAST);
    scout_step(me.x - 1, me.y, WEST);
}
"""),
    _Helper('listen', ('int heard;        /* the signals among the messages '
                       'that were waiting */',), (), (
        """\
/* read what was waiting for me and empty the inbox, so that a signal is
 * heard on one turn and not again. No loop: the first %d messages are
 * read, which is all of them unless more than %d were waiting */
void listen(void) {
    struct message said;
    heard = 0;
""" % (HEARS, HEARS)
        + ''.join('    said = recv(); if (!said.ok) return; '
                  'heard = heard | said.a;\n' for _ in range(HEARS))
        + """\
    flush();
}
""")),
)

# the steps a move ends in, forced: each takes what its plain step takes
# and a friend's square as well. My own square is never stepped onto - the
# map calls it a friend's - which is what a step along an axis with no gap
# would look at
_FORCED_STEPS = {
    'fight_step': """\
/* step onto a square and end my turn, unless it is off the board - one of
 * my own on it included, who is fought if it does not move off first. An
 * enemy's square is stepped onto: that is a fight */
void fight_step_forced(int x, int y, int direction) {
    struct point me = pos();
    if (x == me.x && y == me.y) return;
    if (map(x, y).kind != OFF_BOARD) { move(direction); halt(); }
}
""",
    'careful_step': """\
/* step onto a square and end my turn, if my army's map calls it unknown or
 * empty or shows one of my own on it: never onto an enemy I know of, or off
 * the board */
void careful_step_forced(int x, int y, int direction) {
    struct point me = pos();
    if (x == me.x && y == me.y) return;
    int kind = map(x, y).kind;
    if (kind == UNKNOWN || kind == EMPTY || kind == FRIEND) {
        move(direction);
        halt();
    }
}
""",
    'scout_step': """\
/* a careful step for an explorer, which ends my turn: onto a square my
 * army knows nothing of, or empty, or one of my own's. Stepping onto a
 * square it knows nothing of is what I am for, so I forget how near I had
 * got and start after the next one */
void scout_step_forced(int x, int y, int direction) {
    struct point me = pos();
    if (x == me.x && y == me.y) return;
    int kind = map(x, y).kind;
    if (kind == UNKNOWN) nearest_yet = 0;
    if (kind == UNKNOWN || kind == EMPTY || kind == FRIEND) {
        move(direction);
        halt();
    }
}
""",
}

# every helper a move is made of: these have twins, and a twin calls the
# twins of the ones it calls
_TWINNED = ('fight_step', 'careful_step', 'scout_step', 'walk_at', 'forward',
            'back', 'left', 'right', 'to_enemy_flag', 'to_my_flag', 'to_enemy',
            'from_enemy', 'explore')


def _twin(helper):
    """A helper's forced twin: its text with every twinned name it uses
    given `_forced`, or, for a step, the forced step written above."""
    if helper.name in _FORCED_STEPS:
        text = _FORCED_STEPS[helper.name]
    else:
        text = re.sub(r'\b(%s)\b' % '|'.join(_TWINNED),
                      lambda found: found.group(1) + FORCED, helper.text)
    needs = tuple(name + FORCED if name in _TWINNED else name
                  for name in helper.needs)
    return _Helper(helper.name + FORCED, helper.globals, needs, text)


# the twins are written after everything else, in the order of the helpers
# they mirror, which puts every one below what it calls
_HELPERS = _HELPERS + tuple(_twin(helper) for helper in _HELPERS
                            if helper.name in _TWINNED)

_HELPER = {helper.name: helper for helper in _HELPERS}

# the helpers of the command cards that are the same for every formation. The
# rest - listening, ordering everyone and reporting - name who stands in it,
# and are written for it by `_commanding`
_COMMAND_HELPERS = (
    _Helper('nobody', (), (), """\
/* a card about a squad that is not in this formation does nothing */
void nobody(void) { }
"""),
    _Helper('row_of', (), ('facing',), """\
/* a row counted from my own edge, 1 the nearest, as the board counts it */
int row_of(int row) { return facing() > 0 ? row - 1 : extent().h - row; }
"""),
    _Helper('in_place', (), ('hear', 'row_of'), """\
/* am I where the order that stands leads? */
bool in_place(void) {
    switch (standing) {
    case 2: return true;
    case 3: return dist(my_flag().x, my_flag().y) <= 1;
    case 4: return pos().y == row_of(place);
    case 5: return abs(pos().y - row_of(1)) <= 1;
    case 6: return dist(place / @across@ - 1, row_of(place % @across@)) <= 1;
    }
    return false;
}
"""),
    _Helper('to_line', (), ('row_of', 'fight_step'), """\
/* a step to the row I was told: straight at it, or aside where that is
 * closed, half of a squad trying one side first and half the other */
void to_line(void) {
    struct point me_at = pos();
    int way = sign(row_of(place) - me_at.y);
    int aside = me() % 2 == 0 ? 1 : -1;
    fight_step(me_at.x, me_at.y + way, way > 0 ? SOUTH : NORTH);
    fight_step(me_at.x + aside, me_at.y, aside > 0 ? EAST : WEST);
    fight_step(me_at.x - aside, me_at.y, aside > 0 ? WEST : EAST);
}
"""),
    _Helper('obey', (), ('stay', 'in_place', 'to_enemy_flag', 'to_my_flag',
                         'to_line', 'walk_at', 'to_enemy'), """\
/* carry out the order that stands; there, I hold. With no order, or no way
 * on, this does nothing and my next rule is tried */
void obey(void) {
    if (in_place()) stay();
    switch (standing) {
    case 1: to_enemy_flag(); break;
    case 3: to_my_flag(); break;
    case 4: to_line(); break;
    case 5: to_line(); break;               /* the place is my first row */
    case 6: walk_at(place / @across@ - 1, row_of(place % @across@)); break;
    case 7: to_enemy(); break;
    }
}
"""),
    _Helper('formed_up', (), ('hear',), """\
/* has a squad formed up? From the first turn on which all of it that
 * reported was in place, and from then on: a squad sent on from its line has
 * still formed up */
bool formed_up(int squad) {
    int count = reports[squad];
    if (count > 0 && count % 100 == count / 100) formed[squad] = true;
    return formed[squad];
}
"""),
    _Helper('fewer_left', (), ('hear',), """\
/* has a squad fewer than so many left? It must have reported once, and be
 * short on this turn and the last: one that only rested a turn is not gone */
bool fewer_left(int squad, int many) {
    return known[squad] && reports[squad] % 100 < many
        && before[squad] % 100 < many;
}
"""),
    _Helper('flag_threatened', (), (), """\
/* is the enemy nearest to me, of those my army knows, this near my flag? */
bool flag_threatened(int squares) {
    struct sighting enemy = nearest_enemy();
    struct point flag = my_flag();
    if (enemy.x < 0 || flag.x < 0) return false;
    return abs(enemy.x - flag.x) + abs(enemy.y - flag.y) <= squares;
}
"""),
)
_COMMAND_HELPERS = tuple(
    helper._replace(text=helper.text.replace('@across@', str(ACROSS)))
    for helper in _COMMAND_HELPERS)


def _commanding(field, asks, counts, listens_for):
    """The helpers of the command cards, written for a formation. `asks` is
    whether the program asks how a squad is, `counts` whether it asks how many
    are left and `listens_for` whether it asks how long since an order."""
    mine = field.squads.get(field.mine, 0)
    many = len(field.squads) + 1
    globals_ = [
        'int standing;     /* the order that stands, 0 for none */',
        'int place;        /* the place it names */',
    ]
    clear = ''
    note = ''
    if asks:
        globals_ += [
            f'int reports[{many}];  /* of each squad, how many reported this '
            f'turn, and 100 more',
            '                   * for each of them that was in place */',
            f'bool formed[{many}];  /* whether each has formed up */']
        clear = ''.join(f'    reports[{number}] = 0;\n'
                        for number in field.squads.values())
        if counts:
            globals_ += [
                f'int before[{many}];   /* the same, the turn before */',
                f'bool known[{many}];   /* whether each has ever reported */']
            clear = ''.join(
                f'    before[{number}] = reports[{number}]; '
                f'if (reports[{number}] > 0) known[{number}] = true;\n'
                for number in field.squads.values()) + clear
        note = (f'if (word > {REPORT}) '
                f'reports[word - {REPORT}] += said.c; else ')
    when = ''
    if listens_for:
        globals_.append('int told_at;      /* the turn that order was given */')
        when = ' told_at = turn() - 1;'
    many_read = ASKER_HEARS if asks else HEARS
    low = mine * WORDS
    read = (f'    said = recv(); if (!said.ok) return; word = said.b; {note}'
            f'if (word > {low} && word < {low + WORDS}) '
            f'{{ standing = word - {low}; place = said.c;{when} }}\n')
    told = ''.join(f'    order({number}, what, where);\n'
                   for number in field.squads.values())
    reported = ''.join(
        f'    say("{name}", 0, {REPORT + mine}, at);\n'
        for name in field.askers)
    return (
        _Helper('hear', tuple(globals_), (), f"""\
/* read what was waiting for me: the last order for my squad is the
 * one that stands{', and each report is counted' if asks else ''}. No loop: {many_read} messages at most */
void hear(void) {{
    struct message said;
    int word;
{clear}{read * many_read}    flush();
}}
"""),
        _Helper('order', (
            f'int told[{many}];     /* the turn each squad last had an order '
            'from me */',), (), """\
/* give a squad an order, if it has had none from me this turn: the first of
 * my cards to order it is the one that counts */
void order(int squad, int what, int where) {
    if (told[squad] == turn()) return;
    told[squad] = turn();
    say("all", 0, squad * 16 + what, where);
}
"""),
        _Helper('order_everyone', (), ('order',), f"""\
/* the same, to every squad here that has had none */
void order_everyone(int what, int where) {{
{told}}}
"""),
        _Helper('report', (), ('in_place',), f"""\
/* tell whoever asks how a squad is that I stand, and whether I am in place */
void report(void) {{
    int at = in_place() ? 101 : 1;
{reported}}}
"""),
    )


# --------------------------------------------------------------- the rules

class RuleError(Exception):
    """A rule list the vocabulary, or what is unlocked, does not allow.

    `rule` is the number of the rule at fault, from 1, or None where the
    list as a whole is; `entry` is the vocabulary entry it names, where it
    names one, so that a caller can say which step unlocks it.
    """

    def __init__(self, message, rule=None, entry=None):
        super().__init__(message)
        self.rule = rule
        self.entry = entry


def unlocked_by(step):
    """The ids of every entry unlocked once this step may be fought."""
    return ({entry.id for entry in EVERY
             if entry.step <= int(step)}
            | {order_id(order.id) for order in ORDERS.values()
               if order.step <= int(step)})


def order_id(order):
    """What an order is called among the ids that are unlocked."""
    return f'order:{order}'


def unlocked_at(step):
    """What unlocks an entry, as a refusal names it."""
    return (f'step {step}' if step <= LAST_STEP
            else f'level {step - LAST_STEP} of Command')


def entries_for(step):
    """What one step unlocks, as vocabulary entries, in the table's order."""
    return [entry for entry in EVERY
            if entry.step == int(step)]


def move_fare(health):
    """What one step costs a type in energy: a quarter of its health,
    rounded up, as `UnitType.move_cost` has it."""
    return (int(health) + 3) // 4


def amount(value, design):
    """A `my energy is below` amount as a number: itself, or a named amount
    worked out from the type - a step is its move fare, and a step and a
    strike the fare plus its attack."""
    if value == STEP:
        return move_fare(design['health'])
    if value == STEP_AND_STRIKE:
        return move_fare(design['health']) + int(design['attack'])
    return int(value)


def _part(rule, side, number):
    part = rule.get(side) if isinstance(rule, dict) else None
    if isinstance(part, str):
        part = {'id': part}
    if not isinstance(part, dict) or not isinstance(part.get('id'), str):
        what = 'a condition' if side == 'when' else 'an action'
        raise RuleError(f"rule {number} needs {what}", rule=number)
    return part


def _checked_squad(entry, part, number):
    """The squad an entry names, or None for one that names none. Whether the
    army has it is not asked here: a card may outlive its squad."""
    squad = part.get('squad')
    if not entry.squad:
        if squad is not None:
            raise RuleError(f"rule {number}: `{_bare(entry)}` is about no "
                            f"squad", rule=number, entry=entry)
        return None
    if not isinstance(squad, str) or not squad:
        raise RuleError(f"rule {number}: `{_bare(entry)}` needs a squad",
                        rule=number, entry=entry)
    if squad == EVERYONE and entry.kind == CONDITION:
        raise RuleError(f"rule {number}: `{_bare(entry)}` is asked of one "
                        f"squad, not everyone", rule=number, entry=entry)
    return squad


def _checked_place(order, part, number, entry):
    """The place an order names, or None for one that names none."""
    place = part.get('place')
    if not order.place:
        if place is not None:
            raise RuleError(f"rule {number}: `{order.words}` names no place",
                            rule=number, entry=entry)
        return None
    many = len(order.place)
    given = list(place) if isinstance(place, (list, tuple)) else [place]
    if len(given) != many or any(
            isinstance(each, bool) or not isinstance(each, int)
            or not low <= each <= high
            for each, (low, high) in zip(given, order.place)):
        low, high = order.place[0]
        raise RuleError(
            f"rule {number}: `{order.label}` takes "
            f"{'a number' if many == 1 else 'a column and a row, each'} from "
            f"{low} to {high}", rule=number, entry=entry)
    return given[0] if many == 1 else given


def _checked_value(entry, part, number):
    """An entry's argument as it was given, held to its kind and range."""
    argument = entry.argument
    value = part.get('value')
    what = _bare(entry)
    if argument is None:
        if value is not None:
            raise RuleError(f"rule {number}: `{what}` takes nothing after it",
                            rule=number, entry=entry)
        return None
    if argument.kind == ORDER:
        if not isinstance(value, str) or value not in ORDERS:
            raise RuleError(
                f"rule {number}: an order is one of "
                f"{', '.join(ORDERS)}", rule=number, entry=entry)
        return value
    if argument.kind == SIGNAL:
        if value not in SIGNALS:
            raise RuleError(
                f"rule {number}: `{what}` takes a signal - one of "
                f"{', '.join(SIGNALS)}", rule=number, entry=entry)
        return value
    if argument.kind == AMOUNT and value in (STEP, STEP_AND_STRIKE):
        return value
    if isinstance(value, bool) or not isinstance(value, int):
        raise RuleError(
            f"rule {number}: `{what}` takes a number from {argument.low} to "
            f"{argument.high}", rule=number, entry=entry)
    if not argument.low <= value <= argument.high:
        raise RuleError(
            f"rule {number}: `{what}` takes a number from {argument.low} to "
            f"{argument.high}, not {value}", rule=number, entry=entry)
    return value


def normalise(rules, unlocked=None):
    """A rule list checked and in its one stored form.

    `rules` is a list of `{'when': {'id', 'value'}, 'do': {'id', 'value'}}`;
    an entry that takes no argument may be given as its bare id. `unlocked`
    is the ids the campaign has unlocked, or None to allow the whole
    vocabulary. Refused, as a `RuleError` naming the rule: more than
    sixteen rules, an id the vocabulary does not hold, an entry that is not
    unlocked, and an argument of the wrong kind or out of its range.
    """
    if rules is None:
        rules = []
    if not isinstance(rules, (list, tuple)):
        raise RuleError("a program is a list of rules")
    if len(rules) > MAX_RULES:
        raise RuleError(f"a program holds {_spelled(MAX_RULES)} rules at "
                        f"most; this one has {len(rules)}")
    checked = []
    for number, rule in enumerate(rules, 1):
        sides = {}
        for side, table in (('when', CONDITIONS), ('do', ACTIONS)):
            part = _part(rule, side, number)
            entry = table.get(part['id'])
            if entry is None:
                what = 'condition' if side == 'when' else 'action'
                raise RuleError(f"rule {number}: there is no {what} called "
                                f"{part['id']}", rule=number)
            if unlocked is not None and entry.id not in unlocked:
                raise RuleError(
                    f"rule {number}: `{_bare(entry)}` is not unlocked yet; "
                    f"{unlocked_at(entry.step)} unlocks it",
                    rule=number, entry=entry)
            value = _checked_value(entry, part, number)
            squad = _checked_squad(entry, part, number)
            place = None
            if entry.id == 'order':
                order = ORDERS[value]
                if unlocked is not None and order_id(value) not in unlocked:
                    raise RuleError(
                        f"rule {number}: the order "
                        f"`{order.label}` is not unlocked "
                        f"yet; {unlocked_at(order.step)} unlocks it",
                        rule=number, entry=entry)
                place = _checked_place(order, part, number, entry)
            sides[side] = {key: held for key, held in (
                ('id', entry.id), ('squad', squad), ('value', value),
                ('place', place)) if held is not None}
        checked.append(sides)
    return checked


def _spelled(number):
    return {16: 'sixteen'}.get(number, str(number))


def _bare(entry):
    """An entry's words with its argument left out, for naming it."""
    if entry.squad:
        return {'order': 'order a squad',
                'formed_up': 'a squad has formed up',
                'fewer_left': 'a squad has fewer left'}[entry.id]
    return entry.words.replace(' {}', '').replace('{}', '').strip()


def label(entry):
    """What an entry is called where it is listed rather than used: its
    words with the number or signal it takes left out."""
    return _bare(entry)


# ----------------------------------------------------------- reading a rule

def _shown(entry, value):
    """An argument as the sentence says it."""
    if entry.argument is None:
        return None
    if value == STEP:
        return 'a step'
    if value == STEP_AND_STRIKE:
        return 'a step and a strike'
    if entry.id == 'sleep':
        return f"{value} turn{'' if value == 1 else 's'}"
    return str(value)


def words(part):
    """One side of a rule in words: `my energy is below a step`."""
    entry = CONDITIONS.get(part['id']) or ACTIONS[part['id']]
    if entry.squad:
        squad = part['squad']
        named = squad if squad == EVERYONE else f'the {squad} squad'
        if entry.id == 'order':
            return entry.words.format(
                named, order_said(part['value'], part.get('place')))
        return entry.words.format(named, part.get('value'))
    shown = _shown(entry, part.get('value'))
    return entry.words if shown is None else entry.words.format(shown)


def sentence(rule):
    """A rule as a sentence: `when my energy is below 3, hold`."""
    when, do = words(rule['when']), words(rule['do'])
    if rule['when']['id'] == 'always':
        return f"always, {do}"
    return f"when {when}, {do}"


# ---------------------------------------------------------- becoming C

def _code(part, design, field):
    """The C one side of a rule becomes."""
    entry = CONDITIONS.get(part['id']) or ACTIONS[part['id']]
    value = part.get('value')
    if entry.squad:
        return _squad_code(entry, part, field)
    if entry.argument is None:
        return entry.code
    if entry.argument.kind == SIGNAL:
        return entry.code.format(1 << SIGNALS.index(value))
    if entry.argument.kind == AMOUNT:
        return entry.code.format(amount(value, design))
    return entry.code.format(value)


def _squad_code(entry, part, field):
    """The C of a card about a squad. One that is not in the formation is
    ordered to do nothing, and nothing is true of it."""
    number = field.squads.get(part['squad'])
    if entry.id != 'order':
        return ('false' if number is None
                else entry.code.format(number, part.get('value')))
    order = ORDERS[part['value']]
    place = part.get('place') or 0
    if isinstance(place, list):
        place = place[0] * ACROSS + place[1]
    if order.id == 'back':
        place = 1
    if part['squad'] == EVERYONE and field.squads:
        return f'order_everyone({order.number}, {place});'
    if number is None:
        return 'nobody();'
    return entry.code.format(number, order.number, place)


# the helpers a call is to, for the cards whose code depends on the formation
_CALLED = re.compile(r'\b([a-z_]+)\(')


def _needed(rules, design, field):
    """The helpers a rule list uses, with everything they call, in the
    order the helpers are written."""
    uses_command = any(
        entry.id == rule[side]['id'] for entry in COMMAND
        for rule in rules for side in ('when', 'do'))
    helpers = _HELPERS
    if uses_command:
        asked = {rule['when']['id'] for rule in rules}
        written = _commanding(field, asks_of_squads(rules),
                              'fewer_left' in asked, 'silence' in asked)
        hear, *others = written
        helpers = (hear,) + _HELPERS + _COMMAND_HELPERS + tuple(others)
    known = {helper.name: helper for helper in helpers}
    wanted = set()

    def want(name):
        if name in wanted:
            return
        wanted.add(name)
        for inner in known[name].needs:
            want(inner)

    for rule in rules:
        for side, table in (('when', CONDITIONS), ('do', ACTIONS)):
            entry = table[rule[side]['id']]
            if entry.squad:
                for name in _CALLED.findall(_code(rule[side], design, field)):
                    want(name)
                continue
            for name in entry.needs:
                want(name)
    return [helper for helper in helpers if helper.name in wanted]


# the column the comment beside a rule's line starts at
_COMMENT_AT = 44


def _line(code, comment):
    padded = code.ljust(_COMMENT_AT - 1)
    return f"{padded} /* {comment} */"


def _hearing_both(helpers):
    """The helpers of a program that hears signals and orders alike: `hear`
    reads both, and `listen` is not needed beside it."""
    both = []
    for helper in helpers:
        if helper.name == 'listen':
            continue
        if helper.name == 'hear':
            helper = helper._replace(
                globals=helper.globals + _HELPER['listen'].globals,
                text=helper.text
                .replace('    struct message said;\n',
                         '    struct message said;\n    heard = 0;\n')
                .replace('if (!said.ok) return; ',
                         'if (!said.ok) return; heard = heard | said.a; '))
        both.append(helper)
    return both


Generated = namedtuple('Generated', 'source lines end before')


def generate(design, rules, field=NOBODY):
    """The C a rule list becomes for a type, and where each rule stands.

    `design` is the type's statistics - `attack` and `health` are what the
    named amounts are worked out from - and `rules` a list as `normalise`
    leaves it. Returns the source, a list with one `{'test', 'act'}` pair
    of line numbers a rule, the line of the `halt()` that ends `main`,
    which a run reaches only when no rule settled the turn, and the line of
    what `main` does before its first rule - listening, for a program that
    asks what it heard - or None.

    The same design and rules always give the same text, and for rules with a
    command card the same `field`, which is who stands in the formation.
    """
    rules = normalise(rules)
    helpers = _needed(rules, design, field)
    named = {helper.name for helper in helpers}
    if {'listen', 'hear'} <= named:
        # one inbox, read once: signals are heard as orders are
        helpers = _hearing_both(helpers)
        named.discard('listen')
    listens = named & {'listen', 'hear'}
    out = ['#include <unit.h>', '']
    out.append('/* A rule program. Each turn the rules are tried in order: a '
               'rule whose')
    out.append(' * condition does not hold is passed over, and the first '
               'action that')
    out.append(' * settles the turn - a step, a hold, a sleep - ends the '
               'thinking. */')
    out.append('')
    globals_ = [line for helper in helpers for line in helper.globals]
    if globals_:
        out.extend(globals_)
        out.append('')
    for helper in helpers:
        if not helper.text:
            continue
        out.extend(helper.text.rstrip('\n').split('\n'))
        out.append('')
    out.append('int main(void) {')
    before = None
    if listens:
        out.append(_line(f'    {listens.pop()}();', 'what was I told?'))
        before = len(out)
    lines = []
    for number, rule in enumerate(rules, 1):
        when = CONDITIONS[rule['when']['id']]
        do = ACTIONS[rule['do']['id']]
        condition = _code(rule['when'], design, field)
        action = _code(rule['do'], design, field)
        said = words(rule['when'])
        out.append(_line(
            f"    if ({condition}) {{",
            f"{number}: {said}" if when.id == 'always'
            else f"{number}: when {said}"))
        test = len(out)
        out.append(_line(f"        {action}",
                         f"{' ' * (len(str(number)) + 2)}{words(rule['do'])}"))
        lines.append({'test': test, 'act': len(out)})
        out.append('    }')
    out.append(_line('    halt();', 'no rule settled the turn: no order'))
    end = len(out)
    out.append('}')
    return Generated('\n'.join(out) + '\n', lines, end, before)


# ------------------------------------------------------------- pricing

class _Paths:
    """The dearest way through a compiled program that holds no loop.

    For any address, two numbers: the most a run from there can cost if it
    ends the turn's thinking (at `halt`, at `sleep`, or by running off the
    end) and the most it can cost if it comes back to whoever called (at
    `exit`). Either may be None, for a path that does not exist. A branch
    takes the dearer side; a call costs the dearer of the callee ending
    the run, and the callee returning and the rest going on.

    Every branch of such a program goes forward and no function calls
    itself, so one backward sweep of each function settles it.

    Two cards go against each other: a step towards the enemy flag is taken
    only where the army knows of one, and `no enemy flag has been found`
    holds only where it knows of none. Which it is does not change within a
    turn, so no run pays for both. `known` is which it is taken to be. Nor
    does the order a unit carries out change within a turn, and `order` is the
    number of the one that stands. `dearest` asks for each there may be; left
    out, anything is possible.
    """

    def __init__(self, program, known=None, order=None):
        self.code = program.code
        self.known = known
        self.order = order
        # where the two begin, if the program has them
        self._asks, self._steps = (
            program.words.get(name, (None, None))[1]
            for name in ('flag_not_found', 'to_enemy_flag'))
        self.end = len(self.code)
        self.start = program.start
        self._functions = {}      # entry address -> (ends, returns)
        self._main = None
        # where a branch lands: a word that is landed on may be reached by
        # more than the word before it
        self._landed = {item.arg for item in self.code
                        if item.op in ('branch', '0branch')}
        # the cells a `switch` on the order that stands is read from
        standing = program.words.get('standing')
        self._told = {
            self.code[at + 2].arg for at in range(len(self.code) - 3)
            if standing is not None
            and [item.op for item in self.code[at:at + 4]]
            == ['lit', '@', 'lit', '!']
            and self.code[at].arg == standing[1]}

    def _case(self, at):
        """The order the conditional branch at this address goes past unless it
        is the one that stands, or None: a case of a `switch` on it."""
        before = self.code[max(0, at - 4):at]
        if ([item.op for item in before] == ['lit', '@', 'lit', '=']
                and before[0].arg in self._told):
            return before[2].arg
        return None

    def _always_taken(self, at):
        """Whether what is taken to be known of the enemy flag settles that
        the conditional branch at this address is taken: the one straight
        after asking whether none has been found, with one known, and the
        first of the step towards it, with none. So does the order that
        stands, of a case that is another's."""
        if self.order is not None and self._case(at) not in (None, self.order):
            return True
        if self.known is None or at == 0:
            return False
        if self.known:
            before = self.code[at - 1]
            return (self._asks is not None and before.op == 'call'
                    and before.arg == self._asks)
        return self._steps is not None and at == next(
            index for index in range(self._steps, self.end)
            if self.code[index].op == '0branch')

    def _never_taken(self, at):
        """Whether the conditional branch at this address can never be
        taken: it tests a number the word before it has just pushed, and
        that number is not 0. `always` is written `if (true)`, and the side
        of it that skips the action is not a way through the program. Nor is
        the side that skips the case of the order that stands."""
        if self.order is not None and self._case(at) == self.order:
            return True
        if at == 0 or at in self._landed:
            return False
        before = self.code[at - 1]
        return before.op == 'lit' and before.arg != 0

    @staticmethod
    def _more(a, b):
        if a is None:
            return b
        if b is None:
            return a
        return max(a, b)

    @staticmethod
    def _plus(cost, value):
        return None if value is None else cost + value

    def _extent(self, entry):
        """The address after a function's last word: past the first `exit`
        no forward branch reaches beyond."""
        reach = entry
        at = entry
        while at < self.end:
            item = self.code[at]
            if item.op in ('branch', '0branch'):
                if item.arg <= at:
                    raise ValueError("a program with a loop has no dearest "
                                     "path")
                reach = max(reach, item.arg)
            if item.op == 'exit' and at >= reach:
                return at + 1
            at += 1
        return self.end

    def _sweep(self, entry, stop, top):
        """`(ends, returns)` for every address of one function, by a sweep
        from its last word to its first."""
        table = {stop: (0, None) if top else (None, 0)}
        for at in range(stop - 1, entry - 1, -1):
            item = self.code[at]
            cost = item.cost
            after = table[at + 1]
            if item.op in ('halt', 'sleep'):
                table[at] = (cost, None)
            elif item.op == 'exit':
                # at the top there is nobody to return to: the run is over
                table[at] = (cost, None) if top else (None, cost)
            elif item.op == '0branch' and self._never_taken(at):
                table[at] = (self._plus(cost, after[0]),
                             self._plus(cost, after[1]))
            elif item.op == 'branch' or (item.op == '0branch'
                                         and self._always_taken(at)):
                there = table[item.arg]
                table[at] = (self._plus(cost, there[0]),
                             self._plus(cost, there[1]))
            elif item.op == '0branch':
                there = table[item.arg]
                table[at] = (
                    self._plus(cost, self._more(after[0], there[0])),
                    self._plus(cost, self._more(after[1], there[1])))
            elif item.op == 'call':
                ends, returns = self.function(item.arg)
                table[at] = (
                    self._plus(cost, self._more(
                        ends, None if returns is None
                        else self._plus(returns, after[0]))),
                    None if returns is None
                    else self._plus(cost, self._plus(returns, after[1])))
            else:
                table[at] = (self._plus(cost, after[0]),
                             self._plus(cost, after[1]))
        return table

    def function(self, entry):
        """`(ends, returns)` from a function's first word."""
        if entry not in self._functions:
            table = self._sweep(entry, self._extent(entry), top=False)
            self._functions[entry] = table[entry]
        return self._functions[entry]

    def main(self):
        """The table for the top level: every address from where a run
        starts to the end of the code."""
        if self._main is None:
            self._main = self._sweep(self.start, self.end, top=True)
        return self._main

    def most(self):
        """The most one run of the program can cost."""
        if not self.code:
            return 0
        ends, _returns = self.main()[self.start]
        return ends or 0

    def line(self, number):
        """The most the words of one top-level line can cost with what they
        call: each word, and for a call the dearest way through the callee
        whether it comes back or ends the run."""
        total = 0
        for at in range(self.start, self.end):
            item = self.code[at]
            if item.line != number:
                continue
            total += item.cost
            if item.op == 'call':
                ends, returns = self.function(item.arg)
                total += self._more(ends, returns) or 0
        return total


def dearest(program, orders=None):
    """The most one run of a compiled rule program can cost, whether the
    army knows where an enemy flag is or not and whichever of `orders` stands,
    or none of them. Left out, any order may."""
    if 'standing' not in program.words:
        stands = (None,)
    elif orders is None:
        stands = (0, *(order.number for order in ORDERS.values()))
    else:
        stands = (0, *orders)
    return max(_Paths(program, known, order).most()
               for known in (True, False) for order in stands)


def compute_for(ticks):
    """The least compute whose cap carries this many ticks, or None where
    no compute a type may have carries them."""
    needed = max(1, -(-int(ticks) // TICKS_PER_COMPUTE))
    return needed if needed <= MAX_COMPUTE else None


def price(design, rules, field=NOBODY):
    """What a rule program costs the type that carries it.

    For each rule its sentence, the ticks its test costs and the most its
    action can cost; and for the program the most a turn can cost, the cap
    the type's compute buys, whether the one fits the other, and the
    compute that would carry it where it does not. `before` is the most the
    program can spend before its first rule, which is listening for a
    program that asks what it heard and nothing for any other. Every number is the
    game's own compiler's: the program is compiled and the compiled words
    are added up along the dearest path.
    """
    rules = normalise(rules)
    generated = generate(design, rules, field)
    compiled = compiler.compile(generated.source)
    paths = _Paths(compiled.program)
    most = dearest(compiled.program, field.orders)
    limit = cap(int(design.get('compute') or 0))
    return {
        'rules': [{'sentence': sentence(rule),
                   'test': paths.line(lines['test']),
                   'act': paths.line(lines['act'])}
                  for rule, lines in zip(rules, generated.lines)],
        'before': (0 if generated.before is None
                   else paths.line(generated.before)),
        'most': most,
        'cap': limit,
        'fits': most <= limit,
        'compute_needed': compute_for(most),
    }


# ------------------------------------------------ the rules that cannot work

# what may be wrong with a rule. Each is certain whatever the turn is like:
# a list that could work is warned of nothing
NEVER = 'never'         # one above it always comes first
LATE = 'late'           # a report no unit in its place gets as far as
UNHEARD = 'unheard'     # asks about a squad that does not say
IGNORED = 'ignored'     # an order to a squad that does not carry out any

# the actions that end a turn whatever it is like: any other may find that it
# cannot be done, and pass on
_ENDS = ('hold', 'sleep', 'sleep_long')


def _above(rules, index, stops):
    """The first rule above this one whose action `stops` it and whose
    condition holds whenever this one's does, or None. A condition has one
    answer in a turn, so that is `always` and the very same one."""
    when = rules[index]['when']
    return next((
        number for number, above in enumerate(rules[:index])
        if above['when'] in ({'id': 'always'}, when)
        and stops(above['do'])), None)


def _kept_from(rules, index):
    """The rule that always keeps this one from acting, or None."""
    act = rules[index]['do']

    def stops(above):
        return above['id'] in _ENDS or (
            above['id'] == act['id'] == 'order'
            and above['squad'] in (EVERYONE, act['squad']))
    return _above(rules, index, stops)


def _late(rules, index):
    """The `do as I was told` a unit in its place never gets past to this
    report, or None. The report may still be sent on its way there."""
    if rules[index]['do']['id'] != 'report':
        return None
    return _above(rules, index, lambda above: above['id'] == 'obey')


def _any_rule(lists, wanted):
    """Whether any of these rule lists has a rule that may act and that
    `wanted(rules, index)` is true of."""
    return any(_kept_from(rules, index) is None and wanted(rules, index)
               for rules in lists for index in range(len(rules)))


def _heeds(rules, index):
    """Whether what a rule does depends on the unit's orders."""
    return (rules[index]['do']['id'] == 'obey'
            or rules[index]['when']['id'] in ('no_orders', 'silence'))


def warnings(rules, squads):
    """What is wrong with the rules that cannot work, at most one thing of
    each, as `{'rule', 'kind', 'above'}`: the number of the rule from 0, what
    is wrong, and for `NEVER` and `LATE` the rule that is in its way.

    `squads` holds, by the name of each squad in the formation, the rule lists
    of its types there. A rule about a squad that is not there is left out:
    that is what is to be said of it."""
    found = []
    for index, rule in enumerate(rules):
        named = [part['squad'] for part in rule.values() if 'squad' in part]
        if any(squad != EVERYONE and squad not in squads for squad in named):
            continue
        for kind, above in ((NEVER, _kept_from(rules, index)),
                            (LATE, _late(rules, index))):
            if above is not None:
                found.append({'rule': index, 'kind': kind, 'above': above})
                break
        else:
            kind = _unanswered(rule, squads)
            if kind:
                found.append({'rule': index, 'kind': kind, 'above': None})
    return found


def _unanswered(rule, squads):
    """What is wrong with a rule for what a squad's own rules leave out."""
    when, act = rule['when'], rule['do']
    if CONDITIONS[when['id']].squad:
        # a late report is never that the unit is in its place, but it is
        # counted where the question is how many are left
        formed = when['id'] == 'formed_up'
        if not _any_rule(squads[when['squad']], lambda rules, index: (
                rules[index]['do']['id'] == 'report'
                and not (formed and _late(rules, index) is not None))):
            return UNHEARD
    if act['id'] == 'order':
        ordered = (sum(squads.values(), []) if act['squad'] == EVERYONE
                   else squads[act['squad']])
        if not _any_rule(ordered, _heeds):
            return IGNORED
    return None


def most_a_turn_can_cost(source):
    """The dearest run of a compiled C program that holds no loop."""
    return dearest(compiler.compile(source).program)


# ------------------------------------------------------ the stock doctrines

def _rule(when, do, when_value=None, do_value=None):
    rule = {'when': {'id': when}, 'do': {'id': do}}
    if when_value is not None:
        rule['when']['value'] = when_value
    if do_value is not None:
        rule['do']['value'] = do_value
    return rule


# the four doctrines the default army's programs are, as rule lists a
# player may give a type and then change. They keep each doctrine; they need
# not match the stock programs tick for tick.
#
# Flags are shown until the step that hides them, so what the hunter does to
# find one is left out of it until the cards that say so are unlocked
DOCTRINES = (
    ('hunter', 'walks at the enemy flag, round its own, and fights what it '
               'meets; rests when it cannot afford a step and a strike', (
        _rule('energy_below', 'sleep', STEP_AND_STRIKE, 1),
        _rule('always', 'to_enemy_flag'),
        # while the flag has still to be found: across the board in its own
        # column first, so that several look in several places, and then
        # wherever nobody has looked
        _rule('flag_not_found', 'forward'),
        _rule('flag_not_found', 'explore'),
        _rule('always', 'sleep', do_value=1),
    )),
    ('explorer', 'walks at the nearest unknown square and fights nothing; '
                 'sleeps when there is nothing left to find', (
        _rule('energy_below', 'sleep', STEP, 1),
        _rule('always', 'explore'),
        _rule('always', 'sleep', do_value=1),
    )),
    ('vanguard', 'steps towards the enemy\'s edge when it can afford a step '
                 'and a strike, never onto one of its own', (
        _rule('energy_below', 'sleep', STEP_AND_STRIKE, 1),
        _rule('friend_ahead', 'sleep', do_value=1),
        _rule('always', 'forward'),
        _rule('always', 'sleep', do_value=1),
    )),
    ('warden', 'holds its square, asleep, and strikes back when woken', (
        _rule('always', 'sleep_long'),
    )),
)


def doctrine(name):
    """A stock doctrine's rule list, as a fresh copy to be changed."""
    for known, _says, rules in DOCTRINES:
        if known == name:
            return normalise(rules)
    raise KeyError(name)


def doctrines(unlocked=None):
    """The doctrines on offer: every one whose every entry is unlocked,
    each with its name, what it does and its rules."""
    offered = []
    for name, says, rules in DOCTRINES:
        if unlocked is not None and 'flag_not_found' not in unlocked:
            rules = [rule for rule in rules
                     if rule['when']['id'] != 'flag_not_found']
        used = {rule[side]['id'] for rule in rules for side in ('when', 'do')}
        if unlocked is None or used <= set(unlocked):
            offered.append({'name': name, 'says': says,
                            'rules': normalise(rules)})
    return offered


# ------------------------------------------------- what a turn did with it

NOT_REACHED = 'not reached'
PASSED_OVER = 'passed over'
PASSED_ON = 'tried and passed on'
ACTED_ON = 'acted on'
HALTED_HERE = 'halted here'


def statuses(lines, end, ran, halted=None):
    """What one run did with each rule, read off the lines it ran.

    `lines` and `end` are a program's rule-to-line map and the line of its
    closing `halt()`, as `generate` gave them; `ran` is the trace's own list
    of the source lines the run went through and `halted` the line it
    halted at, or None. One word a rule:

    - *not reached*: an earlier rule settled the turn, or the run halted
      before it;
    - *passed over*: its condition did not hold;
    - *tried and passed on*: its condition held and its action ran, but did
      not settle the turn - a step with no square to take, or telling - and
      the run went on;
    - *acted on*: its action ran and nothing after it did;
    - *halted here*: the controller stopped while this rule was being
      tried, and the unit gave no order.

    A run that halted before any rule was reached - while listening, say -
    names no rule.
    """
    ran = set(ran or ())
    reached = [rule['test'] in ran or rule['act'] in ran for rule in lines]
    halted_in = None
    if halted is not None:
        for index, rule in enumerate(lines):
            if halted in (rule['test'], rule['act']):
                halted_in = index
        if halted_in is None and halted != end:
            # halted inside something a rule called: the rule being tried
            # is the last one the run reached
            for index, was in enumerate(reached):
                if was:
                    halted_in = index
    out = []
    for index, rule in enumerate(lines):
        went_on = (end in ran or any(reached[index + 1:])
                   or (halted_in is not None and halted_in > index)
                   or (halted is not None and halted == end))
        if index == halted_in:
            out.append(HALTED_HERE)
        elif rule['act'] in ran:
            out.append(PASSED_ON if went_on else ACTED_ON)
        elif rule['test'] in ran:
            out.append(PASSED_OVER)
        else:
            out.append(NOT_REACHED)
    return out


def checked_source(design, rules, unlocked=None):
    """A rule list as the C a type's units will run, refused as a
    `RuleError` for what the vocabulary forbids. That the C compiles is the
    generator's promise and not the player's problem; if it ever did not,
    that is an error here and is raised as one."""
    rules = normalise(rules, unlocked)
    generated = generate(design, rules)
    try:
        compiler.compile(generated.source)
    except ProgramError as error:       # pragma: no cover - a generator bug
        raise AssertionError(
            f"a rule program did not compile: {error}") from error
    return generated
