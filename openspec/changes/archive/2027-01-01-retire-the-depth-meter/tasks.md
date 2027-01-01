# Tasks

## 1. Keep the meter as it was built

- [x] 1.1 Keep what the meter changed in `service/campaign.py`, `README.md`, `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md` and `.gitignore` as `as-built/what-it-changed.patch`; verify that applied to the tree this change leaves it gives those five files as commit `8d9c76d` has them
- [x] 1.2 Move `matches/depth.py`, `matches/bench`, `matches/depth`, the three write-ups, `tests/test_depth_meter.py`, `tests/made_up_games.py` and `openspec/specs/depth-meter/spec.md` to the same paths under `as-built/`; verify that every one of them is the file commit `8d9c76d` has, byte for byte
- [x] 1.3 Say in `as-built/README.md` what each part is and that none of it is run from there

## 2. Leave the game as it was

- [x] 2.1 Put the five edited files back as the commit before the meter has them; verify that outside `openspec/changes` the tree is that of commit `597b8e9`, which this work began from
- [x] 2.2 Verify that the tests collected are the 4,243 there were less the meter's 151, and that nothing left in `src`, `tests` or `matches` names the meter or its bench

## 3. Retire the capability

- [x] 3.1 Remove all eighteen requirements of `depth-meter` by a delta and mark the change `retire_capabilities`; verify `openspec validate --specs` passes with one specification fewer

## 4. Point the records at where it went

- [x] 4.1 Say at the head of the proposals of `add-depth-meter`, `give-the-meter-a-bench`, `raise-the-health-cap`, `let-units-see` and `let-units-heal`, and of the three readings files, where the meter's files now are
- [x] 4.2 Have the recipe in `let-units-heal/readings/README.md` read the kept readings from `as-built/`; verify the path it names holds `usual-1-2-3-4` and `usual-5-6-7-8`

## 5. Check what a merge brings

- [x] 5.1 Merge the default branch into a scratch copy; verify it merges clean and differs from the default branch only by files added under `openspec/changes/archive`
- [x] 5.2 On that copy run the lint the build stops on, and collect the tests; verify the lint is clean and the tests collected are the default branch's own
