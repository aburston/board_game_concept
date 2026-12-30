# Design

## Context

See proposal.md for why. What shapes the approach:

- A fight is certain. The same two armies in the same seats always end the same way, so
  a result is a fact and never a chance. All that is uncertain in a reading is which
  armies were tried, and that is the seed's.
- `matches/arena.py` plays a game through the real roles, as `match-series` asks of a
  series. That takes seconds a game, and a reading needs tens of thousands of fights.
- `Campaign.trial` already fights an army against a level through the service and keeps
  nothing. `matches/basics.py` and `tests/command_check.py` measure levels with it, over
  formations drawn by a fixed seed. A fight that way takes about 0.14 seconds on a core.
- An army made of cards is data: types with their statistics and rule lists, units on
  squares, and a flag. A level's `reference` is written so already, and a doctrine file
  is the same thing with its programs in C.

### What a prototype showed

A rough league was built outside the repository and fought with the real rules, at 320
points a side on the default board. An army was a headquarters and soldiers of two
types. Only the headquarters' cards, the soldiers' statistics, the squares and the flag
could change. Two runs were bred each time, and every champion then fought every other
from both seats.

| | Bred against the last four champions | Bred against old champions and new |
|---|---|---|
| Champions | 22, of 16 and 18 generations | 31, of 16 and 15 generations |
| Pairings that changed with the seat | 0 of 231 | 1 of 465 |
| Pairings with no winner | 18 | 39 |
| The best army | beat 16, lost to 5 | beat 25, lost to 3 |
| The mix no army beats | ten armies, the heaviest 23% | eight armies, the heaviest 16% |
| Circular threes | 258 of 1,207, or 21% | 476 of 3,454, or 14% |
| A champion against older ones of its own run | 67 of 99 | 188 of 206 |
| A champion against ones bred for less in the other run | 50 of 109 | 124 of 205 |
| The later half against the earlier half of the other run | | 74 of 107 |

What follows from it:

- **How the armies are bred decides what is found.** Bred against the last four alone,
  a champion beat those four (36 of 39) and was no better than a coin against anything
  else. Bred against old and new, the later half beat the earlier half of a run it had
  never met more than twice as often as it lost. The first way would have called the
  game flat when it is not.
- **A champion's record against its own run flatters it.** It was chosen for that. Only
  armies of another run are a fair test.
- **There is a slope, and it is not steep.** One doubling of breeding won 33 of 57
  against the band below. That is about what doubling a chess program's thinking time
  gains it, so a single doubling is too small a step to ask two wins in three of.
- **Counters stay at the top.** Among the ten best armies 30 of 96 threes were circular.
  The best of one run were seven units of attack 10 and health 4 with one heavy; the
  best of the other, seven of attack 5 and health 8.
- **The seat is nearly, and not exactly, fair.** One pairing in 465 was won from one seat
  and undecided from the other. The figure is worth keeping for that alone.
- Sixteen generations of two armies' worth of choices is a small league. These are
  reasons for the design, and not yet the reading.

## Goals / Non-Goals

**Goals:**

- A reading that can be set beside another: the same seeds, sizes and breeding under two
  sets of rules.
- A meter shown to say yes where there is a ladder and no where there is none.
- Armies that come out as files a person can read, fight with and enter again.

**Non-Goals:**

- The true depth of the game. Breeding is a weak player, so a reading is the least the
  game has, and never the most.
- A strong opponent, or a search cleverer than changing an army and keeping what wins.
- Breeding programs written in C.

## Decisions

### A tier is breeding that beats the tier below twice as often as it loses

Champions are sorted into bands by how long their run had been bred: generation 1, then
2 to 3, 4 to 7, 8 to 15, and so on, each band twice the one before. The count begins at
the first band. The next tier is the first later band whose armies, against the armies
of the tier below, win at least twice as often as they lose. The count goes on from
there. The reading gives the number of tiers and the most it could have found.

| Way | Why or why not |
|---|---|
| A climb through the bands (chosen) | It is the usual measure of a game's depth - the longest chain of players in which each reliably beats the next - with an amount of breeding in place of a player |
| A tier for each doubling that wins two in three | The prototype won 58 in 100 for a doubling, as chess programs do. It would read nothing in a game that climbs steadily |
| A rating fitted to every result | It needs a model of chance, and a fight has none |
| The longest chain of single armies, each beating all before it | Thirty armies with a winner in every pairing always hold such a chain of five, whatever the results |

"Twice as often" is the bar `campaign-command` already sets for a level that needs
command. A comparison with fewer than twenty pairings that have a winner is too small to
say, and makes no tier. The share won is printed for every pair of bands, so a slope that
is short of a tier can still be seen.

### Tiers are counted against other runs

A band is compared only with armies of runs it was not bred in. A reading therefore has
at least two runs, and four at its usual size.

### Champions are bred against old and new

Each new army fights up to eight champions of its own run: the newest three, and five
spread evenly over the older ones. The best by wins less losses joins them; a tie goes
to the one that did better against the newest, and then to the first made. A run begins
with one fresh army for the first generation to fight, which is not a champion.

This is what the prototype's second column did. An army that beats everything before it
is found if there is one.

### What is bred is everything the cards allow

The prototype could change little, and all its flags stayed on the headquarters. The
meter breeds whole armies: up to eight types, each with any statistics the game allows
and any list of cards, the units and their squares, and which carries the flag.

- A fresh army's types begin as the four stock doctrines, the ready made headquarters
  and soldier of Command, a wall and a turret, with statistics drawn at random.
- A change is small: a statistic by a point or two, a card added, taken out, moved or
  given another number, a unit added, removed, moved or made another type, the flag
  given to another unit, or a type added or dropped.
