# Proposal

## Why

The depth meter was built to say whether the game has a ladder of skill, and three rules
were read with it: a higher health cap, a sight bought with points and health that comes
back. None was adopted, and the exploration the meter was built for is closed.

While it was open the game moved on. The default board is now 16 by 16, an army stands in
its middle columns and every unit sees the squares around it (`double-board-and-sight`,
`retune-for-the-larger-board`). The meter, its bench and every reading it has taken are
of the 8 by 8 game. Set on the game as it now is, 13 of the meter's 151 tests fail:

- four of the campaign's levels no longer end in the meter's fight as they end in the
  campaign;
- a unit placed outside its half is no longer refused, and two units placed on one square
  are refused in other words;
- three tests hold a reading to the 8 by 8 board, and a reading now names a board of 16
  by 16;
- an army written out as a doctrine is fielded four columns from where the reading fought
  it;
- the bench no longer has every army lose to another of it: `turrets` loses to none;
- the two kept readings are of rules that have changed.

Bringing the meter up to the game would mean, at the least, standing its armies where the
levels now stand theirs, laying the bench out again for a half of sixteen columns and
eight rows until each of its armies again loses to another, and taking every reading
again. The two kept readings alone took 91 and 55 minutes of fights on the smaller board.
That is new work on a measure whose question has been answered for now, and it would
change the game's code for an exploration that is to leave none behind.

So the meter is retired from the working tree and kept whole in the archive, where what
it found can be read and from where it can be taken up again.

## What Changes

- **The meter leaves the working tree and is kept under this change as it was built.**
  Each file is at the path it had, under `as-built/`:

  | What | Where it stood |
  |---|---|
  | The meter | `matches/depth.py` |
  | The bench of five plain armies | `matches/bench/` |
  | The two readings the write-up is of, and those the ways of breeding against the bench were judged on | `matches/depth/` |
  | What the readings found | `matches/RESULTS-DEPTH.md`, `matches/RESULTS-BENCH.md`, `matches/RESULTS-SIGHT.md` |
  | The meter's tests, and the made-up games it is proven on | `tests/test_depth_meter.py`, `tests/made_up_games.py` |
  | The specification | `openspec/specs/depth-meter/spec.md` |

- **The five files the meter edited are as they were before it.**
  `src/board_game_concept/service/campaign.py` loses the fight the meter asked of the
  game, and `README.md`, `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md` and `.gitignore` lose
  what they said of the meter. Those edits are kept as `as-built/what-it-changed.patch`.
- **BREAKING** **The `depth-meter` capability is retired.** All eighteen of its
  requirements are removed, and its specification leaves `openspec/specs`.
- **The records that name the meter say where it went.** The changes that built it
  (`add-depth-meter`, `give-the-meter-a-bench`) and the three that were read with it
  (`raise-the-health-cap`, `let-units-see`, `let-units-heal`) name its files where they
  stood. Each now says at its head that they are at the same path under `as-built/`, and
  the one command among them that read the kept readings from the working tree reads them
  from there.

Nothing of the game changes: no rule, no level, no card and no screen.

### Taking it up again

The meter runs where it stood. Commit `8d9c76d` is the last tree that held it, on the 8
by 8 game:

    git worktree add ../meter 8d9c76d
    cd ../meter
    python matches/depth.py --seeds 1 2 3 4
    python -m pytest tests/test_depth_meter.py

The copies under `as-built/` are for reading, and are not run from there: the meter and
its tests find each other, the bench and the kept readings by the paths they had.

To read the game as it now is, the meter has to be brought up to the larger board first,
which is the work that Why lists. `as-built/what-it-changed.patch` is what it needs of
the game's code, written against the 8 by 8 game.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `depth-meter`: retired. Every requirement is removed and the specification is kept as
  built under this change.

## Impact

- **The game**: none. Outside `openspec/changes` the tree is what it was before the meter
  was built.
- **Code**: `service/campaign.py` loses the 180 lines the meter added and has back the 8
  it replaced.
- **Tests**: the meter's 151 tests leave the suite with it. No other test is changed.
- **Documents**: `README.md`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md` no longer
  describe a meter that is not there.
- **Specifications**: `depth-meter` is retired. No other specification is touched.
- **The archive**: gains this change, with the meter as built, and a line at the head of
  each record that names the meter's files.
