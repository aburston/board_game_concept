# The readings sight is judged on

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

This folder keeps the readings of the depth meter that say whether sight is adopted. The
first part of this file was written before any of them was taken, so that what counts as
deeper was settled before there was a result to look at. The readings and what they found
are added below it as they are taken.

**Sight is not adopted, and the change is closed.** The rule was built to be read, at
commit `7e3611f`, and was taken out of the game again when the change was closed. What
that commit changed outside this change's own folder is kept here as
`sight-as-built.patch`: the rule in the domain, the command line and the served
interface, the meter that breeds units that see, and their tests. Taking one again,
below, says how a game with sight in it is made from it.

## How they are judged

The proposal says sight is adopted if the reading as proposed shows more tiers than no
sight, or a steeper climb between the same bands, with counters still at the top and
armies that see and armies that do not both in the mix. Here that is made countable. The
readings of today's game are the two that are kept, `matches/depth/usual-1-2-3-4` and
`matches/depth/usual-5-6-7-8`, and each reading of sight is set beside the one from the
same seeds.

| What is asked | How it is counted | Today, seeds 1-4 | Today, seeds 5-8 |
|---|---|---|---|
| More tiers | The tiers the reading finds | 1 | 1 |
| A steeper climb | Of the pairings between a later band and an earlier one that had a winner, the share the later band won | 66.7 in 100 | 68.4 in 100 |
| Counters still at the top | Of the threes of the last band with a winner in every pairing, the share that beat each other in a circle | 15.4 in 100 | 13.9 in 100 |
| Both in the mix | The share of the mix no army beats that is armies that see | none | none |

- **Deeper, on one set of seeds.** More tiers than today's reading of those seeds, or as
  many and a climb at least 5 points in 100 steeper.
- **More of a ladder.** Deeper on both sets of seeds. Deeper on one and no shallower on
  the other - as many tiers, and a climb no more than 5 points lower - settles nothing,
  and both rules are then read from a third set of seeds, 9 to 12. Anything else is no
  more of a ladder.
- **Counters still at the top.** At least half of today's share, on each set of seeds.
- **Both in the mix.** Armies that see hold between 10 and 90 parts in 100 of the mix, on
  each set of seeds. Where they hold less than 10 on both, sight is too dear and is read
  again at half the price. Where they hold more than 90 on both, it is too cheap and is
  read again at double.
- **Bred well enough to say.** A reading whose champions are short of plain play, or
  whose last band loses more pairings than it wins against the last band of today's
  reading from the same seeds, has bred weaker armies and says nothing of depth. It is
  taken again at the long size, with today's game beside it, before it is judged.

Two more things are asked that the proposal does not ask. They are what the health cap
was held to, and a rule that broke either would not be one to adopt whatever its ladder:
the seat changes fewer than 1 pairing in 100, and at least 4 fights in 5 have a winner.

## What is read

| Rule | What it is | What it is for |
|---|---|---|
| Sight as proposed | A type buys sight of 1 to 3 steps for 4, 12 or 24 points, and one that sees, strikes and thinks is never moved | The one that is adopted or not |
| Sight any type may buy | The same prices, and a type that sees, strikes and thinks moves as it is ordered | It says what the swap costs or buys |
| Two steps for every unit | Every unit sees two steps, for nothing, and no type buys sight | It says what making sight a capability costs or buys |

Each is read at the usual size from seeds 1 to 4 and from seeds 5 to 8, with the bench,
the armies held back and the breeding that today's readings were taken with.

Breeding is a weak player, and the stock doctrines it starts from have no card that asks
what the army knows. So six armies written by hand are entered in the readings of sight
as proposed as well: three that were written to use sight, each beside a twin that sees
nothing and spends what the sight cost on more of what it has. They are under
`../armies`, and were written before any reading was taken and not changed after.