- An army is kept only if the game accepts it and every program fits its type's
  compute. Points left over are spent on more units where one can be afforded.

Starting from doctrines that work is a choice. Random card lists mostly stand still,
and a league of armies that do nothing reads as a flat game.

### A fight goes through the service, and can be checked through the roles

`service/campaign.py` gains a way to fight two armies and keep nothing, beside `trial`.
It fields each in its seat and resolves the game by the same calls a campaign fight
makes, which are the calls a person's commands make. Through the roles a reading would
take days.

So that the short cut can be checked, any army can be written out as a doctrine file
with its programs in C beside it, which `arena.py` plays as it plays any doctrine. One
slow test does this for a pairing of bred armies and requires the same winner on the
same turn.

An army's programs are held to their compute before it is fielded: a turn that can cost
more than the type's compute buys is refused, since the game would run it and stop it
half way. A program in C that loops has no dearest turn to be held to. It is left to the
game, which stops it at its cap, as it does for a person who fields one.

### A pairing is two fights

Two armies meet once from each seat. The pairing is won by an army that wins both, or
wins one where the other has no winner. A pairing whose two fights end differently is
counted under Fair, and one won by each army in turn has no winner.

### The mix is found by playing it out

The mix no army beats is found by repeated best replies over the round robin's results,
for a fixed number of rounds. It needs no library the project does not have, and gives
the same answer every time. The reading gives how many armies hold at least two parts in
a hundred of it, and the largest share.

### Counters are counted twice

Circular threes are counted among all the champions fought, and again among the top
band. A game people stay with has styles that beat each other at every level; one where
the circles are only among the weak has a single best way to play.

### The league knows nothing of the game

The league and the figures are written against three things: a fresh army, a changed
copy of one, and the result of a fight. The game is one set of those. Three made-up
games are others, and the tests measure them:

| Made-up game | What the meter has to read |
|---|---|
| The higher number wins | A tier at every band it can see, no circular three, a mix of one army |
| Rock, paper, scissors | No tier, every decided three circular, a mix of three kinds |
| A level and a style: two levels higher wins, otherwise the style decides | Tiers and circular threes both |

### Three sizes

| Size | Runs | Generations | Tiers it can find | Fights | On four cores |
|---|---|---|---|---|---|
| Small, for the tests | 2 | 3 | 1, and too few pairings to find it | 126 | seconds |
| Usual | 4 | 63 | 5 | 69,932 | most of an hour |
| Long | 4 | 255 | 7 | 278,396 | three hours |

A generation is sixteen new armies, twelve changed and four fresh; the small size has
six, four changed and two fresh. The first generation of a run has no champion to copy
and is all fresh. The round robin takes up to six champions of each band of each run,
spread evenly: a hundred armies at the usual size. Work is handed to the cores in a
fixed order and read back in that order, so a reading does not depend on which finished
first.

The small size is there to run the whole command in seconds. Its two bands meet in four
pairings between runs, which is fewer than twenty, so it can show the shape of a reading
and never a tier.

### What a reading leaves behind

A reading prints its figures and writes a folder: the sizes, seeds and commit it was
taken under, every champion fought as an army file, and every result of the round robin.
The first reading's folder is kept beside its write-up, as a series keeps its logs, so
that what the write-up says can be checked. An army file is written as a level's
`reference` is, and an entrant in C names its program files as a doctrine does.

## Risks / Trade-offs

- [No ladder found is not proof of none] → A reading is used to compare two sets of
  rules under the same breeding, and is said to be the least the game has. The made-up
  games show it finds a ladder where there is one. A person's better army can be entered.
- [A rule is tuned until the meter likes it] → A rule change is accepted on a second
  reading from seeds it was not tuned with.
- [The bars are chosen: twice as often, twenty pairings] → Every count is printed beside
  its figure, and the bars are the same for both readings compared.
- [A usual reading takes most of an hour] → It is taken once for each rule change, and
  not by the tests. The small size and the made-up games are what the tests run.
- [Cards are not the whole game] → Programs in C can be entered and placed. If they
  stand far above the bred armies, that is itself a finding about depth.
- [The fresh armies steer the league] → What they begin from is listed above and written
  in the reading. A different beginning is a different reading, and says so.
- [A change to the breeding makes old readings incomparable] → The reading names the
  breeding by a number, and a write-up says which it was taken with.
- [The smallest bands can show a tier that is not there] → A run has one champion in the
  first band and two in the second, so those comparisons are of few armies. Rock, paper,
  scissors read no tier from 381 of 400 sets of seeds; the other 19 read one, always at
  the second or third band. A tier there is trusted when a second reading from other
  seeds has it too, and the pairings won and lost are printed for every pair of bands.
- [A run learns its own champions] → A later champion is the best of its generation
  against champions of its own run, and may be a counter to them and no better against
  anything else. That is what counting against other runs is for, and why a reading can
  find fewer tiers than a run's own record would suggest.

## Open Questions

- Whether sixteen new armies a generation is the best use of an hour, or fewer and more
  generations. **Answered by the first two readings: the sizes stay.** Every run was
  still climbing against its own past at generation 63, and the last band still won 56
  and 58 in 100 of its pairings with the one before it in runs it had never met, so
  sixteen a generation had not run dry. Both readings found two tiers and differ in
  where the second is, so a third tier, if there is one, is a question for the long
  size and not for a different shape of the usual one. What the readings did show is
  that one is not enough to compare two sets of rules by: they differ from each other
  by five fights in a hundred that had a winner and by six threes in a hundred of the
  last band. A rule change is read from two sets of seeds before and two after.
