# program-language Specification

## Purpose

The language a unit program is written in: a subset of C compiled to the
machine's Forth, what it accepts and what it refuses, how a program is priced
line by line, the machine code a player may ask to see, and the line a halt is
traced at.

## Requirements

### Requirement: A Program Is A Subset Of C

A program SHALL be C source, and every program the system accepts SHALL be
valid C against the header `unit.h` the game ships. The subset SHALL hold
`int` and `bool`, structs of them, fixed arrays, functions, `if` `else`
`while` `do` `for` `switch` `break` `continue` `return`, the ternary and C's
operators. `main` SHALL run every turn. A construct outside the subset SHALL
be refused when the program is set, naming its line and what it is.

#### Scenario: Setting a program

- **WHEN** a player sets a program whose `main` is `{ move(SOUTH); }`
- **THEN** every unit of the type orders a step south on every turn

#### Scenario: A C compiler agrees

- **WHEN** a catalogue type's program is given to an ordinary C compiler with `unit.h` on its include path
- **THEN** it compiles without an error or a warning

#### Scenario: A construct the subset lacks

- **WHEN** a program declares `float f;`
- **THEN** it is refused, naming the line and saying floats are not supported

#### Scenario: Names are case-sensitive, as in C

- **WHEN** a program calls `Move(SOUTH)`
- **THEN** it is refused as an undeclared function, naming the line

### Requirement: Values Are Cells With C's Meaning

`int` SHALL be a 32-bit cell that wraps. `bool` SHALL hold 0 or 1, and a
comparison, `!`, `&&` or `||` SHALL yield 1 or 0, with `&&` and `||`
evaluating their right side only when the left leaves it undecided. `/` and
`%` SHALL truncate toward zero, and a zero divisor SHALL give 0. A shift
SHALL be by a constant amount, `>>` arithmetic. A character literal SHALL be
its code.

#### Scenario: True is one

- **WHEN** a program runs `int t = (3 < 4); say("all", t, true, !0);`
- **THEN** the three words said are 1, 1 and 1

#### Scenario: Division truncates toward zero

- **WHEN** a program computes `-7 / 2` and `-7 % 2`
- **THEN** it gets -3 and -1, as C does

#### Scenario: A shift of a negative number

- **WHEN** a program computes `-8 >> 1` and `3 << 2`
- **THEN** it gets -4 and 12

#### Scenario: Overflow wraps

- **WHEN** a program adds 1 to 2147483647
- **THEN** it gets -2147483648 and the controller does not halt

#### Scenario: The right side of `&&` is not run when the left is false

- **WHEN** a program runs `if (false && nearest_enemy().d < 2) hold();`
- **THEN** `nearest_enemy` is not run and its ticks are not spent

### Requirement: Globals Persist Between Turns And Initialise Once

A global SHALL keep its value from one turn to the next, as memory does. A
global with an initialiser SHALL hold that value the first time the program
runs and SHALL NOT be reset on later turns; one without SHALL start at 0.

#### Scenario: A counter across turns

- **WHEN** a program's `main` runs `turns_seen++;` on a global declared `int turns_seen;`
- **THEN** on the third turn the global reads 3

#### Scenario: An initialiser runs once

- **WHEN** a program declares `int budget = 5;` and `main` runs `budget--;`
- **THEN** the first turn sees 5 and leaves 4, and the second turn sees 4

### Requirement: Functions Are Defined Before Use And Never Recurse

A function SHALL be defined before it is called, SHALL take its arguments by
value, and MAY return `int`, `bool`, a struct or nothing. A program whose
functions call each other in a cycle SHALL be refused naming the cycle, and
one whose calls nest deeper than the machine's return stack SHALL be refused
naming the chain.

#### Scenario: A call and a return

- **WHEN** a program defines `int twice(int n) { return n + n; }` and `main` runs `say("all", twice(4), 0, 0)`
- **THEN** the first word said is 8

#### Scenario: Recursion is refused

- **WHEN** a program's `f` calls `g` and `g` calls `f`
- **THEN** it is refused when it is set, naming the line of `g`'s call and saying `f calls g calls f`

#### Scenario: Calls nested too deep

- **WHEN** a program's calls nest seventeen deep along some path
- **THEN** it is refused when it is set, naming the path

### Requirement: Structs, Arrays And Pointers Live In Memory

A struct SHALL be its `int` and `bool` fields in cells, passed and returned by
value. An array SHALL have a constant size and live in memory. A pointer
SHALL be a cell address: `&x`, `&a[i]`, `&s.f`, `*p` and `p[i]`, with
arithmetic counting cells. An index the compiler can see to be out of range
SHALL be refused; one found out of range when the program runs SHALL halt the
controller as a fault, traced at its line.

#### Scenario: A sensor's struct

- **WHEN** a program runs `struct point f = enemy_flag(); if (f.y < 0) rest();`
- **THEN** `f.x` and `f.y` hold what the sensor answered and the test reads `f.y`

#### Scenario: Writing through a pointer

- **WHEN** a program defines `void clear(int *n) { *n = 0; }` and calls `clear(&count)`
- **THEN** the global `count` is 0 afterwards

#### Scenario: A constant index out of range

- **WHEN** a program declares `int seen[8];` and reads `seen[8]`
- **THEN** it is refused when it is set, naming the line

