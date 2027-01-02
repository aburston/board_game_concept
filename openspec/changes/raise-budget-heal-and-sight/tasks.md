# Tasks

## 1. Sight as a statistic

- [ ] 1.1 Add `sight` to `UnitType` (1 to 6, 1 when not given) and its price to the cost. Verify with tests in `test_point_budget.py` and `test_walls.py` for the limits, a Scout of sight 6 at 30 points and a Wall of sight 4 at 16
- [ ] 1.2 Make `Board._look` and `seenBy` use each unit's own sight. Verify in `test_sight.py` with sight 6, a board edge, a corner, a sleeping unit, and a unit that sees one that does not see it
- [ ] 1.3 Teach `ArmyMap.observe` the wider view. Verify that empty squares become known, a remembered enemy is cleared, and seeing still wakes nobody, adds no event and leaves `contact()` at -1
- [ ] 1.4 Store and read sight on both backends, in drafts, type files and the API's types. Verify a round trip on each, and that a type stored without it reads as 1
- [ ] 1.5 Take a sight in `add type`, its help, completion and tables. Verify with the CLI tests that five to seven arguments work and four and eight are refused
- [ ] 1.6 Describe sight and its price in `GAME_RULES.md` (R2, R6) and `README.md`. Verify that `test_cost_table.py` passes and a search finds no "four statistics"

## 2. Hidden flags

- [ ] 2.1 Add the game's flag rule, stored with the game, absent meaning shown, and hidden for new multiplayer games. Verify that an old game opens as shown and a new one is hidden on both backends
- [ ] 2.2 Keep what each seat has found beside its map: learned by sight or a fight, remembered, dropped when its square is seen without it or the flag falls. Verify each scenario of `flag-carrier` with a test, one of them with three players
- [ ] 2.3 Give `Snapshot` only known flags, so `enemy_flag()` and the nearest flag follow. Verify with `test_program_executor.py`
- [ ] 2.4 Publish the flags per seat, and whole to the observer, the administrator and a resolved game. Verify in `test_http_api.py` with a walk over every answer a seat can read that the square is in none of them before it is found
- [ ] 2.5 Add found flags to the state compared for repetition. Verify in `test_game_outcome.py` and `test_determinism.py`
- [ ] 2.6 Show a flag not found in `show flags` and leave it off the board. Verify in `test_cli_tables.py`
- [ ] 2.7 Rewrite R6.5 of `GAME_RULES.md` and the map section of `PROGRAMMING_GUIDE.md`. Verify that `test_programming_guide.py` passes

## 3. The healing flag

- [ ] 3.1 Add the healing phase to `Board.commit` after rest, with reach, supply, refill and the distance that stops it as named constants. Verify every scenario of `flag-healing` in a new `test_flag_healing.py`, including a fight and a healing in one turn, all or none, and the 36th and 52nd turns of the refill
- [ ] 3.2 Keep the supply and its clock in the saved game, the record and the state compared. Verify a round trip on both backends, that two idle armies with full supplies still stop on turn 2, and that `test_determinism.py` passes with units held in another order
- [ ] 3.3 Tell each player what their flag healed, its supply and why it stopped, and an enemy's supply only in contact. Verify in `test_turn_events.py` that no other seat is told, and that healing does not reset the quiet count
- [ ] 3.4 Add the words `flag-supply` and `flags-left`, and `int flag_supply(void)` and `int flags_left(void)`. Verify its cost and answer in `test_program_executor.py` and `test_c_compiler.py`
- [ ] 3.5 Add a rule on healing to `GAME_RULES.md` and the function to `PROGRAMMING_GUIDE.md`. Verify that the guide's tests pass

## 4. Cards

- [ ] 4.1 Add `no enemy flag has been found` and `my flag's supply is below N`, with icons, and name them in Workshop 6 and Workshop 4. Verify in `test_rule_program.py` that each holds when it should, and that `no enemy flag is left` does not hold for a flag not found
- [ ] 4.2 Make a step or an order towards a flag not known pass on. Verify in `test_command_cards.py` that the next card runs and that the order is taken up once the flag is found
- [ ] 4.3 Add search to the hunter's rule list. Verify that it compiles within its type's ticks
- [ ] 4.4 Describe the cards in `RULE_LANGUAGE.md`. Verify that `test_rule_language_guide.py` passes

## 5. Budget and stock army

