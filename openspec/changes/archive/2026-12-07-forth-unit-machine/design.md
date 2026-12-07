# Design

## Context

See proposal.md - Why. What shapes the approach:

- `domain/program.py` is the one place programs are parsed, priced and run.
  `Program(text)` parses or raises `ProgramError(line, message)`;
  `run(program, snapshot, me, contact, memory, inbox, compute, energy, meter)`
  returns a `Result` (order, said, sleep, ticks, halted, charged, meter).
  `board.py`'s think phase, the meter, sleep, the radio and the trace are
  written against that contract and nothing else in it.
- `Snapshot` (turn, extent, flags, `map_at`, `nearest`, the tie-break) is
  the sensor model and is independent of how a program is written.
- A unit's memory is a dict of int to int, serialised as sorted
  `[address, value]` pairs; the inbox is a list of three-word tuples.
- Listings reach players three ways from one `Program.listing()`:
  `service/replay.program_view` (CLI `show program`, the API), the armoury's
  `/_/program/check`, and `http/static/program.js`, which prices lines in the
  browser as they are typed and is held to the server's listing by a parity
  test run under `node`.
- A halt is recorded in the trace as `halted: <line>` and shown as "at line
  N" by the CLI, the web replay and the event text.
- The user has ruled out backward compatibility: nothing need read, run or
  convert a register-machine program, and no saved game before this change
  need load.

## Goals / Non-Goals

**Goals:**

- One machine a player can hold whole: two stacks, a flat memory, a word
  set whose tariff fits on a page, and a price that is the sum of the words.
- Keep the `run()` contract, `Snapshot`, the memory record and the trace
  shape, so the think phase, persistence and the replay are untouched beyond
  what a halt names.
- The default programs read as Forth a player would write, and keep their
  doctrine under the tests the previous change pinned it with.

**Non-Goals:**

- Static stack-depth checking or type checking of programs. A program that
  would underflow is accepted and halts when it runs, as a loop that would
  run forever is.
- A general Forth: no interpreter mode, no `does>`, `postpone`, `recurse`,
  strings, doubles or user-defined compiling words. Definitions are plain
  subroutines; what is compile-time is the fixed list in the spec.
- Converting old programs or loading old games.
- Changing the catalogue's statistics, the meter, the cap or sleep.

## Decisions

**A pure stack machine, no registers and no sensor window.** Sensors push,
actuators pop. The alternative - keeping registers and adding a stack - was
rejected because the point of the change is that the machine has one way to
hold a value in flight; two would double what a player has to understand and
leave the sensor-window problem (`r0`-`r5` clobbered by every sensor) in
place.

**32-bit cells, not 64.** Nothing on an 8x8 to 64x64 board, with energies in
the tens and turns in the hundreds, needs more than 32 bits; 32 wraps at a
boundary players can reason about and keeps the record small. Wrapping is
specified rather than left to the host so that every implementation agrees.
`/` and `mod` round toward zero, the symmetric pair most players expect from
C-family languages; floored division was considered and rejected as the
less familiar rule. Division by zero yields 0 rather than halting because a
halt loses the unit its turn for an arithmetic accident, while 0 is a value
a program can test for.

**Memory of 1024 cells, fixed, persisting across turns; stacks cleared each
run.** Memory is the unit's state between turns, as it is today; 1024 cells
is generous against the dozen a default program uses and small enough that a
program's whole state is thinkable. The stacks are per run so that a run
starts from a known state and a program cannot depend on what a previous
turn left - a program that wants to remember writes memory, which is
explicit. Persisting the stacks was considered and rejected for that reason.
The sparse `[address, value]` record is kept: a unit that writes three cells
stores three pairs, and `@` of an unwritten cell is 0.

**Depths 32 and 16; under- and overflow are faults.** 32 is far above what a
default program holds and small enough to make a runaway push loop halt
quickly. The return stack of 16 keeps the existing call depth, and `>r`
shares it as in every Forth. A fault halts at the word, uncharged, with no
order - the seventeenth `CALL` behaves that way today and the rule is
extended rather than invented.

**Flags are -1 and 0.** Forth's convention, so that `and`/`or`/`invert` work
on flags and `true` is the all-ones cell. `if` takes any non-zero as true so
that a sensor's answer (`flag?`, a distance) can be tested directly.

**The tariff carries the old prices across.** A word that does what an
instruction did costs what the instruction cost: 1 for stack, arithmetic and
branch words and literals, the sensors as before, `say` 5, `recv` 2. `*`,
`/` and `mod` are new and priced at 2 to mark them as the expensive
operations they are in a small machine. A literal costs 1 because pushing is
work and because it makes `1+` (1 tick) worth having over `1 +` (2 ticks),
which is the kind of trade a player should be able to see. `then` and
`begin` cost nothing because nothing is executed there.

**Defining words are compile-time; definitions precede use; no recursion.**
`: ; constant variable create allot` emit no code and cost no ticks. A name
must be defined before the word that uses it, so a definition cannot call
itself or anything after it, and the program's call graph is a DAG: every
definition's total is a finite sum, which is what makes "a line costs the
sum of its words" true. Redefinition, of a built-in or a user word, is
refused rather than shadowed: a player reading a program should find one
meaning per name. `variable` and `create ... allot` take the lowest free
cells in definition order, so a listing shows where every name lives and a
program may still address memory by number.

