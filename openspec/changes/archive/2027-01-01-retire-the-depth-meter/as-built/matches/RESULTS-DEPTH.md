# How deep the game is: the readings bred against the bench

Two readings of the depth meter, `matches/depth.py`, under today's rules. Each
bred armies of cards at equal points in four runs that never met, with every
new army fighting five plain armies written by hand, the bench, as well as
the champions of its own run. Then a hundred of the champions, the five of
the bench and six doctrines the game ships, which no run had met, fought each
other from both seats. They are what a change to the rules is measured
against.

They take the place of the first readings of the game, which were bred with
no bench and whose champions lost to it. What those said that these do not
has a heading of its own below.

What they say, in short. The game is fair by seat. Breeding that fights the
bench gets past plain play: the champions of the last band won more pairings
than they lost against the bench and against the doctrines, in both readings,
by a little in one and by a great deal in the other. There is a ladder, of
one tier in each reading, and it comes late: a run gains on the armies
written by hand in its first three generations, stands still until its
fifteenth, and climbs from there to the end. It is wide: fourteen armies
share the mix that no army beats in one reading and six in the other, and
armies written by hand hold a quarter and a fifth of it. A fight is still a
race to a flag that stands still, and nothing that only defends is anywhere
near the top. And one fight in seven has no winner, most of them because both
armies came to a stop.

## What was measured

**The code.** Commit `21f0f92` (31 December 2026), whose rules are
`GAME_RULES.md` at that commit. Nothing under `src/` has changed since the
first readings were taken, so this is the same game, bred another way. That
commit has four ways of breeding, which were being judged, and these are the
two readings of the fourth. `matches/RESULTS-BENCH.md` is the judging, and
since it the meter has that breeding and no other.

**The commands.** At that commit, `python matches/depth.py --breeding 4` and
the same with `--seeds 5 6 7 8`. Today the option is gone, and
`python matches/depth.py` and `python matches/depth.py --seeds 5 6 7 8` take
them. They took 91 and 55 minutes on four cores, one after the other, with
other work beside them at times.

| | |
|---|---|
| board | 8 x 8, the default (**R2.1**) |
| budget | 320 points a side, the default (**R2.3.1**), the same for both armies of every fight |
| armies | made of cards: up to eight types, their statistics and cards, their units, the square each stands on and which carries the flag. Every one was accepted by the game before it fought |
| breeding | breeding 4: a new army fights every army of the bench and then champions of its own run, and the new armies of a run's first generation are all fresh |
| the bench | `bench-fort`, `bench-glass`, `bench-lances`, `bench-pikes` and `bench-turrets`: the five files under `matches/bench/`, each one plain idea made of cards |
| held back | `held-bulwark`, `held-executioner`, `held-fugitive`, `held-heavies`, `held-lancers` and `held-runners`: the six doctrines the game ships that are written as armies, with their programs in C. No run met one |
| size | the usual size: 4 runs of 63 generations of 16 new armies |
| seeds | 1, 2, 3, 4 for the first reading, and 5, 6, 7, 8 for the second |
| fights | 112,562 a reading: 100,352 to breed the armies, and 12,210 in the round robin of 111 armies |
| kept | `matches/depth/usual-1-2-3-4/` and `matches/depth/usual-5-6-7-8/`: what each was taken under, every army of its round robin as a file, the bench and the armies held back among them as they were fought, and every fight of it |

An army is named for where it was bred: `r3g57` is the champion of generation
57 of run 3. The two readings use the same names for different armies, so an
army below is always said with its reading. An army of the bench goes by
`bench-` and its file's name, and an army held back by `held-` and its
doctrine's. Those eleven are the same armies in both readings.

## The figures

| Figure | Seeds 1, 2, 3, 4 | Seeds 5, 6, 7, 8 |
|---|---|---|
| **Fair**: pairings that changed with the seat | 25 of 6,105 | 12 of 6,105 |
| **Decided**: fights that had a winner | 10,526 of 12,210 (86.2 in 100) | 10,319 of 12,210 (84.5 in 100) |
| **Tiers** | 1 of 5: band 5 | 1 of 5: band 6 |
| **Counters**, all champions | 16,468 of 107,656 threes (15.3 in 100) | 10,803 of 99,247 threes (10.9 in 100) |
| **Counters**, the last band | 177 of 1,147 threes (15.4 in 100) | 178 of 1,282 threes (13.9 in 100) |
| **Best all-rounder** | `r1g38`, won 88 and lost 6 of 110 | `r3g63`, won 102 and lost 6 of 110 |
| **Mix** | 14 armies, the largest share 10.9 in 100 | 6 armies, the largest share 23.0 in 100 |
| **Bench**: the last band against the bench | won 67 and lost 36 of 120 | won 86 and lost 16 of 120 |
| **Bench**: the last band against the armies held back | won 72 and lost 53 of 144 | won 114 and lost 26 of 144 |

