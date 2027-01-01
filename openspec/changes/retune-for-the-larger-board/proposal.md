## Why

The campaign was balanced on a board of 8 by 8 where nothing was seen before it was fought.
`double-board-and-sight` changed both and left the levels as they were, with the tests that judge
balance marked as expected to fail. Played again on 16 by 16, a third of the shipped solutions no longer
won, almost no target could be met, and Basics no longer grew harder from level to level.

## What Changes

- Every shipped solution wins its level again. Most needed nothing. Basics 5 to 8, Command 6 to 8,
  Freeplay 9 and 11 to 16 and Hacker 5 send their army to other squares, later, or from another formation.
- Every target for turns and ticks is set from what the shipped solution now takes: two turns more, and
  about an eighth more ticks. Targets for points stay, but for level 7 of Basics.
- Basics grows harder level by level again. Levels 3, 4, 6 and 7 have a changed opponent, and level 7 a
  smaller budget.
- The Screen doctrine holds the frontier rows and the Keeps' columns of the larger board.
- The expected-to-fail marks and the stand-ins of the tests are removed.

No requirement changes: the specs already ask for all of this. `skip_specs` is set.

## Impact

`campaign/**/*.yaml`, `campaign/doctrines/programs/screen.c`, `android/reference.py`, the campaign tests,
`tests/command_check.py`, `SPEC_COVERAGE.md`. Stars kept in a save were earned against the old targets.
