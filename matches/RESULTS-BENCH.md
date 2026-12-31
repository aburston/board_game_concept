# The bench, and how breeding is held to it

The depth meter, `matches/depth.py`, breeds armies by having the best of sixteen new
ones fight the champions of its own run. The first readings of the game found that what
this bred lost to armies a person writes in a minute: on seeds 5 to 8 the champions of
the last band won 7 and lost 83 of their 120 pairings with five plain armies they had
never met. A ladder counted over such champions is a ladder nobody plays on.

So the meter was given a bench: those five plain armies, kept as files, which every
reading now fights in its round robin, and which breeding can be held to. This is the
judging of how. Four ways of breeding were each read on two sets of seeds. The eight
readings are kept, and one way is kept with them.

What it says, in short. Breeding fights the bench: under each of the three ways that
do, the last band won more of its pairings with armies no run had met, and lost fewer,
than under breeding as it was, on both sets of seeds. What a run should begin from is
not as plain. Begun from the whole bench a reading did best on one set of seeds, and
begun from nothing on the other. By the rule set down before a reading was taken, the
one kept is then the one whose last band has more counters, and that is a run begun
from nothing: breeding 4. What it gives up is the ladder. It found one tier in each
reading, where a run begun from the whole bench found four and three. What it keeps is
breeding that gets somewhere: begun from the whole bench, the champions of the last
band do worse against armies no run has met than the army their run began as.

## What was judged

**The bench** is five armies written by hand, kept under `matches/bench/`. Each is one
plain idea made of cards, within the 320 points a side has, and each loses both fights
of a pairing to at least one other of the five.

| Army | What it fields | The idea |
|---|---|---|
| `bench-fort` | 7 Hunter 9/10/20/2, 3 Wall 0/10/0/0; 317 points | seven heavy hunters that walk to the enemy flag, their own walled into a corner |
| `bench-glass` | 10 Lance 10/4/13/2, 1 Wall 0/10/0/0; 300 points | ten soldiers of attack 10 and health 4 that walk to the enemy flag, the flag on a wall in the corner |
| `bench-lances` | 1 Post 1/5/5/1, 9 Lance 5/8/14/7; 318 points | the campaign's own army: the Lance and the Post that Command 1 hands the player, with the cards it gives them |
| `bench-pikes` | 16 Pike 4/4/8/2, 1 Wall 0/10/0/0; 298 points | sixteen cheap soldiers in two rows that walk to the enemy flag |
| `bench-turrets` | 13 Turret 4/10/8/0, 1 Wall 0/10/0/0; 296 points | a line that stands: thirteen units that do not think, and so never move, and strike back |

A type is given as its attack/health/energy/compute.

**The armies held back** are the six doctrines the game ships that have units of their
own, with their programs in C: `held-bulwark`, `held-executioner`, `held-fugitive`,
`held-heavies`, `held-lancers` and `held-runners`. No run meets one under any of the
four ways, so what the champions do against them is what they were not bred for. That
is what the judging is counted on.

**The four ways.** Under each, the bench and the armies held back fight the round robin.
The ways differ in whether a new army fights the bench while a run is bred, and in what
the sixteen new armies of a run's first generation are.

| Breeding | A new army fights | The new armies of a run's first generation |
|---|---|---|
| 1 | champions of its own run | sixteen fresh armies. This is breeding as it was before the bench |
| 2 | every army of the bench, then champions of its own run | the five of the bench and eleven fresh armies |
| 3 | the same | one army of the bench and fifteen fresh armies. The one is chosen by the run's seed: `fort`, `glass`, `lances` and `pikes` for seeds 1 to 4, and `turrets`, `fort`, `glass` and `lances` for seeds 5 to 8 |
| 4 | the same | sixteen fresh armies |

## What was measured

**The code.** Commit `21f0f92`, which has all four ways in `matches/depth.py` and an
option, `--breeding`, to choose between them. Every reading was taken from a checkout of
that commit with nothing changed, and says so. Nothing under `src/` was changed for the
bench: the game these readings measure is the game the first readings measured.

