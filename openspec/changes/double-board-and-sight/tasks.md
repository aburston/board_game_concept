# Tasks

## 1. The larger board

- [ ] 1.1 Raise the limit in `domain/board.py` to 16 by 16 through one named constant, and the "2–10" wording in `armoury.js`. Verify with tests that 16 is accepted and 1 and 17 are refused
- [ ] 1.2 Set the default size in `domain/army.py` to 16 by 16. Verify that a created game and a campaign fight are both reported as 16 by 16
- [ ] 1.3 Update the sizes in `GAME_RULES.md` (R2.1), `README.md` and the comments that name 8×8 or 10×10. Verify by searching for both sizes

## 2. Centred armies

- [ ] 2.1 Add `army.first_column` and use it in `army.placements`. Verify with tests that the array stands in columns 4 to 11 of 16, 0 to 7 of 8 and 1 to 8 of 11, and that the two seats mirror each other
- [ ] 2.2 Use it where `service/campaign.py` reads opponents, reference armies and opening formations, and in `_flag_square`. Verify with a test that every shipped unit of every level stands in columns 4 to 11 at its written depth
- [ ] 2.3 Make `_fill_squares` fill the middle eight columns first and then the flanks. Verify that an army of 16 auto-placed units stands in the middle block, and that a unit can be placed in columns 0 and 15
- [ ] 2.4 Use it in `matches/arena.py`. Verify that `test_match_harness.py` passes with the geometry it expects updated
- [ ] 2.5 Describe the centred array in `GAME_RULES.md`. Verify that its table agrees with `army.ARRAY`

## 3. Orders that name a square

- [ ] 3.1 Widen the range of an order's row and column to the board's size, and pack the place by a named constant of 32 in the C helpers and in `message`. Verify that row 16 and column 16 survive the round trip, that row 17 is refused, and that a unit ordered to column 16, row 16 walks there from either seat
- [ ] 3.2 Update the ranges in `RULE_LANGUAGE.md` if they are given. Verify that `test_rule_language_guide.py` passes

## 4. Sight

- [ ] 4.1 Add `SIGHT_RANGE` and `sighted_by`, cleared with `seen_by` and filled after the fighting. Verify with tests for a neighbour, a corner, two squares away, a board edge, a Wall, a sleeping unit, and two units stepping onto the square between them
- [ ] 4.2 Publish sighted enemies in `_visible_to` and `contacts_on`. Verify on both storage backends that each player's view holds the unit and its type, that `show designs` remembers it, and that it is gone once out of sight
- [ ] 4.3 Teach `ArmyMap.observe` the squares in sight. Verify that empty ones become known, that an enemy no longer there is cleared, and that one in sight is recorded with its design
- [ ] 4.4 Verify with tests that sight alone leaves `contact()` at -1, leaves `I fought last turn` false, wakes nobody and adds no event
- [ ] 4.5 Leave the stamps of sight out of `state_record`. Verify that two idle units side by side stop as a repeated state, and that `test_determinism.py` passes
- [ ] 4.6 Verify in `test_campaign_hardcore.py` that an enemy beside a unit is shown and listed as met, and that no other unit appears in any answer
- [ ] 4.7 Document sight in `GAME_RULES.md` (R6), and in `PROGRAMMING_GUIDE.md` and the comments of `unit.h` where they say the map is not a sensor. Verify that `test_programming_guide.py` passes

## 5. The board on a phone

- [ ] 5.1 Size the small board of the "go to a square" card so that 16 columns and rows fit it. Verify with `campaign_fits.cjs` at 360 by 640 with that card open
- [ ] 5.2 Assert in a browser walk that all 256 squares are in the window at 360 by 640 while preparing, showing and studying a level, each at least 20 pixels wide, with nothing scrolling
- [ ] 5.3 Mark and name the square under a finger, choose it on release, and nothing off the board, for presses and drags alike. Verify with a touch walk that covers a slide to a neighbour, a release outside, a drag and a quick tap
- [ ] 5.4 Measure the drag threshold in CSS pixels. Verify in the same walk that a tap that wobbles 3 pixels still chooses the unit
- [ ] 5.5 Update the words on known squares in `board.js` and `play.js` from "stood on or fought on" to include seen. Verify by reading the map of a replayed turn
- [ ] 5.6 Check the sprites, flags and fight marks by eye in a screenshot at 360 by 640, and fix only what cannot be told apart

## 6. Whole-game checks

- [ ] 6.1 Mark the tests that judge how a level is won or scored as expected to fail, with one shared reason, and list the requirements they cover in `SPEC_COVERAGE.md`. Verify that no test of geometry, sight or rules is among them
- [ ] 6.2 Run the full suite on both backends, browser walks included. Verify that nothing fails beyond the marked tests, and report how many those are
- [ ] 6.3 Play two stock armies against each other, and every level with its reference army. Verify that each ends without an error, and give the results to the user as a list, changing nothing because of them
- [ ] 6.4 Update the Purpose of `openspec/specs/visibility/spec.md` to mention sight. Verify that `openspec validate --specs` passes
- [ ] 6.5 Build the debug APK, here or through the `android.yml` workflow. Verify that it builds, and tell the user to clear the app's data before playing

## Workflow follow-up

- The user plays the levels by hand and decides on sight range, waking on sight and retuning. Each is a change of its own.
- Archive this change once that testing is done.