- [ ] 5.1 Set `Player.DEFAULT_BUDGET` to 480. Verify by searching code, tests and documents for 320, changing each that means the default and leaving recorded match results
- [ ] 5.2 Give the stock Scout sight 6 and the stock hunters a search by lanes. Verify that no unit halts over a full mirror game and that each army finds the other's flag
- [ ] 5.3 Add the third rank to the array. Verify in `test_default_army.py` the mirror, 468 points, 12 left, columns 4 to 11, and that every unit but Keeps and Walls leaves its square within twenty turns
- [ ] 5.4 Play the stock mirror and the shipped doctrines against one another with flags shown on the old code and hidden on the new. Verify that the share left undecided is no higher, and write both figures in the change
- [ ] 5.5 Update the tables in `GAME_RULES.md` and `README.md`. Verify that they agree with `army.py`

## 6. The campaign

- [ ] 6.1 Let a level say whether flags are shown, and set Basics, Workshop 1 to 5 and Hacker 1 to 5 to show them. Verify with a test that reads all 48 levels
- [ ] 6.2 Leave the carrier out of a briefing, and the square out of a hardcore one, where flags are hidden. Verify in `test_campaign_http.py` and `test_campaign_hardcore.py` by walking the answers
- [ ] 6.3 Hold sight at 1 until Workshop 6 is open, Hacker excepted. Verify the refusal names the step, and that an old save opens with its types unchanged
- [ ] 6.4 Teach every opponent and given type that hunts the flag to search. Verify in fights on each level that hides flags that its hunters find the player's, and that `test_opponents_keep_off_their_own.py` passes
- [ ] 6.5 Build Basics 8, Workshop 8 and the sixteen of Freeplay up to between 432 and 480 points. Verify by pricing them, and that no two play alike
- [ ] 6.6 Mend the solutions of Basics and Workshop, then set their targets. Verify with `test_campaign_basics.py` and `test_campaign_service.py` that each wins with every star and that Basics still gets harder level by level
- [ ] 6.7 Do the same for Command. Verify with `test_command_levels.py` that each is won with its cards and not without them
- [ ] 6.8 Do the same for Freeplay and Hacker. Verify with `test_campaign_command.py` and `test_campaign_hacker.py`
- [ ] 6.9 Rewrite the lessons and hints that say the flag is always known, and tell of healing in Basics 4, and of searching and buying sight in Workshop 6. Verify by searching the files for the old words and reading all three
- [ ] 6.10 Account for healing on the fourth level of Basics and for sight on the sixth, and lay both out so that each is seen when fought as it opens. Verify in `test_campaign_basics.py` that the numbers are the record's, from the opening formation and from others

## 7. Web and Android

- [ ] 7.1 Add sight to the armoury and workshop as blocks with an icon and its price, and to every list of statistics. Verify with `test_web_flow.py`, and that it is not offered before Workshop 6
- [ ] 7.2 Mark what a chosen unit sees. Verify in a browser walk while placing and in a replay
- [ ] 7.3 Show the supply, the reach, units healed and why healing stopped. Verify in a browser walk, and with colour turned off in a screenshot
- [ ] 7.4 Draw only flags that are known, and say in words when one is not found, while preparing, showing and studying a level. Verify for an ordinary and a hardcore save
- [ ] 7.5 Fit twenty-two units a side and the new marks at 360 by 640. Verify with `campaign_fits.cjs` that nothing scrolls
- [ ] 7.6 Explain healing and sight in speech bubbles where the account is given. Verify with `campaign_teaches.cjs` at 360 by 640 and 1280 by 720 that each says the right thing, points at the right unit, fits, and can be gone through from the keyboard
- [ ] 7.7 Build the Android app and run its walk. Verify with `android/drive.cjs`, and that `android/reference.py` agrees with the server

## 8. The whole product

- [ ] 8.1 Run the full test suite and the browser walks. Verify that all pass with none skipped or marked as expected to fail
- [ ] 8.2 Open a campaign save, a game in setup and a resolved game made by the version before. Verify that each opens, that a kept fight replays as it did, and that stars are as they were
- [ ] 8.3 Time a full game at 480 points a side against one at 320 on the old code. Verify that a fight on a phone still starts without a wait worth noticing, and write the figures in the change
- [ ] 8.4 Update `SPEC_COVERAGE.md` and `MODULE_DESCRIPTION.md`. Verify that each new requirement names its test

## Workflow follow-up

- The user plays it through and judges balance by hand before it is archived.
- When archiving, bring the Purpose of `visibility` and `flag-carrier` into line: both say flags are always shown or that a unit sees only the squares around it.