**The commands.** `python matches/depth.py --breeding N --seeds 1 2 3 4` and the same
with `--seeds 5 6 7 8`, for N from 1 to 4, each with `--out` naming its folder. They
were taken one after another on four cores. A reading took from 38 to 91 minutes, and
the eight a little over seven hours: breeding 1 fights fewer fights, and armies that
stand each other off fight longer ones.

| | |
|---|---|
| board | 8 x 8, the default |
| budget | 320 points a side, the default, the same for both armies of every fight |
| size | the usual size: 4 runs of 63 generations of 16 new armies |
| seeds | 1, 2, 3, 4 and 5, 6, 7, 8 |
| round robin | 111 armies: the hundred champions of a reading, the five of the bench and the six held back, every pairing from both seats |
| fights | under breedings 2, 3 and 4, 112,562 a reading: 100,352 to breed the armies and 12,210 in the round robin. Under breeding 1, 72,242: 60,032 and 12,210 |
| kept | a folder for each reading under `matches/depth/`, named in the table below: what it was taken under, every army of its round robin as a file, and every fight of it |

## The readings side by side

The last band is the 24 champions of generations 32 to 63, six from each run. A cell
such as 93-35 of 144 is the pairings it won and lost; in the rest neither army won both
fights. Tiers is of five at the most. Counters is of the threes of the last band in
which every pairing has a winner, how many beat each other in a circle. Decided is the
fights that had a winner, and Fair the pairings that changed with the seat.

| Breeding | Seeds | The last band against the armies held back | against the bench | Tiers | Counters, the last band | Decided | Fair | Fights | Folder under `matches/depth/` |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1, 2, 3, 4 | 53-83 of 144 | 38-64 of 120 | 2 of 5 | 233 of 1,429 | 11,238 of 12,210 | 31 of 6,105 | 72,242 | `judged/breeding-1-usual-1-2-3-4` |
| 2 | 1, 2, 3, 4 | 93-35 of 144 | 116-1 of 120 | 4 of 5 | 153 of 1,769 | 11,681 of 12,210 | 47 of 6,105 | 112,562 | `judged/breeding-2-usual-1-2-3-4` |
| 3 | 1, 2, 3, 4 | 88-41 of 144 | 79-20 of 120 | 1 of 5 | 225 of 1,498 | 11,207 of 12,210 | 138 of 6,105 | 112,562 | `judged/breeding-3-usual-1-2-3-4` |
| 4 | 1, 2, 3, 4 | 72-53 of 144 | 67-36 of 120 | 1 of 5 | 177 of 1,147 | 10,526 of 12,210 | 25 of 6,105 | 112,562 | `usual-1-2-3-4` |
| 1 | 5, 6, 7, 8 | 55-71 of 144 | 7-83 of 120 | 2 of 5 | 139 of 1,407 | 10,648 of 12,210 | 12 of 6,105 | 72,242 | `judged/breeding-1-usual-5-6-7-8` |
| 2 | 5, 6, 7, 8 | 87-47 of 144 | 112-6 of 120 | 3 of 5 | 279 of 1,715 | 11,398 of 12,210 | 3 of 6,105 | 112,562 | `judged/breeding-2-usual-5-6-7-8` |
| 3 | 5, 6, 7, 8 | 66-67 of 144 | 91-22 of 120 | 1 of 5 | 35 of 1,610 | 10,643 of 12,210 | 27 of 6,105 | 112,562 | `judged/breeding-3-usual-5-6-7-8` |
| 4 | 5, 6, 7, 8 | 114-26 of 144 | 86-16 of 120 | 1 of 5 | 178 of 1,282 | 10,319 of 12,210 | 12 of 6,105 | 112,562 | `usual-5-6-7-8` |

Three of the eight say at their head that their champions are short of plain play:
both readings of breeding 1, and breeding 3 on seeds 5 to 8, by one pairing.

Where there was a trial to go by, the reading is the trial again, to the pairing:
breedings 1, 2 and 4 on seeds 1 to 4 read as the proposal of this change said they
would.

## Whether breeding fights the bench