| Army | What it is |
|---|---|
| `alarm-sees` | What Command teaches, with a keep that sees: lances sent at the flag, spears that guard the keep, and a keep that sees three steps and calls the spears out to meet what comes within three squares of it |
| `alarm-blind` | The same army with a keep that sees nothing. Nothing it has costs the 29 points it leaves |
| `pickets-sees` | Cheap soldiers that walk at the enemy flag and turn on an enemy known within three squares, with two watch posts on the front row that see three steps |
| `pickets-blind` | The same soldiers with no watch posts, and two more of them and a wall |
| `outriders-sees` | Hunters that go at the nearest enemy their army knows within six squares, and at the flag when none is known, with two scouts that see two steps and walk ahead |
| `outriders-blind` | The same pack with scouts that see nothing, and a ninth hunter |

The two plainer rules are not branches of the game. Each is the commit the readings of
sight as proposed were taken at, with one of the two scripts under `patches` run on a
checkout of it: `any.py` takes out the sentry's dropped order, and `free.py` has every
unit see two steps and no type buy sight. Neither is merged anywhere.

## What is kept

What the readings found, and what is made of it, is in `matches/RESULTS-SIGHT.md`.

A folder with a reading in it is what the depth meter wrote: `reading.yaml`, every army of
the round robin under `armies`, and every fight of it in `results.csv`. Where only a
`reading.yaml` is kept, the armies are those of the reading it was fought from.

| Folder or file | What it is |
|---|---|
| `as-proposed/usual-1-2-3-4`, `as-proposed/usual-5-6-7-8`, `as-proposed/usual-9-10-11-12` | Sight as proposed, the usual size from seeds 1 to 4, from seeds 5 to 8 and from seeds 9 to 12, at commit `7e3611f` |
| `today/usual-9-10-11-12` | Today's game from seeds 9 to 12, at commit `bc8aa06`, the last before sight. The judging asks for both rules from a third set of seeds, and `matches/depth` keeps today's game from the first two only |
| `as-proposed/usual-1-2-3-4-with-6-entered`, `as-proposed/usual-5-6-7-8-with-6-entered` | The same again with the six armies under `../armies` entered. Neither was bred a second time: a fight the first had fought was given the result it had there |
| `blindfolded/usual-1-2-3-4`, `blindfolded/usual-5-6-7-8`, `blindfolded/usual-9-10-11-12` | The round robin of each reading as proposed, fought again by the same armies with nobody seeing. Only the `reading.yaml` is kept |
| `blindfolded/worth-usual-1-2-3-4.txt`, `blindfolded/worth-usual-5-6-7-8.txt`, `blindfolded/worth-usual-9-10-11-12.txt` | Every champion that sees, fought again blindfolded against every other army of its round robin: its record seeing, its record blindfolded, and how many of its fights ended otherwise |
| `blindfolded/worth-usual-1-2-3-4-with-6-entered.txt`, `blindfolded/worth-usual-5-6-7-8-with-6-entered.txt` | The same for the three armies written by hand that see, and for the last band, in the round robin of 117 |
| `free/usual-1-2-3-4` | Two steps for every unit, for nothing: the usual size from seeds 1 to 4, at commit `7e3611f` with `patches/free.py` run on it |
| `free/usual-1-2-3-4-with-nobody-seeing` | The round robin of that reading fought again by the same armies at commit `7e3611f`, where none of them sees. Only the `reading.yaml` is kept |
| `free/todays-armies-1-2-3-4`, `free/todays-armies-5-6-7-8` | The round robins of today's two kept readings, `matches/depth/usual-1-2-3-4` and `matches/depth/usual-5-6-7-8`, fought again by the same armies with every unit seeing two steps for nothing. Only the `reading.yaml` is kept |
| `any/usual-1-2-3-4`, `any/usual-5-6-7-8` | Sight any type may buy, with nothing given up: the usual size from seeds 1 to 4 and from seeds 5 to 8, at commit `7e3611f` with `patches/any.py` run on it |
| `any/usual-1-2-3-4-with-nobody-seeing`, `any/usual-5-6-7-8-with-nobody-seeing` | The round robin of each of those readings fought again by the same armies with both seats blindfolded. Only the `reading.yaml` is kept |
| `any/worth-usual-1-2-3-4.txt`, `any/worth-usual-5-6-7-8.txt` | Every champion of each of those readings that sees, fought again blindfolded against every other army of its round robin |
| `any/as-proposed-armies-1-2-3-4` | The round robin of `as-proposed/usual-1-2-3-4` fought again by the same armies without the swap. Only the `reading.yaml` is kept, and it is the reading's own: no fight ended otherwise |
| `any/as-proposed-armies-5-6-7-8.txt` | The same for `as-proposed/usual-5-6-7-8`. Two of its armies cannot be fielded without the swap, so it is the other 109, and what is kept is how many of their fights ended otherwise |
| `placebo/usual-1-2-3-4`, `placebo/usual-5-6-7-8` | A sight that does nothing: sight as proposed bred from seeds 1 to 4 and from seeds 5 to 8 with both seats blindfolded from the first fight to the last, at commit `7e3611f` with `patches/blindfold.py` run on it and `BLINDFOLD=12`. A type buys sight at the same prices and nobody ever sees |
| `placebo/usual-1-2-3-4-with-sight-working`, `placebo/usual-5-6-7-8-with-sight-working` | The round robin of each of those readings fought again by the same armies at commit `7e3611f`, where what they bought works. Only the `reading.yaml` is kept |
| `guards/armies` | Nine armies written after the readings, to ask whether a program can use a sighting where cards cannot: a keep, five lances, walls, and three guards whose program in C goes to stand where the enemy nearest them will step, or stands where it began. They differ in how far the keep sees and in how many walls the points left buy |
| `guards/usual-1-2-3-4-with-6-entered.txt`, `guards/usual-5-6-7-8-with-6-entered.txt` | Each of the nine against the 117 armies of a round robin in both seats, and those that see again blindfolded |

