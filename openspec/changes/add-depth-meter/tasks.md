# Tasks

## 1. Two armies against each other

- [ ] 1.1 Add to `service/campaign.py` a way to fight two armies, each written as a level's reference is, one in each seat at one budget, and keep nothing; verify it answers who won and on which turn, that a level's solution against that level's opponent written as an army ends as the level's own fight does, and that nothing is left in the store
- [ ] 1.2 Refuse an army the game would refuse, in the game's own words, and one whose program does not fit its compute; verify an army over budget, a unit outside its half, no flag, and a statistic out of range
- [ ] 1.3 Fight a pairing from both seats and answer who won it and whether its two fights agreed; verify the rule on results written by hand - both won, one won and one with no winner, one each, neither - and on a real pairing
- [ ] 1.4 Describe the new way to fight in `MODULE_DESCRIPTION.md`, beside `trial`

## 2. The league and its figures, on any game

- [ ] 2.1 Write the league in `matches/depth.py` against three things - a fresh army, a changed copy, a fight's result: runs from seeds, generations, opponents old and new, the champion chosen and how a tie is settled; verify on the game where the higher number wins that champions rise, and that a run bred alone and beside another has the same champions
- [ ] 2.2 Write the round robin over bands and entrants, and Fair and Decided; verify on results written by hand, with a pairing that changes with the seat and one with no winner
- [ ] 2.3 Write Tiers, with the pairings won and lost for every pair of bands; verify by hand a game that climbs, a slope that makes every second band a tier, a comparison too small to say, and a band that beats only its own run
- [ ] 2.4 Write Counters, for all champions and for the last band, the best all-rounder, and the mix; verify by hand one army that beats all, three in a circle, and a three with a pairing nobody won
- [ ] 2.5 Hand fights to worker processes in a fixed order and read them back in that order; verify a reading is the same on one worker and on four, and the same twice
- [ ] 2.6 Verify the three made-up games read as `depth-meter` says, at the usual size

## 3. Armies made of cards

- [ ] 3.1 Draw fresh armies from the stock doctrines, the ready made headquarters and soldier, a wall and a turret; verify over a thousand that each is accepted by the game, fits its compute and spends what it can, and that the kinds `depth-meter` names are among them
- [ ] 3.2 Write the changes, each small; verify over a thousand changes of one army that every result is accepted, that every card of the vocabulary and every kind of change has occurred, and that the same seed makes the same changes
- [ ] 3.3 Verify a small reading of the real game from start to finish: two runs of three generations end in a reading, and the same seeds give the same one

## 4. The command, and what a reading leaves

- [ ] 4.1 Give the command its sizes, seeds, budget, entrants and a place to write, and print the reading with every count beside its figure; verify the small size from the command line, and that `--help` names each
- [ ] 4.2 Write the folder: what the reading was taken under, each champion as an army file, and every result; verify that a champion's file entered in another reading fights as it did and is in no band, and that an army in C is placed
- [ ] 4.3 Write an army out as a doctrine with its programs beside it; verify with one slow test that a pairing of bred armies played by `arena.py` has the winner and the turn the reading gave
- [ ] 4.4 Describe the command, the five figures and how to read them in `README.md`, beside `matches/basics.py`; verify the commands written there run as written

## 5. The first reading

- [ ] 5.1 Take a usual reading of today's rules, and a second from other seeds, and keep the first with its armies and results under `matches/depth/`
- [ ] 5.2 Write `matches/RESULTS-DEPTH.md`: what it was taken under, the figures of both readings and where they differ, the armies of the mix and what kind each is, and what it says of the questions still open; note in this change whether the sizes should change
- [ ] 5.3 Add `depth-meter` to `SPEC_COVERAGE.md` with the test each requirement names, and verify that each exists
- [ ] 5.4 Run the whole suite on both backends and verify that it passes
