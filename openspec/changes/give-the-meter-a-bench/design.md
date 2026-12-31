# Design

## Context

The meter is one file, `matches/depth.py`, in two parts.

The first is the league: `breed`, `read`, the round robin and `figures`. It knows three
things of a game - a fresh army, a changed copy of one, and the result of a fight - and
nothing else. `tests/made_up_games.py` holds four games that are those three things, and
the league is proven on them before it is trusted with the game.

The second is the game: `Cards` makes and changes armies of cards, `take` takes a
reading of them, and `summary`, `report` and `write` say what the reading was.

How a run is bred today, which is what `BREEDING = 1` names:

- At the usual size a generation has 16 new armies: 12 changed copies of the run's last
  four champions and 4 fresh ones.
- Each fights up to eight champions of its own run, the newest three and five spread over
  the older, once from either seat.
- The one with the most fights won less fights lost is the next champion. Of two level,
  the one that did better against the newest champion, and then the one made first.
- The first generation has no champion to fight, and fights one fresh army that is never
  a champion.

A usual round robin is a hundred champions, 25 a run from six bands, and any army given
with `--enter`. An army entered is in no band and counts toward no tier or counter. It is
counted in Fair, Decided, the best all-rounder and the mix.

What shapes this design:

- The league goes on knowing nothing of the game, so a bench reaches it as armies.
- The proofs on the made-up games are what the figures are trusted by. They hold as they
  are wherever there is no bench.
- A usual reading takes 35 to 40 minutes on four cores, so judging is counted in hours.
- A reading can be had again from its commit, its seeds and its size. That stays so for
  every reading that is judged.
- Nothing under `src/` changes.

### What the trials were

The trials of the proposal were a patch of nine lines to `breed`, with the bench read
from a folder named in the environment. It did two things. It put the bench armies ahead
of the champions each new army fights. And, in one trial, it made the bench armies the
first of the new armies of generation 1. How the last band stood against the bench and
the doctrines was worked out afterwards, by entering them.

This design builds that patch, with the round robin and the figure done by the meter. So
there are figures on seeds 1 to 4 for a build to be checked against:

| On seeds 1, 2, 3, 4 | The last band against the bench, of 120 | Against the six doctrines, of 144 | Tiers, of 5 |
|---|---|---|---|
| Bred as now | won 38, lost 64 | won 53, lost 83 | 2 |
| Fought the bench, begun from the whole of it | won 116, lost 1 | won 93, lost 35 | 4 |
| Fought the bench, begun from nothing | won 67, lost 36 | won 72, lost 53 | 1 |

On seeds 5 to 8, bred as now, the last band won 7 and lost 83 against the bench.

A fight with a doctrine in it runs programs in C and takes about as long as a fight of
cards. A small reading fights 126 fights in 5 seconds here. With the bench in breeding,
and the bench and the six doctrines in the round robin, it fights 728 in 13.

## Goals / Non-Goals

**Goals:**

- The league takes a bench and armies held back as it takes an army entered: each a
  name and an army.
- Where there is no bench, a run is bred fight for fight as breeding 1 breeds it.
- A build can be checked against the trials on the first set of seeds.
- Every reading that is judged names a commit and a breeding it can be had again from.
- One bench for every reading of a breeding.

**Non-Goals:**

- An option to take a reading with another bench, or with none.
- A bench for each budget.
- A faster reading.
- Any change to how Fair, Decided, the best all-rounder and the mix are counted.
- The gap in the wall rule that a trial found. It is a question for the rules.

## Decisions

### It is built in two steps, and only the second is judged

Step one puts the bench and the armies held back in the round robin and adds the Bench
figure. Nothing that is bred changes. Step two has every new army fight the bench.

The proposal keeps step one whatever the readings say. Its readings are also the "bred
without the bench" side of the judging, and what is kept if step two fails.

### The league is given the bench, and the command finds it

`read` takes three lists beside its seeds: armies entered, the bench and the armies held
back, each a name and an army. It does not know where any came from. A made-up game is
given a bench the same way, so what the league does with one is proven where the answer
is known.

`take` finds them for the game:

- **The bench**: every file under `matches/bench/`, in the order of its name, read by
  `load_army`.
- **The armies held back**: every doctrine under the game's `campaign/doctrines/` that
  has units of its own. Six do today. The other four field the stock army and are not
  written as armies.

Each is asked of the game at the budget of the reading. One it refuses takes no part,
and the reading is still taken. That is not how `--enter` works, where a refusal stops
the reading: an army entered is one a person asked for, and the bench is not.

| Way | Why or why not |
|---|---|
| The league reads the files itself | It would know the game, and a made-up game could have no bench |
| A `--bench` option naming another folder | Two readings of one breeding could then differ by their bench. A rule is read with one bench before and after |
| The doctrines named in a list in `depth.py` | The spec says the doctrines the game ships. A list would go on holding six when the game ships seven |
| A bench army that does not fit the budget stops the reading | `--budget 100` would take no reading at all. A test holds every bench file to the default budget, which is where it is plain play |

### An entry says what it is there as

