# The readings sight is judged on

This folder keeps the readings of the depth meter that say whether sight is adopted. The
first part of this file was written before any of them was taken, so that what counts as
deeper was settled before there was a result to look at. The readings and what they found
are added below it as they are taken.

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

Each folder is what the depth meter wrote: `reading.yaml`, every army of the round robin
under `armies`, and every fight of it in `results.csv`.

| Folder | What it is |
|---|---|
| `as-proposed/usual-1-2-3-4` | Sight as proposed, the usual size from seeds 1 to 4, at commit `7e3611f` |
| `as-proposed/usual-1-2-3-4-with-6-entered` | The same again with the six armies under `../armies` entered. It was not bred a second time: a fight the first had fought was given the result it had there |
| `blindfolded/usual-1-2-3-4` | The round robin of the first fought again by the same armies with nobody seeing, which is what `patches/blindfold.py` is for. Only its `reading.yaml` is kept: its armies are the first's |