#### Scenario: An index out of range when it runs

- **WHEN** a program reads `seen[i]` with `i` holding 20 and `seen` eight cells from the last of memory
- **THEN** the controller halts as a fault, the unit gives no order, and the trace names the line of the read

### Requirement: The Builtins Are The Functions Of `unit.h`

Every sensor, map word, radio word and actuator of the machine SHALL be
reachable as a function declared in `unit.h`, costing what the machine word
costs. A sensor that answers more than one number SHALL return a struct.
`say` SHALL take its recipient as a string literal, a unit's name or `"all"`,
and strings SHALL be accepted nowhere else. The directions, the map answers,
`true` and `false` SHALL be named in `unit.h`.

#### Scenario: Position and a step

- **WHEN** a program runs `struct point me = pos(); move(me.x < 3 ? EAST : WEST);`
- **THEN** the unit orders east when its x is below 3 and west otherwise

#### Scenario: Saying to everyone

- **WHEN** a program runs `say("all", 1, 2, 3)`
- **THEN** every friend's inbox holds the three words

#### Scenario: A recipient that is not a literal

- **WHEN** a program runs `say(who, 1, 2, 3)` with `who` a variable
- **THEN** it is refused when it is set, naming the line and saying the recipient must be a name in quotes

#### Scenario: A builtin costs what its word costs

- **WHEN** a program's line is `struct sighting s = nearest_enemy();`
- **THEN** its listed cost is the sensor's 4 ticks plus 2 for each of the three fields stored

### Requirement: A Program Is Checked When It Is Set

A program SHALL be checked when it is set, and a refusal SHALL name the line
and say what is wrong in the language's own terms; the type's program SHALL be
unchanged. The check SHALL refuse what the machine would fault on: an
expression deeper than the data stack, calls deeper than the return stack,
memory past the last cell. A program SHALL NOT be refused for what it would do
when it runs.

#### Scenario: A missing semicolon

- **WHEN** a program's line 4 reads `hold()`
- **THEN** it is refused as `line 4: expected ';'` and the type's program is as it was

#### Scenario: An undeclared name

- **WHEN** a program uses `target` without declaring it
- **THEN** it is refused, naming the line and saying `target` is not declared

#### Scenario: An expression too deep for the machine

- **WHEN** a program's expression would need more than thirty-two cells of stack at once
- **THEN** it is refused, naming the line and saying to split the expression

#### Scenario: More memory than there is

- **WHEN** a program's globals, arrays and functions need more than 1024 cells
- **THEN** it is refused, saying how many cells it needs

#### Scenario: A program that would loop

- **WHEN** a program's `main` is `while (true) {}`
- **THEN** it is accepted; the cap stops it when it runs

#### Scenario: An accepted program never faults on its stacks

- **WHEN** any accepted program runs
- **THEN** its trace never records a stack fault; the only fault it can meet is an index out of range

### Requirement: A Program Is Priced By Its Source Lines

Each source line SHALL be priced as the ticks of the machine words compiled
from it. The line that opens a function SHALL also show the function's total,
charged each time it is called beyond the tick of the call. The straight-run
total SHALL be that of `main`. A table of what each operation and builtin
costs SHALL be readable wherever a program is written.

#### Scenario: A test costs what its words cost

- **WHEN** a program's line reads `if (energy() < NEED) rest();`
- **THEN** its listed cost is 5 ticks: the sensor, the constant, the comparison, the test and the call

#### Scenario: A variable read is a fetch

- **WHEN** a program's line reads `x = a + b;`
- **THEN** its listed cost is 7 ticks

#### Scenario: A function's total

- **WHEN** a program defines `void rest(void) { sleep(1); }`
- **THEN** its opening line shows the function's total of 3 ticks, and a line calling `rest()` shows 1

#### Scenario: A comment costs nothing

- **WHEN** a line holds only a comment, a blank or a declaration without an initialiser
- **THEN** it shows no cost

### Requirement: The Machine Code Is Available On Request

The machine code a program compiled to - the Forth, with each source line as
a comment above the words it became - SHALL be readable by the type's owner
and by the observer on request, in the armoury, at a client's prompt and
through the API, and SHALL be shown nowhere unasked. What is shown SHALL be
what the units run.

#### Scenario: Asking for the machine code

- **WHEN** an owner asks for a type's machine code
- **THEN** they read Forth in which `\ 12: target = enemy_flag();` stands above `enemy-flag target.y ! target.x !`

#### Scenario: It is not shown unasked

- **WHEN** an owner lists a program or reads a trace
- **THEN** no Forth word appears unless they asked for the machine code

#### Scenario: What ran is what is shown

- **WHEN** the compiler changes after a game was recorded
- **THEN** the game's units still run, and show, the machine code recorded with their type

### Requirement: A Halt Is Traced At The Source Line

A controller that halts, at the cap or at a fault, SHALL be traced at the
source line it stopped on, and wherever the program is at hand the line's
text SHALL be shown with it.

#### Scenario: A halt at the cap

- **WHEN** a controller reaches the cap inside `while (true) count++;` on line 9
- **THEN** its owner reads that it halted at line 9 and sees `while (true) count++;`

#### Scenario: A halt at a fault

- **WHEN** an index out of range is met on line 14
- **THEN** its owner reads that it halted at line 14 with the reason