| `sight-as-built.patch` | Sight as it was built and read: what commit `7e3611f` changed in the game, its meter and its tests. On a checkout of `bc8aa06`, the commit before it, it makes the game every reading here names |

## Taking one again

No game with sight is on any branch that is kept. One is made from the commit before
sight was built, with the patch on it:

    git worktree add ../sight bc8aa06
    git -C ../sight apply "$PWD/openspec/changes/archive/2027-01-01-let-units-see/readings/sight-as-built.patch"

That checkout is what a `reading.yaml` here calls commit `7e3611f`. A reading as
proposed is `python matches/depth.py` run in it. For a plainer rule or a blindfold, a
script under `patches` is run on a copy of it first, and each script under `tools`
takes the checkout it is to fight in as its first argument.

## What made them

| File | What it does |
|---|---|
| `patches/any.py`, `patches/free.py` | Make a checkout of commit `7e3611f` into the game under one of the two plainer rules |
| `patches/blindfold.py` | Makes a checkout one in which a seat can be blindfolded: with `BLINDFOLD` set to a player's number, or to `12` for both, that player's units see nothing and are otherwise what they were. It is no rule anybody proposes |
| `tools/trial.py` | Takes a reading with a checkout's own meter and keeps every fight, so that a reading can be taken again with armies entered without breeding its champions a second time |
| `tools/robin.py` | Fights the round robin of a kept reading again in another checkout, and writes what the meter says of it: the same armies under another rule |
| `tools/worth.py` | Fights each army of a reading that sees against every other army of it again, blindfolded, and sets its two records side by side |
| `tools/cross.py` | Fights the last band of one reading against the last band of another |
| `tools/extra.py` | Fights armies that were in no reading against every army of one, and those that see again blindfolded |
| `tools/accepted.py` | Fights the round robin of a reading again in a checkout that refuses some of its armies, by the armies it accepts, and says how many fights ended otherwise |
| `tools/same.py` | Sets two round robins of the same armies side by side: how many fights ended otherwise, how many with another winner, and how far each record moved. It fights nothing, and it wants the `results.csv` of both, so a round robin of which only the `reading.yaml` is kept is fought again with `tools/robin.py` first |
| `tools/lines.py` | Sets two readings bred from the same seeds side by side, run by run: how many champions are the same army in both, and the first generation kept at which they differ. It fights nothing |

None of them is part of the game, and none is run by its tests. Each says at its top how
it is run.
