# Proposal

## Why

The Forth stack machine is the right machine for a unit - small, priced to
the word, deterministic - but Forth is the wrong language to put in front of
a player: a stack and postfix words are too hard for most people to grasp, and
the game wants its programs read and written by anybody who has seen a bit of
C. So the machine stays and the language changes: a unit program is written in
a subset of C, with a working C preprocessor, and is compiled into the Forth
the machine already runs. The Forth is kept out of sight and shown only to
somebody who asks for it.

## What Changes

- **Programs are written in a subset of C.** `int`, `bool`, structs of ints,
  fixed arrays, functions without recursion, `if` `else` `while` `for` `do`
  `switch` `break` `continue` `return`, the ternary, C's operators with C's
  meaning (`true` is 1, `/` and `%` truncate toward zero, overflow wraps, `>>`
  is an arithmetic shift). `main` runs every turn; globals keep their values
  between turns and are initialised once, as C statics are. Every accepted
  program is valid C: `unit.h` is a real header shipped with the game, and a
  test compiles the default programs with a C compiler where one is installed.
  **BREAKING**: Forth programs, and saved games holding them, are not read.
- **A working C preprocessor.** `#include <unit.h>` (built-in headers only,
  never a file), object-like and function-like `#define`, `#undef`,
  `#if` / `#ifdef` / `#ifndef` / `#elif` / `#else` / `#endif` with integer
  constant expressions and `defined`, `#error`, `##` and `__LINE__`, with
  expansion bounded and every refusal naming the line the player wrote. It
  revives the `program-preprocessor` capability retired by `forth-unit-machine`,
  now on C tokens with C's rules.
- **One compiler, in Python, from C to the machine's Forth.** The machine, its
  word set, tariff, cap, meter, faults and trace are unchanged inside. The
  compiler lays out memory, gives every function's parameters and locals fixed
  cells (there is no recursion), keeps a line map from each word to the source
  line, and refuses statically what the machine would fault on: an expression
  deeper than the data stack, calls deeper than the return stack, memory past
  the last cell. A compiled program cannot underflow or overflow, so the only
  fault a player can meet is an index out of range.
- **Everything a player sees speaks C.** The armoury edits C, prices each line
  by compiling it and totals each function; a refused line is marked with a
  C-style message; the CLI's `show program` lists C; a halt is traced at the
  source line and shown with the statement on it; the word-set panel becomes a
  table of what each operation costs. The browser's Forth lister is retired:
  the server's check prices the program, as it already does for the final
  word.
- **Machine code on request.** The compiled Forth, with each source line as a
  comment above the words it became, is available from a folded "machine
  code" panel in the armoury, from `show machine <type>` at a client's prompt,
  and as a `machine` field in the API. Hidden by default everywhere.
- **The toll is paid through ticks per compute point.** Compiled C spends more
  ticks than hand-written Forth and no optimiser is written now. If a default
  program would not fit under its type's cap, the number of ticks a point of
  compute buys rises from a hundred until it does, and the meter's ticks per
  energy rise with it; the catalogue's compute values and costs do not change.
- **The stored program is the source and its machine code.** A type carries
  the C its owner wrote, which is what is listed and read back, and the Forth
  it compiled to, which is what its units run and what a replay runs, so a
  later compiler never changes a recorded game.
- **The default programs and the match doctrines are rewritten in C**, keeping
  their doctrine; `PROGRAMMING_GUIDE.md`, `GAME_RULES.md` R10 and the other
  documents describe the language, with the machine as its appendix.

## Capabilities

### New Capabilities
- `program-language`: the language a unit program is written in - the subset
  of C, what is refused and how, how a program is priced line by line and
  function by function, the machine code a player may ask for, and the line a
  halt is traced at.
- `program-preprocessor`: the C preprocessor a program passes through before
  it is compiled - directives, macros, conditionals, the built-in headers,
  its bounds and its errors.

### Modified Capabilities
- `unit-program`: the machine becomes internal. A type carries C source and
  the machine code compiled from it; the form checks move to the language; the
  cap and the meter are stated in ticks per compute point rather than a
  hundred; the trace names the source line; the Forth-source and
  line-by-words requirements are removed.
- `web-interface`: the armoury edits C, lists lines and functions by
  compiling, marks refused lines with the compiler's message, offers the
  machine code folded away and a cost table in place of the word set; traces
  name the source line and its statement.
- `player-client`: `set program` reads a `.c` file, `show program` lists C
  with function totals, and `show machine` prints the compiled Forth.
- `default-army`: the default programs read as C - named functions, structs
  and constants from `unit.h` - and keep their doctrine.

## Impact

- `domain/`: new preprocessor and compiler modules and the shipped `unit.h`;
  `program.py` gains a way to build a `Program` from machine code with a line
  map, and `TICKS_PER_COMPUTE` may rise; `army.py` rewritten in C.
- `service/`: `set_program` and `add_type` compile, store source and machine
  code, and refuse with the compiler's message; `replay.program_view` lists
  source lines and functions and carries the machine code.
- `storage/`: a `machine` field beside `program` in the YAML documents and a
  column in `unit_types`; not migrated, as the schema already says.
- `http/`: `/_/program` serves the cost table, `/_/program/check` the C
  listing and machine code, `programs/<type>` both texts; `armoury.js` edits
  and lists C with the machine-code panel; `program.js` retired; `play.js`
  shows the source line.
- `cli/`: `set program` takes `.c`, `show program` lists C, new `show machine`.
- `matches/`: eleven doctrines in `.c`, the arena's listing filter, a tenth
  series and its write-up.
- Tests: new preprocessor and compiler suites (each construct's lowering and
  cost, each refusal, the static depth and memory checks, the line map, a C
  compiler accepting the defaults where available); the parser, executor and
  machine tests kept; every suite that embeds a program rewritten in C; the
  default-army doctrine tests reading variables through the compiler's symbol
  table; the static-serving parity tests replaced by tests of the C listing.
- Documents: `PROGRAMMING_GUIDE.md`, `GAME_RULES.md`, `README.md`,
  `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md`.
