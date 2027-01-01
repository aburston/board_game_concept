# Proposal

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

## Why

A reading of the depth meter is a reading of the armies it bred, and they are weak
players. Five plain armies were written by hand, each one idea a person tries first: the
campaign's Lances and Post, ten soldiers of attack 10, sixteen cheap ones, seven heavy
hunters with the flag walled into a corner, and a line of turrets. In the first kept
reading the champions of the last band won 38 of their 120 pairings with those five and
lost 64. In the second they won 7 and lost 83. The seven hunters did better than every
one of the hundred champions in both.

So Tiers counts rungs that end below what a person fields in an afternoon, and a rule
can be commended or refused on a ladder nobody would climb. The first rule read by the
meter, `raise-the-health-cap`, held three of its four bars on such a ladder and fails
on a better one. The same readings ranked the campaign's Lances first, when armies that
beat them 99 times in 100 can be bred.

A reading does not say any of this. Nothing in it stands for plain play.

## What Changes

- **A bench is kept**: a short list of armies written by hand, as files under
  `matches/bench/`. Each is plain, made of cards, within the budget, and one the game
  accepts. The five above are those files.
- **Every reading fights the bench in its round robin.** A bench army is listed with its
  record and its place among the champions. Like an army entered, it is in no band and
  counts toward no tier.
- **A reading gives a new figure, Bench**: the pairings its last band won and lost
  against the bench, and against the armies held back. Where it lost more than it won of
  either, the reading says at its head that its champions are short of plain play.
- **Breeding fights the bench, and no run begins from it.** In every generation each new
  army fights the bench armies as well as champions of its own run, and the one that
  does best over all of them becomes the next champion. The new armies of a run's first
  generation are all fresh.
- **The doctrines the game ships fight the round robin too, and no run meets them.**
  They are the armies held back: each is listed, and the reading gives how its last band
  did against them beside how it did against the bench.
- **That is breeding 4.** A reading taken with it is not set beside one taken with
  breeding 1, so the two kept readings are taken again and written up again. This
  change was proposed with a run begun from the whole bench, which is breeding 2. The
  judging kept another beginning, and what it found is below.
- **A reading says which bench it was taken with**, as it says its seeds. The bench
  decides a reading as they do.

### How it is judged

The bench in the round robin, and the Bench figure, measure and change nothing that is
bred. They are kept as they are.

Breeding against the bench is kept only if it breeds better players, and that is read
from armies no run has met: the six doctrines the game ships, whose programs are in C
and were written before the meter was. They are fought against the last band of a
reading bred with the bench and of one bred without, on the same seeds.

| The last band bred with the bench | Then |
|---|---|
| Wins more of its pairings with the doctrines and loses fewer, on both sets of seeds | Breeding fights the bench |
| Does so on one set and not the other | A third set of seeds is read, and it is kept if it does so there |
| Does no better | The bench is fought in the round robin only, breeding stays breeding 1, and the kept readings are taken again only to add the bench to their round robin |

Three ways of beginning a run are read the same way before one is kept: from the whole
bench; from one bench army, a different one for each run; and from nothing, as now. The
first and the last were tried, below, on one set of seeds. The one kept is the one whose
last band does best against the doctrines, and of two that do as well, the one with more
Counters in its last band.

### What was tried

These are the trials the change was proposed on, before anything was built. The judging
that followed read each way on a second set of seeds as well, and is given after them.

Two trials were read against the first kept reading, on its seeds and under today's
rules. In both, every new army fought the five bench armies as well as its run's
champions. In the first the bench also stood among the first armies of every run. In
the second no run began from it. Each fought 110,252 fights where the kept reading
fought 69,932. The first took 40 minutes on four cores with other work beside it; a kept
reading takes 35 to 40.