Fair, Decided, the best all-rounder and the mix are counted over all 111
armies. Tiers and Counters are counted over the hundred champions.

**Fair.** The seat hardly matters. Of the 25 pairings that changed with it in
the first reading, each army won from one seat in 7, and in 18 one fight had
a winner and the other had none; of the 12 in the second, 7 and 5. Over all
the fights with a winner, the first seat won 5,270 and the second 5,256 in the
first reading, and 5,159 and 5,160 in the second.

**Decided.** About one fight in seven had no winner. They were fought again
to see why. Of the first reading's 1,684, 358 were drawn, both armies out of
the game on the same turn; 1,294 stopped after fifty turns in which nothing
happened (**R7.7**); and 32 ran to the cap of 500 turns (**R7.6**). Of the
second's 1,891, 419 were drawn, 1,399 stopped after fifty quiet turns, 70 ran
to the cap, and 3 stopped on a state that repeated (**R7.5**). So a fifth of
them are a race that ended level, and the rest are armies that came to a
stop. It is not only the armies that never come. The bench's turrets and the
Bulwark are in 203 and 145 of those fights, and champions fighting champions
account for 1,341 and 1,564. Between two champions of the last band a fight
had a winner 82 times in 100 in the first reading and 86 in the second.

**Where the readings differ.** They agree on one tier, on Fair, on Decided
and on the counters of the last band. They differ in which band is the tier;
in how far past plain play the last band is, 67-36 and 72-53 against 86-16
and 114-26; and in the mix, fourteen armies with none above a ninth against
six with three above a fifth. A difference of that size between two sets of
rules would therefore mean nothing on one reading each.

## The ladder

Champions are sorted into bands by how long their run had been bred, each band
twice as long as the one before. A cell is the pairings a band won and lost
against an earlier one, counting only armies of runs it never met.

Seeds 1, 2, 3, 4:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 6-11 | | | | |
| 3 | 4 to 7 | 16 | 10-27 | 27-56 | | | |
| 4 | 8 to 15 | 24 | 34-20 | 66-47 | 154-80 | | |
| 5 | 16 to 31 | 24 | **44-16** | 80-39 | 171-65 | 220-160 | |
| 6 | 32 to 63 | 24 | 41-24 | 95-36 | 233-28 | 289-110 | 253-143 |

Seeds 5, 6, 7, 8:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 13-9 | | | | |
| 3 | 4 to 7 | 16 | 22-22 | 38-35 | | | |
| 4 | 8 to 15 | 24 | 40-24 | 78-46 | 151-96 | | |
| 5 | 16 to 31 | 24 | 38-22 | 75-40 | 155-73 | 210-156 | |
| 6 | 32 to 63 | 24 | **50-12** | 98-27 | 192-51 | 281-92 | 289-95 |

A tier is a band that wins twice for every once it loses against the tier
below, and the cells in bold are the ones that made a tier. The bench gives a
second way to see the same climb, against armies that are the same for every
band: each band against the eleven armies written by hand, and how many in a
hundred of the pairings with a winner it won.

| | Band 1 | Band 2 | Band 3 | Band 4 | Band 5 | Band 6 |
|---|---|---|---|---|---|---|
| seeds 1, 2, 3, 4 | 8-24 | 28-38 | 57-87 | 98-129 | 136-107 | 139-89 |
| in 100 | 25 | 42 | 40 | 43 | 56 | 61 |
| seeds 5, 6, 7, 8 | 14-24 | 37-39 | 69-79 | 96-122 | 137-86 | 200-42 |
| in 100 | 37 | 49 | 47 | 44 | 61 | 83 |

What the tables say:

- **There is a ladder, and its one tier comes late.** The first champion of
  a run is now the best of sixteen fresh armies against the bench, and no
  band won twice as often as it lost against the first until the fifth in
  the first reading, 44-16, and the sixth in the second, 50-12.
