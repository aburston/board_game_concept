# Programming Units: A Development Guide

This guide covers how to write the programs your unit types run. It explains
the machine, the syntax and the costs, gives a complete reference for every
word, and ends with worked examples, common patterns and a way to test a
program before you commit it.

Everything here was checked against the machine in
`src/board_game_concept/domain/program.py` and the think phase in
`src/board_game_concept/domain/board.py`. The rules behind it are
`GAME_RULES.md` **R10** and `openspec/specs/unit-program/spec.md`. If this
guide disagrees with the code, the code is right; please fix the guide. Every
program in a `forth` block below is compiled by `tests/test_programming_guide.py`,
so an example you copy is one the game accepts.

---

## Contents

1. [What a program is](#1-what-a-program-is)
2. [Getting a program onto a type](#2-getting-a-program-onto-a-type)
3. [The machine](#3-the-machine)
4. [Source syntax](#4-source-syntax)
5. [How a run works](#5-how-a-run-works)
6. [Paying for thought: the cap and the meter](#6-paying-for-thought-the-cap-and-the-meter)
7. [Word reference](#7-word-reference)
8. [Quick reference card](#8-quick-reference-card)
9. [Determinism and tie-breaking](#9-determinism-and-tie-breaking)
10. [Patterns and idioms](#10-patterns-and-idioms)
11. [Worked examples](#11-worked-examples)
12. [Testing and debugging](#12-testing-and-debugging)
13. [Pitfalls](#13-pitfalls)

---

## 1. What a program is

Players give no orders during play. Once every setup is committed, the game
plays itself to the end, and every move a unit makes comes from its
**controller**: a small stack machine that runs its type's **program** once
per turn.

- A program belongs to a **unit type**. Every unit of that type runs the same
  code, but each unit has its own memory, inbox, meter and sleep state.
- Only a type with **compute above 0** has a controller. A compute-0 type
  (a wall or turret) has no program, and setting one on it is refused.
- A program runs in the **think phase**, the first of the six phases of a
  turn. It reads the board as the turn began and decides on one order for its
  unit: a step north, east, south or west, or nothing. It can also send
  messages to friendly units and put its unit to sleep.
- Thinking costs **energy**, from the same pool the unit spends on moving and
  striking. Every word has a fixed price in **ticks**, and ticks are converted
  to energy through a meter (see [section 6](#6-paying-for-thought-the-cap-and-the-meter)).

A turn, from a controller's point of view:

```
think    every awake controller runs once, against a snapshot of the board
         taken before any of them ran. Orders, messages, sleep, meter charge.
deploy   (setup turn only)
move     every order is applied at once
combat   every square holding more than one unit is fought out
map      each army's shared map is updated; struck sleepers are woken
rest     every standing unit recovers 2 energy, up to its design maximum
```

Messages sent this turn are delivered after every controller has run, so they
are read on the **next** turn. The map your program reads is the map as it was
at the end of the **previous** turn.

---

## 2. Getting a program onto a type

A program is plain text, conventionally saved with a `.fs` extension. You can
set it any time during setup, until you commit. After the commit it is fixed.

**Command line (`bgcclient`):**

```
bgcclient> add type Guard g 2 4 10 5
bgcclient> set program Guard guard.fs
bgcclient> show program Guard
```

`set program` reads the file on the machine where the client runs, checks it,
and lists it back with the tick cost of each line and the total of each
definition. `show program <type>` lists any type you are allowed to read, with
per-line ticks and the per-turn cap the type's compute buys.

**Web interface:** the armoury has a program editor for each type with
compute. It prices every line as you type, using the same tariff the server
charges, totals each definition under the line that opens it, and shows the
cost of a straight run against the type's cap. The word set and its tariff
fold open beneath the listing.

**Match doctrines (`matches/bots/*.yaml`):** a type's `program:` key names a
file, relative to the YAML file:

```yaml
types:
  - {name: Lance, symbol: '!', attack: 8, health: 2, energy: 10, compute: 4, program: programs/hunter9.fs}
```

**Checking happens when you set the program.** A word the set does not have,
a definition or a control structure left open, a `;` or `then` with nothing
to close, a `say` with no name after it, a number that does not fit a cell, a
name defined twice, or more memory than the machine holds is refused with the
line number, for example `line 7: fly is not a word`. The type keeps its
previous program. A program is never refused for what it would *do*: an
infinite loop is accepted, and the cap stops it when it runs; a word that
would empty the stack is accepted, and the fault stops it when it runs.

**Default programs.** Every type in the stock catalogue (`domain/army.py`)
ships with a program. These are good starting points to read and adapt:

| Program | Used by | What it does |
|---|---|---|
| hunter | Runner, Line, Lance, Heavy | Walks towards the nearest enemy flag, going round its own units. Rests if it can't afford a step and a strike. |
| explorer | Scout | Walks towards the nearest unknown square, sidesteps obstacles, and gives up after 20 turns without progress. |
| vanguard | Pawn | Steps towards the enemy's edge of the board, never onto a friend. |
| warden | Keep | `100 sleep`. It wakes only when struck. |

Run `show program Runner` (or any other type) in a session to see one; the
hunter is read through in [section 11.3](#113-reading-the-default-hunter).

---

## 3. The machine

The machine is a small Forth. Words take their arguments from a **data
stack** and leave their results on it; `3 4 +` pushes 3, pushes 4, and
replaces them with 7. A **return stack** remembers where a called definition
goes back to, and holds a cell or two a program puts out of the way with `>r`.
A **memory** of cells persists from turn to turn. That is the whole machine.

| Part | Size | Lifetime | Notes |
|---|---|---|---|
| Data stack | 32 cells | **One run.** Empty at the start of every turn. | Every sensor pushes its answer here; every actuator pops its argument. Pushing a 33rd cell, or popping an empty stack, is a fault. |
| Return stack | 16 entries | **One run.** Empty at the start of every turn. | Shared by calls of defined words and by `>r` / `r>`. A 17th entry is a fault. |
| Memory | 1024 cells, addresses 0 to 1023 | **The unit's life.** Persists across turns. | Unwritten cells read as 0. `variable` and `create` give cells names; an address outside 0 to 1023 is a fault. Holding memory is free. |
| Inbox | Unbounded queue of 3-word messages | **The unit's life.** | Filled by friends' `say`. Read oldest first with `recv`; emptied with `flush`. Messages never expire. |
| Meter | 0 to `100 × compute − 1` ticks | **The unit's life.** | Converts ticks into energy. |
| Sleep counter | 0 to 100 turns | **Until it counts down or a blow wakes the unit.** | Set by `sleep`. |

**Cells** are 32-bit two's complement integers, −2147483648 to 2147483647,
and arithmetic **wraps**: `2147483647 1+` is −2147483648. Division rounds
towards zero, and anything divided by zero is 0; so is anything `mod` zero.
A **flag** is −1 for true and 0 for false, as the comparison words leave it
and as `if`, `until` and `while` read it: any non-zero cell counts as true.
There is no random number and no clock; nothing differs between two runs
given the same board, memory and inbox.

**What a program can see:**

- its own unit: square (`pos`), health, energy, whether it carries the flag
  (`flag?`), and its number among its type's units (`me`)
- the turn number (`turn`) and the board size (`extent`)
- the flags' squares (`my-flag`, `enemy-flag`). Every flag's square is public.
- the enemy its own unit fought last turn (`contact`)
- the army's **shared map** (`map`, `enemy-at`, `nearest-friend`,
  `nearest-enemy`, `nearest-unknown`)
- its own memory and inbox

The shared map is the army's knowledge of the board. A square becomes known
only when one of your units stands on it or fights on it. Nothing is sensed
from a distance. For each square the map holds one of five kinds, each named
by a built-in constant:

| `map` kind | Constant | Meaning | Turn pushed with it |
|---|---|---|---|
| 0 | `unknown` | No unit of yours has stood or fought here | -1 |
| 1 | `empty` | A unit of yours stood here, and nothing was met since | the turn it last stood here |
| 2 | `friend` | One of your units stands here now | the current turn |
| 3 | `enemy` | An enemy was met here | the turn it was met |
| 4 | `off-board` | The coordinates are outside the board | -1 |

A remembered enemy stays on the map until one of your units stands on that
square, or meets that enemy somewhere else. The map is not told when an enemy
walks away, so check the turn `map` pushes to judge how stale a sighting is.
`enemy-at` gives a remembered enemy's designed attack and health.

---

## 4. Source syntax

```forth
\ a backslash runs a comment to the end of the line
( a comment in parentheses may run
  over more than one line )
3 constant need          \ a name for a number
variable heading         \ a name for a memory cell, which starts at 0

: rest ( -- ) 1 sleep ;  \ a definition: the words between : name and ;
: step ( dir -- ) move halt ;

energy need < if rest then          \ the top level is what runs each turn
heading @ 0= if east heading ! then
heading @ step
```

- **A program is words separated by whitespace.** Line breaks are whitespace
  too, so a definition may run over several lines. Error messages give the
  source line number, counting every line.
- **Words are case-insensitive.** `move`, `MOVE` and `Move` are the same
  word. This guide writes them in lower case. The one exception is the name
  after `say`: unit names are case-sensitive, so `say Keep1` and `say keep1`
  are different recipients.
- **Comments.** `\` as a word of its own runs a comment to the end of the
  line. `(` as a word of its own opens a comment that the next `)` closes,
  on that line or a later one. Both must be set off by whitespace: `(x` is
  a word, not a comment.
- **Numbers** are decimal, optionally negative: `-1`, `42`. Hex and other
  bases are not accepted, and a number that does not fit a cell is refused.
- **`: name ... ;`** defines a new word. A definition must come before any
  use of it, may not hold another definition, and may not use itself; so a
  program cannot recurse, and every definition's cost is a finite sum. A
  name may be defined once, and may not be a word of the machine or a number.
- **`n constant name`** gives a name to the number before it; the name then
  pushes that number for a tick, as writing the number would.
- **`variable name`** gives a name to the next free memory cell, counting
  from 0 in the order the program defines them. The name pushes the cell's
  address; `@` reads it and `!` writes it. **`create name n allot`** gives a
  name to `n` cells in a row, for a small array. The 1024 cells are all the
  memory there is.
- **`say name`** takes the recipient from the text: the name of one of your
  own units, or `all`. The three words it sends come off the stack.
- **Control structures** are the usual Forth ones: `flag if ... then`,
  `flag if ... else ... then`, `begin ... flag until`, `begin ... again`,
  `begin ... flag while ... repeat`. They may nest, and must be closed before
  the definition they are in ends; the top level must close them too. `exit`
  leaves the current definition at once.
- **The top level** - every word outside a definition, in the order written -
  is what runs each turn. Definitions run only when their names are used.
- **Defining words cost nothing**: `:`, `;`, `constant`, `variable`, `create`
  and `allot` act when the program is set, not when it runs. (`;` itself
  costs a tick, because it is the return from the definition.)

---

## 5. How a run works

Each turn, an awake unit with a controller and a program runs once:

1. Both stacks are emptied, and execution starts at the first word of the
   top level.
2. Words run in order. A defined word's name runs its body and comes back;
   `if`, `begin` and the rest move the program counter.
3. Before each word, the machine checks two limits (see
   [section 6](#6-paying-for-thought-the-cap-and-the-meter)). If either would
   be exceeded, the controller **halts** at that word.
4. The run ends at the first of these:

| Ends by | Order for the turn | Messages said | Sleep | Trace |
|---|---|---|---|---|
| Running past the last word of the top level | **kept** | sent | none | normal |
| `halt` | **kept** | sent | none | normal |
| `exit` at the top level, with nothing to return to | **kept** | sent | none | normal |
| `n sleep` | **kept** | sent | `n` turns | records the sleep |
| Hitting the per-turn tick cap | **dropped** | sent | none | `halted` at that word |
| The meter needing energy the unit doesn't have | **dropped** | sent | none | `halted` at that word |
| A fault | **dropped** | sent | none | `halted` at that word |

**The order.** `move` and `hold` set the turn's order. A later one replaces an
earlier one, and nothing is applied until the run ends. A `move` given a cell
that is not 1 to 4 does nothing, and any earlier order stands. If the run ends
without any `move` or `hold`, the unit stays where it is. That has the same
effect as `hold`, but costs one tick less. Neither word ends the run: write
`halt` after the order if there is nothing more to think, or the words after
it will run too and be paid for.

**Sleep keeps the order.** `north move 3 sleep` moves north this turn, then
sleeps for the next three turns.

**A halt drops the order but not the bill.** Every tick spent before a halt is
still charged to the meter, and any `say` already executed is still delivered.
The word the controller halted at is not charged.

**Faults.** A fault is a word that cannot do what it says: taking a cell off
an empty stack, pushing a 33rd cell, a 17th entry on the return stack (a
seventeenth nested call, or `>r` once too often), `r>` with nothing of yours
on the return stack, `exit` finding a cell left by `>r` where its return
address should be, or `@` and `!` with an address outside 0 to 1023. The
controller halts there as it halts at the cap, and the trace names the word
and its line. These are **not** faults: dividing by zero (the answer is 0),
arithmetic that overflows (it wraps), `move` with a cell that is not a
direction (ignored), `sleep` with a count outside 1 to 100 (clamped).

### Sleeping and waking

`n sleep` (1 to 100) turns the controller off for the next `n` turns. A
sleeping unit spends no ticks and gives no order, but it still recovers 2
energy a turn and still strikes back at whatever walks into it.

- **Only a blow wakes a sleeper.** If the unit was in a contest on its square,
  its sleep is cancelled at the end of that turn and its controller runs next
  turn. Use `contact` then to see what hit it.
- **Messages do not wake a sleeper.** They wait in the inbox.
- `1 sleep` means "skip one turn", so a program that always ends in `1 sleep`
  runs every other turn.

### Unit numbers

`me` pushes the unit's number among its type's units, counting from 0. Units
are numbered in **name order**, counting every unit of the type the player
deployed, destroyed or not, so a unit's number never changes.

The sort is by string, so `lance10` comes before `lance2`. If the numbering
matters, give the units names that sort the way you mean them to, such as
`lance01`, `lance02` and so on.

---

## 6. Paying for thought: the cap and the meter

Let `cap = 100 × compute`.

**The cap.** A run may spend at most `cap` ticks in one turn. The word that
would take it past the cap is not executed: the controller halts there, and
the order is dropped.

**The meter.** Every tick spent is added to the unit's meter. Each time the
meter reaches `cap`, the unit pays **1 energy** and the meter drops by `cap`.
The remainder carries over to the next turn. The charge is taken in the think
phase, before movement, so thinking can leave a unit unable to pay for the
move it just ordered. When that happens the move is refused and reported.

**Running out of energy.** If a word would fill the meter and the unit
doesn't have the energy to pay, the controller halts at that word. A unit
with 0 energy can still think until its meter is about to fill.

Some consequences:

- Thinking never costs more than **1 energy per turn**, because the cap is
  equal to the meter's size.
- A program that reaches the cap every turn pays 1 energy a turn and gives
  **no order** for it. That is the worst case.
- A program spending `t` ticks every turn on compute `c` pays 1 energy every
  `100c ÷ t` turns. For example, on compute 2 a 60-tick program pays on turn 4
  (meter 240, charge 1, carry 40), and the next charge comes sooner because
  of the carry.
- Ticks are charged **per word executed**, not per line. A loop body that
  runs ten times is paid for ten times, and a definition's body is paid for
  every time its name is used, plus one tick for the call.
- No word costs more or less depending on what it answers. `nearest-enemy`
  costs 4 ticks whether the map holds twelve enemies or none, so a program's
  cost on a given path is the same on every board.

**Budgeting a program.** Work out your longest path through the code, then
pick a compute value whose cap covers it with room to spare. The armoury
editor and `show program` show two things: the ticks of the words on each
line, with each `:` line also carrying the total of its definition's body;
and the cost of a *straight run* - every word of the top level once, each
use of a definition priced at that definition's total. The straight run is
not the longest path when your code loops or skips sections, and a loop needs
counting by hand. The default hunter's straight run is 174 ticks on a cap of
300 or more.

Remember that compute is also bought with points: a type costs
`attack + health + energy + compute`.

---

## 7. Word reference

Notation: a **stack effect** `( before -- after )` names what a word takes
off the data stack, deepest first, and what it leaves. `R:` is the return
stack. A **flag** is −1 or 0. `dir` is a direction, 1 to 4, which the
constants `north`, `east`, `south` and `west` push. Every word's price is the
ticks it costs each time it runs.

### 7.1 The stack (1 tick each)

| Word | Effect | |
|---|---|---|
| `dup` | `( a -- a a )` | a copy of the top |
| `drop` | `( a -- )` | throw the top away |
| `swap` | `( a b -- b a )` | |
| `over` | `( a b -- a b a )` | a copy of the second |
| `rot` | `( a b c -- b c a )` | the third to the top |
| `nip` | `( a b -- b )` | throw the second away |
| `tuck` | `( a b -- b a b )` | a copy of the top under the second |
| `2dup` | `( a b -- a b a b )` | |
| `2drop` | `( a b -- )` | |
| `2swap` | `( a b c d -- c d a b )` | |
| `>r` | `( a -- ) R: ( -- a )` | put the top out of the way on the return stack |
| `r>` | `( -- a ) R: ( a -- )` | bring it back; it must be yours, and it must come back before the definition that put it there returns |

### 7.2 Arithmetic and logic

| Word | Ticks | Effect | |
|---|---|---|---|
| `+` `-` | 1 | `( a b -- a±b )` | wrapping at 32 bits |
| `1+` `1-` | 1 | `( a -- a±1 )` | |
| `negate` | 1 | `( a -- -a )` | |
| `abs` | 1 | `( a -- |a| )` | |
| `sign` | 1 | `( a -- -1|0|1 )` | |
| `min` `max` | 1 | `( a b -- lesser|greater )` | |
| `*` | 2 | `( a b -- a*b )` | wrapping |
| `/` | 2 | `( a b -- a/b )` | towards zero; `a 0 /` is 0 |
| `mod` | 2 | `( a b -- a mod b )` | the sign of `a`; `a 0 mod` is 0 |
| `and` `or` `xor` | 1 | `( a b -- a&b )` | bitwise, so they work on flags too |
| `invert` | 1 | `( a -- ~a )` | bitwise not: `-1 invert` is 0 |

### 7.3 Comparison (1 tick each)

| Word | Effect | |
|---|---|---|
| `=` `<>` | `( a b -- flag )` | equal, not equal |
| `<` `>` | `( a b -- flag )` | `3 4 <` is true |
| `0=` | `( a -- flag )` | true for 0 - the logical not of a flag |
| `0<` | `( a -- flag )` | true for a negative - which is how a sensor says it has nothing to report |

### 7.4 Memory (1 tick each)

| Word | Effect | |
|---|---|---|
| `@` | `( addr -- value )` | read a cell; an unwritten cell is 0 |
| `!` | `( value addr -- )` | write a cell: `5 count !` |

An address outside 0 to 1023 is a fault. Memory outlives the run: it is how
a unit remembers anything from one turn to the next.

### 7.5 Control

| Word | Ticks | Effect | |
|---|---|---|---|
| `if` | 1 | `( flag -- )` | run what follows when the flag is non-zero, to `else` or `then` |
| `else` | 1 | | the other branch; its tick is paid when the `if` branch runs past it |
| `then` | 0 | | closes the `if`; no word of the machine, so no tick |
| `begin` | 0 | | marks the top of a loop |
| `until` | 1 | `( flag -- )` | back to `begin` while the flag is zero |
| `again` | 1 | | back to `begin`, every time; only `exit`, `halt`, `sleep` or the cap leaves |
| `while` | 1 | `( flag -- )` | on to `repeat` while the flag is non-zero, else out past it |
| `repeat` | 1 | | back to `begin` |
| `exit` | 1 | | leave the definition at once; at the top level, end the run as `halt` does |
| `halt` | 0 | | end the run; the order so far stands |

### 7.6 Defining words (no ticks)

| Form | |
|---|---|
| `: name words ;` | a new word; `;` is its return and costs a tick when it runs |
| `n constant name` | `name` pushes `n` |
| `variable name` | `name` pushes the address of its cell |
| `create name n allot` | `name` pushes the address of the first of `n` cells |

A use of a defined word costs **1 tick for the call** plus its body as it
runs; a constant's or variable's name costs 1 tick, as a number does.

### 7.7 Sensors

#### `pos` `( -- x y )` 1 tick

My own square. Columns run west to east from 0, rows north to south from 0.

#### `health` `( -- n )`, `energy` `( -- n )` 1 tick each

My health and energy as the turn began. Health is what is left, not the
design; so is energy.

#### `flag?` `( -- flag )` 1 tick

True if I carry my player's flag.

#### `me` `( -- n )` 1 tick

My number among my type's units, from 0 in name order (see
[Unit numbers](#unit-numbers)).

#### `turn` `( -- n )` 1 tick

The turn number. Turns asleep count.

#### `extent` `( -- w h )` 1 tick

The board's width and height. Columns run 0 to `w-1`, rows 0 to `h-1`.

#### `dist` `( x y -- n )` 1 tick

How many steps from my square to `(x, y)`: the Manhattan distance,
`|dx| + |dy|`.

#### `my-flag` `( -- x y )`, `enemy-flag` `( -- x y )` 2 ticks each

Where my player's flag stands, or the nearest enemy flag; `-1 -1` if there
is none - every carrier destroyed, or the flag not yet designated. Every
flag's square is public knowledge: this does not come from the map. With more
than one enemy flag, the nearest is chosen (see
[section 9](#9-determinism-and-tie-breaking)). `my-flag` does not care whether
I am the carrier; `flag?` does.

#### `contact` `( -- x y attack health )` 2 ticks

The enemy I fought on my square last turn: where it stood when the fight
began, and its **designed** attack and health; `-1 -1 -1 -1` if I fought
nobody. This is what wakes a sleeper, and what a sleeper reads first.

### 7.8 The map

#### `map` `( x y -- kind turn )` 3 ticks

What my army knows of a square: the kind as a number the constants
`unknown`, `empty`, `friend`, `enemy` and `off-board` name, and the turn the
knowledge dates from (`-1` for unknown or off the board). A square I stand on
is `friend`.

#### `enemy-at` `( x y -- attack health )` 3 ticks

The designed attack and health of the enemy my army remembers on a square,
or `-1 -1` if it remembers no enemy there.

#### `nearest-friend`, `nearest-enemy`, `nearest-unknown` `( -- x y d )` 4 ticks each

The nearest square of that kind on my army's map, with its distance from
me; `-1 -1 -1` if there is none. `nearest-friend` excludes my own square.
Ties are settled as [section 9](#9-determinism-and-tie-breaking) says.

### 7.9 The radio

#### `say name` `( w1 w2 w3 -- )` 5 ticks

Send three cells to one of my own units by name, or to every one of them
with `say all`. The name is a word of the program, written after `say`, and
is case-sensitive. Delivered after every controller has run, read next turn.
A message to a unit that is not mine, is destroyed, or has no controller is
dropped and noted in my trace.

#### `recv` `( -- w1 w2 w3 flag )` 2 ticks

The oldest message in my inbox and a true flag, or `0 0 0 0` when the inbox
is empty. Reading removes the message.

#### `flush` `( -- )` 1 tick

Empty my inbox.

### 7.10 Actuators

#### `move` `( dir -- )` 1 tick

My order for the turn: a step `north`, `east`, `south` or `west` (1 to 4).
A later `move` or `hold` replaces it. Anything but 1 to 4 is ignored. The
run goes on: `halt` after it if there is nothing more to decide.

#### `hold` `( -- )` 1 tick

No order, said on purpose. The effect is that of giving no order at all,
for a tick more; its use is making the choice visible in the trace.

#### `sleep` `( n -- )` 1 tick

Sleep for `n` turns, 1 to 100 (a count outside that is clamped), and end the
run. The order so far stands.

---

## 8. Quick reference card

| Word | Ticks | Stack effect |
|---|---|---|
| `dup` | 1 | `( a -- a a )` |
| `drop` | 1 | `( a -- )` |
| `swap` | 1 | `( a b -- b a )` |
| `over` | 1 | `( a b -- a b a )` |
| `rot` | 1 | `( a b c -- b c a )` |
| `nip` | 1 | `( a b -- b )` |
| `tuck` | 1 | `( a b -- b a b )` |
| `2dup` | 1 | `( a b -- a b a b )` |
| `2drop` | 1 | `( a b -- )` |
| `2swap` | 1 | `( a b c d -- c d a b )` |
| `>r` | 1 | `( a -- ) R: ( -- a )` |
| `r>` | 1 | `( -- a ) R: ( a -- )` |
| `+` | 1 | `( a b -- a+b )` |
| `-` | 1 | `( a b -- a-b )` |
| `1+` | 1 | `( a -- a+1 )` |
| `1-` | 1 | `( a -- a-1 )` |
| `negate` | 1 | `( a -- -a )` |
| `abs` | 1 | `( a -- \|a\| )` |
| `sign` | 1 | `( a -- -1\|0\|1 )` |
| `min` | 1 | `( a b -- lesser )` |
| `max` | 1 | `( a b -- greater )` |
| `*` | 2 | `( a b -- a*b )` |
| `/` | 2 | `( a b -- a/b )` |
| `mod` | 2 | `( a b -- a mod b )` |
| `and` | 1 | `( a b -- a&b )` |
| `or` | 1 | `( a b -- a\|b )` |
| `xor` | 1 | `( a b -- a^b )` |
| `invert` | 1 | `( a -- ~a )` |
| `=` | 1 | `( a b -- flag )` |
| `<>` | 1 | `( a b -- flag )` |
| `<` | 1 | `( a b -- flag )` |
| `>` | 1 | `( a b -- flag )` |
| `0=` | 1 | `( a -- flag )` |
| `0<` | 1 | `( a -- flag )` |
| `@` | 1 | `( addr -- value )` |
| `!` | 1 | `( value addr -- )` |
| `if` | 1 | `( flag -- )` |
| `else` | 1 | `( -- )` |
| `then` | 0 | `( -- )` |
| `begin` | 0 | `( -- )` |
| `until` | 1 | `( flag -- )` |
| `again` | 1 | `( -- )` |
| `while` | 1 | `( flag -- )` |
| `repeat` | 1 | `( -- )` |
| `exit` | 1 | `( -- )` |
| `halt` | 0 | `( -- )` |
| `:` | 0 | `: name ... ;` |
| `;` | 1 | `( -- )` |
| `constant` | 0 | `n constant name` |
| `variable` | 0 | `variable name` |
| `create` | 0 | `create name n allot` |
| `allot` | 0 | `create name n allot` |
| `pos` | 1 | `( -- x y )` |
| `health` | 1 | `( -- n )` |
| `energy` | 1 | `( -- n )` |
| `flag?` | 1 | `( -- flag )` |
| `me` | 1 | `( -- n )` |
| `turn` | 1 | `( -- n )` |
| `extent` | 1 | `( -- w h )` |
| `dist` | 1 | `( x y -- n )` |
| `my-flag` | 2 | `( -- x y )` |
| `enemy-flag` | 2 | `( -- x y )` |
| `contact` | 2 | `( -- x y attack health )` |
| `map` | 3 | `( x y -- kind turn )` |
| `enemy-at` | 3 | `( x y -- attack health )` |
| `nearest-friend` | 4 | `( -- x y d )` |
| `nearest-enemy` | 4 | `( -- x y d )` |
| `nearest-unknown` | 4 | `( -- x y d )` |
| `say` | 5 | `( w1 w2 w3 -- ) say name` |
| `recv` | 2 | `( -- w1 w2 w3 flag )` |
| `flush` | 1 | `( -- )` |
| `move` | 1 | `( dir -- )` |
| `hold` | 1 | `( -- )` |
| `sleep` | 1 | `( n -- )` |

A number, a constant's name or a variable's name costs **1** tick to push; a
use of a defined word costs **1** tick for the call and its body as it runs.

Constants: `north` = 1, `east` = 2, `south` = 3, `west` = 4, `unknown` = 0, `empty` = 1, `friend` = 2, `enemy` = 3, `off-board` = 4, `true` = -1, `false` = 0.

Limits: data stack 32 · return stack 16 · memory 1024 cells · cells 32-bit,
wrapping · `sleep` 1-100 · cap `100 × compute` ticks per turn · 1 energy per
`100 × compute` ticks on the meter.

---

## 9. Determinism and tie-breaking

The game has no randomness (R1.2). Programs fit that rule: the same program
with the same snapshot, memory and inbox always gives the same order, sends
the same messages and spends the same ticks. Some practical consequences:

- **"Nearest" ties are settled by position.** `nearest-friend`,
  `nearest-enemy`, `nearest-unknown` and `enemy-flag` pick the closest
  square. If two are equally close, they pick the one in the row nearer
  **your own edge** of the board: row 0 for the player deployed nearer row 0,
  the last row for the other. If that still ties, they pick the lower x. Both
  seats of a mirrored game therefore make mirrored choices.
- **Controllers run in a fixed order**, but none of them can see another's
  output from the same turn, so the order can't matter.
- **A game whose whole state repeats stops as undecided.** The state includes
  memory, meters, sleep counters and inboxes. A program that patrols a fixed
  loop will eventually repeat and end the game. A program that changes its
  memory every turn (a counter, for example) avoids that, but then the
  50-quiet-turns rule or the 500-turn cap will end the game instead.

If you want behaviour that varies between units, base it on something that
differs between them, such as `me` (the unit number), the square, or `turn`.

---

## 10. Patterns and idioms

### Name the decision

A definition costs a tick to call and reads like a sentence at the top
level. Give every test and every action a name, and comment each with its
stack effect; the top level then says what the unit does, and the listing
prices each decision on the line that defines it.

```forth
\ a unit that reads as a sentence
3 constant need
: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;
: broke? ( -- flag ) energy need < ;
: hunting? ( -- flag ) enemy-flag nip 0< 0= ;

broke? if rest then
hunting? if south step then
rest
```

### Afford it before you order it

A move costs `ceil(designed health ÷ 4)` energy, and a strike costs the
attack value. A unit that arrives without energy for a strike is inert in the
fight it walked into. Check energy before moving:

```forth
\ fare 1 + attack 2 for this type
3 constant need
: rest ( -- ) 1 sleep ;      \ free: recovers 2 energy and costs 2 ticks
energy need < if rest then   \ can't afford both: rest instead
south move
```

### Test what the map says about a square

```forth
\ what stands south of me, as my army knows it
: south-of-me ( -- x y ) pos 1+ ;
south-of-me map drop                 \ the kind; the turn is dropped
dup friend = if drop hold halt then  \ one of mine: wait
dup enemy = if drop south move halt then
drop                                 \ unknown, empty or off the board
south move
```

### Turn a delta into a direction

With `dx` or `dy` reduced to −1, 0 or 1 by `sign`:

- east/west: `3 − sign(dx)` gives 2 (`east`) for dx > 0 and 4 (`west`) for dx < 0
- south/north: `2 + sign(dy)` gives 3 (`south`) for dy > 0 and 1 (`north`) for dy < 0

```forth
\ towards the enemy flag along the row
: ew ( dx -- dir ) sign 3 swap - ;
: ns ( dy -- dir ) sign 2 + ;
enemy-flag drop pos drop -           \ dx to the flag
dup 0= if drop hold else ew move then
```

Make sure the delta isn't zero first: `3 − 0` is 3, which means south. The
explicit `0 > if east else west then` costs the same and cannot be read wrong.

### Read the whole inbox

```forth
\ take every message; keep the last one's words in memory
variable kind  variable arg-x  variable arg-y
begin recv while
  arg-y ! arg-x ! kind !
repeat 2drop drop                    \ the zeros an empty inbox pushes
kind @ 1 = if arg-x @ arg-y @ 2drop then
hold
```

`recv` pushes `w1 w2 w3` and a flag; `while` takes the flag. Each message
costs at least 6 ticks to read and store, and the inbox has no size limit.
Either bound the loop with a counter, or `flush` once you have what you
need.

### A message protocol

Three cells aren't much. A common convention is **word 1 = kind** and
words 2-3 = coordinates or a value. Agree the kinds across every type in your
army, for example:

| Kind | Meaning | w2, w3 |
|---|---|---|
| 1 | rally here | x, y |
| 2 | flag under attack from | x, y |
| 3 | I'm taking the target at | x, y |

Kind 0 is best left unused, so that a message you forgot to fill in is easy
to spot: an empty inbox reads as `0 0 0`.

### State machines in memory

Keep a mode in a variable and dispatch on it at the top of the program:

```forth
\ mode: 0 = start, 1 = advancing, 2 = holding
variable mode
: start ( -- ) 1 mode ! north move ;
: advancing ( -- ) north move ;
: holding ( -- ) hold ;
mode @ dup 0= if drop start exit then
1 = if advancing else holding then
```

Number the modes so that 0, the value of unwritten memory, is a safe
starting state.

### Different roles from one program

```forth
\ unit 0 of this type leads, unit 1 takes the left flank, the rest the right
: leader ( -- ) south move ;
: left ( -- ) west move ;
: right ( -- ) east move ;
me dup 0= if drop leader exit then
1 = if left else right then
```

### Counting and timers

```forth
\ a per-unit counter of turns awake, and a limit on them
variable awake
awake @ 1+ dup awake !
20 > if 100 sleep then
hold
```

`turn` gives absolute time, and turns asleep keep counting. A memory counter
counts only the turns the program actually ran.

### Spend nothing when there's nothing to do

`sleep` is the cheapest action in the game: 2 ticks with its count, and the
unit still recovers energy and strikes back. A guard that sleeps 100 turns at
a time costs almost nothing and is woken by the first blow. The longer the
sleep, the slower the unit reacts to messages, since messages don't wake it.

### Keep a cell out of the way

`>r` puts the top of the stack on the return stack and `r>` brings it back,
for a value that would otherwise need juggling under two others. Bring it
back before the definition returns, or `;` finds your cell where its return
address should be and the controller faults.

```forth
\ the greater of two distances, keeping the first square's x aside
: further? ( x1 y1 x2 y2 -- flag ) dist >r dist r> < ;
3 3 5 5 further? if hold else south move then
```

---

## 11. Worked examples

All three examples compile, and were run against the machine while this
guide was written.

### 11.1 Patrol: memory as state

Walks its row from edge to edge, turning at each end. A variable holds the
heading. It uses about 20 ticks a turn and fits compute 1.

```forth
\ patrol: walk my row from edge to edge, turning at each end
variable heading        \ 1 east, -1 west; 0 before the first turn, read as east

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;
\ the heading I have, or east before I have chosen one
: chosen ( -- h ) heading @ dup 0= if drop 1 then ;
\ would a step that way leave the board?
: at-edge? ( h -- flag ) pos drop + dup 0< swap extent drop 1- > or ;

energy 1 < if rest then                 \ the fare for health 1-4
chosen dup at-edge? if negate then      \ at the end of the row: turn round
dup heading !
0 > if east else west then step
```

Line by line: `chosen` reads the heading and treats a fresh cell as east.
`at-edge?` adds the heading to my column and asks whether the result is off
either end. The heading, turned if need be, is written back and turned into a
direction. Nothing else is remembered, so two units of the type patrol
independently.

### 11.2 Keep and guard: the radio

A Keep that stands still and, when struck, tells everyone where the blow came
from:

```forth
\ keep: stand still; when struck, tell everyone where the blow came from
: rest ( -- ) 1 sleep ;
contact dup 0< if 2drop 2drop rest then     \ nobody fought me last turn
2drop                                       \ its attack and health: not needed
1 rot rot say all                           \ kind 1, x, y: come here
hold
```

`contact` pushes four cells, or four −1s. The test `dup 0<` reads the health,
the top one; when there was no fight, all four are dropped and the Keep rests.
Otherwise the attacker's statistics are dropped, the kind is pushed and
rotated under the square, and `say all` takes `1 x y` as its three words.

A guard that waits beside it, listening, and walks to the square the Keep
names:

```forth
\ guard: wait by the keep; when it calls, walk to the square it names
3 constant need           \ fare 1 + attack 2
variable goal-x  variable goal-y  variable called

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;
\ take every message; a kind-1 message names where to go
: listen ( -- )
    begin recv while
        rot 1 = if goal-y ! goal-x ! true called ! else 2drop then
    repeat 2drop drop ;
\ the longer leg first: down the column when it is the longer
: toward ( dx dy -- dir )
    over abs over abs < if nip 0 > if south else north then
    else drop 0 > if east else west then then ;

listen
called @ 0= if rest then                    \ nothing to do yet
energy need < if rest then
goal-x @ pos drop -  goal-y @ pos nip -     \ dx dy
2dup or 0= if 2drop false called ! hold halt then   \ arrived
toward step
```

The guard rests a turn at a time rather than sleeping long, because a
message does not wake a sleeper. `listen` reads every message and keeps the
last call; `rot` brings the kind, the deepest of the three words, to the top
to test it. When the guard arrives, it clears `called` and holds until the
next call.

### 11.3 Reading the default hunter

The hunter every stock type that hunts runs, as `domain/army.py` ships it for
the Runner (`need` 3: a fare of 1 plus an attack of 2):

```forth
3 constant need
: target ( -- x y ) enemy-flag ;
\ hunter: walk at the nearest enemy flag, round my own units, and fight
\ whatever I walk into. I set out only when I can afford a step and the
\ strike that may follow it, so that I arrive able to fight; when I cannot,
\ or when my own units stand both ways round, I rest a turn.
\
\ need is a step's fare plus my attack; target is what I walk at

variable way-x      \ -1 west, 0 level, 1 east: towards the flag
variable way-y      \ -1 north, 0 level, 1 south
variable row-gap    \ how far along the row the flag is
variable col-gap    \ how far down the column

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;

\ is one of my own on the square? a level axis looks at my own square,
\ which is mine, so it answers yes and the other axis is tried
: mine? ( x y -- flag ) map drop friend = ;
: row-clear? ( -- flag ) pos swap way-x @ + swap mine? 0= ;
: col-clear? ( -- flag ) pos way-y @ + mine? 0= ;
: row-step ( -- ) way-x @ 0 > if east else west then step ;
: col-step ( -- ) way-y @ 0 > if south else north then step ;

\ which way, and how far, is the flag from me?
: aim ( fx fy -- ) pos rot swap - col-gap ! - row-gap !
    row-gap @ sign way-x !  col-gap @ sign way-y ! ;

energy need < if rest then
target dup 0< if 2drop rest then        \ nothing left to hunt
aim
row-gap @ abs col-gap @ abs < if        \ the shorter axis first
    col-clear? if col-step then
    row-clear? if row-step then
else
    row-clear? if row-step then
    col-clear? if col-step then
then
rest                                    \ my own stand both ways: wait
```

Read it from the top level up. A hunter that cannot afford a step and a
strike rests. One with no enemy flag to go at rests. Otherwise `aim` works
out which way the flag is along each axis and how far, keeping both in
variables, and the hunter tries the shorter axis first, then the other, each
only if the square it would step onto is not one of its own. `step` is
`move halt`, so the first step that is allowed ends the run; if both are
blocked, the hunter rests. The straight run costs 174 ticks against a Runner's
cap of 500, and every default program is held within its cap on every turn
of a stock-army game by `tests/test_default_army.py`.

---

## 12. Testing and debugging

### Before you commit

- `set program` / the armoury editor will catch a word the machine does not
  have or a structure left open, and show you ticks per line and per
  definition.
- Compare the straight-run total and your longest path against the cap
  (`100 × compute`). If a path can reach the cap, the unit will sometimes give
  no order at all.
- Count the stack. Write the stack effect beside every definition and check
  that the top level ends with nothing left over - leftovers cost nothing,
  but a word that wants more than is there faults, and a fault drops the
  order.

### Run a program directly in Python

The machine is a pure function, so you can test a program without playing
a game. From the repository root:

```python
# PYTHONPATH=src python3 try_program.py
from board_game_concept.domain.program import Program, Snapshot, run
from board_game_concept.domain.army_map import ArmyMap

program = Program(open('guard.fs').read())      # raises ProgramError on a bad program

# turn 5, an 8 x 8 board, I am player 1; friends by name -> square;
# flags by player number -> square; the army's map; my own edge row
snapshot = Snapshot(5, 8, 8, 1, {'guard1': (3, 3)}, {2: (4, 7)}, ArmyMap(), edge=0)

me = {'x': 3, 'y': 3, 'health': 4, 'energy': 10, 'flag': False, 'number': 0}
memory, inbox = {}, [(2, 6, 1)]                  # persisted between calls by you

result = run(program, snapshot, me, None, memory, inbox,
             compute=1, energy=me['energy'], meter=0)
print(result.order, result.said, result.sleep, result.ticks, result.charged,
      result.halted, result.halted_word, memory)
```

`result.order` is `None`, `'hold'`, or a direction 1-4. `contact`, the fifth
argument, is `(x, y, attack, health)` or `None`. To put things on the map,
build an `ArmyMap` and fill in `visited[(x, y)] = turn` or
`enemies[(x, y)] = (turn, attack, health)`. Call `run` repeatedly, carrying
`memory`, `inbox` and `result.meter` forward, to simulate several turns.
`program.listing()` gives each line's ticks and each definition's total, as
`show program` prints them.

`tests/test_program_executor.py` and `tests/test_program_parser.py` have many
more examples of driving the machine this way.

### Play it

- **One game:** `python matches/arena.py --game 900 --p1 my_doctrine.yaml --p2 matches/bots/flag_hunt.yaml`.
  The log in `matches/logs/game_900.log` has the board after every turn and
  every controller trace.
- **Single-handed:** take both seats as the administrator (see the README's
  "Playing a game single-handed"), set your program on one side, and commit
  both.

### Read the traces

After the game resolves, `show turn <n>` prints the board and **your**
controllers' traces for that turn: ticks spent, energy charged, the order
given, messages said and dropped, whether the unit slept, was woken, or
halted, and at which word and line. `show turn <n> known` draws the board as
your army knew it, which is exactly what your programs were reading. Use
`next` and `prev` to step through turns.

Things to look for:

| Trace shows | Likely cause |
|---|---|
| `halted` at a line, every turn | A loop that never exits, or a path longer than the cap |
| `halted` at `drop`, `+`, `!` or another word that takes something | The stack was emptier than you thought: a sensor that pushes two cells read as one, or a branch that leaves a different depth |
| `halted` at `@` or `!` | An address outside the 1024 cells: a value where an address should be |
| `halted`, and energy 0 | The unit thought itself out of energy. Rest more, or think less. |
| order given, but the unit didn't move | The meter charge left too little energy for the fare, or the move went off the board |
| a message `dropped` | The recipient's name is misspelled or in the wrong case, it is destroyed, or it is a compute-0 type |
| a unit idles all game | `move` was given a cell that is not 1 to 4, or the order was followed by words that replaced it |

---

## 13. Pitfalls

1. **Mind the depth.** Every word's stack effect is in the reference; a word
   that wants more than is on the stack faults, the controller halts there
   and gives no order. `pos` pushes two cells and `contact` four: drop what
   you do not use.
2. **`move` does not end the run.** The words after it run too, and a later
   `move` or `hold` replaces it. End the turn's thinking with `halt` or
   `sleep` when the decision is made.
3. **A halted controller gives no order,** even if it already ran `move`.
   Keep the longest path well under the cap.
4. **A zero delta is not "no move".** `3 − sign(0)` is 3, which is south.
   Check that you haven't arrived before computing a direction.
5. **Stepping onto a friend starts a fight.** Friendly fire is total. Check
   with `map` (`friend`) before stepping.
6. **Messages don't wake sleepers,** and they arrive a turn late. A long
   sleep means a slow response.
7. **Unit numbers follow string order,** so `x10` < `x2`. Zero-pad names when
   the numbering matters.
8. **`contact` and `enemy-at` report designed statistics,** not the health an
   enemy has left.
9. **The map is memory, not sight.** An enemy stays where it was met until
   you stand on its square. Check the turn `map` pushes for the age of a
   sighting.
10. **`nearest-friend` excludes your own square;** `my-flag` does not care
    whether you are the carrier. Use `flag?` for that.
11. **Nothing to report is −1, except from `recv`.** `enemy-flag`,
    `nearest-*`, `contact` and `enemy-at` push −1s; an empty inbox pushes
    `0 0 0 0`, a zero flag. Test the top cell with `0<` or the flag with
    `if`.
12. **Definitions come first.** A name must be defined above every use of
    it, may not be used inside its own definition, and may not be defined
    twice. A definition is not a label: it runs only when named.
13. **`;` and `then` must balance.** A definition or an `if` left open, or a
    `;` outside a definition, is refused when the program is set, naming the
    line it was opened on.
14. **Cells wrap.** `2147483647 1+` is −2147483648, with no warning. The
    board's numbers are small; keep your counters that way too.
15. **Patrols that repeat end the game.** A whole-game state that has been
    seen before stops the game as undecided.
16. **Energy is shared.** Every tick is eventually paid for out of the same
    energy that buys moves and strikes. A unit that thinks every turn on a
    small compute pays for it in moves.
