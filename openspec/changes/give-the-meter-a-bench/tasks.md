# Tasks

## 1. The bench as files

- [x] 1.1 Move `fort.yaml`, `glass.yaml`, `lances.yaml`, `pikes.yaml` and `turrets.yaml` from this change's `bench/` to `matches/bench/`, and change the line of the proposal that says where they are drafted; verify the five are under `matches/bench/` and this change holds no army file
- [x] 1.2 In `tests/test_depth_meter.py`, hold the bench to what is said of it: every file made of cards with no program in C, accepted by the game at the default budget, no more files than the small size has new armies, and every army losing both fights of a pairing to at least one other; verify the new tests pass

## 2. The bench and the armies held back in the round robin

- [x] 2.1 In `matches/depth.py`, have an entry say what it is there as, and have `read` take a bench and armies held back beside those entered and fight them in the round robin, in no band; verify on made-up games in `tests/test_depth_meter.py` that each fights every other army from both seats, is listed with its record and place, and that Tiers and Counters are what they are without them
- [x] 2.2 Add the Bench figure to `figures`: for each bench army and each army held back the pairings the last band won and lost, the two sums, and whether the champions are short; verify by tests worked by hand for the four scenarios of "A Reading Says How Its Last Band Stands Against Plain Play", and on the game where the higher number wins with an army held back that is out of reach
- [x] 2.3 Have `take` find the bench under `matches/bench/` and the doctrines that have units of their own, name them `bench-` and `held-`, leave out any the game refuses at the budget, and enter under `entered-` a file named as one of them is; verify by tests that at 320 points five and six take part, that at 100 none does and the reading is still taken, and that a reading changes no file under `src/`
- [x] 2.4 Have `summary`, `report` and `write` say it: the bench and the armies held back at the head, the line that the champions are short, the Bench figure after Mix, the `bench` key of `reading.yaml`, and every such army written with the champions, its programs in C beside it; change the tests of the command for the counts of a small reading with one army entered (18 armies, 306 fights in the round robin) and verify they pass
- [x] 2.5 Describe the bench, the armies held back and the Bench figure in `README.md`, in the head of `matches/depth.py` and in what `--help` prints, and change the README's `--enter` example to an army that is not already in the round robin; verify the tests that run the README's commands pass
- [x] 2.6 Add the four new requirements to `SPEC_COVERAGE.md` with the tests that hold each, say six figures there where it says five, and change the count the coverage test holds from 14 to 18; verify `test_every_test_the_coverage_names_for_the_meter_is_one_there_is` passes

## 3. Breeding against the bench

- [x] 3.1 Have `breed` take the bench and each new army fight it ahead of the champions of its run, the score counted over all and the newest champion still deciding between two that are level; verify on made-up games that a new army of generations 1, 2 and 20 fights every bench army once from either seat, and that with no bench every test of the league there is today passes unchanged
- [x] 3.2 Add the three beginnings and the four breedings of the design, `--breeding` on the command, and `BREEDING = 2`; verify by tests the new armies of generation 1 under each, that the one bench army goes by the run's seed, that a run bred beside another and without it has the same champions, and the scenario "A bench on the ladder"
- [x] 3.3 Change the tests that hold a small reading of the command to breeding 2 (456 fights to breed, 762 in all with one army entered), and add a test that the same seeds, sizes and bench give the same reading on one core and on four; verify `pytest tests/test_depth_meter.py` and `pytest -m slow tests/test_depth_meter.py` pass
- [x] 3.4 Say in `README.md`, the head of `matches/depth.py`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md` how a run is bred against the bench, and that `--breeding` is there while the breeding is judged; verify each figure given against the code, then commit, so that every reading that follows names one commit with nothing uncommitted

## 4. The readings

Each reading is one command of under an hour on four cores. They are run in the
background, one at a time: eight of them, seven or eight hours in all.

- [x] 4.1 Tell `.gitignore` to keep `matches/depth/judged/`, and take `python matches/depth.py --breeding 2 --out matches/depth/judged/breeding-2-usual-1-2-3-4`; verify it names the commit of 3.4 with nothing uncommitted, fought 112,562 fights, found 4 tiers of 5, and that its last band won 116 and lost 1 against the bench and won 93 and lost 35 against the armies held back, as the trial did. If it does not, stop and find out why before another reading is taken
- [x] 4.2 Take breeding 1 on the same seeds; verify 72,242 fights, 2 tiers of 5, and the last band 38 and 64 against the bench and 53 and 83 against the armies held back, as the proposal says of the first kept reading
- [x] 4.3 Take breedings 3 and 4 on the same seeds; verify each fought 112,562 fights, and that breeding 4 found 1 tier with its last band 67 and 36 against the bench and 72 and 53 against the armies held back, as the second trial did
- [x] 4.4 Take all four with `--seeds 5 6 7 8`; verify each names the same commit, and that the last band of breeding 1 won 7 and lost 83 against the bench
- [ ] 4.5 Write `matches/RESULTS-BENCH.md`: for each breeding on each set of seeds, the commit, the last band against the armies held back and against the bench, Tiers, Counters in the last band, Decided and Fair; then which beginning is kept and whether breeding fights the bench, each by the rule of the design and the table of the proposal. Where the table asks for a third set, first take breeding 1 and the beginning kept with `--seeds 9 10 11 12`. Add a test that every figure the write-up gives of a reading is in that reading's folder; verify it passes

## 5. What is kept

- [ ] 5.1 Take a small reading of the breeding kept, written to a folder outside the repository. Then take `--breeding` and the breedings not kept out of `matches/depth.py` and its tests, set `BREEDING` to the number kept with a note of what each number was, and take the small reading again; verify the two folders are the same but for what they say of the commit, that `--help` names no `--breeding`, and that `pytest tests/test_depth_meter.py` passes
- [ ] 5.2 If what is kept is not what this change says - another beginning, or no breeding against the bench - change the spec delta, the proposal and the design to say what is kept, and the tests of 3.1 and 3.2 with them; verify `openspec validate give-the-meter-a-bench` passes
- [ ] 5.3 Move the two readings of the breeding kept to `matches/depth/usual-1-2-3-4/` and `matches/depth/usual-5-6-7-8/` in place of those there, and change the tests of the kept readings: 111 armies and 12,210 fights, the bench and the armies held back named and kept as they were fought, each the same as today's file or the write-up saying at its head that it is not, and the head saying so where the champions are short; verify they pass
- [ ] 5.4 Write `matches/RESULTS-DEPTH.md` again from the two readings, with the bench at its head and what the first readings said that these do not; verify the tests of the write-up pass, and that every army it names has its file in the folder beside it
- [ ] 5.5 Change what `README.md` and `SPEC_COVERAGE.md` say the readings found, and say in the proposal of `raise-the-health-cap` which readings it is now judged against; verify each figure against the `reading.yaml` of the reading it is from

## 6. The whole

- [ ] 6.1 Run the whole suite on both backends and `openspec validate give-the-meter-a-bench`; verify both pass, and that `git diff --stat` from the commit before this change shows no file under `src/`

## Workflow follow-up

- Archive the change once the readings have been looked over. Its delta is folded into
  `openspec/specs/depth-meter/spec.md` then.
- `raise-the-health-cap` is judged next, against the readings kept here.
