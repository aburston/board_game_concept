# Design

## Context

See proposal.md for why. What shapes the approach:

- The machine is a Forth stack machine in `domain/program.py`: 32-bit cells, a
  32-cell data stack and a 16-cell return stack cleared each run, 1024 cells of
  memory kept between turns, structured control only (`if else then`, `begin
  until again while repeat`, `exit`), definitions before use, no recursion, a
  tariff per word, `say` naming its recipient at compile time, faults that
  halt uncharged, a cap of `TICKS_PER_COMPUTE × compute` ticks a turn and a
  meter that charges one energy per cap's worth of ticks. `Program(text)`
  compiles Forth text to items that carry their source line and word;
  `Result.halted` and `halted_word` come from the item the run stopped at.
- A type's program is one text field, checked by `Program(text)` when it is
  set, stored in YAML and in `unit_types.program`, listed through
  `replay.program_view` by the CLI and the API, and run by `board.py`'s think
  phase from the `Program` the unit was loaded with.
- The browser has its own Forth lister (`program.js`) kept in step with the
  server by a parity test, and the armoury asks `/_/program/check` for the
  final word after a 400 ms pause in typing.
- The retired preprocessor (`add-program-preprocessor`, archived) was a
  hand-written, bounded, file-free subset of cpp on assembly lines, with
  errors speaking of the source line. Its shape is right; its tokens were not C.
- The project's invariant: resolution is a pure function of the board and the
  orders. A compiler is part of that function, so a recorded game must not
  depend on which compiler ran later.

## Goals / Non-Goals

**Goals:**
- One compiler, in Python, from a subset of C to the machine's Forth, shared by
  the server, the CLI and the browser through the existing check endpoint.
- Every accepted program is valid C, checkable with an ordinary C compiler.
- Nothing a player must read names a word or a stack; the Forth is one click
  or one command away for whoever asks.
- The lowering is plain and predictable; its cost is paid in ticks per compute
  point, not in cleverness.

**Non-Goals:**
- An optimising compiler. Stack-resident temporaries, common-subexpression
  sharing and peephole passes are later work; the design leaves room for them
  by keeping Forth text as the boundary.
- Recursion, a heap, strings, floats, `char` arrays, function pointers, more
  than one source file, or any C the machine has no honest home for.
- Reading programs or saved games written for the Forth machine.
- A browser-side compiler.

## Decisions

### A hand-written recursive-descent compiler, Forth text as its output

The compiler parses the subset with its own tokeniser and parser and emits
Forth source text, which `Program` then compiles as it does today.

- *Why text and not items:* the Forth is the machine-code view, the thing
  tests read, and the thing a developer debugs; emitting it keeps the machine's
  compiler the single authority on items, costs and structure. It also means
  the compiler's output is checkable by the machine's own compiler, so a
  compiler bug that emits unbalanced structure is caught before it runs.
- *Why not pycparser or another front end:* it is a dependency that accepts
  all of C, so every unsupported construct would still need to be found and
  refused by hand, and its errors do not speak the game's language. The subset
  is small enough that a parser of a few hundred lines covers it.
- *Why Python only:* the browser's parity test exists because two listers had
  to agree. A compiler is larger than a lister; two of them would be the
  largest maintenance burden in the project. The check endpoint already gives
  the armoury the server's answer; the editor shows the last listing while a
  new one is on its way.

### The subset is valid C, and `unit.h` is a real header

`unit.h` ships in the package as plain C: `#define`s for the directions, the
map answers and `all`-style names are not needed; structs for every sensor
that answers more than one number; prototypes for every builtin. A test
compiles the default programs with `cc -std=c11 -fsyntax-only -Wall -Werror`
when a C compiler is installed and skips otherwise.

- `say` is the one place C needs a string: `say("x1", a, b, c)` and
  `say("all", a, b, c)`. The compiler accepts a string literal only there, as
  the recipient's compile-time name, and nowhere else.
- `bool` is a keyword of the subset and `#include <stdbool.h>` and `<stdint.h>`
  are accepted as empty built-in headers, so a program that compiles here
  compiles with a system compiler unchanged.
- Builtins that are one machine word each are plain functions: `abs`, `sign`,
  `min`, `max`, `dist`, `health`, `energy`, `turn`, `me`, `has_flag`, `flush`,
  `hold`, `halt`, `move`, `sleep`. Multi-value sensors return structs:
  `struct point pos(void)`, `my_flag`, `enemy_flag`; `struct size extent(void)`;
  `struct sighting nearest_enemy(void)`, `nearest_friend`, `nearest_unknown`
  (`x y d`); `struct contact contact(void)`; `struct cell map(int, int)`
  (`kind`, `turn`); `struct enemy enemy_at(int, int)`; `struct message
  recv(void)` (`a b c ok`). A struct return is simply several cells on the
  stack, stored field by field.