The rule was set down before a reading was taken. It is asked of the last band's
pairings with the armies held back, and never of the bench, since every run that fights
the bench has fought it. On a set of seeds, breeding against the bench does better than
breeding 1 when its last band wins more of those pairings and loses fewer. On both
sets, it is kept.

| Seeds | Breeding 1 | Breeding 2 | Breeding 3 | Breeding 4 |
|---|---|---|---|---|
| 1, 2, 3, 4 | won 53, lost 83 | won 93, lost 35 | won 88, lost 41 | won 72, lost 53 |
| 5, 6, 7, 8 | won 55, lost 71 | won 87, lost 47 | won 66, lost 67 | won 114, lost 26 |

All three ways that fight the bench won more and lost fewer than breeding 1, on both
sets. **Breeding fights the bench**, whichever beginning is kept, and no third set of
seeds was asked for.

## Which beginning is kept

One beginning does better than another when its last band's pairings won less pairings
lost, with the armies held back, is the greater on both sets of seeds. The beginning
kept is the one that does better than both others. Where there is none, the one kept
is, of those no other does better than, the one with more circular threes in a hundred
in its last band, both sets counted together.

| A run begins from | Breeding | Won less lost, seeds 1 to 4 | Won less lost, seeds 5 to 8 | Circular threes of the last band, both sets |
|---|---|---|---|---|
| the whole bench | 2 | +58 | +40 | 432 of 3,484: 12.4 in 100 |
| one army of the bench | 3 | +47 | -1 | 260 of 3,108: 8.4 in 100 |
| nothing | 4 | +19 | +88 | 355 of 2,429: 14.6 in 100 |

- The whole bench does better than one army of it, on both sets.
- The whole bench does better than nothing on seeds 1 to 4, and nothing does better
  than the whole bench on seeds 5 to 8. Neither does better than the other.
- So no beginning does better than both others. Two are bettered by none, the whole
  bench and nothing, and of those the last band of a run begun from nothing has more
  circular threes: 14.6 in 100 against 12.4.

**A run begins from nothing.** Breeding 4 is kept: every new army fights every army of
the bench and then champions of its own run, and the new armies of a first generation
are all fresh.

This is not what the change proposed. It proposed breeding 2, on the strength of one
trial of each on seeds 1 to 4, where breeding 2 was far ahead. The second set of seeds
was asked for so that one set would not decide it, and on the second set breeding 4 is
as far ahead.

## What each way bred

The first champion of a run is the best of its first generation: an army of the bench
by name, or a fresh one. The rest is counted over the 24 champions of the last band. A
wall is a type with no energy, as the rules have it, and a unit that fights is one that
thinks and has attack.

| Breeding | Seeds | The first champion of runs 1 to 4 | Armies with the flag on a wall | Walls in an army | Hunters in 100 of the units that fight | Best all-rounder of the 111 |
|---|---|---|---|---|---|---|
| 1 | 1 to 4 | fresh, fresh, fresh, fresh | 8 | 5.4 | 32 | `bench-fort`, 99-8 |
| 2 | 1 to 4 | `fort`, `fort`, `fort`, `fort` | 21 | 10.6 | 83 | `r2g63`, 102-4 |
| 3 | 1 to 4 | `fort`, fresh, `lances`, `pikes` | 12 | 5.1 | 50 | `r4g63`, 93-17 |
| 4 | 1 to 4 | fresh, fresh, fresh, fresh | 0 | 1.9 | 38 | `r1g38`, 88-6 |
| 1 | 5 to 8 | fresh, fresh, fresh, fresh | 7 | 1.8 | 21 | `bench-fort`, 100-6 |
| 2 | 5 to 8 | `fort`, `fort`, `fort`, `fort` | 11 | 4.4 | 81 | `r4g57`, 100-9 |
| 3 | 5 to 8 | `turrets`, `fort`, `glass`, `lances` | 14 | 8.5 | 40 | `r1g57`, 92-5 |
| 4 | 5 to 8 | fresh, fresh, fresh, fresh | 8 | 7.4 | 66 | `r3g63`, 102-6 |