- **A run stands still before it climbs.** Against the armies written by
  hand, the champions of generations 2 and 3 did better than the first, 42
  and 49 in 100 for 25 and 37. The next two bands did about the same: 40
  and 43 in the first reading, 47 and 44 in the second. Then the fifth and
  the sixth climbed, to 61 in 100 in the first reading and 83 in the second.
- **In the first reading the early bands went backwards against each other.**
  Its second band lost to the first of other runs, 6-11, and its third lost
  to both, 10-27 and 27-56. The same two bands did better than the first
  against the armies written by hand. In the second reading the third band
  was level with the first, 22-22. So of the thirty comparisons of a band
  with an earlier one, over the two readings, the later band won 26, lost 3
  and was level in 1.
- **Once it climbs, it has not flattened.** Against the band just before it,
  a band won 35, 33, 66, 58 and 64 in 100 of the pairings with a winner in
  the first reading, and 59, 52, 61, 57 and 75 in the second. The last
  doubling of the second reading is its steepest, 289-95.
- **A run's own record flatters it.** Against the band before it in its own
  run a band won 73-7, 104-11 and 109-14, where against the same bands of
  other runs it won 154-80, 220-160 and 253-143 (the first reading, bands 4,
  5 and 6; the second is alike). A champion is chosen for beating the bench
  and its own run's champions, and much of what it learns is how to beat
  them and nobody else. This is why tiers are counted against other runs
  only.
- **What a run found counts for as much as how long it was bred.** Run
  against run over all their champions, the second reading goes round: run 1
  beat run 2 by 349-205, run 2 beat run 4 by 298-205, and run 4 beat run 1
  by 366-113. Run 3 lost to all three, and has the best army of the reading.
  In the first reading run 4 beat run 2 by two to one, 394-194, run 2 beat
  run 1, 310-238, and runs 1 and 4 were near level.

## Counters and the mix

Of the threes of champions in which every pairing had a winner, 15 in 100
beat each other in a circle in the first reading and 11 in the second. At the
top it does not go away: 15 in 100 of the last band's threes in the first
reading and 14 in the second. A game of dice would have 25 in 100, and a game
that is all ladder none.

The mix is shares of armies such that no army wins against it more often than
it loses. It is played out and not solved: the army that does best against it
gains 0.012 of a pairing in the first reading and 0.007 in the second. An
army of the bench or one held back can be in it, and then it is an answer
about the game and not only about what was bred.

The tables give every army that holds two parts in a hundred of a mix or
more, which is 95.4 in 100 of the first reading's and 98.6 of the second's.
A type is given as its attack/health/energy/compute.

The mix of seeds 1, 2, 3, 4:

