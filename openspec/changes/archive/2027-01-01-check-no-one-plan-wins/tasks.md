# Tasks

Archived on 1 January 2027, and not built. None of these was begun, and none is ticked.

## 1. One copy of the scattering

- [ ] 1.1 Move `tests/command_check.py` to `matches/command_check.py` and point the tests that read it there; verify `python matches/command_check.py 3 24` prints what it printed, and that `test_command_levels.py` passes unchanged in what it asks
- [ ] 1.2 Name the new place in `README.md` and `MODULE_DESCRIPTION.md` wherever the old one is named; verify the commands written there run as written

## 2. The plain plans

- [ ] 2.1 Write `matches/plain_plans.yaml` with the four soldiers and the four plans of `campaign-variety`, and read it; verify the sixteen pairs are read, each soldier with the ready made soldier's cards and the report, and that every card is one the vocabulary holds
- [ ] 2.2 Build a plan's army for a level: the headquarters with the flag, soldiers while the budget buys one, one to a column while there are columns; verify on every level that the army is accepted by the game, costs no more than the budget, that one more soldier would, and that every program fits its compute
- [ ] 2.3 Leave out a plan on a level that allows too few types, and mark one that needs a card not yet unlocked there; verify the plan of two squads on a level of two types, and a plan that asks `has formed up` on Command 3 and on Command 4
- [ ] 2.4 Read a whole army from the list as a plan of its own; verify one written as a level's reference is, fought on every level its cost and types fit
- [ ] 2.5 Add a test that fails, naming it, when a plan that was on the list is gone; verify by taking one off

## 3. Each other's solutions

- [ ] 3.1 Fit a solution to another level's budget, taking units from the end of its list or adding its most numerous type; verify a dearer one cut down, a cheaper one filled out, that the flag carrier and headquarters stay, and that what is fought is accepted by the game
- [ ] 3.2 Fight every solution on every other level over the same scattered formations as the plans; verify on two levels over four formations against fights made one at a time

## 4. The command and its tables

- [ ] 4.1 Write `matches/variety.py`: every level or the ones named, twenty formations or the number asked for, fights handed to the cores in a fixed order; verify from the command line, and that two levels over four formations measure the same twice and on one core as on four
- [ ] 4.2 Print the two tables and each level's two figures, Plain with and without the plans marked as early, Borrowed with the earlier levels apart; verify by hand on results made up for the purpose
- [ ] 4.3 Describe the measure and how to read it in `README.md`, beside `matches/basics.py`; verify the commands written there run as written

## 5. Today's tables

- [ ] 5.1 Measure all sixteen levels over twenty formations and write `matches/RESULTS-VARIETY.md`: what it was measured at, both tables, each level's figures, and which levels a plan from elsewhere wins
- [ ] 5.2 Add a test that the write-up's figures for two levels are the measure's at its seeds; verify it fails when a figure in the write-up is changed
- [ ] 5.3 Add `campaign-variety` to `SPEC_COVERAGE.md` with the test each requirement names, and verify that each exists
- [ ] 5.4 Run the whole suite on both backends and verify that it passes