**`say` names its recipient in the source.** `say runner1` is one item: the
name is read at compile time and matched exactly, as unit names are; `all`
broadcasts, as it did. A run-time recipient (a cell holding a unit's number)
was considered and rejected: units are named, not numbered, and the radio's
cost is meant to be visible as five ticks for one message to one place.

**`sleep` clamps a run-time count.** The old `SLEEP n` was a literal, checked
when the program was set. `sleep` takes its count from the stack, so the
check moves to run time: below 1 sleeps 1, above 100 sleeps 100. A fault was
considered and rejected: sleeping too long is not a bug worth a lost turn,
and clamping keeps "no sleep lasts more than 100 turns" true.

**Comments are `\` and `( ... )`.** Both standard; `(` comments may span
lines and must be closed, or the program is refused naming the opening
line. The old `;` comment goes: `;` ends a definition.

**Case-insensitive words, exact unit names.** As every Forth and as the
instruction set was.

**Compilation: tokens to a flat list of items; a threaded-code executor.**
The tokeniser yields `(word, line)` with comments removed. The compiler
walks the tokens once, keeping a dictionary of built-in words and user
definitions, a control-structure stack for `if/else/then` and `begin/
until/again/while/repeat`, and emits items into one code list: a primitive,
a literal, a call to a definition's address, a branch or a conditional
branch, `exit`, or `say <name>`. Every item records its source line, its
word as written and its cost. Definitions compile into the code list;
the top level compiles into a separate entry sequence so the executor
starts there. The executor is a loop over items with `pc`, a data stack and
a return stack as Python lists bounded by the depths, charging each item's
cost against the cap and the meter exactly as today before executing it,
and breaking with `halted` set at a fault. Alternatives: an AST interpreter
(rejected: branch costs are easier to make exact and visible as items), or
compiling to Python closures (rejected: harder to trace and to price).

**Pricing is static and compositional.** `Program.listing()` gives each
source line the sum of the costs of the items compiled from it, and each
`:` line its definition's total, which is the sum of the body's items with
every call expanded to its own total (finite, by the DAG). `Program.ticks`,
the straight-run total, is the top level priced the same way. The listing
entry becomes `(number, raw, ticks, definition)` with `definition` a
`(name, total)` pair on a `:` line and `None` elsewhere; `expanded` goes.

**The trace names the word and the line.** `halted` stays the line number so
every consumer that keys on `halted is not None` is unchanged, and a new
`halted_word` carries the word as written, shown as "at line 12 (`@`)" by
the CLI, the web replay and the event text.

**The tariff endpoint describes the word set.** `/_/program` answers
`ticks` (word to cost), `stack` (word to stack effect, for the editor's
reference panel), `constants` (name to value), `defining` (the compile-time
words), `ticks_per_compute`, `max_sleep`, `cells` and `memory` and the stack
depths. `headers` and `conditions` go. `program.js` tokenises Forth the same
way, tracks names defined by `:`, `constant`, `variable` and `create`, prices
literals and user words at 1, and shows a `:` line's total, held to the
server by the existing parity test over the default programs and a corpus
that exercises every word.

**Files and names.** Program files are `.fs`, the usual Forth extension;
the client does not care about the extension, so this is convention only.
`matches/bots/programs/*.asm` become `.fs` and the nine doctrine files point
at them; `arena.py` is unchanged. `domain/preprocess.py` is deleted with its
tests.

**Default programs.** Each is rewritten from its doctrine, not translated:
memory named with `variable`, decisions as short `:` definitions, a comment
on each saying what it decides, constants for what the type's doctrine
parameterises (`3 constant need` for the hunter's energy floor). The
doctrine tests in `tests/test_default_army.py` keep their `think()` helper,
reading memory by the addresses the rewritten programs' variables take, and
the stock-army scenarios are unchanged.

## Risks / Trade-offs

- [A catalogue program that fails to parse breaks every server start and
  every CLI test] → `test_every_default_program_parses` is the first test
  written against the new machine, and the CLI suites are run alone after
  the catalogue changes, as the previous change learned.
- [Browser pricing drifts from the server's] → the `node` parity test is
  extended with a corpus that uses every word, every control structure, a
  multi-line `(` comment, a multi-line definition and `say`.
- [A Forth default program needs more ticks than the register one and
  stops fitting its cap] → the caps are 300 to 800 ticks and the register
  programs used a fraction of that; `test_each_default_program_fits_its_cap_on_every_turn`
  stands guard, and the arena series shows whether anything halts in play.
- [The stock army plays differently, so series results change] → the
  doctrine is specified and tested; results are allowed to differ and are
  written up as a new series rather than compared to the old.
- [Old saved games refuse to load] → accepted by the user; the stored
  program is refused with the line, as any refused program is, and the
  local game directories from earlier series are not fixtures.
- [Pricing a literal at 1 tick makes constants cost where `#define` did
  not] → deliberate: a constant is a push. Programs that want a value often
  keep it on the stack or in a variable; the guide says so.

## Migration Plan

None is required: there is no compatibility to preserve. The change lands
as one branch: machine and tests first, then the default programs and the
listing surfaces, then the harness doctrines and the documents. Rollback is
reverting the branch; nothing persisted changes shape except that a halt
gains `halted_word`.

## Open Questions

- Whether the match harness's eleven doctrine programs are all worth
  carrying across, or whether `hunter3/8/9/11` fold into one file with a
  constant. Decided during the rewrite; the doctrines' behaviour is what
  the series records.
