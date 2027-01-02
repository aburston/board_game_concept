## 1. The record

- [x] 1.1 Add `target_health` and `target_player` to the `attacked` event in `exchangeAttacks`, reading the health of every target before any blow lands. Verify in `tests/test_turn_events.py` that two blows on a unit of 3 health both say 3, that a second exchange says what was left, and that the order of the contestants changes neither
- [x] 1.2 Verify in `tests/test_turn_feed.py` that both details reach a seat in the fight, that a seat outside it is told neither, and that the text of an attack still gives its full damage
- [x] 1.3 Append `destroyed` in `incomingAttack` only for a unit not already destroyed. Verify in `tests/test_turn_events.py` that a unit struck again after the fatal blow is destroyed once with every attack still recorded, that two units destroyed together are each recorded once, and that units of one name on both sides are both recorded
- [x] 1.4 Verify that `tests/test_determinism.py` passes and that a turn with a fight reads back the same from the YAML and SQLite stores

## 2. The mark

- [x] 2.1 Cap each unit's loss in `marksFrom`, keyed by player and name, and give `isMine` both in `play.js` and `level.js`. Verify by running the shipped function under `node` for every figure in the `web-interface` scenarios, including units of one name on both sides and a turn recorded without the health
- [x] 2.2 Keep each fallen unit once in `marksFrom`, by player and name. Verify under `node` with a record that repeats a destruction, and that two players' fallen units of one name are both kept
- [x] 2.3 Choose one side in `drawFight` for the skull and the figure, and colour the skull with it in `style.css`. Match `lost` by player and name. Verify in `tests/test_unit_drawing.py` each row of the table in design.md, both sides losing a unit, and a skull with no figure
- [x] 2.4 Reword `describeFight` in `board.js` to what the fight cost in health. Verify in `tests/test_unit_drawing.py` that the words give both sides' losses, and that the side drawn has the same figure
- [x] 2.5 Add the new tests to `SPEC_COVERAGE.md`, and correct any description of the mark in `README.md` and `GAME_RULES.md`. Verify by searching both for it

## 3. Integration

- [x] 3.1 Verify with the full suite on both backends and every browser walk. One walk, `test_the_first_attack_is_explained[ends-mouse-None]`, fails now and then under load, on the code before this change as well: it reads the page after closing a bubble, in the half second before the fight ends
- [x] 3.2 Verify in a browser that a unit of 3 health destroyed by blows of 10 and 3 is marked with a skull and -3, while the account of the turn still gives 10 and 3 and says once that it was destroyed
- [x] 3.3 Verify in a browser, in the one (dark) theme the page has, that an enemy destroyed by a unit that was hurt is marked with the enemy's loss, and that the two colours of skull can be told apart on a square with a unit and on an empty one