| Share in 100 | Army | Its record | What it fields | The kind |
|---|---|---|---|---|
| 10.9 | `r3g51` | 75-27 | 4 Hunter 5/9/18/3, 1 HunterB 2/9/14/2, 2 Explorer 5/6/10/5, 5 Turret 2/10/8/0 | sturdy hunters that go for the flag; its own on a turret of health 10 on the back row |
| 10.5 | `r4g57` | 88-13 | 5 Lance 10/5/14/9, 4 Post 3/4/5/2, 3 Hunter 6/2/11/2 | lances of attack 10 sent by posts, and light hunters; the flag on a post on the back row |
| 10.2 | `held-fugitive` | 68-25 | 11 Lance 8/2/10/4, 1 Runner 2/4/10/5 | held back, with programs in C: eleven lances, the flag on a runner that walks the back row |
| 9.4 | `r4g51` | 81-19 | 6 Lance 10/5/14/9, 3 Post 3/4/6/2, 2 Hunter 6/2/11/2 | as `r4g57` |
| 7.2 | `r3g38` | 51-34 | 7 Lance 8/3/13/9, 1 Post 0/8/15/4, 2 Explorer 1/5/7/5, 22 Wall 0/1/0/0 | every square of its half filled: lances sent by a post, and twenty-two walls of one point; the flag on an explorer on the back row |
| 6.7 | `held-executioner` | 73-36 | 9 Exec 10/4/12/4, 1 Keep 1/10/5/8 | held back: nine units of attack 10 and health 4, the flag on a keep |
| 6.7 | `r1g38` | 88-6 | 6 Lance 10/3/12/7, 2 LanceB 9/2/20/8, 2 Post 3/10/7/5 | lancers and a commander: glass lances of attack 10 and 9 sent by posts of health 10, one of which carries the flag in the corner. The best all-rounder |
| 6.5 | `r1g44` | 78-20 | as `r1g38` | as `r1g38`, on other squares |
| 5.6 | `r4g19` | 70-31 | 5 Lance 10/5/18/7, 3 Turret 6/8/6/0, 2 Post 1/8/15/4 | lances of attack 10 sent by posts; the flag on a turret on the back row |
| 5.0 | `r1g57` | 74-18 | 4 Lance 10/3/12/7, 3 LanceB 9/2/20/8, 2 Post 3/10/7/12, 1 Wall 0/10/0/0 | as `r1g38` |
| 4.7 | `bench-fort` | 66-38 | 7 Hunter 9/10/20/2, 3 Wall 0/10/0/0 | of the bench: seven heavy hunters, the flag walled into a corner |
| 4.5 | `r3g63` | 73-28 | 6 Hunter 5/9/18/3, 4 Turret 2/10/8/0, 1 Post 4/3/13/1 | as `r3g51` |
| 4.4 | `r1g03` | 36-62 | 3 Hunter 5/9/19/4, 10 Warden 1/9/4/3, 5 Explorer 0/1/1/5 | a champion of the third generation, in the mix for what it beats: six of the other thirteen, the Fugitive and `r4g57` among them |
| 3.1 | `bench-pikes` | 51-51 | 16 Pike 4/4/8/2, 1 Wall 0/10/0/0 | of the bench: sixteen cheap soldiers that walk to the flag |

The mix of seeds 5, 6, 7, 8:

| Share in 100 | Army | Its record | What it fields | The kind |
|---|---|---|---|---|
| 23.0 | `r4g63` | 93-8 | 9 Hunter 5/6/10/2, 1 HunterB 3/2/13/3, 3 Turret 10/10/10/0 | cheap hunters that go for the flag; its own on a turret of attack 10 and health 10 on the back row, another in front of it |
| 20.6 | `r3g63` | 102-6 | 9 Hunter 5/8/17/4, 14 Wall 0/1/0/0 | hunters, and fourteen walls of one point; the flag on one of the walls on the back row, with more of them beside it and in front. The best all-rounder |
| 20.1 | `bench-fort` | 69-37 | 7 Hunter 9/10/20/2, 3 Wall 0/10/0/0 | of the bench: seven heavy hunters, the flag walled into a corner |
| 16.5 | `r3g51` | 86-14 | as `r3g63` | as `r3g63` |
| 16.3 | `r2g57` | 78-21 | 4 Lance 10/9/20/11, 3 Post 5/10/17/1, 21 Wall 0/1/0/0 | lancers and commanders: four heavy lances of attack 10 sent by posts, and twenty-one walls of one point; the flag on a post on the back row among walls |
| 2.1 | `r1g57` | 60-20 | 3 Hunter 10/9/22/2, 1 Vanguard 8/5/18/3, 2 Warden 7/5/20/1, 1 Lance 4/10/16/7, 6 Wall 0/9/0/0 | heavy hunters of attack 10; the flag on a wall of health 9 on the back row |

What the mixes say:

- **Armies written by hand hold a quarter of the first and a fifth of the
  second.** The Fugitive, the Executioner, the `fort` and the `pikes` hold
  24.7 in 100 of the first reading's mix between them, and the `fort` 20.1
  of the second's. Breeding has passed them on the whole and has not made
  them useless.
- **The top of the second reading goes round.** `r4g63` beats `r3g63`, which
  beats the `fort`, which beats `r4g63`: hunters with the flag on a turret
  beat hunters behind walls, which beat heavy hunters, which beat the first.
- **The best army of each reading loses to a swarm.** `r1g38` lost 6 of its
  110 pairings and `r3g63` lost 6 of its. Both lost to the sixteen pikes of
  the bench and to the Runners, fourteen units of attack 2. `r1g38` also lost
  to the Executioner, the Fugitive, `r4g57` and `r1g28` of its reading, and
  `r3g63` to `r4g63`, `r2g57`, `r2g63` and `r3g09` of its.
- **Every army of either mix wins by going for the flag.** Fought again and
  watched, each took the flag in its owner's half of the board in at least
  93 of 100 of the fights it won.

