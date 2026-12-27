# Tasks

## 1. The programs

- [x] 1.1 In `guard8.c`, rest when the square the guard would step to is held by one of its own, and say so in its comment. Verified by: a test with a friend on that square orders no step, one with it clear steps as before, and the first fails on today's program.
- [x] 1.2 Do the same in `fugitive.c`, keeping its heading. Verified by: the same two tests for a friend beside it on its row, and the first fails on today's program.
- [x] 1.3 Check the levels these change. Verified by: `test_every_reference_army_wins_its_step`, `tests/test_campaign_basics.py` with `SHARES` unedited, and `tests/test_match_harness.py` pass.

## 2. What holds it

- [x] 2.1 Add a test that fights every level of the three chapters with its shipped solution, or step 8's for a doctrine, and a few fixed formations, and finds no order of the opponent onto its own. Verified by: it passes, and with today's two programs it fails on step 7 and Bulwark, naming the turn and the units.
- [x] 2.2 Add a test that every shipped solution of Basics and Workshop strikes the enemy flag carrier itself on the turn it falls. Verified by: it passes, and with today's guard it fails on step 7 alone.
- [x] 2.3 Name both tests in the `campaign-ladder` row of `SPEC_COVERAGE.md`. Verified by: the row says which test holds which requirement.

## 3. Freeplay's order

- [x] 3.1 Measure Bulwark and Fugitive again with the seven armies and the 200 formations named in `service/campaign.py`. Verified by: the figures match design decision 4; if not, the order follows the new ones and the design is corrected.
- [x] 3.2 Put Advance before Bulwark in `OPEN_FIGHTS` and correct the figures in its comment. Verified by: the Freeplay tests pass, and a save that has won Bulwark still shows it won, in its new place. Two browser walks name Freeplay's first and second levels, and follow them.

## 4. The whole

- [x] 4.1 Run the whole Python suite. Verified by: it is green.
- [x] 4.2 Fight step 7 in the browser with its shipped solution. Verified by: the Heavies stay off the Keep and the last blow is the player's.
