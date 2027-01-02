# Programming Units: A Development Guide

This guide covers how to write the programs your unit types run. It explains
the language - a small, strict subset of C - the header `unit.h` that is its
whole library, how a run works, what each line costs and why, and ends with
worked examples, common patterns and a way to test a program before you
commit it.

Everything here was checked against the compiler in
`src/board_game_concept/domain/compiler.py`, the preprocessor beside it, the
machine in `program.py` and the think phase in `board.py`. The rules behind it
are `GAME_RULES.md` **R10** and the `program-language`, `program-preprocessor`
and `unit-program` specifications under `openspec/`. If this guide disagrees
with the code, the code is right; please fix the guide. Every program in a `c`
block below is compiled by `tests/test_programming_guide.py`, with the game's
compiler and with the system's C compiler when there is one, so an example you
copy is one the game accepts; the cost table in [section 8](#8-what-everything-costs)
is held to the compiler's own, row for row.

---

## Contents

1. [What a program is](#1-what-a-program-is)
2. [Getting a program onto a type](#2-getting-a-program-onto-a-type)
3. [The language](#3-the-language)
4. [The preprocessor](#4-the-preprocessor)
5. [`unit.h`: the reference](#5-unith-the-reference)
6. [How a run works](#6-how-a-run-works)
7. [Paying for thought: the cap and the meter](#7-paying-for-thought-the-cap-and-the-meter)
8. [What everything costs](#8-what-everything-costs)
9. [Determinism and tie-breaking](#9-determinism-and-tie-breaking)
10. [Patterns and idioms](#10-patterns-and-idioms)
11. [Worked examples](#11-worked-examples)
12. [The machine code](#12-the-machine-code)
13. [Testing and debugging](#13-testing-and-debugging)
14. [Pitfalls](#14-pitfalls)

---

## 1. What a program is

Players give no orders during play. Once every setup is committed, the game
plays itself to the end, and every move a unit makes comes from its
**controller**: a small machine that runs its type's **program** once per
turn.

- A program belongs to a **unit type**. Every unit of that type runs the same
  code, but each unit has its own memory, inbox, meter and sleep state.
- Only a type with **compute above 0** has a controller. A compute-0 type
  (a wall or turret) has no program, and setting one on it is refused.
- A program runs in the **think phase**, the first of the six phases of a
  turn. It reads the board as the turn began and decides on one order for its
  unit: a step north, east, south or west, or nothing. It can also send
  messages to friendly units and put its unit to sleep.
- Thinking costs **energy**, from the same pool the unit spends on moving and
  striking. Every operation has a fixed price in **ticks**, and ticks are
  converted to energy through a meter (see
  [section 7](#7-paying-for-thought-the-cap-and-the-meter)).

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

A program is a C source file, conventionally saved with a `.c` extension. You
can set it any time during setup, until you commit. After the commit it is
fixed.

Here is a whole one. It is the program this guide returns to when it shows a
listing and, in [section 12](#12-the-machine-code), the machine code it
compiles to:

```c
#include <unit.h>

/* sentry: step south while I can afford a step and a strike, and rest when
 * I cannot. I count my steps. */

#define NEED 3          /* a step's fare plus my attack */

int steps;              /* how many steps I have ordered: kept between turns */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

int main(void) {
    if (energy() < NEED) rest();
    steps++;
    move(SOUTH);
}
```

**Command line (`bgcclient`):**

```
bgcclient> add type Sentry s 2 4 10 2
bgcclient> set program Sentry sentry.c
bgcclient> show program Sentry
bgcclient> show machine Sentry
```

`set program` reads the file on the machine where the client runs, compiles
it, and lists it back with the tick cost of each line and the total of each
function. `show program <type>` lists any type you are allowed to read the
same way, with the per-turn cap the type's compute buys and the cost of a
straight run:

```
Sentry: compute 2, 200 ticks per energy, cap 200 ticks a turn
LINE  TICKS  PROGRAM
   1      -  #include <unit.h>
   2      -
   3      -  /* sentry: step south while I can afford a step and a strike, and rest when
   4      -   * I cannot. I count my steps. */
   5      -
   6      -  #define NEED 3          /* a step's fare plus my attack */
   7      -
   8      -  int steps;              /* how many steps I have ordered: kept between turns */
   9      -
  10      -  /* a turn's rest */
  11      3  _Noreturn void rest(void) { sleep(1); }
                 = rest() costs 3 ticks a call
  12      -
  13      -  int main(void) {
  14      5      if (energy() < NEED) rest();
  15      5      steps++;
  16      2      move(SOUTH);
  17      -  }
a straight run costs 15 ticks
```

A line that is blank, a comment, a directive or a declaration without an
initialiser costs nothing and shows no ticks. Under the line that opens a
function is what a call of it costs. `show machine <type>` prints the machine
code the program compiled to, for whoever wants to see it; nothing else shows
it (see [section 12](#12-the-machine-code)).

**Web interface:** the armoury has a program editor for each type with
compute. As you type, it sends the text to the server's compiler and draws
what comes back: every line priced in ticks, each function's total under the
line that opens it, and the cost of a straight run against the type's cap. A
line the compiler refuses is marked with the compiler's message, and the
program cannot be set until it is fixed. Beneath the listing, folded, are the
table of what each operation and function costs and the machine code the
program compiled to.

**Match doctrines (`src/board_game_concept/campaign/doctrines/*.yaml`, or a file of your own):** a type's `program:` key names a
file, relative to the YAML file:

```yaml
types:
  - {name: Lance, symbol: '!', attack: 8, health: 2, energy: 10, compute: 4, program: programs/hunter9.c}
```

**Checking happens when you set the program.** The compiler refuses, naming
the line and saying what is wrong in the language's own terms:

- what C itself would refuse - a missing semicolon (`line 4: expected ';'`),
  a name that is not declared (`line 3: fly is not declared`), a function
  used before it is declared, a name declared twice, a `const` assigned to, a
  non-void function that may reach its end without returning, a `_Noreturn`
  function that may return;
- a construct the subset lacks, by name: `line 2: floats are not supported;
  every number is an int`, and likewise for `char`, `unsigned`, `long`,
  `enum`, `typedef`, `sizeof`, `goto`, casts and the rest of
  [section 3.7](#37-what-is-not-there);
- what the machine would fault on, so that an accepted program never does:
  functions that call each other in a cycle (`f calls g calls f`), calls
  nested more than sixteen deep, an expression too deep for the machine's
  stack, an array index the compiler can see is out of range, a global
  pointer initialised at its declaration, a global initialised with anything
  but a constant, more memory than the 1024 cells there are;
- a `say` whose recipient is not a name in quotes, a number that does not fit
  a cell, and a `#` line that is not a directive.

The type keeps its previous program. A program is never refused for what it
would *do*: `while (true) {}` is accepted, and the cap stops it when it
runs; an array indexed by a variable is accepted, and the fault stops it if
the index is ever out of range.

**Default programs.** Every type in the stock catalogue (`domain/army.py`)
ships with a program. These are good starting points to read and adapt:

| Program | Used by | What it does |
|---|---|---|
| hunter | Runner, Line, Lance, Heavy | Walks towards the nearest enemy flag, going round its own units, and looks for it while none has been found: across the board, then wherever nobody has looked. Rests if it can't afford a step and a strike. |
| explorer | Scout | Walks towards the nearest unknown square, sidesteps obstacles, and gives up after 20 turns without progress. |
| vanguard | Pawn | Steps towards the enemy's edge of the board, never onto a friend. |
| warden | Keep | `sleep(MAX_SLEEP);`. It wakes only when struck. |

Run `show program Runner` (or any other type) in a session to see one; the
hunter is read through in [section 11.3](#113-reading-the-default-hunter).

---

## 3. The language

The language is C with most of it taken away. What is left is a C compiler's
C: every program the game accepts is accepted, without a warning, by an
ordinary C compiler given `unit.h` on its include path (`cc -std=c11 -Wall
-Wextra`), and the guide's tests hold it to that. So a C compiler is a
second checker you can lean on, and what you know of C holds unless this
section says otherwise.

### 3.1 The shape of a program

```c
#include <unit.h>                 /* every program begins so */

#define NEED 3                    /* names for numbers */

int steps_taken;                  /* globals: the unit's memory */

/* functions, each defined before it is used */
_Noreturn void rest(void) { sleep(1); }

bool clear_ahead(void) {
    struct point me = pos();
    return map(me.x, me.y + 1).kind != FRIEND;
}

int main(void) {                  /* runs once every turn */
    if (energy() < NEED) rest();
    if (clear_ahead()) {
        steps_taken++;
        move(SOUTH);
    }
}
```

- **A program is one file** of declarations and functions, and
  `int main(void)` is what runs each turn. There is no other entry point and
  no other file: `#include` brings in only the headers the game holds.
- **Everything is declared before it is used,** as in C: a function above its
  first call (a prototype counts), a variable above its first read. Names are
  **case-sensitive**: `Move` is not `move`.
- **Comments** are C's, `/* ... */` and `// ...`. They cost nothing, and
  neither do blank lines, directives or declarations.
- **`main` ends the turn's thinking** when it returns or runs off its end:
  the order it gave stands. `halt()` ends it from anywhere, and so does
  `sleep()`. `return` from `main` costs nothing.

### 3.2 Types and values

There are two types of value, and both are one **cell** of the machine:

- **`int`** is a 32-bit two's complement integer, −2147483648 to 2147483647.
  Arithmetic **wraps**: `2147483647 + 1` is −2147483648, with no warning and
  no fault. `/` and `%` truncate towards zero, as C does (`-7 / 2` is −3 and
  `-7 % 2` is −1), and **anything divided by zero is 0**, as is anything `%`
  zero; neither is a fault. A shift is by a **constant** amount only:
  `x << 2` is `x * 4`, and `>>` is arithmetic, so `-8 >> 1` is −4.
- **`bool`**, from `<stdbool.h>` (which `unit.h` includes), holds 0 or 1.
  A comparison, `!`, `&&` or `||` yields 1 or 0, and an `int` stored in a
  `bool` becomes 0 or 1. In a test - `if`, `while`, `for`, `? :`, `&&`,
  `||`, `!` - any non-zero value is true. `&&` and `||` evaluate their right
  side only when the left leaves the answer undecided, and the ticks of a
  right side that is skipped are not spent.
- A **character literal** such as `'a'` is its code, an `int`. There is no
  `char`, and no string anywhere but as the recipient of `say`.
- A **`const int`** is a named number: `const int NEED = 3;` costs what
  writing `3` costs, must be initialised with a constant, and cannot be
  assigned to. `#define` does the same job in the preprocessor.

There are no floats, no `unsigned`, `long`, `short` or `char`, no `enum`
(name numbers with `#define` or `const int`), no `typedef`, no `union`, no
casts and no `sizeof` - every value is a cell, so there is nothing to ask the
size of.

### 3.3 Variables

Every variable - a global, a parameter, a local - is **one cell of the
unit's memory**, or one cell per field for a struct and one per element for
an array. There is no recursion, so no variable ever needs more than one
cell, and the compiler gives each its own. That is why a variable read costs
two ticks: a cell's address, then a fetch (see
[section 8](#8-what-everything-costs)).

- **Globals persist.** A global keeps its value from one turn to the next,
  for the unit's life. It is 0 until written. A global with an initialiser
  (`int budget = 5;`) holds that value the first time the program runs and
  is **not** reset on later turns; the initialiser must be a constant, as C
  requires. Globals are how a unit remembers anything; name them for what
  they remember.
- **Locals are block-scoped,** as in C, and each has a cell of its own. A
  local with an initialiser is set every time its declaration runs. One
  without reads whatever its cell last held - 0 the first turn, and the
  previous run's leftovers after that - so initialise your locals, as a C
  compiler would make you.
- **`static` locals persist** like a global and are initialised once. A
  static local is a global with a smaller name.
- **Parameters** are the function's own cells, filled by the caller's
  values. A function may change them; the caller's variables are untouched.
- There are **1024 cells** in all. The listing refuses a program that needs
  more, saying how many it needs. Holding memory costs nothing.

### 3.4 Functions

```c
#include <unit.h>

/* a function is defined before it is called, takes its arguments by value,
 * and returns an int, a bool, a struct or nothing */

int twice(int n) { return n + n; }

bool near(struct point p) { return dist(p.x, p.y) < 3; }

struct point ahead(void) {
    struct point me = pos();
    me.y += 1;
    return me;
}

/* a function that always ends the turn says so: both compilers check that
 * it never reaches its end, and a reader sees the turn stop at the call */
_Noreturn void step(int direction) { move(direction); halt(); }

int main(void) {
    if (near(enemy_flag())) step(SOUTH);
    if (twice(energy()) < 7) halt();        /* too tired to go on */
    step(near(ahead()) ? NORTH : EAST);
}
```

- A function is **defined, or at least declared, before it is called**. The
  compiler refuses a call to a function declared further down, naming both
  lines.
- **No recursion.** A function may not call itself, directly or through
  others; a cycle is refused naming it (`f calls g calls f`). So every
  function's cost is a finite sum, which the listing shows on the line that
  opens it. Calls may nest at most **sixteen** deep along any path; the
  compiler refuses a program that nests them deeper, naming the chain.
- A function that returns a value must **return on every path**; one that
  may reach its end without a `return` is refused, as a C compiler would
  warn.
- **`_Noreturn`** marks a function that never returns because it always
  ends the turn's thinking with `halt()` or `sleep()`. The compiler checks
  that it cannot reach its end, and a C compiler checks the same. The
  default programs use it for `rest()` and `step()`, so that a line such as
  `if (energy() < NEED) rest();` reads as what it is: the end of the turn
  when the test holds.
- **Costs.** The line that calls a function pays for its argument
  expressions and 1 tick for the call. The function's own total, shown on its
  opening line, pays 2 ticks to take each argument into its cell, every
  statement in the body once, and 1 tick to return at the closing brace. A
  `return` in the middle of a body costs 1 more, the jump out; as the last
  statement it costs nothing extra. A `return` from `main` costs nothing at
  all: the turn's thinking simply ends.

### 3.5 Structs, arrays and pointers

```c
#include <unit.h>

struct goal { struct point at; int since; };    /* a struct may hold a struct */

struct goal target;                             /* in memory, like every global */
int seen[5];                                    /* how often each map kind was ahead */

void clear(int *cell) { *cell = 0; }           /* a pointer is a cell's address */

int main(void) {
    struct point flag = enemy_flag();           /* a sensor's answer, by value */
    if (flag.x != target.at.x || flag.y != target.at.y) {
        target.at = flag;                       /* copied a field at a time */
        target.since = turn();
    }
    struct point me = pos();
    int kind = map(me.x, me.y + 1).kind;        /* 0 to 4: always in range */
    seen[kind]++;
    if (seen[kind] > 10) clear(&seen[kind]);
    hold();
}
```

- A **struct** is its fields laid out in cells: `int`, `bool` or another
  struct. Structs are passed and returned by value, and `a = b` copies them a
  field at a time, costing 2 ticks a field on top of producing the value. A
  struct assignment is a statement, not a value: `(m = recv()).ok` is
  refused. Every sensor that answers more than one number returns a struct
  (`struct point`, `struct sighting` and the rest of
  [section 5](#5-unith-the-reference)); read the fields you want and ignore
  the others.
- An **array** has a constant size and lives in memory, global or local.
  `seen[5]` is five cells, indexed 0 to 4. An index the compiler can see -
  a constant - is checked when the program is set, and one out of range is
  refused. An index that is a variable is checked **when it runs**: out of
  range, the controller faults, halts at that line and gives no order (see
  [section 6](#6-how-a-run-works)). Indexing by a variable costs 3 ticks
  more than reading a variable; by a constant, 1 or nothing.
- A **pointer** is a cell address. `&x`, `&a[i]` and `&s.f` take one;
  `*p`, `p[i]` and `p->f` use one; `p + n` and `p++` count in cells, and
  pointers may be compared. A pointer may point at an `int`, a `bool` or a
  struct, and an array decays to a pointer when passed, as in C. A **global
  pointer cannot be initialised** at its declaration: point it at something
  in `main`. A pointer that reaches outside the 1024 cells faults when it is
  used.

### 3.6 Statements

The statements are C's: `if` and `else`; `while`, `do ... while` and `for`,
with a declaration allowed in a `for` header; `switch` with `case`,
`default` and `break`, falling through where there is no `break` as C does;
`break` and `continue`; `return`; blocks; and expression statements built
from assignment, the compound assignments (`+=` and the rest), `++` and
`--` before or after a name, the comma operator and `? :`.

```c
#include <unit.h>

/* lookout: step towards the nearest enemy my army knows of within three
 * squares along my row; rest when there is none */

int found;                          /* the column it was found in, or -1 */

_Noreturn void rest(void) { sleep(1); }

int main(void) {
    struct point me = pos();
    found = -1;
    for (int gap = 1; gap < 4; gap++) {                 /* nearest first */
        if (map(me.x - gap, me.y).kind == ENEMY) { found = me.x - gap; break; }
        if (map(me.x + gap, me.y).kind == ENEMY) { found = me.x + gap; break; }
    }
    if (found < 0) rest();                              /* none within three */
    switch (sign(found - me.x)) {
    case -1: move(WEST); break;
    case 1: move(EAST); break;
    default: hold();
    }
}
```

Two things to keep in mind, both about cost: a loop pays for its test and its
jump **on every lap**, so the straight-run total the listing shows (each
statement once) is not the cost of a turn that loops; and a `switch` tries
its cases in order, 5 ticks each, so a long `switch` on a late case is
dearer than it looks. The lookout's straight run is 122 ticks, but a turn
costs between 104 and 210 depending on how far it has to look, so it needs
compute 3. [Section 8](#8-what-everything-costs) has the numbers.

### 3.7 What is not there

The compiler names what it lacks when it meets it, rather than complaining
of an unexpected token. There is no:

| Missing | The compiler says | Use instead |
|---|---|---|
| `float`, `double` | floats are not supported; every number is an int | integers; the board's numbers are small |
| `char`, strings | the language has no strings or characters, only ints | a character literal is an int; `say`'s recipient is the one string |
| `unsigned`, `long`, `short`, `signed` | every number is a signed 32-bit int | `int` |
| `enum` | name numbers with `#define` or `const int` | `#define`, `const int` |
| `typedef`, `union`, `extern`, `goto`, `sizeof`, casts | not supported | - |
| recursion | `f calls f`, or the cycle | a loop, or a global |
| a shift by a variable | a shift must be by a constant amount | `*` and `/` |
| `main` with arguments, or `void main` | main must be declared `int main(void)` | - |
| `#include "file"`, or any header but the built-in ones | only the built-in headers can be included | one file |
| function pointers, variable-length arrays, `static` functions, bit-fields | expected a declaration, or not supported | - |

`register`, `volatile`, `inline`, `restrict`, `auto` and the `_`-prefixed
keywords of C11 are refused by name too; none has anything to do on this
machine.

---

## 4. The preprocessor

A program passes through a C preprocessor before it is compiled: the one
most people who have read any C already know, cut down. Comments are
removed, lines ending in `\` are joined, lines beginning with `#` are
carried out, and macros are expanded, on C's preprocessing tokens with C's
rules.

```c
#include <unit.h>

#define NEED 3                                      /* a named number */
#define STEP(d) do { move(d); halt(); } while (0)   /* an inline helper */
#define FIELD(s, f) s##_##f                         /* token pasting */

#ifndef NEED
#error define NEED first
#endif

int flag_x;         /* the enemy flag's column, kept between turns */

int main(void) {
    FIELD(flag, x) = enemy_flag().x;                /* flag_x = ... */
#if NEED > 2
    if (energy() < NEED) sleep(1);
#endif
    if (flag_x < 0) sleep(1);
    STEP(SOUTH);
}
```

- **`#define NAME body`** replaces every later `NAME` with its body;
  **`#define NAME(a, b) body`** replaces every later `NAME(x, y)` with the
  body, `a` and `b` replaced by the arguments given, and is refused at a use
  with the wrong number of them. **`##`** pastes two tokens into one. A macro
  is never expanded inside its own expansion, as in C. Redefining a macro
  with a different body is refused; **`#undef NAME`** ends a definition
  first. There is no `#` stringising, because there are no strings to make.
- **`#if`** takes an integer constant expression, with `defined(NAME)`; a
  name that is no macro is 0 in it, as in C. **`#ifdef`**, **`#ifndef`**,
  **`#elif`**, **`#else`** and **`#endif`** keep or drop the lines between
  them. An `#if` without its `#endif` is refused naming the line it opened
  on; a stray `#else` or `#endif` naming its own.
- **`#include <unit.h>`** brings in the game's header, and every program
  needs it. `<stdbool.h>` and `<stdint.h>` are accepted and bring in nothing
  (`unit.h` already includes the first), so a program compiles unchanged
  with a system compiler. Any other header, and any `#include "..."`, is
  refused: a program is one file. Including a header twice is harmless.
- **`#error text`** refuses the program with the text, naming the line, so a
  program can refuse its own misconfiguration. **`#pragma`** is ignored. A
  `#` line that is none of these is refused naming the line.
- **`__LINE__`** is the source line it stands on.
- **Everything speaks of the source line you wrote.** A refusal in a token a
  macro produced names the line the macro was used on and the macro's name;
  a line using a macro is priced at what its expansion compiled to; a
  directive line costs nothing of its own.
- **Expansion is bounded.** A program longer than 4096 lines, a line whose
  expansion runs past 4096 tokens, or macros nested more than 64 deep in
  macros is refused, naming the line. Nothing outside the program and the
  built-in headers is read: no file, no environment, no clock.

A macro and a function do the same job at different prices. A function-like
macro pastes its body in wherever it is used, costing the body's ticks there
and nothing to call; a function costs 1 tick to call and 2 to take each
argument, but its body is in one place, priced once on the line that opens
it, and a C compiler can check it. The default programs use `#define` for
numbers and functions for everything else.

---

## 5. `unit.h`: the reference

`unit.h` is the whole library. Every function in it is one word of the
machine and costs what that word costs; a sensor that answers more than one
number returns a struct. Here it is, as the game ships it:

```c
/* unit.h - what a unit's program can see and do.
 *
 * Every function here is one word of the machine and costs what that word
 * costs; a sensor that answers more than one number returns a struct. A
 * square that is not there, a flag that is gone or not found and an enemy that is not
 * where you looked answer -1 in every field.
 */
#ifndef UNIT_H
#define UNIT_H

#include <stdbool.h>

/* the directions move() takes */
#define NORTH 1
#define EAST 2
#define SOUTH 3
#define WEST 4

/* what map() says a square holds: nothing known, nothing, one of mine, an
 * enemy, or no square at all */
#define UNKNOWN 0
#define EMPTY 1
#define FRIEND 2
#define ENEMY 3
#define OFF_BOARD 4

/* the longest sleep() a unit may take in one order */
#define MAX_SLEEP 100

struct point { int x; int y; };
struct size { int w; int h; };
struct sighting { int x; int y; int d; };
struct contact { int x; int y; int attack; int health; };
struct cell { int kind; int turn; };
struct enemy { int attack; int health; };
struct message { int a; int b; int c; bool ok; };

/* what I am and where I stand */
struct point pos(void);
int health(void);
int energy(void);
bool has_flag(void);
int me(void);
int turn(void);
struct size extent(void);
int dist(int x, int y);
struct point my_flag(void);
struct point enemy_flag(void);
int flag_supply(void);
int flags_left(void);
struct contact contact(void);

/* what my army knows of the board */
struct cell map(int x, int y);
struct enemy enemy_at(int x, int y);
struct sighting nearest_friend(void);
struct sighting nearest_enemy(void);
struct sighting nearest_unknown(void);

/* the radio: three words to one of my own, by name, or to "all" */
void say(const char *to, int a, int b, int c);
struct message recv(void);
void flush(void);

/* what I do this turn. halt() and sleep() end the turn's thinking */
void move(int direction);
void hold(void);
_Noreturn void sleep(int turns);
_Noreturn void halt(void);

/* arithmetic the machine does in one tick */
int abs(int n);
int sign(int n);
int min(int a, int b);
int max(int a, int b);

#endif
```

A few rules that hold throughout:

- **Nothing to report is −1 in every field.** A flag that has fallen, a
  square that is not there, an enemy that is not where you looked, a fight
  that did not happen: `-1` in each field of the answer. The one exception
  is `recv`, whose `ok` is `false` and whose words are 0 when the inbox is
  empty.
- **Coordinates** run west to east from column 0 and north to south from row
  0; `extent()` gives the width and height, so the last column is `w - 1`
  and the last row `h - 1`.
- **Every answer is as the turn began.** Nothing a controller does this turn
  shows in any sensor this turn.
- **No answer costs more or less for what it says.** `nearest_enemy()` costs
  4 ticks whether the map holds twelve enemies or none, so a program's cost
  along a path is the same on every board.

### 5.1 The constants

`NORTH`, `EAST`, `SOUTH` and `WEST` (1 to 4) are the directions `move()`
takes. `UNKNOWN`, `EMPTY`, `FRIEND`, `ENEMY` and `OFF_BOARD` (0 to 4) are
what `map()` answers in `kind`. `MAX_SLEEP` (100) is the longest sleep.
`true` and `false` come from `<stdbool.h>`. Each costs what a number costs.

### 5.2 What I am and where I stand

| Function | Answers |
|---|---|
| `struct point pos(void)` | my own square, `x` and `y` |
| `int health(void)` | my health as the turn began: what is left, not the design |
| `int energy(void)` | my energy as the turn began |
| `bool has_flag(void)` | whether I carry my player's flag |
| `int me(void)` | my number among my type's units, from 0 in name order (see [Unit numbers](#unit-numbers)) |
| `int turn(void)` | the turn number; turns asleep count |
| `struct size extent(void)` | the board's width `w` and height `h` |
| `int dist(int x, int y)` | how many steps from my square to `(x, y)`: the Manhattan distance, `|dx| + |dy|` |
| `struct point my_flag(void)` | where my player's flag stands, or −1 −1 if there is none: every carrier destroyed, or the flag not yet designated. It does not care whether I am the carrier; `has_flag()` does |
| `struct point enemy_flag(void)` | where the nearest enemy flag **my army knows of** stands, or −1 −1. Most games hide flags: one is known once a unit of yours has had it in sight, and then to the whole army, where it was last seen. Where a game shows its flags, every one of them is known from the start. With more than one enemy flag, the nearest is chosen as [section 9](#9-determinism-and-tie-breaking) says |
| `int flags_left(void)` | how many enemy flags still stand, found or not. `enemy_flag().x < 0 && flags_left() > 0` is a flag that has still to be found |
| `int flag_supply(void)` | how many more units my own flag can heal: 9 to begin with, 1 less for each health it gives back. 0 once my flag has fallen |
| `struct contact contact(void)` | the enemy I fought on my square last turn: where it stood when the fight began, `x` and `y`, and its **designed** `attack` and `health`; −1 in every field if I fought nobody. This is what wakes a sleeper, and what a sleeper reads first |

### 5.3 What my army knows of the board

The shared map is the army's knowledge of the board. A square becomes known
only when one of your units stands on it, fights on it, or ends a turn with
it in sight. Nothing further off is sensed. For each square the map holds one of five kinds:

| `kind` | Meaning | `turn` with it |
|---|---|---|
| `UNKNOWN` | No unit of yours has stood, fought or looked here | −1 |
| `EMPTY` | A unit of yours stood here or had it in sight, and nothing was met since | the turn it was last stood on or seen |
| `FRIEND` | One of your units stands here now | the current turn |
| `ENEMY` | An enemy was fought or seen here | the turn it was last met |
| `OFF_BOARD` | The coordinates are outside the board | −1 |

Every unit sees the squares within its type's **sight** at the end of a turn,
diagonals counting as one: the eight around it for a sight of 1, and every
square within six for the stock Scout. So an enemy in sight of one of yours is
on the map next turn, though `contact()` answers only
for one you fought. A remembered enemy stays on the map until one of your
units has that square in sight and finds it gone. The map is not told when an enemy
walks away, so check the `turn` a cell carries to judge how stale a sighting
is.

| Function | Answers |
|---|---|
| `struct cell map(int x, int y)` | what my army knows of a square: its `kind` and the `turn` the knowledge dates from. A square I stand on is `FRIEND` |
| `struct enemy enemy_at(int x, int y)` | the designed `attack` and `health` of the enemy my army remembers on a square, or −1 −1 if it remembers none there |
| `struct sighting nearest_friend(void)` | the nearest square my army knows a friend on, `x`, `y` and its distance `d` from me, or −1 in each; my own square is excluded |
| `struct sighting nearest_enemy(void)` | the nearest square my army knows an enemy on, or −1s |
| `struct sighting nearest_unknown(void)` | the nearest square my army knows nothing of, or −1s |

Ties among nearest squares are settled as
[section 9](#9-determinism-and-tie-breaking) says.

### 5.4 The radio

| Function | Does |
|---|---|
| `void say(const char *to, int a, int b, int c)` | send three numbers to one of my own units by name, `say("keep1", ...)`, or to every one of them, `say("all", ...)`. The recipient must be a literal in quotes and is case-sensitive. Delivered after every controller has run, read next turn. A message to a unit that is not mine, is destroyed, or has no controller is dropped and noted in my trace |
| `struct message recv(void)` | the oldest message in my inbox, `a`, `b`, `c` and `ok` true, or three 0s and `ok` false when the inbox is empty. Reading removes the message |
| `void flush(void)` | empty my inbox |

The inbox is unbounded and messages never expire; a unit that never reads
them keeps them all.

### 5.5 What I do this turn

| Function | Does |
|---|---|
| `void move(int direction)` | my order for the turn: a step `NORTH`, `EAST`, `SOUTH` or `WEST`. A later `move()` or `hold()` replaces it. A value that is not 1 to 4 is ignored, and any earlier order stands. The run goes on: `halt()` after it if there is nothing more to decide |
| `void hold(void)` | no order, said on purpose. The effect is that of giving no order at all, for a tick more; its use is making the choice visible in the trace |
| `_Noreturn void sleep(int turns)` | sleep for so many turns, 1 to `MAX_SLEEP` (a count outside that is clamped), and end the run. The order so far stands |
| `_Noreturn void halt(void)` | end the run. The order so far stands. Costs nothing |

### 5.6 Arithmetic the machine does in one tick

`abs(n)`, `sign(n)` (−1, 0 or 1), `min(a, b)` and `max(a, b)` are words of
the machine and cost 1 tick each, where the same thing written out in `if`s
costs several. Use them.

---

## 6. How a run works

Each turn, an awake unit with a controller and a program runs once:

1. The machine's stacks are emptied, and `main` is called. Memory - every
   global, and every cell a local or a parameter lives in - is as the last
   run left it.
2. Statements run in order; a call runs the function's body and comes back.
3. Before each operation, the machine checks two limits (see
   [section 7](#7-paying-for-thought-the-cap-and-the-meter)). If either would
   be exceeded, the controller **halts** there.
4. The run ends at the first of these:

| Ends by | Order for the turn | Messages said | Sleep | Trace |
|---|---|---|---|---|
| `main` returning, or running off its end | **kept** | sent | none | normal |
| `halt()` | **kept** | sent | none | normal |
| `sleep(n)` | **kept** | sent | `n` turns | records the sleep |
| Hitting the per-turn tick cap | **dropped** | sent | none | `halted` at that line |
| The meter needing energy the unit doesn't have | **dropped** | sent | none | `halted` at that line |
| A fault | **dropped** | sent | none | `halted` at that line |

**The order.** `move()` and `hold()` set the turn's order. A later one replaces
an earlier one, and nothing is applied until the run ends. `move()` given a
value that is not 1 to 4 does nothing, and any earlier order stands. If the
run ends without any `move()` or `hold()`, the unit stays where it is. That
has the same effect as `hold()`, but costs one tick less. Neither function
ends the run: the statements after it run too, and are paid for. Call
`halt()` after the order if there is nothing more to think, or put the order
in a `_Noreturn` function that does.

**Sleep keeps the order.** `move(NORTH); sleep(3);` moves north this turn,
then sleeps for the next three turns. A `sleep()` or `halt()` inside a
function ends the whole run, not just the function.

**A halt drops the order but not the bill.** Every tick spent before a halt is
still charged to the meter, and any `say()` already executed is still
delivered. The operation the controller halted at is not charged.

**Faults.** The compiler refuses anything that would overrun the machine's
stacks, so an accepted program never faults on them. The one fault an
accepted program can meet is an **index out of range when it runs**: an array
indexed by a variable that is outside the array, or a pointer that has been
walked outside the 1024 cells of memory. The controller halts there as it
halts at the cap, the unit gives no order, and the trace names the line. These
are **not** faults: dividing by zero (the answer is 0), arithmetic that
overflows (it wraps), `move()` with a value that is not a direction (ignored),
`sleep()` with a count outside 1 to 100 (clamped).

### Sleeping and waking

`sleep(n)` (1 to 100) turns the controller off for the next `n` turns. A
sleeping unit spends no ticks and gives no order, but it still recovers 2
energy a turn and still strikes back at whatever walks into it.

- **Only a blow wakes a sleeper.** If the unit was in a contest on its square,
  its sleep is cancelled at the end of that turn and its controller runs next
  turn. Use `contact()` then to see what hit it.
- **Messages do not wake a sleeper.** They wait in the inbox.
- `sleep(1)` means "skip one turn", so a program that always ends in
  `sleep(1)` runs every other turn.

### Unit numbers

`me()` is the unit's number among its type's units, counting from 0. Units
are numbered in **name order**, counting every unit of the type the player
deployed, destroyed or not, so a unit's number never changes.

The sort is by string, so `lance10` comes before `lance2`. If the numbering
matters, give the units names that sort the way you mean them to, such as
`lance01`, `lance02` and so on.

---

## 7. Paying for thought: the cap and the meter

Let `cap = 100 × compute`.

**The cap.** A run may spend at most `cap` ticks in one turn. The operation
that would take it past the cap is not executed: the controller halts there,
and the order is dropped.

**The meter.** Every tick spent is added to the unit's meter. Each time the
meter reaches `cap`, the unit pays **1 energy** and the meter drops by `cap`.
The remainder carries over to the next turn. The charge is taken in the think
phase, before movement, so thinking can leave a unit unable to pay for the
move it just ordered. When that happens the move is refused and reported.

**Running out of energy.** If an operation would fill the meter and the unit
doesn't have the energy to pay, the controller halts at that operation. A
unit with 0 energy can still think until its meter is about to fill.

Some consequences:

- Thinking never costs more than **1 energy per turn**, because the cap is
  equal to the meter's size.
- A program that reaches the cap every turn pays 1 energy a turn and gives
  **no order** for it. That is the worst case.
- A program spending `t` ticks every turn on compute `c` pays 1 energy every
  `100c ÷ t` turns. For example, on compute 2 a 60-tick program pays on turn 4
  (meter 240, charge 1, carry 40), and the next charge comes sooner because
  of the carry.
- Ticks are charged **for what runs**, not per line. A loop body that runs
  ten times is paid for ten times, and a function's body is paid for every
  time it is called, plus one tick for the call.
- No operation costs more or less depending on what it answers, so a
  program's cost on a given path is the same on every board.

**Budgeting a program.** Work out your longest path through the code, then
pick a compute value whose cap covers it with room to spare. The armoury
editor and `show program` show two things: the ticks of each line, with each
function's total under the line that opens it; and the cost of a *straight
run* - every statement of `main` once, each call priced at its function's
total. The straight run is not the longest path when your code loops, and a
loop needs counting by hand; nor is it the usual cost when `main` ends early
most turns, as the default programs do. The default hunter's straight run is
269 ticks on a cap of 300 or more, and no default program has come within
half of its cap on any turn of a stock game.

Remember that compute is also bought with points: a type costs
`attack + health + energy + compute`.

---

## 8. What everything costs

Underneath, a program is compiled into the words of a small stack machine.
Every word has a fixed price in ticks, and **a line costs the sum of the
words compiled from it**, which is the number the listing shows beside it.
You never need to read those words - [section 12](#12-the-machine-code) is
for when you want to - but the prices follow from them, and knowing a few
explains every number in a listing:

- **A number costs 1 tick** - a literal, a `#define`d name, a `const int`,
  `NORTH` or `FRIEND`.
- **A variable is a cell of memory**, and so is a field or an element.
  Reading one is its address and a fetch: **2 ticks**. Writing one is the
  value, then its address and a store: **2 ticks** on top of the value. So
  `x = 5;` costs 3 and `x = y;` costs 4, and the first thing a function does
  with each argument is store it in its cell, 2 ticks a parameter.
- **`+`, `-`, the bitwise operators and the comparisons cost 1**; `*`, `/`
  and `%` cost 2. A comparison *in a test* costs 1, because the machine's
  truth is any non-zero value; a comparison *kept as a value* costs 1 more,
  to make it C's 1 or 0.
- **A test costs 1 and a branch costs 1.** `if (x) ...` is a read, the test
  and whatever follows; `else` adds a jump; `&&` and `||` are branches, 3
  ticks, and the right side is paid for only when it is reached; `? :` is a
  test and a branch.
- **A loop pays its test and its jump every lap.** `break` and `continue`
  cost 3 and make every lap of their loop 6 dearer, because the loop must
  read a mark each time round; a `switch` tries its cases in order at 5
  ticks each.
- **A call costs 1**, plus the function's total (shown on its opening line),
  which pays 2 to take each argument and 1 to return. `return` in the middle
  of a function costs 1; in `main`, or as a function's last statement, it
  costs nothing. `halt()` costs nothing.

The two tables below are the compiler's own: `GET /_/program` serves them,
the armoury folds them open beneath the editor, and `tests/test_programming_guide.py`
holds the copy here to them row for row. *Ticks* is what the operation
itself costs; *the line costs* is what the whole example line costs in a
listing, so you can see the operation's price in its context.

### Operations

| Operation | Ticks | For example | The line costs | Why |
|---|---|---|---|---|
| a number, or a name from #define or const | 1 | `x = NEED;` | 3 | the number and the store |
| reading a variable | 2 | `x = y;` | 4 | the address and the fetch, then the store |
| assigning to a variable | 2 | `x = 5;` | 3 | the number, then the address and the store |
| + - | 1 | `x = y + 1;` | 6 | a read, the number, the sum and the store |
| * / % | 2 | `x = y * 2;` | 7 | a read, the number, the product and the store |
| & \| ^ | 1 | `x = y & 1;` | 6 | a read, the number, the and and the store |
| << by a constant | 3 | `x = y << 1;` | 7 | a multiplication by the power of two |
| >> by a constant | 8 | `x = y >> 1;` | 12 | a division by the power of two, with a test and a correction so that a negative number rounds as C does |
| == != < > in a test | 1 | `if (x == y) hold();` | 7 | two reads, the comparison, the test and the call |
| <= >= in a test | 2 | `if (x <= y) hold();` | 8 | a comparison and a not |
| a comparison kept as a value | 2 | `x = y < 1;` | 7 | the comparison, then one tick to make it a 0 or a 1 |
| ! in a test | 1 | `if (!x) hold();` | 5 | as a value, 1 more |
| - or ~ before a value | 1 | `x = -y;` | 5 | a read, the negation and the store |
| && \|\| in a test | 3 | `if (x > 0 && y > 0) hold();` | 13 | the branch; the right side is only paid when it is reached |
| ? : | 2 | `x = y > 0 ? 1 : 2;` | 10 | the test, the branch, one of the values and the store |
| x++ x-- | 5 | `x++;` | 5 | a read, the step and the store |
| x += ... and the other compound assignments | 5 | `x += 2;` | 6 | a read, the number, the sum and the store |
| if | 1 | `if (x) hold();` | 4 | a read, the test and the call |
| else | 1 | `if (x) hold(); else rest();` | 6 | the test and both calls; one branch runs, the test is paid once |
| a loop: every lap | 2 | `while (x > 0) x--;` | 11 | the test, the lap and the step, paid every lap |
| while (true): every lap | 1 | `while (true) hold();` | 2 | the hold and the jump back |
| break or continue | 3 | `while (x > 0) if (x-- == 3) break;` | 27 | a mark in a cell the loop reads every lap, which makes each lap 6 dearer |
| switch: each case tried | 5 | `switch (x) { case 1: hold(); break; default: rest(); }` | 12 | storing the value, then the case and the default |
| calling a function | 1 | `rest();` | 1 | and the function's total, shown on its opening line |
| taking an argument | 2 | `step(NORTH);` | 2 | the caller pays the direction and the call; the function's total pays 2 to take each argument into its cell |
| return from a function | 1 | `if (x < 0) return 1;` | 7 | a read, the comparison, the test, the value and the return; the last statement returns for nothing |
| return in main | 0 | `if (x < 0) return 0;` | 5 | the turn's thinking ends: nothing to pay |
| indexing an array by a variable | 3 | `x = seen[y];` | 7 | the index and the addition on top of the read; an index that is a constant costs 1 or nothing |
| copying a struct | 4 | `p = my_flag();` | 6 | the sensor, then a store a field |
| &x, the address of a variable | 1 | `q = &x;` | 3 | an address is a number |
| *q, what a pointer points at | 1 | `x = *q;` | 5 | a read of the pointer and one of its cell, then the store |

### Functions of `unit.h`

| Function | Ticks | For example | The line costs | What it answers |
|---|---|---|---|---|
| `struct point pos(void)` | 1 | `p = pos();` | 5 | where I stand |
| `int health(void)` | 1 | `x = health();` | 3 | my health as the turn began |
| `int energy(void)` | 1 | `x = energy();` | 3 | my energy as the turn began |
| `bool has_flag(void)` | 1 | `if (has_flag()) hold();` | 3 | whether I carry my flag |
| `int me(void)` | 1 | `x = me();` | 3 | my number among my type's units, from 0 |
| `int turn(void)` | 1 | `x = turn();` | 3 | the turn number |
| `struct size extent(void)` | 1 | `board = extent();` | 5 | the board's width and height |
| `int dist(int x, int y)` | 1 | `x = dist(3, 4);` | 5 | how many steps from me to a square |
| `struct point my_flag(void)` | 2 | `p = my_flag();` | 6 | where my flag stands, or -1 -1 |
| `struct point enemy_flag(void)` | 2 | `p = enemy_flag();` | 6 | where the nearest enemy flag my army knows of stands, or -1 -1 |
| `int flag_supply(void)` | 1 | `x = flag_supply();` | 3 | how many more my flag can heal |
| `int flags_left(void)` | 1 | `x = flags_left();` | 3 | how many enemy flags still stand, found or not |
| `struct contact contact(void)` | 2 | `fight = contact();` | 10 | the enemy I fought last turn, or -1 in every field |
| `struct cell map(int x, int y)` | 3 | `here = map(3, 4);` | 9 | what my army knows of a square, and from which turn |
| `struct enemy enemy_at(int x, int y)` | 3 | `foe = enemy_at(3, 4);` | 9 | the enemy my army remembers on a square, or -1 -1 |
| `struct sighting nearest_friend(void)` | 4 | `seen_at = nearest_friend();` | 10 | the nearest square my army knows a friend on, with its distance |
| `struct sighting nearest_enemy(void)` | 4 | `seen_at = nearest_enemy();` | 10 | the nearest square my army knows an enemy on, with its distance |
| `struct sighting nearest_unknown(void)` | 4 | `seen_at = nearest_unknown();` | 10 | the nearest square my army knows nothing of, with its distance |
| `void say(const char *to, int a, int b, int c)` | 5 | `say("all", 1, 2, 3);` | 8 | three numbers to one of my units by name, or to "all" |
| `struct message recv(void)` | 2 | `word = recv();` | 11 | the oldest message in my inbox, ok false when there is none |
| `void flush(void)` | 1 | `flush();` | 1 | empty my inbox |
| `void move(int direction)` | 1 | `move(NORTH);` | 2 | my order for the turn: a step |
| `void hold(void)` | 1 | `hold();` | 1 | my order for the turn: stay |
| `_Noreturn void sleep(int turns)` | 1 | `sleep(5);` | 2 | sleep so many turns and end the thinking |
| `_Noreturn void halt(void)` | 0 | `halt();` | 0 | end the turn's thinking; the order stands |
| `int abs(int n)` | 1 | `x = abs(y);` | 5 | the absolute value |
| `int sign(int n)` | 1 | `x = sign(y);` | 5 | -1, 0 or 1 |
| `int min(int a, int b)` | 1 | `x = min(y, 3);` | 6 | the lesser |
| `int max(int a, int b)` | 1 | `x = max(y, 3);` | 6 | the greater |

### The machine's limits

A point of compute buys **100 ticks** of thinking a turn, and 100 ticks a
turn is the most the meter charges one energy for. Cells are **32 bits**;
memory is **1024 cells**; an expression may need at most **32 cells** of the
machine's stack at once, and calls may nest at most **16 deep** - both are
checked when the program is set, never when it runs. The longest sleep is
**100 turns**.

---

## 9. Determinism and tie-breaking

The game has no randomness (R1.2). Programs fit that rule: the same program
with the same snapshot, memory and inbox always gives the same order, sends
the same messages and spends the same ticks. Some practical consequences:

- **"Nearest" ties are settled by position.** `nearest_friend()`,
  `nearest_enemy()`, `nearest_unknown()` and `enemy_flag()` pick the closest
  square. If two are equally close, they pick the one in the row nearer
  **your own edge** of the board: row 0 for the player deployed nearer row 0,
  the last row for the other. If that still ties, they pick the lower x. Both
  seats of a mirrored game therefore make mirrored choices.
- **Controllers run in a fixed order**, but none of them can see another's
  output from the same turn, so the order can't matter.
- **A game whose whole state repeats stops as undecided.** The state includes
  memory, meters, sleep counters and inboxes. A program that patrols a fixed
  loop will eventually repeat and end the game. A program that changes a
  global every turn (a counter, for example) avoids that, but then the
  50-quiet-turns rule or the 500-turn cap will end the game instead.

If you want behaviour that varies between units, base it on something that
differs between them, such as `me()` (the unit number), the square, or
`turn()`.

---

## 10. Patterns and idioms

### Name the decision

A function costs a tick to call and reads like a sentence in `main`. Give
every test and every action a name, and say in a comment what it decides;
`main` then says what the unit does, and the listing prices each decision on
the line that defines it.

```c
#include <unit.h>

/* a unit that reads as a sentence */

#define NEED 3

_Noreturn void rest(void) { sleep(1); }
_Noreturn void step(int direction) { move(direction); halt(); }

/* can I not afford a step and a strike? */
bool broke(void) { return energy() < NEED; }

/* is there an enemy flag left to go at? */
bool hunting(void) { return enemy_flag().x >= 0; }

int main(void) {
    if (broke()) rest();
    if (hunting()) step(SOUTH);
    rest();
}
```

### End the turn where the decision is made

`move()` does not end the run. The default programs put every order in a
`_Noreturn` function - `step()` is `move(direction); halt();` - so that a
line such as `if (clear) step(SOUTH);` is read, by you and by both compilers,
as the end of the turn when the test holds. Everything after it in `main` is
what happens when it did not.

### Afford it before you order it

A move costs `ceil(designed health ÷ 4)` energy, and a strike costs the
attack value. A unit that arrives without energy for a strike is inert in the
fight it walked into. Check energy before moving:

```c
#include <unit.h>

#define NEED 3      /* fare 1 + attack 2 for this type */

_Noreturn void rest(void) { sleep(1); }     /* free: recovers 2 energy, costs 3 ticks */

int main(void) {
    if (energy() < NEED) rest();            /* can't afford both: rest instead */
    move(SOUTH);
}
```

### Test what the map says about a square

```c
#include <unit.h>

/* what stands south of me, as my army knows it */

_Noreturn void stay(void) { hold(); halt(); }

int main(void) {
    struct point me = pos();
    int kind = map(me.x, me.y + 1).kind;
    if (kind == FRIEND) stay();             /* one of mine: wait */
    if (kind == OFF_BOARD) stay();          /* the edge */
    move(SOUTH);                            /* unknown, empty or an enemy */
}
```

### Turn a delta into a direction

With a delta reduced to −1, 0 or 1 by `sign()`, a conditional names the
direction. Make sure the delta isn't zero first: a zero delta is not "no
move", it is whichever branch 0 falls into.

```c
#include <unit.h>

/* towards the enemy flag along the row */

int main(void) {
    int dx = enemy_flag().x - pos().x;
    if (dx == 0) hold();
    else move(dx > 0 ? EAST : WEST);
}
```

For two deltas, take the longer leg first; the guard in
[section 11.2](#112-keep-and-guard-the-radio) has a `toward()` that does.

### Read the whole inbox

```c
#include <unit.h>

/* take every message; keep the last one's words */

int kind, arg_x, arg_y;

int main(void) {
    struct message m = recv();
    while (m.ok) {
        kind = m.a;
        arg_x = m.b;
        arg_y = m.c;
        m = recv();
    }
    hold();
}
```

`recv()` costs 11 ticks once its four fields are stored, and the loop and the
stores bring a message to about 27 ticks; the inbox has no size limit.
Either bound the loop with a counter, or `flush()` once you have what you
need.

### A message protocol

Three numbers aren't much. A common convention is **`a` = kind** and `b`,
`c` = coordinates or a value. Agree the kinds across every type in your army,
for example:

| Kind | Meaning | `b`, `c` |
|---|---|---|
| 1 | rally here | x, y |
| 2 | flag under attack from | x, y |
| 3 | I'm taking the target at | x, y |

Kind 0 is best left unused, so that a message you forgot to fill in is easy
to spot. Name the kinds with `#define`.

### State machines in memory

Keep a mode in a global and dispatch on it at the top of the program:

```c
#include <unit.h>

/* mode: what I am doing, kept between turns */

#define START 0             /* the value of unwritten memory: a safe start */
#define ADVANCING 1
#define HOLDING 2

int mode;

int main(void) {
    switch (mode) {
    case START:
        mode = ADVANCING;
        move(NORTH);
        break;
    case ADVANCING:
        if (pos().y == 0) mode = HOLDING;
        move(NORTH);
        break;
    default:
        hold();
    }
}
```

Number the modes so that 0, the value of unwritten memory, is a safe
starting state.

### Different roles from one program

```c
#include <unit.h>

/* unit 0 of this type leads, unit 1 takes the left flank, the rest the right */

int main(void) {
    switch (me()) {
    case 0: move(SOUTH); break;
    case 1: move(WEST); break;
    default: move(EAST);
    }
}
```

### Counting and timers

```c
#include <unit.h>

/* a per-unit count of turns awake, and a limit on them */

int awake;

int main(void) {
    awake++;
    if (awake > 20) sleep(MAX_SLEEP);
    hold();
}
```

`turn()` gives absolute time, and turns asleep keep counting. A global
counter counts only the turns the program actually ran.

### Spend nothing when there's nothing to do

`sleep()` is the cheapest action in the game: 2 ticks with its count, and
the unit still recovers energy and strikes back. A guard that sleeps 100
turns at a time costs almost nothing and is woken by the first blow. The
longer the sleep, the slower the unit reacts to messages, since messages
don't wake it.

### A macro or a function

```c
#include <unit.h>

#define SQUARE(n) ((n) * (n))               /* pasted in where it is used */

int square(int n) { return n * n; }         /* called: 1 tick, then its total */

int main(void) {
    int d = SQUARE(3) + square(4);
    if (d > 20) hold();
}
```

The macro costs its body wherever it appears, and nothing to call; the
function costs 1 to call, 2 to take its argument and 1 to return, and its
body is priced once, where it is defined. For a line or two the macro is
cheaper; for anything you would want to read in a listing, or have a C
compiler check, write the function.

---

## 11. Worked examples

All three examples compile, and were run against the machine while this
guide was written.

### 11.1 Patrol: memory as state

Walks its row from edge to edge, turning at each end. A global holds the
heading. A turn costs about 60 ticks, and the straight run 73; it fits
compute 1.

```c
#include <unit.h>

/* patrol: walk my row from edge to edge, turning at each end. My heading is
 * kept between turns; nothing else is. */

#define NEED 1          /* the fare for health 1 to 4; I strike nothing */

int heading;            /* 1 east, -1 west; 0 before my first turn, read as east */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* the heading I have, or east before I have chosen one */
int chosen(void) { return heading == 0 ? 1 : heading; }

/* would a step that way leave the board? */
bool at_edge(int way) {
    int x = pos().x + way;
    return x < 0 || x >= extent().w;
}

int main(void) {
    if (energy() < NEED) rest();
    int way = chosen();
    if (at_edge(way)) way = -way;           /* at the end of the row: turn */
    heading = way;
    step(way > 0 ? EAST : WEST);
}
```

Line by line: `chosen()` reads the heading and treats a fresh cell as east.
`at_edge()` adds the heading to my column and asks whether the result is off
either end. The heading, turned if need be, is written back and turned into a
direction. Nothing else is remembered, so two units of the type patrol
independently. The match bots' `fugitive.c` is this program with one more
test: it turns away from an enemy its army knows of within two columns.

### 11.2 Keep and guard: the radio

A Keep that stands still and, when struck, tells everyone where the blow came
from:

```c
#include <unit.h>

/* keep: stand still; when struck, tell everyone where the blow came from */

#define RALLY 1         /* the kind of message that names a square */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

int main(void) {
    struct contact blow = contact();
    if (blow.health < 0) rest();            /* nobody fought me last turn */
    say("all", RALLY, blow.x, blow.y);      /* come here */
    hold();
}
```

`contact()` answers four numbers, or four −1s. The test reads `health`; when
there was no fight the Keep rests, and otherwise the square the attacker
stood on goes out to everyone as a rally. A Keep that sleeps is woken by the
blow, so this program runs the turn after every fight and not otherwise.

A guard that waits beside it, listening, and walks to the square the Keep
names:

```c
#include <unit.h>

/* guard: wait by the keep; when it calls, walk to the square it names */

#define NEED 3          /* fare 1 + attack 2 */
#define RALLY 1         /* the kind of message that names a square */

int goal_x, goal_y;     /* where I was last called to */
bool called;            /* whether I am on my way there */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* take every message; the last call names where to go */
void listen(void) {
    struct message m = recv();
    while (m.ok) {
        if (m.a == RALLY) {
            goal_x = m.b;
            goal_y = m.c;
            called = true;
        }
        m = recv();
    }
}

/* the way to a square so far along the row and down the column: the longer
 * leg first, down the column when it is the longer */
int toward(int dx, int dy) {
    if (abs(dx) < abs(dy)) return dy > 0 ? SOUTH : NORTH;
    return dx > 0 ? EAST : WEST;
}

int main(void) {
    listen();
    if (!called) rest();                    /* nothing to do yet */
    if (energy() < NEED) rest();
    struct point me = pos();
    int dx = goal_x - me.x;
    int dy = goal_y - me.y;
    if (dx == 0 && dy == 0) {               /* arrived */
        called = false;
        hold();
        halt();
    }
    step(toward(dx, dy));
}
```

The guard rests a turn at a time rather than sleeping long, because a
message does not wake a sleeper. `listen()` reads every message and keeps the
last call. When the guard arrives, it clears `called` and holds until the
next call. A turn with an empty inbox and nothing to do costs about
23 ticks; a turn on the way costs about 80, and about 27 more for every
message read.

### 11.3 Reading the default hunter

The hunter every stock type that hunts runs, as `domain/army.py` ships it for
the Runner (`NEED` 3: a fare of 1 plus an attack of 2):

```c
#include <unit.h>

/* hunter: walk at the nearest enemy flag my army knows of, round my own
 * units, and fight whatever I walk into. While none has been found I look for
 * one: across the board down my own column, then wherever nobody has looked.
 * I set out only when I can afford a step and the strike that may follow it,
 * so that I arrive able to fight; when I cannot, or when my own units stand
 * both ways round, I rest a turn.
 *
 * NEED is a step's fare plus my attack; target() is what I walk at. */

#define NEED 3
#define PATIENCE 4      /* turns I wait behind my own before I go round */

int way_x;      /* -1 west, 0 level, 1 east: towards the flag */
int way_y;      /* -1 north, 0 level, 1 south */
int row_gap;    /* how far along the row the flag is */
int col_gap;    /* how far down the column */
int ahead;      /* -1 north, 1 south: the way to their edge */
int waited;     /* turns I have stood behind my own while looking */
bool crossed;   /* have I looked down my own column? */

/* what I walk at: a square, or x below 0 when I know of none */
struct point target(void) { return enemy_flag(); }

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
```

Read it from `main` up. A hunter that cannot afford a step and a strike
rests. One that knows of no flag asks `flags_left()` whether there is one to
find: with none left it rests, and otherwise `search()` gives it somewhere to
look, the far end of its own column first and then the nearest square its army
knows nothing of. It waits a few turns behind its own before it gives up on the
column. Then `aim()` works out which way the square it is going to is along each
axis and how far, keeping both in globals, and the hunter tries the shorter axis
first, then the other, each only if the square it would step onto is not one of
its own. `step()` is `move(); halt();`, so the first step that is allowed ends
the run; if both are blocked, the hunter rests. The straight run costs 388 ticks against a Runner's cap of 500,
and every default program is held within its cap on every turn of a
stock-army game by `tests/test_default_army.py`.

---

## 12. The machine code

The unit machine does not run C. It runs a small stack machine's words, and
the compiler turns your program into them when the program is set. You never
need to read them: every listing, every refusal and every trace speaks of
the lines you wrote. But the words are there for whoever wants to see what
the units are running, and asking is the only way to see them:

- **At the prompt:** `show machine <type>`, for one of your own types, or any
  type as the observer. `show program` never shows a machine word.
- **In the armoury:** the panel *The machine code*, folded beneath the
  editor, holds the code of whatever the editor last compiled.
- **Through the API:** `GET /games/<gameno>/players/<n>/programs/<type>`
  answers the listing with a `machine` field, and `POST /_/program/check`
  answers a `machine` for any program it accepts.

The sentry of [section 2](#2-getting-a-program-onto-a-type) compiles to this.
Each source line stands as a comment, `\ 14:`, above the words it became:

```forth
\ 8: int steps;              /* how many steps I have ordered: kept between turns */
variable steps

\ 11: _Noreturn void rest(void) { sleep(1); }
: rest 1 sleep ;

\ 14:     if (energy() < NEED) rest();
energy 3 < if rest then
\ 15:     steps++;
steps @ 1+ steps !
\ 16:     move(SOUTH);
3 move
```

A global is a `variable`, a cell of memory; a function is a `: name ... ;`
definition, with a cell for each of its parameters and locals; a number is
written out; and a sensor or an actuator is one word. Reading a variable is
its name (its address) and `@`, which is where the two ticks of a variable
read come from; writing one is the value, the name and `!`. The machine code
and the listing are two views of the same words, so a line's ticks are the
ticks of the words under its comment.

**What is stored.** When a program is set, the machine code it compiled to is
stored with the type, and that is what its units run - a later change to the
compiler changes neither a game already recorded nor what `show machine`
shows for it. A halt, at the cap or at a fault, is traced at the **source
line**: `show turn` says `halts at line 9` and the armoury shows the line's
text; the machine word it stopped at is in the record for whoever reads the
machine code, and shown nowhere unasked.

---

## 13. Testing and debugging

### Before you commit

- `set program` and the armoury editor compile the program and refuse what
  C would refuse, naming the line; they show you ticks per line and per
  function.
- A system C compiler agrees with the game's about every program the game
  accepts, so `cc -std=c11 -fsyntax-only -Wall -Wextra -I<dir> guard.c`,
  with `unit.h` copied from `src/board_game_concept/domain/unit.h` into
  `<dir>`, is a second opinion that also catches what the game does not
  check: `if (x = 3)`, an unused variable, a local read before it is set.
- Compare the straight-run total and your longest path against the cap
  (`100 × compute`). If a path can reach the cap, the unit will sometimes
  give no order at all.
- Mind the loops. Every lap of a loop is paid for, and a `while` over the
  inbox or a `for` over the board can cost more than the rest of the program
  together.

### Run a program directly in Python

The compiler and the machine are pure functions, so you can test a program
without playing a game. From the repository root:

```python
# PYTHONPATH=src python3 try_program.py
from board_game_concept.domain.compiler import compile
from board_game_concept.domain.program import Snapshot, run
from board_game_concept.domain.army_map import ArmyMap

compiled = compile(open('guard.c').read())      # raises ProgramError on a bad program
print(compiled.ticks)                           # the straight run
for number, text, ticks, function in compiled.lines:
    print(number, ticks, function, text)        # the listing

# turn 5, an 8 x 8 board, I am player 1; friends by name -> square;
# flags by player number -> square; the army's map; my own edge row
snapshot = Snapshot(5, 8, 8, 1, {'guard1': (3, 3)}, {2: (4, 7)}, ArmyMap(), edge=0)
# known_flags={} would make it a flag not yet found; supply=9 is my own flag's

me = {'x': 3, 'y': 3, 'health': 4, 'energy': 10, 'flag': False, 'number': 0}
memory, inbox = {}, [(1, 6, 1)]                 # persisted between calls by you

result = run(compiled.program, snapshot, me, None, memory, inbox,
             compute=2, energy=me['energy'], meter=0)
print(result.order, result.said, result.sleep, result.ticks, result.charged,
      result.halted, memory)
```

`result.order` is `None`, `'hold'`, or a direction 1-4. `contact`, the fifth
argument, is `(x, y, attack, health)` or `None`. To put things on the map,
build an `ArmyMap` and fill in `visited[(x, y)] = turn` or
`enemies[(x, y)] = (turn, attack, health)`. Call `run` repeatedly, carrying
`memory`, `inbox` and `result.meter` forward, to simulate several turns.
`compiled.machine` is the machine code, and `compiled.program` is what the
units run.

`tests/test_c_compiler.py` has several hundred programs driven this way, one
for every rule of the language, and `tests/test_program_executor.py` drives
the machine beneath it.

### Play it

- **One game:** `python matches/arena.py --game 900 --p1 my_doctrine.yaml --p2 flag_hunt` - a shipped doctrine by name, or a path to a doctrine file.
  The log in `matches/logs/game_900.log` has the board after every turn and
  every controller trace.
- **Single-handed:** take both seats as the administrator (see the README's
  "Playing a game single-handed"), set your program on one side, and commit
  both.

### Read the traces

After the game resolves, `show turn <n>` prints the board and **your**
controllers' traces for that turn: ticks spent, energy charged, the order
given, messages said and dropped, whether the unit slept, was woken, or
halted, and at which line. `show turn <n> known` draws the board as your army
knew it, which is exactly what your programs were reading. Use `next` and
`prev` to step through turns.

Things to look for:

| Trace shows | Likely cause |
|---|---|
| `halts at line` *n*, every turn | A loop that never exits, or a path longer than the cap |
| `halts at line` *n*, where *n* indexes an array | The index was out of range: a sensor's −1 used as a coordinate, or a count that ran past the end |
| `halts at line` *n*, and energy 0 | The unit thought itself out of energy. Rest more, or think less. |
| order given, but the unit didn't move | The meter charge left too little energy for the fare, or the move went off the board |
| a message `dropped` | The recipient's name is misspelled or in the wrong case, it is destroyed, or it is a compute-0 type |
| a unit idles all game | `move()` was given a value that is not 1 to 4, or the order was followed by a `hold()` or another `move()` that replaced it |
| a unit does the same thing whatever happens | A local where a global was meant, or a global never written; or a `_Noreturn` helper called before the test that should guard it |

---

## 14. Pitfalls

1. **`move()` does not end the run.** The statements after it run too, and a
   later `move()` or `hold()` replaces it. End the turn's thinking with
   `halt()` or `sleep()` when the decision is made, or put the order in a
   `_Noreturn` function that does.
2. **A halted controller gives no order,** even if it already ran `move()`.
   Keep the longest path well under the cap, and remember that a loop's
   straight-run cost is one lap.
3. **A zero delta is not "no move".** `dx > 0 ? EAST : WEST` sends a unit
   west when `dx` is 0. Check that you haven't arrived before computing a
   direction.
4. **Stepping onto a friend starts a fight.** Friendly fire is total. Check
   with `map()` (`FRIEND`) before stepping.
5. **Messages don't wake sleepers,** and they arrive a turn late. A long
   sleep means a slow response.
6. **Unit numbers follow string order,** so `x10` < `x2`. Zero-pad names when
   the numbering matters.
7. **`contact()` and `enemy_at()` report designed statistics,** not the
   health an enemy has left.
8. **The map is memory beyond one square.** An enemy further off stays where
   it was met until one of yours has its square in sight. Check the `turn` in a `map()` cell for the age of
   a sighting.
9. **`nearest_friend()` excludes your own square;** `my_flag()` does not care
   whether you are the carrier. Use `has_flag()` for that.
10. **Nothing to report is −1, except from `recv()`.** `enemy_flag()`,
    `nearest_*()`, `contact()` and `enemy_at()` answer −1s; an empty inbox
    answers `ok` false. A −1 used as a coordinate is an index out of range
    waiting to happen.
11. **Globals persist, locals don't.** A global keeps last turn's value, and
    its initialiser runs once, the first turn; a local without an initialiser
    holds whatever its cell last held. Decide which you mean, and initialise
    what you mean to reset.
12. **Declare before use,** as C demands: a function above its first call, a
    name above its first read. The compiler names both lines when you don't.
13. **`=` is not `==`.** `if (x = 3)` is accepted - it is C - and always
    true. A C compiler with `-Wall` catches it; the game's does not.
14. **`switch` falls through** without `break`, as in C, and tries its cases
    in order at 5 ticks each.
15. **Cells wrap.** `2147483647 + 1` is −2147483648, with no warning. The
    board's numbers are small; keep your counters that way too.
16. **Division is integer division,** towards zero, and dividing by zero
    gives 0 rather than a fault - which can hide a mistake.
17. **The right side of `&&` and `||` may not run.** `if (x && energy() < 3)`
    neither spends the sensor's ticks nor reads it when `x` is false. That
    is what you want of a test, and not what you want of a side effect.
18. **`say()`'s recipient is a literal.** `say(who, ...)` with a variable is
    refused; the name is in quotes, and is case-sensitive.
19. **Patrols that repeat end the game.** A whole-game state that has been
    seen before stops the game as undecided.
20. **Energy is shared.** Every tick is eventually paid for out of the same
    energy that buys moves and strikes. A unit that thinks every turn on a
    small compute pays for it in moves.