An entry of the round robin carries one of four words: a champion, a bench army, an army
held back, or an army entered. Today it is told apart by having no run. The figures need
to tell the bench from the armies held back, and both from an army entered.

Each goes by a name that says the same, since `results.csv` and the folder of armies hold
names and nothing else:

| What it is | Its name |
|---|---|
| A champion | `r3g57`, as now |
| A bench army | `bench-` and its file's name: `bench-fort` |
| An army held back | `held-` and its file's name: `held-fugitive` |
| An army entered | Its file's name, or `entered-` and that name where it would be one of the three above |

The last row is today's rule for a file named as a champion is, made to cover the two
new kinds. The bench's `lances` and the doctrine `lancers` are one letter apart, which
is the other reason for the first word.

### A new army fights the bench first, then its champions

The armies a new army fights are the bench, in order, and after them what it fights
today. Its score is counted over all of them.

- The newest champion is still the last army fought, so the rule for two that are level
  is unchanged.
- The first generation still fights its one fresh army, after the bench. With an empty
  bench the list is today's list, and that is what keeps the made-up proofs as they are.
- It costs two fights for each bench army, for each new army, in each generation: 40,320
  more in a usual reading of five bench armies.

| Way | Why not |
|---|---|
| The bench counted for less than a champion | It is not what was tried, and how much less is one more number to choose |
| A new army must first beat the bench to be a champion | No army of generation 1 would be one. The trials counted the bench in the score and bred armies that beat it |
| The bench in place of the old champions | Old champions are what stops a run forgetting what it once beat |

### A run begins from the whole bench, and two other beginnings are read

All three fight the bench in every generation. They differ in the new armies of
generation 1.

| Begun from | The new armies of generation 1 |
|---|---|
| The whole bench | The bench armies, in order, then fresh ones |
| One bench army | One bench army, then fresh ones |
| Nothing | Fresh ones, as now |

The one bench army is chosen by the run's seed: the army numbered one less than the
seed, counted round the bench. Seeds 1 to 4 begin from `fort`, `glass`, `lances` and
`pikes`, and seeds 5 to 8 from `turrets`, `fort`, `glass` and `lances`. It is not chosen
by the run's place in the reading, because a run is decided by its own seed: bred beside
another run or without it, its champions are the same.

The whole bench must fit in a generation. The small size has six new armies, and a test
holds the bench to no more.

### Each way of breeding has a number while it is judged

| Breeding | A new army fights the bench | A run begins from |
|---|---|---|
| 1 | No | Nothing |
| 2 | Yes | The whole bench |
| 3 | Yes | One bench army |
| 4 | Yes | Nothing |

While it is judged, the command takes `--breeding` with one of the four, and 2 where
nothing is said. A reading says its number, as it does now. Once one is kept, the option
and the other three come out, `BREEDING` is the number kept, and the note beside it says
what each number was.

All four are in one commit, so every judged reading names the same commit and its own
breeding, and each can be taken again if a machine stops half way.

| Way | Why not |
|---|---|
| A commit for each, and each put back after its readings | The tests would be changed three times over, and a reading that failed could not be taken again without going back |
| Branches that are not merged | The readings would name commits that are on no branch that is kept |
| A setting in the environment, as the trials had | A reading would not say how it was bred |

### How "does better" is counted

Both questions are asked of the last band's pairings with the armies held back, and
never of the bench: every run has fought the bench.

**Which beginning.** One beginning does better than another when its last band's
pairings won less pairings lost is the greater on both sets of seeds. The beginning kept
is the one that does better than both others. Where there is none, the one kept is, of
those no other does better than, the one with more circular threes in a hundred in its
last band, both sets counted together.

**Whether breeding fights the bench at all.** This is the table of the proposal, asked
of the beginning kept against breeding 1. On a set of seeds it does so when its last
band wins more of those pairings and loses fewer. On both sets, it is kept. On neither,
it is not. On one, both are read on seeds 9, 10, 11 and 12, and it is kept if it does so
there.

The eight readings fight about 820,000 fights: seven or eight hours on four cores, taken
one after another. Breeding 2 on seeds 1 to 4 is taken first, because the trial says
what it must read.

### The Bench figure is of the last band, in pairings

For each bench army and each army held back, the pairings the champions of the last band
won and lost with it. Then the two sums. The champions are short of plain play when
either sum has more lost than won.

It is printed after Mix. From the trial begun from the bench, it would read:

```
Bench     the last band won 116 and lost 1 of its 120 pairings with the bench,
          and won 93 and lost 35 of its 144 with the armies held back
            bench-fort         won 24 and lost  0 of 24
            bench-glass        won 22 and lost  0 of 24
            bench-lances       won 24 and lost  0 of 24
            bench-pikes        won 22 and lost  1 of 24
            bench-turrets      won 24 and lost  0 of 24
            held-bulwark       won 20 and lost  0 of 24
            held-executioner   won 11 and lost 10 of 24
            held-fugitive      won  8 and lost 15 of 24
            held-heavies       won 23 and lost  1 of 24
            held-lancers       won 16 and lost  3 of 24
            held-runners       won 15 and lost  6 of 24
```

