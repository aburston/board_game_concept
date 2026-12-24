# Tasks

## 1. Sprite names in the domain

- [ ] 1.1 Add `domain/sprites.py` with the sixteen names, the catalogue's name-to-sprite table and `sprite_for(name, attack, energy)`; verify with unit tests for a catalogue name, a wall, a scout, a fighter, and two designs that differ only in compute
- [ ] 1.2 Give `UnitType` an optional `sprite`, resolved when absent and refused when unknown with the allowed names listed; verify with unit tests, and that a deployed unit has its type's sprite
- [ ] 1.3 Name a sprite for each `CATALOGUE` row in `domain/army.py`; verify a test finds eight different ones
- [ ] 1.4 Test that games differing only in sprites cost and resolve the same, and that a sprite is not part of the repeated-state check; verify `tests/test_determinism.py` still passes
- [ ] 1.5 Describe sprites in `GAME_RULES.md` R2.4 and `MODULE_DESCRIPTION.md`, saying they have no effect on play; verify any test that reads those documents passes

## 2. Keeping and publishing a sprite

- [ ] 2.1 Accept an optional `sprite` in the add-type command and carry it through `define_type`, `set_program` and loading a player; verify over HTTP that one is kept, an unknown one is refused, one left out is given a default, and setting a program does not change it
- [ ] 2.2 Write and read `sprite` for types, units, orders, met designs and turn records in the YAML backend, and carry it through restoring a unit and describing an enemy; verify with round-trip tests in `tests/test_repository.py`
- [ ] 2.3 Do the same in SQLite, with the column in `schema.sql`; verify the same tests pass with `BOARD_GAME_BACKEND=sqlite`
- [ ] 2.4 Add the missing column when an older SQLite game is opened, under `BEGIN IMMEDIATE`; verify with a database built from the previous schema that setup can go on, a resolved game replays, two connections can open it at once, and one lacking `compute` is still refused
- [ ] 2.5 Resolve a missing sprite when an older YAML game or turn record is read; verify against records with the field removed
- [ ] 2.6 Publish `sprite` beside `symbol` in the types, designs, units, orders and replay views; verify an unmet flag carrier's sprite is given to nobody and the CLI's table columns are unchanged
- [ ] 2.7 Publish a unit's `number`; verify it agrees with `me()` plus one, does not change when a unit is destroyed, and is withheld for an enemy before the game is resolved
- [ ] 2.8 Document the optional `sprite`, and `sprite` and `number` in the views, where the HTTP API is described; verify the documented request works as written

## 3. The drawing modules

- [ ] 3.1 Add `blocks.js` with the pure function from a value to its blocks, and its drawing; verify through `node` for 0, 4, 7 of 10, 10, 34, 100 and an unknown value, and add the file to the list in `tests/test_static_serving.py`
- [ ] 3.2 Add `sprites.js` with the drawing of a picture as one path a colour, the digits, the four statistic icons and the heading letters; verify through `node` that a known picture gives the expected paths, and that the file parses and is served
- [ ] 3.3 Draw the eight catalogue sprites, two frames each, with a palette for each; verify on a contact sheet in colour and greyscale at phone and desktop size, sent to the user for approval
- [ ] 3.4 Draw the eight spare sprites; verify on the same contact sheet, with the user's approval
- [ ] 3.5 Test that the names match `domain/sprites.py`, no two pictures are alike in shape, and no two palettes are alike or use a player's colour; verify the tests fail when a sprite is duplicated

## 4. The dark theme

- [ ] 4.1 Replace both schemes in `style.css` with the one dark set of tokens, and remove the level tokens; verify a test that computes contrast from the tokens, and one that no light scheme is left
- [ ] 4.2 Draw headings in pixel letters over their hidden text, falling back to plain text; verify in a browser that the accessible name is read once, long headings wrap at 360 pixels, and an unsupported character shows the plain heading
- [ ] 4.3 Restyle the lobby, sign-in, forms, cards and page icon; verify with screenshots of each screen at 360 and 1280 pixels, in a browser that asks for a light scheme

## 5. The board

- [ ] 5.1 Draw units as sprites with number, flag, health and energy as the design lays them out, removing the ring, arc and bar; replace `tests/test_unit_levels.py` with tests of the new geometry, including that nothing leaves its square and that drag, click and keyboard targets still cover it
- [ ] 5.2 Frame and tint each unit's square by owner, solid for the seat's own and broken for an enemy's, and show player numbers for three or more players and for watchers; verify for a seat, an observer and a three-player game, and that ownership can be read in greyscale
- [ ] 5.3 Move the fight marks clear of the blocks; verify with a replayed fight that a survivor's blocks are uncovered and an empty square shows its loss
- [ ] 5.4 Choose the frame from the turn's parity, and the first for reduced motion; verify stepping forward and back gives the same picture, and that reduced motion holds one frame
- [ ] 5.5 Keep remembered enemies, unmet flags, pending units, the cursor and the selection distinct from units; verify with the known-board view and the committed-setup board
- [ ] 5.6 Say energy as "7 of 10" in a unit's description where the design is known; verify with a test of `describeUnit`

## 6. The armoury and the forces

- [ ] 6.1 Show each type and unit with its sprite and rows of icon, blocks and figure, in the armoury and the forces list; verify that an enemy has no compute row and that the icons' names can be read without hovering
- [ ] 6.2 Add the sprite picker to the designer; verify picking by pointer and by keyboard, picking none, and that the choice survives a refusal and a redraw
- [ ] 6.3 Draw the budget in blocks with what one is worth, choosing the smallest of 1, 2, 5, 10, 20 or 50 that needs no more than 32 blocks; verify for budgets of 1, 320 and 1000, and for 12 left of 320
- [ ] 6.4 Update the README's description of the web interface; verify every statement in it against the running page

## 7. The whole of it

- [ ] 7.1 Run the full test suite on both backends and the linter; verify all pass
- [ ] 7.2 Play a default two-player game from setup to replay in a browser at 360 and 1280 pixels, with pointer and with keyboard alone; verify with screenshots, including a check with colour vision deficiency simulated
- [ ] 7.3 Install the wheel in a clean environment and open the page; verify the two new modules are served
- [ ] 7.4 Open games saved by the previous version on both backends, then open them again with that version; verify both directions work
