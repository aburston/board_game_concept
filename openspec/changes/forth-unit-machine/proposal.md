# Proposal

## Why

The machine inside a unit is deliberately small so that a player can hold
all of it in their head and own every tick their program spends. The
register machine does not quite deliver that: eight registers of which six
are overwritten by every sensor, a `JIF` that compares registers only, and a
preprocessor bolted on so that `r6` could be called `here_x`. Each layer was
a patch over the one below, and a player now has to understand all three.

A Forth stack machine is smaller and needs no patches. Fifty-odd words, two
stacks, a flat memory; `: name ... ;` is the macro system, `variable` is a
memory cell, `@` and `!` are `LOAD` and `STORE`. Every word costs a stated
number of ticks and a definition costs the sum of its words, so a program's
price is read off the listing word by word - which is the property the game
was built around.

## What Changes

- **BREAKING: the register machine is replaced by a stack machine.** A
  controller has a data stack (32 cells), a return stack (16 cells), both
  empty at the start of every run, and a fixed memory of 1024 cells that
  persists across turns. Cells are 32-bit two's complement and wrap. There
  are no registers and no sensor window: sensors push their answers,
  actuators pop their arguments.
- **BREAKING: programs are Forth.** Whitespace-separated words, `\` and
  `( )` comments, `: name ... ;` definitions, `constant`, `variable`,
  `create`/`allot`, `if else then`, `begin until`, `begin while repeat`,
  `exit`. The program's top level is what runs each turn. Words are
  case-insensitive; unit names in `say` are not.
- **The tariff is a one-page table of words.** Stack, arithmetic, logic and
  compare words cost 1 tick; `*`, `/` and `mod` cost 2; sensors cost what
  the matching instruction costs today (`pos` 1, `enemy-flag` 2, `map` 3,
  `nearest-*` 4); `say` 5, `recv` 2; a literal, a call and a return cost 1;
  `halt` 0. The meter, the cap and sleep are unchanged.
- **Stack and memory faults halt the controller** where they happen, as the
  seventeenth `CALL` does today: underflow, overflow, an address outside
  0-1023. Division by zero yields 0 and is not a fault.
- **BREAKING: the C preprocessor and `<unit.h>` are retired.** Directions
  and map answers are built-in constants (`north`..`west`, `unknown`..
  `off-board`); everything `unit.h` named is either a word or unnecessary.
- **The default programs are rewritten in Forth,** keeping their doctrine,
  held by the doctrine tests the previous change added.
- **Listings price words, not instructions.** `show program`, the API and
  the armoury give each line the ticks of the words on it and each `:`
  definition its total; a halt is traced at the source line of the word.
- **No backward compatibility.** A program written for the register machine
  is refused when a game holding it is loaded, as any refused program is.
  The match-harness doctrines are rewritten in Forth; recorded series stand
  as history of the machine they were played on.

## Capabilities

### New Capabilities

None: the stack machine is the new content of `unit-program`.

### Modified Capabilities

- `unit-program`: the machine (stacks, cells, memory), the word set and its
  tariff, the source syntax and what is checked when a program is set,
  faults that halt, and the trace speaking of words and lines.
- `default-army`: the default programs are Forth and read as words of the
  language; the doctrine requirement stays.
- `web-interface`: the armoury prices a line by its words and shows each
  definition's total; the macro requirement is removed.
- `player-client`: `set program` reads a Forth file; the listing is per
  line and per definition.

### Removed Capabilities

- `program-preprocessor`: retired whole. Forth's defining words are its
  macro system; a delta under `specs/program-preprocessor/` removes every
  requirement so the capability is retired at archive.

## Impact

- `domain/program.py`: rewritten - tokeniser, `:`-compiler to threaded
  code, stack executor. `run(...)`'s signature and `Result` are unchanged,
  so `board.py`'s think phase, the meter and sleep code are untouched.
- `domain/preprocess.py` and `tests/test_preprocess.py`: deleted.
- `domain/army.py`: the four default programs rewritten in Forth.
- `domain/unit.py`, `board.py`, `storage/*`: no change beyond memory being
  bounded; the sparse `[address, value]` record already fits.
- `service/replay.program_view`, `http/app.py` (`/_/program`,
  `/_/program/check`), `cli/render.print_program`, `http/static/program.js`,
  `armoury.js`: listings by word; `expanded`/`headers` go, `definitions`
  arrives.
- `matches/bots/programs/*.asm` → `.fs`, the nine doctrine YAMLs updated.
- `PROGRAMMING_GUIDE.md` rewritten; `GAME_RULES.md` R10; `README.md`,
  `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md`.
- Tests: `test_program_parser.py` and `test_program_executor.py` rewritten;
  `test_default_army.py` doctrine, cap, mirror and stock-army tests kept
  with new program fixtures; `test_programming_guide.py` parses `forth`
  blocks; `test_static_serving.py` parity; `test_http_api.py`,
  `test_cli_client_surface.py` program tests.
- Assumptions recorded here: 32-bit cells (not 64); stacks cleared each run
  rather than persisted; `sleep` clamps a run-time count to 1-100; no static
  stack-depth checking in this change.