Each line goes on to give that army's own record in the round robin and its place, as an
army entered is listed today. The head of a reading names the bench and the armies held
back on two lines after the breeding, and has one line more when the champions are
short. `reading.yaml` gains one key, `bench`: the names of both lists, the two sums,
whether the champions are short, and each army's line.

With no bench army and no army held back, the figure says that there was nothing to set
the last band against.

### The bench is counted as an army entered is

Fair, Decided, the best all-rounder and the mix count every army of the round robin.
Tiers and Counters count champions. That is today's rule for an army entered, and it is
left alone.

- A usual round robin is 111 armies: 6,105 pairings and 12,210 fights, where it was
  4,950 and 9,900.
- The best all-rounder can be an army nobody bred. In the first kept reading it would
  have been one: the Fugitive and the bench's seven hunters each did better than all
  hundred champions.
- The mix can hold such an army, and then it is an answer about the game and not only
  about what was bred.

| Way | Why not |
|---|---|
| Fair and Decided of the champions alone | An army entered would be counted one way and a bench army another. `results.csv` holds every fight for whoever wants the count |
| The best and the mix of the champions alone | "Is there one army that wins everything" would be answered without the strongest armies in the room |

### What is kept, and where

| What | Where |
|---|---|
| The bench | `matches/bench/`, the five files moved from this change |
| Every judged reading | `matches/depth/judged/breeding-<number>-usual-<seeds>/`, which `.gitignore` is told to keep |
| The two readings of the breeding kept | Moved to `matches/depth/usual-1-2-3-4/` and `usual-5-6-7-8/`, in place of the two there now |
| The judging, side by side | `matches/RESULTS-BENCH.md` |
| What the game reads as | `matches/RESULTS-DEPTH.md`, written again from the two kept |

A kept reading holds every army of its round robin as a file, so it holds its bench and
its armies held back as they were fought. The test that holds a write-up to today's
rules also holds it to today's bench and today's doctrines: where a kept file and
today's differ, the write-up must say so at its head.

### The made-up proofs are left alone, and the bench is proven beside them

No test of the league on a made-up game is changed, since none gives a bench. New ones
give one:

- Where the higher number wins, a bench of one army is the first champion of every run,
  and every later champion beats it.
- An army held back that is higher than any bred is fought by no run, beats the whole
  last band, and the reading says the champions are short.
- With the bench and the armies held back taken out of a round robin, Tiers and Counters
  are what they were.
- The sums of the figure are worked by hand for the scenarios of the spec.

## Risks / Trade-offs

- **[Judging takes seven or eight hours of readings]** → Each is one command of under
  an hour, run in the background and one at a time. The first is checked against the
  trial before the rest are spent.
- **[Every run becomes one family]** → It did in the trial begun from the whole bench.
  That is why a run begun from one bench army is read, and why Counters in the last band
  decide between two beginnings that do as well.
- **[The first band of every run is the same army]** → `fort` won the first generation
  of all four runs. Four champions and one bench army of a round robin are then one
  army. Tiers still counts band 2 against it, and the write-up says so.
- **[Champions learn five armies and nothing else]** → The armies held back are there to
  show it. No run meets them, and the figure gives them beside the bench.
- **[The armies held back have now been judged against]** → No run has met them, and
  this change reads them once. A later change to breeding that is tried on them again
  and again would wear them out, and should bring an army of its own that nothing has
  met.
- **[A rule change makes a bench army one the game refuses]** → A test holds every bench
  file to the default budget, so it fails with the rule and not a reading later.
- **[Fair and Decided now count armies that stand still]** → `bench-turrets` and
  `held-bulwark` never come. Each figure is given with its counts, and the same eleven
  are in every reading.
- **[A usual reading is 112,562 fights where it was 69,932]** → The trial of 110,252
  took about as long as a kept reading.
- **[`--breeding` is left in]** → A task takes it out and checks that the command no
  longer names it.
- **[Another change touches this spec]** → `let-units-see` adds a requirement and
  modifies none. `raise-the-health-cap` waits for the readings this keeps.

## Migration Plan

- The two kept readings are replaced, and `matches/RESULTS-DEPTH.md` is written again
  from the new ones. It says what the first readings said that these do not. The first
  readings stay in the history of the repository at the commit they name.
- A small reading of the breeding kept is taken before the option comes out and again
  after, and the two must be the same but for the commit.
- If step two is not kept, `breed` is as it is today and `BREEDING` stays 1. The spec
  delta loses its change to how armies are bred, and the proposal says which row of its
  table was met. If another beginning is kept, the delta and the proposal are changed to
  say that one.

## Open Questions

- Whether the bench is the right five. `turrets` won no pairing against the champions of
  one trial and one against those of the other. Changing the bench is a new breeding and
  a change of its own.
- Whether a reading should be of five runs if a run begins from one bench army, so that
  every bench army begins one. It only arises if breeding 3 is kept.
- What stands for plain play at another budget. Here, nothing does.