Each run's last band is six armies, with 36 pairings against the armies held back. Won
and lost, run by run:

| Breeding | Seeds | Run 1 | Run 2 | Run 3 | Run 4 |
|---|---|---|---|---|---|
| 1 | 1 to 4 | 19-15 | 8-25 | 14-22 | 12-21 |
| 2 | 1 to 4 | 25-7 | 24-7 | 17-17 | 27-4 |
| 3 | 1 to 4 | 24-4 | 24-11 | 13-19 | 27-7 |
| 4 | 1 to 4 | 12-15 | 24-11 | 17-15 | 19-12 |
| 1 | 5 to 8 | 11-19 | 9-23 | 15-17 | 20-12 |
| 2 | 5 to 8 | 24-11 | 12-20 | 26-7 | 25-9 |
| 3 | 5 to 8 | 25-10 | 16-20 | 11-21 | 14-16 |
| 4 | 5 to 8 | 27-9 | 30-3 | 25-11 | 32-3 |

And the last band against each army in no band, with that army's place of 111 after
it:

| Army | 1, seeds 1-4 | 2, seeds 1-4 | 3, seeds 1-4 | 4, seeds 1-4 | 1, seeds 5-8 | 2, seeds 5-8 | 3, seeds 5-8 | 4, seeds 5-8 |
|---|---|---|---|---|---|---|---|---|
| `bench-fort` | 5-17, 1st | 24-0, 106th | 13-8, 70th | 9-10, 33rd | 0-22, 1st | 24-0, 108th | 15-9, 85th | 18-5, 27th |
| `bench-glass` | 8-13, 5th | 22-0, 60th | 14-8, 92nd | 12-11, 52nd | 1-20, 3rd | 19-3, 66th | 17-7, 98th | 14-6, 34th |
| `bench-lances` | 8-16, 7th | 24-0, 111th | 19-4, 100th | 15-6, 53rd | 3-21, 11th | 24-0, 111th | 21-2, 111th | 20-3, 86th |
| `bench-pikes` | 8-16, 9th | 22-1, 98th | 23-0, 110th | 13-9, 51st | 2-20, 7th | 21-3, 101st | 20-4, 102nd | 21-2, 91st |
| `bench-turrets` | 9-2, 55th | 24-0, 110th | 10-0, 80th | 18-0, 97th | 1-0, 62nd | 24-0, 109th | 18-0, 108th | 13-0, 90th |
| `held-bulwark` | 19-1, 101st | 20-0, 108th | 15-0, 106th | 20-0, 109th | 11-1, 94th | 22-2, 110th | 15-1, 100th | 23-0, 110th |
| `held-executioner` | 7-17, 4th | 11-10, 28th | 9-12, 51st | 9-15, 27th | 6-17, 6th | 9-11, 26th | 8-14, 36th | 17-6, 24th |
| `held-fugitive` | 2-21, 2nd | 8-15, 58th | 12-11, 29th | 9-10, 16th | 6-18, 5th | 4-19, 29th | 2-21, 17th | 15-8, 26th |
| `held-heavies` | 8-16, 13th | 23-1, 109th | 15-8, 89th | 8-12, 36th | 7-15, 9th | 22-0, 103rd | 19-5, 105th | 19-5, 64th |
| `held-lancers` | 9-13, 14th | 16-3, 94th | 17-6, 74th | 12-8, 66th | 9-13, 12th | 19-5, 92nd | 11-13, 64th | 22-1, 74th |
| `held-runners` | 8-15, 44th | 15-6, 95th | 20-4, 101st | 14-8, 64th | 16-7, 66th | 11-10, 98th | 11-13, 74th | 18-6, 98th |

And each band against the armies held back, which is how far breeding carried a run
against armies it had not met. A band is the champions of generation 1, of 2 to 3, of 4
to 7 and so on, each twice as long as the one before: 4, 8, 16, 24, 24 and 24 armies. A
cell is the pairings a band won and lost with the six, and after them how many in a
hundred of those with a winner it won:

