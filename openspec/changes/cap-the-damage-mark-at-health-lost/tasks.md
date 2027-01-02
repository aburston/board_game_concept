## 1. The record

- [ ] 1.1 Add `target_health` and `target_player` to the `attacked` event in `exchangeAttacks`, reading the health of every target before any blow lands. Verify in `tests/test_turn_events.py` that two blows on a unit of 3 health both say 3, that a second exchange says what was left, and that the order of the contestants changes neither
- [ ] 1.2 Verify in `tests/test_turn_feed.py` that both details reach a seat in the fight, that a seat outside it is told neither, and that the text of an attack still gives its full damage
- [ ] 1.3 Verify that `tests/test_determinism.py` passes and that a turn with a fight reads back the same from the YAML and SQLite stores

## 2. The mark

- [ ] 2.1 Cap each unit's loss in `marksFrom`, keyed by player and name, and give `isMine` both in `play.js` and `level.js`. Verify by running the shipped function under `node` for every figure in the `web-interface` scenarios, including units of one name on both sides and a turn recorded without the health
- [ ] 2.2 Reword `describeFight` in `board.js` to health lost. Verify in `tests/test_unit_drawing.py` that the words and the drawn figure agree
- [ ] 2.3 Add the new tests to `SPEC_COVERAGE.md`, and correct any description of the mark in `README.md` and `GAME_RULES.md`. Verify by searching both for it

## 3. Integration

- [ ] 3.1 Verify with the full suite on both backends and every browser walk
- [ ] 3.2 Verify in a browser that a unit of 3 health destroyed by blows of 10 and 3 is marked with a skull and -3, while the account of the turn still gives 10 and 3