## The bench and the armies held back

Every new army of every generation fought the five of the bench. No run met
the six held back, so what the last band did against them is what it was not
bred for. Each is given with the pairings the 24 champions of the last band
won and lost against it, its own record over the round robin, and its place
among the 111.

Seeds 1, 2, 3, 4. The last band won 67 and lost 36 of 120 against the bench,
and won 72 and lost 53 of 144 against the armies held back:

| Army | The last band against it | Its own record | Its place of 111 | What it fields |
|---|---|---|---|---|
| `bench-fort` | 9-10 | 66-38 | 33 | 7 Hunter 9/10/20/2, 3 Wall 0/10/0/0; the flag on a wall |
| `bench-glass` | 12-11 | 53-53 | 52 | 10 Lance 10/4/13/2, 1 Wall 0/10/0/0; the flag on the wall |
| `bench-lances` | 15-6 | 51-52 | 53 | 1 Post 1/5/5/1, 9 Lance 5/8/14/7; the flag on the post |
| `bench-pikes` | 13-9 | 51-51 | 51 | 16 Pike 4/4/8/2, 1 Wall 0/10/0/0; the flag on the wall |
| `bench-turrets` | 18-0 | 3-43 | 97 | 13 Turret 4/10/8/0, 1 Wall 0/10/0/0; the flag on the wall |
| `held-bulwark` | 20-0 | 2-71 | 109 | 8 Wall 0/10/0/0, 4 Heavy 5/10/15/4, 1 Keep 1/10/5/8, 1 Runner 2/4/10/5, 1 Scout 0/2/12/6; the flag on the keep |
| `held-executioner` | 9-15 | 73-36 | 27 | 9 Exec 10/4/12/4, 1 Keep 1/10/5/8; the flag on the keep |
| `held-fugitive` | 9-10 | 68-25 | 16 | 11 Lance 8/2/10/4, 1 Runner 2/4/10/5; the flag on the runner |
| `held-heavies` | 8-12 | 64-38 | 36 | 7 Heavy 5/10/15/4, 1 Keep 1/10/5/8, 1 Runner 2/4/10/5; the flag on the keep |
| `held-lancers` | 12-8 | 47-55 | 66 | 11 Lance 8/2/10/4, 1 Keep 1/10/5/8; the flag on the keep |
| `held-runners` | 14-8 | 43-51 | 64 | 14 Runner 2/4/10/5, 1 Keep 1/10/5/8; the flag on the keep |

Seeds 5, 6, 7, 8. The last band won 86 and lost 16 of 120 against the bench,
and won 114 and lost 26 of 144 against the armies held back:

| Army | The last band against it | Its own record | Its place of 111 | What it fields |
|---|---|---|---|---|
| `bench-fort` | 18-5 | 69-37 | 27 | as above |
| `bench-glass` | 14-6 | 56-35 | 34 | as above |
| `bench-lances` | 20-3 | 34-69 | 86 | as above |
| `bench-pikes` | 21-2 | 27-73 | 91 | as above |
| `bench-turrets` | 13-0 | 4-48 | 90 | as above |
| `held-bulwark` | 23-0 | 3-92 | 110 | as above |
| `held-executioner` | 17-6 | 65-30 | 24 | as above |
| `held-fugitive` | 15-8 | 64-32 | 26 | as above |
| `held-heavies` | 19-5 | 53-51 | 64 | as above |
| `held-lancers` | 22-1 | 45-53 | 74 | as above |
| `held-runners` | 18-6 | 19-80 | 98 | as above |

- **The champions are past plain play, and in the first reading only just.**
  There the `fort`, the Fugitive, the Executioner and the Heavies each won
  more pairings from the last band than they lost. In the second reading no
  army written by hand did, and the nearest was the Fugitive, 8 to the last
  band's 15.
- **Fifteen champions of the first reading and twenty-three of the second
  do better than the best army written by hand.** That army is the Fugitive
  in the first reading, 16th of 111, and the Executioner in the second,
  24th.
- **A flag that walks is still worth a great deal.** The Fugitive is the
  Lancers with the flag on a runner that walks the back row. Of their 24
  pairings with the last band the Lancers won 8 and 1, and the Fugitive 10
  and 8.