| Breeding | Seeds | Band 1 | Band 2 | Band 3 | Band 4 | Band 5 | Band 6 |
|---|---|---|---|---|---|---|---|
| 1 | 1 to 4 | 1-19, 5 | 3-39, 7 | 14-69, 17 | 31-96, 24 | 43-91, 32 | 53-83, 39 |
| 2 | 1 to 4 | 20-4, 83 | 38-10, 79 | 69-21, 77 | 98-36, 73 | 104-33, 76 | 93-35, 73 |
| 3 | 1 to 4 | 15-9, 62 | 23-22, 51 | 64-24, 73 | 68-56, 55 | 71-56, 56 | 88-41, 68 |
| 4 | 1 to 4 | 4-13, 24 | 14-24, 37 | 27-54, 33 | 54-74, 42 | 74-59, 56 | 72-53, 58 |
| 1 | 5 to 8 | 6-14, 30 | 8-34, 19 | 16-70, 19 | 23-102, 18 | 36-90, 29 | 55-71, 44 |
| 2 | 5 to 8 | 20-4, 83 | 36-9, 80 | 69-25, 73 | 80-63, 56 | 92-49, 65 | 87-47, 65 |
| 3 | 5 to 8 | 12-7, 63 | 21-15, 58 | 39-30, 57 | 86-48, 64 | 71-55, 56 | 66-67, 50 |
| 4 | 5 to 8 | 9-12, 43 | 17-25, 40 | 34-48, 41 | 58-67, 46 | 75-51, 60 | 114-26, 81 |

What the tables say:

- **Bred as it was, the champions are short of plain play.** Under breeding 1 the
  `fort` is the best all-rounder of all 111 armies in both readings, and eight of the
  eleven armies written by hand stand in the first fourteen of both. Seven heavy
  hunters and three walls, written in a minute, did better than everything 63
  generations bred.
- **Fighting the bench is what changes it.** Under breedings 2, 3 and 4 the last band
  won more than it lost against the bench in all six readings, and against the armies
  held back in five of the six.
- **Begun from the whole bench, a reading is one family.** The `fort` wins three of
  its four pairings with the rest of the bench, which is more than any other of the
  five does, and no fresh army of a first generation did as well. So it is the first
  champion of all eight runs, and what is bred from it keeps its shape: four in five of
  the units that fight are hunters, and in 24 and 18 of the 24 armies the flag stands
  on a wall, or on a wall given a point of energy. The champions leave the bench far
  behind, 116-1 and 112-6, and that is what they began from and were bred against. Its
  ladder is the longest, four tiers and three, and the first of those is built in: its
  first band is the `fort` four times over, and every army after it was chosen for
  beating the bench the `fort` is in.
- **Begun from the whole bench, breeding loses ground against what it has not met.**
  The `fort` wins five of its six pairings with the armies held back, and it is the
  first band of every run: 20-4, which is 83 in a hundred. Sixty-three generations
  later the last band wins 73 in a hundred and 65. What was bred from the `fort` is
  better against the bench it fought and against the champions bred before it, and
  worse against the armies nothing had fought. So most of what the judging counts for
  breeding 2 is the army it began from, which was written by hand.
- **Begun from one army of the bench, a run is what that army makes of it.** The runs
  begun from `lances` and `glass` lost to the armies held back three times of four, and
  the runs begun from `fort`, `pikes` and `turrets` won three times of four. So the
  reading is decided by which armies its seeds give it, and that is the wrong thing
  for a seed to decide. On seed 2 `glass` did not win its first generation, and the
  run is breeding 4's run of that seed, file for file. On seeds 5 to 8 the last band
  of one run won every pairing with the last bands of the other three, so few threes
  of the last band go round: 35 of 1,610.
- **Begun from nothing, each run finds its own army.** On seeds 5 to 8 the four are
  lances that obey posts, hunters behind seventeen walls, hunters with the flag on a
  turret, and hunters and wardens with the flag on a warden or a wall. All four beat
  the armies held back, 114-26 between them, which is the most any reading won. On
  seeds 1 to 4 two of the four are lances that obey posts, as the campaign's are, a
  third is hunters with posts, and between them the four won 72-53.
