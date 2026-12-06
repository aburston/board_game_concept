# Tasks

## 1. The machine: tokeniser, compiler and executor

- [ ] 1.1 Replace the parser in `domain/program.py` with a Forth tokeniser (whitespace words, `\` and multi-line `( )` comments, case-folded words, line tracking) and a compiler to a flat item list - literals, primitives, calls, branches, `exit`, `say <name>` - with `: ; constant variable create allot` as compile-time words, definitions before use, no nesting, no redefinition, memory allocated from cell 0, and refusals naming the line for unknown words, open definitions and comments, unbalanced structures, `say` with no name, numbers that do not fit a cell and memory beyond 1024 cells; verify with a rewritten `tests/test_program_parser.py` covering each refusal scenario of "A Program's Form Is Checked When It Is Set" and each accepted form
- [ ] 1.2 Replace the executor in `run()` with a threaded-code loop over a 32-cell data stack, a 16-cell return stack shared by calls and `>r`, 32-bit wrapping arithmetic, toward-zero `/` and `mod` with zero yielding 0, -1/0 flags, bounded memory, and faults (underflow, overflow, address out of range) that halt uncharged with no order; keep the `run()` signature, the cap and meter checks and `Result` unchanged apart from a new `halted_word`; verify with a rewritten `tests/test_program_executor.py` covering every word's stack effect and cost, each fault, wrapping and division scenarios, the cap and meter scenarios, and the determinism scenarios carried over
- [ ] 1.3 Implement every sensor, map, radio and actuator word against `Snapshot`, `me`, `contact`, `inbox` and `Result` - `pos health energy flag? me turn extent dist my-flag enemy-flag contact map enemy-at nearest-friend nearest-enemy nearest-unknown say recv flush move hold sleep halt` - with `sleep` clamping to 1..100 and `move` ignoring a non-direction; verify with executor tests for each word, the tie-break scenario, `contact` and `enemy-at` with and without an answer, `recv` on an empty inbox and `500 sleep`
- [ ] 1.4 Replace `Program.listing()` and `Program.ticks` with per-line word sums, per-definition totals (calls expanded, DAG) and the straight-run total, returning `(number, raw, ticks, definition)`; verify with parser tests for the pricing scenarios of "Every Word Has One Published Cost", "The Armoury Prices A Line By Its Words" and a multi-line definition
- [ ] 1.5 Delete `domain/preprocess.py` and `tests/test_preprocess.py`, and remove `HEADERS`, `CONDITIONS`, `REGISTERS` and every import of them from `program.py`, `unit.py`, `army_map.py`, `service/game.py`, `service/games.py`; verify `python -c "import board_game_concept.domain.program"` and `pytest tests/test_program_parser.py tests/test_program_executor.py` pass and `grep -rn preprocess src tests` finds nothing
- [ ] 1.6 Export the tariff for the editor from `program.py`: `TICKS` by word, `STACK_EFFECTS`, `CONSTANTS`, `DEFINING`, `CELL_BITS`, `MEMORY_CELLS`, `DATA_DEPTH`, `RETURN_DEPTH`, `MAX_SLEEP`; verify a test asserts every word in `TICKS` has a stack effect and every word the executor runs is in `TICKS`

## 2. The think phase, the trace and persistence

- [ ] 2.1 Record `halted_word` beside `halted` in `board.py`'s trace, print it in `domain/events.py`'s text, `cli/render.py`'s trace table and `http/static/play.js` as "at line N (`word`)"; verify with `tests/test_think_phase.py` and `tests/test_turn_reporting.py` cases that halt at the cap and at a fault and read the word and line back through the record, the CLI and the API
- [ ] 2.2 Rewrite the programs embedded in `tests/test_think_phase.py`, `test_sleep.py`, `test_army_map.py`, `test_determinism.py`, `test_resolve_game.py`, `test_turn_reporting.py`, `test_energy_regeneration.py`, `test_draft_replay.py`, `test_draft_recording.py`, `test_repository.py`, `test_sqlite_repository.py` and `tests/game_harness.py` in Forth, keeping what each test asserts; verify `pytest` on those files passes
- [ ] 2.3 Confirm memory persistence and the record shape: a unit that writes cells 0 and 1000 is saved and reloaded with exactly those pairs, and `@` of cell 1023 on a fresh unit is 0; verify with a `tests/test_repository.py` case and a `tests/test_sqlite_repository.py` case

## 3. The default programs

- [ ] 3.1 Rewrite the hunter, explorer, vanguard and warden in `domain/army.py` as Forth - named variables, short `:` definitions with a comment each, built-in constants, `constant` for the parameters `hunter()`, `explorer()` and `vanguard()` take - keeping the doctrine the catalogue states; verify `tests/test_default_army.py::test_every_default_program_parses` passes before anything else is run
- [ ] 3.2 Carry the doctrine tests across: adapt `think()` to read the rewritten programs' variables by address, keep every `TestTheHunter`, `TestTheExplorer`, `TestTheVanguard` and `TestTheWarden` case, and update `own_lines()` and the "reads as words" test to assert named definitions, named memory and no numeric direction or map answer; verify `pytest tests/test_default_army.py` passes, including the cap-on-every-turn, blocked-hunter, whole-army, scout-round-enemy and mirror tests
- [ ] 3.3 Decide the fate of the old-versus-new snapshot tests (`_snapshots()`, `test_the_hunter_with_a_subroutine_gives_the_same_orders`, `test_the_explorer_with_a_subroutine_gives_the_same_orders`): keep them where the Forth programs still make the recorded choices, otherwise retire them with a comment saying the doctrine tests replace them; verify the file's tests pass and the decision is recorded in the test module docstring

## 4. Listings: CLI, API and armoury

- [ ] 4.1 Update `service/replay.program_view` to the new listing entries (`definition` in place of `expanded`), `cli/render.print_program` to show a definition's total under its `:` line, and `/_/program/check` and `/_/program` in `http/app.py` to the new fields; verify with `tests/test_http_api.py` cases for a program with a definition, a refused program naming the line, and the tariff's `ticks`, `stack`, `constants` and depths
- [ ] 4.2 Rewrite `http/static/program.js` to tokenise Forth, track names defined by `:`, `constant`, `variable` and `create`, price lines and definitions as the server does, and mark a line with what is wrong; rewrite `armoury.js`'s program rows to show definition totals and a word-set reference panel in place of the headers panel, with `style.css` as needed; verify with `tests/test_static_serving.py` parity over the four default programs and a corpus using every word, every structure, a multi-line comment and `say`, and the existing editor tests updated for the new panel
- [ ] 4.3 Update the CLI program tests - `tests/test_cli_client_surface.py`, `test_cli_observer_surface.py`, `test_server_client_integration.py`, `test_web_flow.py`, `test_grammar.py` - to Forth programs and `.fs` file names, and the `show program` expectation to include a definition's total; verify those suites pass when run on their own, never alongside another CLI suite

## 5. The match harness

- [ ] 5.1 Rewrite the eleven programs in `matches/bots/programs/` as `.fs` files keeping each doctrine (folding the `hunterN` variants into one file with a `constant` if the design's open question is answered that way), update the nine doctrine YAMLs to the new paths, and delete the `.asm` files; verify `tests/test_match_harness.py` passes and `python matches/arena.py --check` or its equivalent accepts every doctrine
- [ ] 5.2 Play the standard draw with `matches/series.sh` under the new programs, confirm no controller halts in any game, and write the series up in `matches/RESULTS-FORTH-MACHINE.md` in the form of `RESULTS-READABLE-PROGRAMS.md`; verify the write-up names every game's outcome and the logs exist under `matches/logs/`

## 6. Documents

- [ ] 6.1 Rewrite `PROGRAMMING_GUIDE.md` for the Forth machine - the machine, source syntax, how a run works, the cap and meter, a word reference with stack effects and ticks, the quick-reference card, determinism, idioms, worked examples including the default programs, testing, pitfalls - with every example in a ```forth block; update `tests/test_programming_guide.py` to parse `forth` blocks, run each through `Program`, and check the quick-reference card against `TICKS`; verify `pytest tests/test_programming_guide.py` passes
- [ ] 6.2 Rewrite `GAME_RULES.md` R10.2 (the machine and its tariff), R10.4 to R10.9 where they name instructions, and the cost table's R10 rows; update `README.md`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md` to drop the preprocessor and describe the stack machine; verify `grep -n -i -E "preprocess|unit\.h|register" README.md MODULE_DESCRIPTION.md SPEC_COVERAGE.md GAME_RULES.md PROGRAMMING_GUIDE.md` finds only deliberate historical mentions

## 7. Integration

- [ ] 7.1 Run the full suite with `pytest -q -p no:cacheprovider` (the CLI suites alone first, then everything) and `python -m board_game_concept.test_suite`; verify every test but the known terminal-only completion test passes
- [ ] 7.2 Walk the armoury by hand or with Playwright: paste a default program, see each line priced and each definition totalled, break a line and see it marked, open the word-set panel; verify with a screenshot kept out of the repository and the parity test green

## Workflow follow-up

- Archive the change after review, syncing the deltas into `openspec/specs/` so `program-preprocessor` is left with no requirements and is removed.
- Verify the archived specs validate with `openspec validate --specs --strict`.