- **An army that stands is no test.** The last band lost no pairing to the
  bench's turrets or to the Bulwark, the one doctrine built to defend, which
  is 109th and 110th of 111. The turrets won 3 and 4 pairings of 110, and
  more than half of their 220 fights in each reading had no winner.

## What the armies became

Counted over the champions of each band, first reading and then second. A
unit that fights is one that thinks and has attack, and a wall is a type with
no energy:

| | Band 1 | Band 2 | Band 3 | Band 4 | Band 5 | Band 6 |
|---|---|---|---|---|---|---|
| attack of a unit that fights, seeds 1-4 | 3.8 | 3.9 | 4.7 | 5.5 | 5.4 | 5.7 |
| attack of a unit that fights, seeds 5-8 | 6.5 | 7.1 | 6.9 | 6.5 | 6.4 | 6.1 |
| its health, seeds 1-4 | 5.4 | 5.3 | 3.9 | 4.5 | 6.4 | 6.4 |
| its health, seeds 5-8 | 6.7 | 7.0 | 6.8 | 6.3 | 6.9 | 7.1 |
| units in an army, seeds 1-4 | 16.8 | 17.5 | 17.1 | 14.0 | 14.9 | 13.1 |
| units in an army, seeds 5-8 | 10.8 | 10.0 | 9.9 | 10.2 | 14.5 | 16.8 |
| units in 100 that are walls, seeds 1-4 | 10 | 14 | 27 | 16 | 24 | 15 |
| units in 100 that are walls, seeds 5-8 | 2 | 1 | 0 | 5 | 37 | 44 |
| armies with the flag on a wall, seeds 1-4 | 1 of 4 | 2 of 8 | 4 of 16 | 4 of 24 | 0 of 24 | 0 of 24 |
| armies with the flag on a wall, seeds 5-8 | 0 of 4 | 0 of 8 | 0 of 16 | 2 of 24 | 6 of 24 | 8 of 24 |
| rows between the flag and its own edge, seeds 1-4 | 0.50 | 0.50 | 0.31 | 0.25 | 0.08 | 0.00 |
| rows between the flag and its own edge, seeds 5-8 | 0.50 | 0.38 | 0.56 | 0.38 | 0.25 | 0.17 |

- **Each reading found another army.** The first found lancers and a
  commander. Its ten best records all field a type of attack 9 or 10 that
  thinks, and nine of the ten are lances that obey a post: the army Command
  hands the player, with attack 10 for 5 and health 3 or 5 for 8. The second
  found hunters behind walls. Seven of its ten best field hunters of attack 5
  that go for the flag, six of them beside fourteen to twenty-four walls of
  a point or three each, and the other three are four lances of attack 10
  and health 9 sent by posts.
- **Attack is not all that breeding buys now.** The attack of the units that
  fight rose by half in the first reading. In the second it began at 6.5
  and ended a little lower, while the armies grew from eleven units to
  seventeen by adding walls.
- **A fight is a race to a flag that stands still.** The fights with a
  winner were fought again and watched. All but 486 of the first reading's
  10,526 and 141 of the second's 10,319 ended with a flag falling, and those
  others with the loser left with no unit that is not a wall. The flag fell
  in its own half of the board in 99 and 98 of 100 of them, and on the very
  square its carrier began on in 88 and 94 of 100. What took it was a lance
  in 71 of 100 in the first reading and a hunter in 22; in the second a
  hunter in 55 and a lance in 39. The median fight with a winner ends on
  turn 13 and on turn 10, 78 and 94 in 100 of them by turn 20, and none
  lasted past turn 167. The armies do meet on the way: of its 11.5 units
  that are not walls the winner lost 6.3 a fight in the first reading, and
  of 9.4 it lost 4.9 in the second. The loser lost 8.3 of 12.3, and 6.0 of
  9.7.
- **Only the bench's turrets won standing still.** Six fights of the first
  reading and eight of the second were won by an army whose units all stood
  where they began, and every one of them by `bench-turrets`.
- **Walls are cover, and cheap.** A wall costs its health and nothing else,
  so a point buys a square that has to be struck or gone round. In the last
  band of the second reading 177 of 402 units are walls, 145 of them of one
  point, and 8 of the 24 champions carry the flag on one. In the first
  reading 46 of 314 are, and no flag is on a wall: 18 are on a post, 4 on a
  turret and 2 on an explorer. All 24 of those flags and 20 of the second
  reading's 24 stand on the back row.