- **And begun from nothing, breeding climbs.** Against the armies held back the bands
  of breeding 4 go from 24 in a hundred to 58, and from 43 to 81. The first readings
  climbed too, from 5 to 39 and from 30 to 44, and ended a little below where the
  fourth band of breeding 4 stands.
- **It is past plain play, and not far past.** Under breeding 4 the last band lost 36
  and 16 of its 120 pairings with the bench it had fought all along. The `fort` stands
  33rd and 27th of 111, and holds a fifth of the second reading's mix.
- **A flag that walks beats nearly everything bred.** The Fugitive, eleven lances with
  the flag on a runner that walks the back row, won more pairings than it lost against
  the last band of six of the eight readings, and lost by one in a seventh. Only
  breeding 4 on seeds 5 to 8 beat it clearly, 15-8.
- **The Bulwark beats next to nothing that was bred.** The one doctrine built to
  defend lost to the last band of every reading, 145-5 over the eight.

## What is kept

- **The bench in the round robin, and the Bench figure.** They measure and change
  nothing that is bred, and every reading has them.
- **Breeding 4.** `--breeding` was there to choose between the four while they were
  judged, and is taken out with the other three. `python matches/depth.py` is breeding
  4, and says so.
- **Its two readings are the kept readings.** They stand at `matches/depth/usual-1-2-3-4`
  and `matches/depth/usual-5-6-7-8`, in place of the first readings of the game. They
  are what `matches/RESULTS-DEPTH.md` is written from, and what a change to the rules
  is measured against.
- **The other six readings**, under `matches/depth/judged/`, as what this judging was
  counted on.

## What the judging does not say

- **It does not say that breeding 4's last band is the better of the two.** Each won
  one set of seeds from the other. Summed over both, against the armies held back,
  breeding 2 won 180 pairings and lost 82, and breeding 4 won 186 and lost 79.
- **It counted where a last band stood, and not how far breeding had carried it.** The
  rule was set down before it was known that a run begun from the whole bench begins
  as the `fort`, which beats five of the six armies held back by itself. By the table
  of bands above, breeding 2 ends below where it began on both sets of seeds, and
  breeding 4 ends far above. That is not what the rule asked, and it points the same
  way as the rule did.
- **The counters that decided it are close.** 14.6 in 100 against 12.4, where the two
  readings of breeding 2 alone have 8.6 and 16.3. What stands behind them is plainer
  than the figure: eight runs that all began as one army, against eight that each
  found their own.
- **A reading is four runs, and a run decides a great deal.** Over the 32 runs, a
  run's last band did anything from 8-25 to 32-3 against the armies held back, and
  under one breeding on one set of seeds from 12-20 to 26-7. Under breeding 4 the two
  sets differ by 69 pairings, won less lost, and under breeding 3 by 48. Two sets of
  seeds is few, and a change to the rules read on two will need a wide margin to be
  believed.
- **Tiers had no say.** Breeding 4 found one tier in each reading, where breeding 1
  found two and breeding 2 four and three. A meter that reads one tier has little room
  to show a ladder getting shorter. If the longer ladder is wanted more than the
  variety, breeding 2 is the one to take: its two readings are kept, and it is breeding
  4 with the bench standing among the new armies of a run's first generation.
- **It is one bench.** Five armies, one of which beats three of the other four.
  Another bench would breed other champions.
- **The armies held back have now been judged against.** No run has met them still, but
  a breeding was chosen by how its champions did against them. The next choice between
  two breedings wants armies that neither was chosen by.

## Taking it again

At commit `21f0f92`, where `--breeding` is:

```
python matches/depth.py --breeding 3 --seeds 5 6 7 8 --out /tmp/again
```

and so for each. The folder written is the folder kept, file for file, for as long as
the commit is that one. Since that commit there is one breeding, and
`python matches/depth.py` and `python matches/depth.py --seeds 5 6 7 8` give its two
readings again, for as long as the rules and the bench are what they were.