| | Kept, breeding 1 | Fought the bench, and begun from it | Fought the bench only |
|---|---|---|---|
| The last band against the six doctrines, of 144 pairings | won 53, lost 83 | won 93, lost 35 | won 72, lost 53 |
| The last band against the bench, of 120 pairings | won 38, lost 64 | won 116, lost 1 | won 67, lost 36 |
| Tiers, of 5 | 2 | 4 | 1 |
| Decided: fights with a winner, of 9,900 | 9,220 | 9,492 | 8,559 |
| Fair: pairings the seat changed, of 4,950 | 27 | 41 | 18 |
| Counters in the last band, in 100 | 16.3 | 8.6 | 15.4 |
| Armies of the last band with the flag on a wall, of 24 | 8 | 21 | 0 |
| Walls in an army of the last band, on average | 5.4 | 10.6 | 1.9 |

- **Begun from the bench, it breeds far better players.** Against armies no run had met,
  its last band turned 53 pairings won and 83 lost into 93 won and 35 lost. The Heavies,
  which had won 78 pairings of 100 against the kept champions, won 3.
- **Its ladder is twice as long, and starts higher.** Every band up to the fifth won two
  for one against the band before it in runs it had never met, where two bands had. And
  its first band is `fort`, which did better than every champion of the kept reading.
- **What it bred defends.** Its armies wall their flag in and keep ten walls where five
  were kept. Of the kept readings the write-up says that nothing bred defends.
- **A flag that walks still beats it.** The Fugitive won 15 pairings and lost 8 against
  its last band. Nothing else held back or on the bench won more there than it lost.
- **Every run became one family.** `fort` won the first generation of all four runs,
  and 21 of the 24 armies of the last band field hunters of attack 10 and health 10
  behind walls. Counters fell by half. That is not the beginning alone: under the
  health cap, read the same way, the last band had 14.4 counters in 100 and 3 of its 24
  armies walled the flag.
- **Fighting the bench without beginning from it helps less.** Its last band did better
  against the doctrines than the kept one and worse than the first trial's, and still
  lost 36 of its 120 pairings with the bench it had fought all along. It found one
  tier. Sixteen of its last 24 armies have lances that obey a post, as the campaign's
  do, and none walls its flag.
- **It changed a verdict.** `raise-the-health-cap`, read without a bench, held three of
  its four bars. Bred against the bench and begun from it, a third of its fights had no
  winner, and it fails.
- **It found a gap in a rule.** The first army to beat `fort` in one run was `fort` with
  a point of energy on its walls. A player left with nothing but walls is out, and a
  wall is a type with no energy. A unit with no attack and no compute but one energy can
  do no more than a wall and is not one, so its army stays in when its fighters are
  gone. Whether that is wanted is a question for the rules and not for the meter.

### What the judging found

Each way was read on seeds 1 to 4 and on seeds 5 to 8, at one commit, and the eight
readings are set side by side in `matches/RESULTS-BENCH.md`. The last band against the
six doctrines, of 144 pairings:

| Breeding | A new army fights the bench | A run begins from | Seeds 1 to 4 | Seeds 5 to 8 | Counters in the last band, both sets, in 100 | Tiers, of 5 |
|---|---|---|---|---|---|---|
| 1 | No | Nothing | won 53, lost 83 | won 55, lost 71 | 13.1 | 2 and 2 |
| 2 | Yes | The whole bench | won 93, lost 35 | won 87, lost 47 | 12.4 | 4 and 3 |
| 3 | Yes | One bench army | won 88, lost 41 | won 66, lost 67 | 8.4 | 1 and 1 |
| 4 | Yes | Nothing | won 72, lost 53 | won 114, lost 26 | 14.6 | 1 and 1 |

- **Breeding fights the bench.** Each of the three ways that fight it won more of those
  pairings and lost fewer than breeding 1, on both sets of seeds. That is the first row
  of the table under "How it is judged", and no third set of seeds was read.
- **A run begins from nothing: breeding 4.** On seeds 1 to 4 a run begun from the whole
  bench did best, as the trials had said. On seeds 5 to 8 a run begun from nothing did
  best by as much. Neither does better than the other on both sets, so the one kept is
  the one with more Counters in its last band: 14.6 in 100 against 12.4.
- **One bench army is no beginning.** A run begun from `lances` or `glass` lost to the
  doctrines three times of four. Breeding 2 did better than breeding 3 on both sets.