- **The programs stayed small.** The stock lists use three of the eighteen
  conditions and eight of the thirty-one actions. In the last band a type
  that thinks holds about three cards, and eight at the most of sixteen
  allowed. 32 of the 67 such types of the first reading and 28 of the 57 of
  the second hold a card from outside the stock lists - a signal heard, the
  enemy flag within so many squares, a step away from the nearest enemy, an
  order to guard the flag - and 20 in each still hold a stock list exactly
  as it was given. What changed more was statistics, numbers on cards,
  squares and how many of each.

## What the first readings said that these do not

The first readings were taken at commit `96f9ab1` with breeding 1: a new army
fought champions of its own run and nothing else, and the round robin was the
hundred champions alone. Their champions were bred again for the judging and
fought with the bench and the armies held back beside them, and are kept
under `matches/depth/judged/breeding-1-usual-1-2-3-4` and
`breeding-1-usual-5-6-7-8`: the same hundred armies in each, file for file.
So the two can be set side by side.

| | The first readings, seeds 1-4 and 5-8 | These, seeds 1-4 and 5-8 |
|---|---|---|
| The last band against the bench, of 120 pairings | 38-64 and 7-83 | 67-36 and 86-16 |
| The last band against the armies held back, of 144 | 53-83 and 55-71 | 72-53 and 114-26 |
| The first band against the eleven written by hand, in 100 | 3 and 17 | 25 and 37 |
| The last band against the eleven, in 100 | 38 and 29 | 61 and 83 |
| Place of the best army written by hand, of 111 | 1st and 1st: the `fort` | 16th and 24th |
| Tiers, of 5 | 2 and 2 | 1 and 1 |
| A later band against an earlier one: won, of 15 comparisons | 15 and 15 | 12 and 14 |
| Fights with a winner, in 100, of the hundred champions | 93 and 88 | 86 and 84 |
| Counters in the last band, in 100 | 16.3 and 9.9 | 15.4 and 13.9 |
| Armies in the mix, and its largest share in 100, of the champions alone | 10 and 9; 21.0 and 22.5 | counted with the eleven: 14 and 6; 10.9 and 23.0 |

- **They said breeding was a weak player, and it was weaker than they
  knew.** With the doctrines entered beside them the Fugitive stood first
  and fourth. With the bench there as well, seven heavy hunters and three
  walls did better than every champion of both. Bred against the bench,
  fifteen of the hundred champions do better than any army written by hand
  in one reading, and twenty-three in the other.
- **They found two tiers, and these find one.** The rungs are not the same
  rungs. A tier is counted up from the first band, and the first band of
  these readings does about as well against the armies written by hand as
  the last band of those did. The two tiers of the first readings were
  climbed on the way to where these begin.
- **They said every band beat every earlier one.** Thirty comparisons of
  thirty. Here it is 26, and the early bands of the first reading lost to
  the ones before them.
- **They said a third to a half of the fights with no winner were a race
  that ended level.** Here a fifth are. The rest stopped, and there are more
  of them: 1,294 and 1,399 fights of 12,210 stopped after fifty quiet turns,
  where 354 and 784 of 9,900 did.
- **They said no fight was won by an army that stood where it began.** The
  bench's turrets won six and eight.
- **They said attack is what breeding buys**, and that a lance took the flag
  in 60 and 54 of 100 fights and a hunter in 32 and 34. In one of these
  readings that is still so. In the other, hunters took it more often than
  lances, and what breeding bought was walls.
- **What they said that still holds.** The game is fair by seat. A fight is
  a race to a flag that stands still. Nothing that only defends is near the
  top. No one army holds a quarter of the mix. And one reading differs from
  another by enough that a change is read on two.

## What it says of the questions still open

**Is there a ladder?** Yes: one tier in each reading, with a slope under it
that the bench measures. That is far from a game a player can climb for
years, and it is not nothing: the made-up game that is all counters reads no
tier at this size from 381 sets of seeds in 400, and the one that is all
ladder reads five. The last doubling of breeding was still worth 64 and 75 in
100 against the one before, so whether a second tier lies past 63 generations
is a question for the long size.

**Is there one army that wins everything?** No. The best single army of each
reading lost 6 pairings of 110, two of them to cheap swarms written by hand.
The largest share of either mix is under a quarter, and the first reading's
mix has fourteen armies in it with none above a ninth.