*Alternative:* a C-shaped dialect with `true` as -1 and out-parameters. Rejected:
the whole point is that what a player knows about C stays true.

### Values, types and the lowering of expressions

- `int` is a cell. `bool` is an `int` that holds 0 or 1. A comparison lowers to
  the machine's flag and `negate` (1 tick) so it yields 1; `!x` is `0= negate`;
  `&&` and `||` short-circuit through `if else then` and yield 0 or 1. `if`,
  `while` and `?:` test the machine's "nonzero is true" directly, so no
  normalisation is spent where C does not need one.
- `/` and `%` are the machine's `/` and `mod` (toward zero; zero divisor gives
  zero, which the guide documents as the one place the machine is kinder than
  C). `+ - *` wrap, as the cells do. `& | ^ ~` are `and or xor invert`.
- Shifts are by a constant only: `x << n` is `2^n *`; `x >> n` is an arithmetic
  shift, done exactly for negatives as `dup 0< if 2^n 1- - then 2^n /`. A
  shift by a variable amount is refused with a message saying so.
- A struct is its fields' cells laid side by side; `s.f` is `s offset + @`; a
  struct value on the stack is its fields in order, the last on top.
- An array is `create name n allot`; `a[i]` is `a i +` then `@` or `!`. A
  pointer is a cell address: `&x`, `&a[i]`, `&s.f`, `*p`, `p[i]`, pointer
  parameters for out-parameters; arithmetic on one counts cells. There is no
  pointer to a pointer and no cast.
- A character literal is its code, an `int`. `unsigned`, `char`, `long`,
  `float`, `double` and casts are refused by name.

### Memory layout: static frames, because there is no recursion

Globals, arrays and the parameters and locals of every function get fixed cells
in a layout the compiler owns: globals first, in declaration order, then each
function's frame. A function is entered with its arguments on the stack and
begins by storing them into its parameter cells, last argument first (two ticks
a parameter). Locals are cells in the same frame. The compiler refuses a call
graph with a cycle, naming it (`f calls g calls f`), and refuses a layout past
1024 cells, saying how many were needed.

The compiler exports its symbol table (name to cell, struct field to offset) so
the doctrine tests can read a program's variables as they do today.

*Alternative:* a stack of frames in memory with a frame pointer, allowing
recursion. Rejected: every local access becomes address arithmetic (four or
five ticks instead of two) for a feature the machine's return stack of sixteen
could barely hold.

### Globals persist between turns and initialise once

C statics start at their initialiser and keep their value. Memory persists
between turns, so the compiler reserves cell 0 as the "initialised" flag of a
program that has any initialiser, and emits at the top of `main`'s code
`0 @ 0= if <initialisers> true 0 ! then` (a handful of ticks a turn, nothing
when there is no initialiser). A unit is created with zeroed memory, so a
global without an initialiser starts at zero, as in C.

### Control flow lowers to the structured words, with flags where C can leave early

- `if / else`, `while`, `do while` and `for` are `if else then`, `begin while
  repeat`, `begin until` and the `while` form with the step before `repeat`.
- `switch` is an `if else` chain on the value held in a temporary cell, with
  C's fall-through: each case tests "matched already or matches now".
- `break`, `continue` and a `return` inside a loop cannot jump out of the
  structured words, so each loop that contains one gets a flag cell: `break`
  sets it and the rest of the body is wrapped in a test of it; the loop's
  condition is `and`ed with its clear state; `continue` is a `break` whose flag
  is cleared at the end of the body; a `return` inside a loop stores its value
  in the function's result cell, sets a return flag, breaks every enclosing
  loop and the words after them are wrapped in a test of that flag. A `return`
  with no loop between it and the function's end is a plain `exit`, and in
  `main` any `return` is `halt`, which ends the run from anywhere.

*Alternative:* synthetic definitions and `exit` for `break` and `continue`.
Rejected: a `return` inside such a body cannot leave the function, and every
synthetic definition spends return-stack depth the compiler would have to
account for. Flags cost a few ticks and nothing else.

### The compiler refuses what the machine would fault on

The compiler knows every word's stack effect and every function's call graph,
so it computes the deepest point of every expression and refuses one past the
data stack ("this expression is too deep; split it"), computes the longest
chain of calls and refuses one past the return stack, and refuses a layout
past the last cell. A compiled program therefore never underflows or
overflows, and the one fault left to meet at run time is an index out of
range, which the compiler also refuses when the index is a constant it can
see.

### The line map, and what the trace names