- **What is given up for it.** A run begun from nothing found one tier in each reading,
  where one begun from the whole bench found four and three. Its fights had a winner 86
  and 85 times in 100, where those had 96 and 93. Its two readings took 91 and 55
  minutes, where those took 42 and 38.
- **The margin is narrow.** Summed over both sets the two beginnings are level against
  the doctrines: 186 pairings won and 79 lost, and 180 and 82. The counters that decide
  between them differ by less than breeding 2's own two readings do, which had 8.6 and
  16.3 in 100. The rule was set down before a reading was taken and is followed as
  written. Both readings of breeding 2 stay under `matches/depth/judged/`.
- **What the rule did not count points the same way.** A run begun from the whole bench
  begins as the `fort`, which beats five of the six doctrines by itself: its first
  champions won 83 in 100 of their pairings with them. Its last band won 73 and 65. So
  sixty-three generations bred from the `fort` did worse against armies no run had met
  than the `fort` does. Begun from nothing, the first champions won 24 and 43 in 100
  and the last band 58 and 81.

### Choices made

- **Plain armies, and not the best that can be written.** A bench is a floor: what
  anybody fields first. An army tuned against the champions would be a ceiling that moves
  with every reading.
- **Cards, as the armies bred are.** The doctrines are in C, and are worth more as
  judges that no run has met.
- **Five.** Each bench army costs every new army two more fights a generation. Five
  between them lose to each other: every one loses both fights of a pairing to at least
  one other.
- **A run begins from nothing, by the rule set down for it.** The change was proposed
  with a run begun from the whole bench: of the two ways tried on seeds 1 to 4 it bred
  the better players by a wide margin. Its cost was one family where there may be
  several, which is why other beginnings were read before one was kept, and why Counters
  in the last band decide between two that do as well. On two sets of seeds they did
  decide it.
- **A rule is read with one bench, before and after.** An army that only the new rule
  allows is entered beside it, and joins the bench once the rule is adopted. Changing
  the bench is a new breeding, as changing anything else about breeding is.

### Other ways considered

| Way | Why not |
|---|---|
| Enter the bench and leave breeding alone | It says where plain play stands and makes no champion better. It is what is kept if breeding against the bench fails its judging |
| The long size, 255 generations for 63 | Every run was still climbing at 63, so it would help, at four times the hour, and it would still not say where plain play stands |
| The six doctrines as the bench | They are the only armies written before the meter was, and so the only judges nobody could have tuned. Their fights also run a program in C for every unit |
| Let the runs share their best armies | Runs that never meet are what Tiers is counted against |

### Not included

- Any rule of the game, level or card.
- New kinds of army for breeding to make, or new sizes of reading.
- A bench in C.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `depth-meter`: a bench of hand-written armies is kept and is part of what a reading is
  taken under; new armies fight it in breeding, and no run begins from it; it and the
  doctrines the game ships fight the round robin and are listed; the reading gives how
  its last band stands against both

## Impact

- `matches/bench/`: the bench, five files. `matches/depth.py`: who a new army fights,
  the round robin, the Bench figure, what a reading prints and writes, and the breeding
  number.
- A usual reading fights 112,562 fights where it fought 69,932. The two kept took 91
  and 55 minutes on four cores, with other work beside them at times, where a reading
  took 35 to 40: their fights last half as long again.
- The judging was eight usual readings, a little over seven hours on four cores. Those
  of the breedings not kept stay under `matches/depth/judged/`, and all eight are set
  side by side in a new `matches/RESULTS-BENCH.md`.
- `matches/depth/usual-1-2-3-4` and `usual-5-6-7-8` are taken again, and
  `matches/RESULTS-DEPTH.md` is written again from them.
- `tests/test_depth_meter.py`: the breeding number, the bench on the made-up games, and
  the kept readings. `README.md`, `SPEC_COVERAGE.md` and `MODULE_DESCRIPTION.md` where
  they describe the meter and what its readings found.
- Nothing under `src/` changes, and no reading of the game changes a file of it.
- `raise-the-health-cap` depends on this: it is judged against the readings this keeps.