**Are lances too strong?** Lancers and a commander are the best army of one
reading: `r1g38` of the first is eight lances of attack 10 and 9 and two
posts, and it lost 6 pairings of 110. They are not the best of the other.
There four lances of attack 10 and health 9 behind walls of one point hold a
sixth of the mix: they beat the best army of the reading, hunters of attack 5
behind walls of their own, and the `fort`, and lose to the other three
armies of the mix, which are hunters too. What the two readings have in
common is that units sent straight for the flag are the best thing these
rules have, and that what beats them is another army doing the same thing
more cheaply or behind more cover. Nothing beat either by defending.

**Does anything defend?** Not that breeding found, and not as shipped. A flag
that is reached is taken where it stood: nine in ten of the flags that fell had
never moved. The cards for defence are there, and by the last band a few types
of each reading hold an order to guard the flag. Cover is bought with walls of
one point, and the flag is hidden on a wall, a post or a turret on the back
row. What there is of standing ground shows in Decided and not in who wins: one
fight in seven has no winner, and four in five of those are two armies that
have come to a stop. A rule that is meant to make defence pay - a higher cap on
health, sight - can be judged by whether an army like the Bulwark leaves the
bottom, whether flags stop falling on the square they began on, and whether
Decided holds.

**Is it fair?** By seat, yes: one pairing in 244 changed with it in the first
reading, and one in 509 in the second.

**How big is the room for new plans?** Wider than it is deep, as far as
breeding went. Two readings found two different armies at the top, the runs
of a reading differ, and a quarter of one mix is armies no run bred. But every
one of them is the same plan - reach the flag first - carried out by different
units from different squares. The armies at the top differ in statistics,
numbers and squares far more than in what their programs do.

**What a change is measured by.** Under the same breeding and bench and from
the same seeds. First the Bench figure: a change after which the last band is
short of plain play has made breeding worse and has shown nothing of the
game. Then Tiers and the table of bands behind it, and each band against the
armies written by hand; the counters of the last band; the largest share of
the mix; Decided; and besides the figures, how long a fight lasts, where the
flags fall and where a defending army places. On two readings before and two
after, since one reading differs from another by as much as is written above.

**The sizes** stay as they are. The last band won more than it lost against
the one before it in both readings, 253-143 and 289-95, so the breeding had
not run dry at 63 generations. Four runs leave the second band 24 pairings
with the first, which is too few to judge the first step by: in the first
reading 17 of them had a winner, and 20 are asked.

## What a reading is not

- **It is a floor.** Only armies of cards are bred, by small changes from
  stock types, and the best of sixteen is a weak way to search. What breeding
  did not find may still be there.
- **It is one bench.** Five armies, each a plain idea. Another bench would
  breed other champions, and changing it is a new breeding.
- **The armies held back have been judged against.** No run has met them,
  but this way of breeding was chosen over three others by how its champions
  did against them. The next choice between two breedings wants armies that
  neither was chosen by.
- **The smallest bands can mislead.** A run has one champion in the first band
  and two in the second. On a made-up game with no ladder at all, and no bench,
  19 sets of seeds in 400 read a tier or two at the second and third bands, and
  none read one later. The tiers of these readings are at the fifth band and
  the sixth, of 60 and 62 pairings with a winner.
- **A program in C that loops is not held to its compute** before it is
  fielded, as a program made of cards is, because it has no dearest turn to be
  held to. The game stops it at its cap, as it does for a person who fields
  one. No army bred is written in C, and the six held back are.
- **Nothing here is a level.** These armies were bred to beat each other at
  equal points with everything unlocked, and say nothing of what a campaign
  level allows.

## Taking it again

```
python matches/depth.py                    # the first reading
python matches/depth.py --seeds 5 6 7 8    # the second
```

Each writes its folder again: the same armies and the same results, fight for
fight, for as long as the rules, the breeding and the bench are the same,
under the name of the commit it was taken at. After a change to the rules
they will differ. This write-up is then of superseded rules and says so at
its head, and the tests hold it to that by fighting some of its results
again. They hold it to today's bench and today's doctrines the same way: each
is kept as it was fought, and where a kept file and today's differ the
write-up says so at its head.

What was seen of a fight above by fighting it again - how it ended, where the
flag fell and to what - is not in the kept folders. It can be had again from
the armies that are.