The compiler attributes every emitted word to the source line of the token it
came from, writes each source line above the words it produced as a `\`
comment in the machine code, and keeps a line map (machine line to source
line) beside the text. `Program` gains a constructor taking the map, so each
item's `line` is the source line and `Result.halted` needs no translation; the
item's `word` stays the machine word. The record keeps both, the player sees
"line 12: `target = enemy_flag();`" wherever the program is at hand, and the
machine-code view shows the word.

A source line is priced as the ticks of the words attributed to it, exactly as
a Forth line is priced by its words today, so `Program.listing()` over the
machine code, folded by the map, prices the C. A function's total is its
definition's total; the straight run is `main`'s top-level total.

### A type stores its source and its machine code

`program` keeps the C a player wrote: what is listed, read back and copied. A
new `machine` field holds the compiled Forth text and its line map. The think
phase and a replay run the machine code, so a recorded game never depends on a
later compiler; a check or a `set program` compiles afresh. YAML gains the
field in the type document; `unit_types` gains a `machine` column, unmigrated
as the schema's other recent columns are.

*Alternative:* store the source only and compile on load. Rejected: a compiler
fix would silently change what a saved game's units do on replay.

### The toll is one number

`TICKS_PER_COMPUTE` stays the single knob for the cap and the meter. The
implementation writes the four default programs in C, reads their straight-run
totals, and raises the constant from 100 to the smallest round number under
which every default fits its type's cap with the margin the doctrine tests
require. The catalogue's compute values and point costs do not change, so the
default deployment still fits the budget and no earlier design decision moves.

### The preprocessor returns, on C tokens

A new module reads the retired design: a hand-written, deterministic, file-free
subset of cpp, bounded in lines, tokens and depth, with errors naming the
source line. It works on C preprocessing tokens after comments are stripped and
line continuations joined: object-like and function-like `#define`, `#undef`,
`#if` / `#ifdef` / `#ifndef` / `#elif` / `#else` / `#endif` with integer constant
expressions and `defined`, `#error`, `##`, `__LINE__`, and `#include` of the
built-in headers only. `#` stringising is not offered because the language
has no strings to make. Line numbers are preserved through expansion so the
compiler's map and errors point at what was typed, and a token that came from
a macro names the macro in a refusal.

### The player-facing surfaces

- *Armoury:* the editor holds C; each line shows the ticks the server's check
  gave it, a function's opening line also its total, a refused line the
  compiler's message; the "cost table" panel lists what each operation and
  builtin costs in C terms, generated from the tariff; the "machine code"
  panel, folded, shows the compiled Forth. `program.js` is deleted and the
  parity tests with it; `armoury.js` renders from the check's answer alone.
- *CLI:* `set program <type> <file.c>`, `show program <type>` lists C with
  function totals and the straight run, `show machine <type>` prints the Forth.
- *API:* `/_/program` serves the cost table; `/_/program/check` returns
  `lines` (source line, text, ticks, function total or null, error or null),
  `total`, `machine`; `programs/<type>` returns both texts.
- *Trace:* `halted` is the source line; renderers show the statement from the
  listing when they have it and the line alone when they do not.

## Risks / Trade-offs

- [A compiler bug changes what a program does without anyone noticing] → every
  construct has a lowering test that runs the result on the machine; the
  machine's compiler checks the emitted structure; the machine-code view shows
  what ran; the doctrine tests hold the defaults to their behaviour.
- [Compiled programs cost two to three times hand-written Forth] → accepted
  for now by design; `TICKS_PER_COMPUTE` absorbs it for the defaults; the Forth
  boundary leaves room for an optimiser later without touching the language.
- [The flag lowering makes `break` and `return` in loops cost a few ticks per
  lap] → documented in the guide's cost table; the machine-code view shows it.
- [An honest program is refused as too deep for the stack] → the message says
  to split the expression; thirty-two cells is deeper than any default needs.
- [The server's check is the only lister, so a slow link shows stale ticks for
  a moment] → the editor keeps the last listing and marks it as being
  refreshed; the final word was already the server's.
- [`say` taking a string is a surprise to the "no strings" rule] → one
  documented exception, and valid C.
- [The ninth series' results stop being reproducible from the current
  programs] → they stay history under `matches/`, as earlier series do; a
  tenth series is played and written up.

## Migration Plan

None of the stored form is migrated: programs and games written for the Forth
machine are not read, as the proposal states, in the same way the Forth change
treated the register machine's. Deploying is a release of the package; a game
started under it carries C source and machine code from its first type.
Rollback is the previous release, which likewise does not read the new form.

## Open Questions

- The exact `TICKS_PER_COMPUTE` after the defaults are measured (a task reads
  the numbers and chooses the smallest round value that fits).
- Whether the cost table shows a flat list of operations or groups them as the
  guide's reference does; nothing else depends on it.
