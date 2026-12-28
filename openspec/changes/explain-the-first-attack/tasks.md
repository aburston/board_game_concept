# Tasks

## 1. The account

- [x] 1.1 Read `explains` from a level of Basics, set it in `1.yaml` and describe it in `campaign/__init__.py`, and verify that a value the game does not know is refused and that the level's share, turns and ticks are as before
- [x] 1.2 Work out the account in `service/campaign.py` and put it with the first turn a blow was struck on, and verify on both backends the sums of the level as it opens, that no other turn and no other level has one, and that a fight kept before has it
- [x] 1.3 Verify over all 32 squares of the half that every sum comes to what the record holds, with the four cases of the design each met, and that nothing of the opponent's compute, ticks, meter or energy is in it
- [x] 1.4 Describe the field in `README.md` where the route is listed, and verify that it is answered over HTTP

## 2. Waiting

- [x] 2.1 Let a showing wait on a turn in `turns.js`, and verify in a browser that the next turn comes on the beat after it and every one after at the same pace, that a turn not waited on is as before, and that settings opened meanwhile change nothing

## 3. The bubbles

- [x] 3.1 Draw the five from the account in `explain.js`, and verify in a browser the words and numbers for a square of each of the four cases
- [x] 3.2 Place each by its unit and mark the unit as chosen, and verify that it is whole, with its unit in sight and nothing scrolling, at 360 by 640 and 1280 by 720, for an attack in the middle, at the top edge and at each side, and after the window is changed
- [x] 3.3 Next, back, close and Escape, with the keyboard put on next and a reader told each bubble, and verify by mouse, by finger and from the keyboard alone
- [x] 3.4 Take the bubble away on skip, on leaving and on another fight, and verify each, and that no bubble tells how the fight ends
- [x] 3.5 Add `explain.js` to the modules `test_static_serving.py` holds and to `MODULE_DESCRIPTION.md`, and say in `README.md` that the first attack is explained

## 4. Together

- [x] 4.1 Add the new requirements to `SPEC_COVERAGE.md`, and verify that each names a test that exists
- [ ] 4.2 Run the whole suite on both backends, browser walks included, and verify that it passes
