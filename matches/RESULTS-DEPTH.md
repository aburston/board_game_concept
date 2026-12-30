# How deep the game is: the first readings

Two readings of the depth meter, `matches/depth.py`, under today's rules. Each
bred armies of cards at equal points in four runs that never met, and fought a
hundred of their champions against each other from both seats. They are what a
change to the rules is measured against.

What they say, in short. The game is fair by seat. It is wide: nine or ten
armies share the mix that no army beats, and no one of them holds a quarter of
it. It has a ladder, and a short one: two tiers in 63 generations, in both
readings. And a fight is a race to a flag that stands still: half of those
with a winner are over by turn 10, four in five and more end with a flag
taken on the square it began on, attack is what breeding buys, and nothing
that only defends is anywhere near the top.

## What was measured

**The code.** Commit `96f9ab1` (30 December 2026), whose rules are
`GAME_RULES.md` at that commit. Nothing under `src/` was changed to take the
readings, and a reading changes nothing of the game.

**The commands.** `python matches/depth.py` and
`python matches/depth.py --seeds 5 6 7 8`. Taken side by side on four cores
they took 70 minutes each; going by the processor time each used, one alone
takes 35 to 40.

| | |
|---|---|
| board | 8 x 8, the default (**R2.1**) |
| budget | 320 points a side, the default (**R2.3.1**), the same for both armies of every fight |
| armies | made of cards: up to eight types, their statistics and cards, their units, the square each stands on and which carries the flag. Every one was accepted by the game before it fought |
| breeding | breeding 1 |
| size | the usual size: 4 runs of 63 generations of 16 new armies |
| seeds | 1, 2, 3, 4 for the first reading, and 5, 6, 7, 8 for the second |
| fights | 69,932 a reading: 60,032 to breed the armies, and 9,900 in the round robin of 100 champions |
| kept | `matches/depth/usual-1-2-3-4/` and `matches/depth/usual-5-6-7-8/`: what each was taken under, every army of its round robin as a file, and every fight of it |

An army is named for where it was bred: `r3g57` is the champion of generation
57 of run 3. The two readings use the same names for different armies, so an
army below is always said with its reading.

## The figures

| Figure | Seeds 1, 2, 3, 4 | Seeds 5, 6, 7, 8 |
|---|---|---|
| **Fair**: pairings that changed with the seat | 27 of 4,950 | 11 of 4,950 |
| **Decided**: fights that had a winner | 9,220 of 9,900 (93.1 in 100) | 8,755 of 9,900 (88.4 in 100) |
| **Tiers** | 2 of 5: bands 3 and 5 | 2 of 5: bands 3 and 6 |
| **Counters**, all champions | 17,031 of 130,190 threes (13.1 in 100) | 14,119 of 112,520 threes (12.5 in 100) |
| **Counters**, the last band | 233 of 1,429 threes (16.3 in 100) | 139 of 1,407 threes (9.9 in 100) |
| **Best all-rounder** | `r1g38`, won 85 and lost 10 of 99 | `r3g44`, won 88 and lost 3 of 99 |
| **Mix** | 10 armies, the largest share 21.0 in 100 | 9 armies, the largest share 22.5 in 100 |

**Fair.** The seat hardly matters. Of the 27 pairings that changed with it in
the first reading, each army won from one seat in 15, and in 12 one fight had
a winner and the other had none; of the 11 in the second, 4 and 7. Over all
the fights with a winner, the first seat won 4,617 and the second 4,603 in the
first reading, and 4,382 and 4,373 in the second.

**Decided.** About one fight in fifteen of the first reading and one in nine
of the second had no winner. They were fought again to see why. Of the first
reading's 680, 313 were drawn, both armies out of the game on the same turn
and half of them by turn 10; 354 stopped after fifty turns in which nothing
happened (**R7.7**); and 13 ran to the cap of 500 turns (**R7.6**). Of the
second's 1,145, 357 were drawn, 784 stopped after fifty quiet turns, and 4 on
a state that repeated (**R7.5**). So a third to a half of them are a race
that ended level, and the rest are armies that came to a stop.

**Where the readings differ.** They agree on the number of tiers and on the
size of everything else. They differ in which band is the second tier, in how
many fights had a winner (93 against 88 in 100), and in the counters of the
last band (16 against 10 in 100). A difference of that size between two sets
of rules would therefore mean nothing on one reading each.

## The ladder

Champions are sorted into bands by how long their run had been bred, each band
twice as long as the one before. A cell is the pairings a band won and lost
against an earlier one, counting only armies of runs it never met.

Seeds 1, 2, 3, 4:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 14-8 | | | | |
| 3 | 4 to 7 | 16 | **41-6** | 71-23 | | | |
| 4 | 8 to 15 | 24 | 57-10 | 101-30 | 175-91 | | |
| 5 | 16 to 31 | 24 | 58-12 | 114-24 | **206-70** | 239-160 | |
| 6 | 32 to 63 | 24 | 50-17 | 108-31 | 190-72 | 257-150 | 230-180 |

Seeds 5, 6, 7, 8:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 10-9 | | | | |
| 3 | 4 to 7 | 16 | **24-12** | 59-25 | | | |
| 4 | 8 to 15 | 24 | 34-29 | 90-43 | 147-116 | | |
| 5 | 16 to 31 | 24 | 33-30 | 89-41 | 153-96 | 203-171 | |
| 6 | 32 to 63 | 24 | 50-19 | 101-34 | **179-74** | 272-118 | 221-161 |

A tier is a band that wins twice for every once it loses against the tier
below, and the cells in bold are the ones that made a tier. What the tables
say:

- **There is a ladder.** Every band won more than it lost against every
  earlier band of runs it had never met: thirty comparisons of thirty, over
  the two readings. More breeding makes better armies, and not only better
  against the armies they were bred on.
- **It is short and it flattens.** Against the band just before it, a band
  won 64, 76, 66, 60 and 56 in 100 of the pairings with a winner in the first
  reading, and 53, 70, 56, 54 and 58 in the second. The first seven
  generations are worth a tier. After that it takes two or three doublings
  of breeding to win twice as often as lose.
- **The second reading's first tier stands on the line**: 24 won and 12 lost
  is exactly twice. One pairing the other way and that reading has one tier.
  Its second band could not be judged at all: 19 of its 24 pairings with the
  first band had a winner, and 20 are asked.
- **A run's own record flatters it.** Against earlier bands of its own run a
  band won 81-0, 125-11 and 119-13 where against other runs it won 175-91,
  239-160 and 230-180 (the first reading; the second is alike). A champion is
  chosen for beating its own run's champions, and much of what it learns is
  how to beat them and nobody else. This is why tiers are counted against
  other runs only.
- **What an army is counts for as much as how long it was bred.** In the
  second reading the four first champions, each the best of sixteen fresh
  armies, lost only 34-29 and 33-30 to bands 4 and 5 of other runs. Run
  against run over all their champions, one run of that reading lost to each
  of the others by more than two to one, and in the first reading run 3 beat
  run 4 by nearly two to one, run 4 beat run 1 by a little, and runs 1 and 3
  were level.

## Counters and the mix

About one three in eight of champions beat each other in a circle, and at the
top it does not go away: 16 in 100 of the last band's threes in the first
reading and 10 in 100 in the second. A game of dice would have 25 in 100, and
a game that is all ladder none.

The mix is shares of armies such that no army wins against it more often than
it loses. It is played out and not solved: the army that does best against it
gains 0.009 of a pairing in the first reading and 0.011 in the second.

The mix of seeds 1, 2, 3, 4. Every run has an army in it:

| Share in 100 | Army | Its record | What it fields | The kind |
|---|---|---|---|---|
| 21.0 | `r2g51` | 72-20 | 10 Hunter 6/1/13/3, 5 Wall 0/10/0/0, 2 Post 1/10/6/1 | a swarm of ten cheap hunters that go for the flag; its own flag on a wall of health 10 at its own edge |
| 15.5 | `r4g31` | 70-16 | 6 Lance 5/8/11/8, 2 LanceB 8/9/14/8, 3 Post 4/2/7/2 | sturdy lances sent by a post; the flag on a lance that stays at its own edge |
| 10.4 | `r1g57` | 75-17 | 5 Hunter 10/6/19/4, 2 Lance 5/7/11/7, 15 walls of 5 and 2 points, 1 Turret | hunters of attack 10 that go for the flag, and cheap walls; its own flag on a wall among the walls |
| 10.0 | `r2g19` | 78-18 | 5 Lance 10/10/17/7, 1 LanceB 9/2/11/7, 24 Wall 0/1/0/0, 1 Turret, 1 Post | every square of its half filled: twenty-four walls of one point each round the flag, and five lances of attack 10 sent for the other |
| 8.6 | `r3g11` | 63-35 | 4 Lance 10/7/18/9, 4 Explorer 4/7/8/5, 1 Post 4/8/14/1 | four lances of attack 10 sent by a post, and explorers |
| 8.6 | `r3g57` | 85-10 | 3 Lance 10/7/16/9, 3 Hunter 6/2/8/3, 3 vanguards, 6 Wall 0/6/0/0 | three lances of attack 10 that order each other to the flag, with no post, and hunters; its own flag stands in the corner beside walls |
| 8.4 | `r4g51` | 65-26 | as `r4g31`, with two dearer posts for its three | as `r4g31` |
| 6.9 | `r4g44` | 75-21 | as `r4g31`, with two dearer posts for its three | as `r4g31` |
| 6.5 | `r1g38` | 85-10 | 6 Hunter 10/6/19/4, 17 walls of 5 and 2 points, 1 Post | as `r1g57`. The best all-rounder |
| 2.4 | `r1g63` | 78-12 | 5 Hunter 10/6/17/4, 2 Lance, 23 walls, 1 Turret | as `r1g57` |

The mix of seeds 5, 6, 7, 8:

| Share in 100 | Army | Its record | What it fields | The kind |
|---|---|---|---|---|
| 22.5 | `r4g31` | 60-25 | 4 Hunter 9/6/16/2, 3 Lance 3/8/16/9, 2 Turret 5/2/10/1, 4 Post 0/4/6/1 | hunters of attack 9 that go for the flag; its own on a post at its own edge |
| 18.3 | `r3g51` | 79-13 | 7 Lance 10/4/13/9, 2 Post 4/9/9/3 | lancers and a commander: seven lances of attack 10 and health 4 sent by a post, which carries the flag in the corner |
| 13.4 | `r3g25` | 65-30 | 5 Hunter 8/7/15/6, 4 Lance 5/5/9/7, 1 Turret 3/10/8/0, 1 Post | hunters and lances; the flag on a turret of health 10 |
| 12.6 | `r4g51` | 77-13 | 3 Lance 10/7/18/7, 6 Hunter 5/3/12/3, 3 Wall 0/9/0/0, 2 Post | lances of attack 10 and light hunters; the flag on a wall of health 9 |
| 12.3 | `r3g63` | 86-5 | as `r3g51` | lancers and a commander |
| 6.4 | `r2g44` | 49-33 | 4 Vanguard 4/10/12/3, 5 Lance 3/6/15/7, 7 Wall 0/4/0/0, 1 Post | lances of attack 3 sent for the flag and a line of health 10 that advances; its own flag on a wall among walls |
| 3.5 | `r1g11` | 68-15 | 5 Vanguard 7/8/13/3, 3 Lance 8/2/19/8, 1 Turret, 2 Post | a line that advances, and lances sent for the flag |
| 3.3 | `r2g07` | 29-62 | a light army of five types | in the mix for one thing: it beats all three armies of lancers |
| 3.2 | `r3g57` | 85-11 | as `r3g51`, with one unit more | lancers and a commander |

Its best all-rounder, `r3g44` (3 Lance 5/5/9/7, 3 Turret 5/10/8/4, 4 Hunter
8/9/15/8, the flag on a Turret), lost three pairings of 99 and holds less than
one part in 100 of the mix: the three it lost were to `r3g51`, `r3g63` and
`r4g31`, which between them hold more than half of it.

Every army of either mix wins by going for the flag. Fought again and watched,
each took the flag in its owner's half of the board in at least 86 of 100 of
the fights it won. And of the fights they lost, all but six in the two
readings together ended with their own flag falling on the square it began
on.

## What the armies became

Counted over the champions of each band, first reading and then second:

| | Band 1 | Band 2 | Band 3 | Band 4 | Band 5 | Band 6 |
|---|---|---|---|---|---|---|
| attack of a unit that fights, seeds 1-4 | 2.5 | 3.7 | 3.9 | 4.3 | 5.9 | 6.1 |
| attack of a unit that fights, seeds 5-8 | 3.7 | 3.7 | 5.2 | 5.4 | 5.8 | 6.1 |
| its health, seeds 1-4 | 7.3 | 6.5 | 7.1 | 7.5 | 6.7 | 5.6 |
| its health, seeds 5-8 | 5.6 | 5.7 | 4.7 | 4.9 | 5.8 | 6.2 |
| units in 100 that are walls, seeds 1-4 | 5 | 3 | 0 | 0 | 14 | 36 |
| units in 100 that are walls, seeds 5-8 | 0 | 0 | 0 | 5 | 3 | 15 |
| rows between the flag and its own edge, seeds 1-4 | 2.0 | 1.4 | 0.8 | 0.7 | 0.2 | 0.5 |
| rows between the flag and its own edge, seeds 5-8 | 0.5 | 1.1 | 0.8 | 0.6 | 0.2 | 0.3 |

- **Attack is what breeding buys.** The attack of the units that fight more
  than doubled in the first reading and rose by two thirds in the second. Of
  the ten best records of each reading, eight field a type of attack 9 or 10.
- **A fight is a race to a flag that stands still.** The fights with a
  winner were fought again and watched. All but 37 of the first reading's
  9,220 and 10 of the second's 8,755 ended with a flag falling. It fell in its
  own half of the board in 93 and 97 of 100 of them, and on the very square
  its carrier began on in 79 and 92 of 100. What took it was a lance or a
  hunter, in 93 and 88 of 100. The median fight with a winner ends on turn 10,
  95 in 100 of them by turn 20, and none lasted past turn 48. The armies do
  meet on the way: of its eleven or so units that are not walls the winner
  lost 4.0 a fight in the first reading and 5.6 in the second, and the loser
  5.8 and 7.2. But no fight of either reading was won by an army whose units
  all stood where they began.
- **Walls came late, and as cover.** A wall costs its health and nothing
  else, so a point or two buys a square that has to be struck or gone round.
  In the last band of the first reading a third of all units are walls, most
  of them of two, five and six points, and 8 of its 24 champions carry the
  flag on a wall; in the second a seventh are walls, and 7 of 24 carry the
  flag on one. They are there to be in the way of the other army's race, and
  nothing guards them.
- **The programs stayed small.** The stock lists use three of the eighteen
  conditions and eight of the thirty-one actions. A type that thinks holds
  about three cards and five at the most, of sixteen allowed. In the last
  band, 32 of the 66 such types of the first reading and 18 of the 77 of the
  second hold a card from outside the stock lists - a signal heard, the flag
  within reach, a step back, an order to meet the nearest enemy - and a
  quarter of them in the first reading and half in the second still hold a
  stock list exactly as it was given. What changed more was statistics,
  numbers on cards, squares and how many of each.

## The armies the game ships, against the champions

Beside the readings, and not one of them: the six doctrines under
`campaign/doctrines/` that are written as armies were fought against the
hundred champions kept from each reading and against each other, every pairing
from both seats, as a reading fights. That is what entering them lists, less
the breeding, since the same seeds breed the same champions:
`python matches/depth.py --enter src/board_game_concept/campaign/doctrines/lancers.yaml`
and so on. Their programs are written in C by hand, and none spends more than
318 of its 320 points. These fights are not in the kept folders, and neither
is what was seen of a fight above by fighting it again: how it ended, where
the flag fell and to what. Both can be had again from the armies that are
kept.

| Doctrine | What it fields | Among the champions of seeds 1-4 | Among those of seeds 5-8 |
|---|---|---|---|
| Fugitive | 11 Lance 8/2/10/4, the flag on a Runner that walks the back row | won 93, lost 7 of 105: 1st of 106 | won 89, lost 13: 4th |
| Executioner | 9 Exec 10/4/12/4, the flag on a Keep | won 94, lost 11: 2nd | won 89, lost 14: 5th |
| Heavies | 7 Heavy 5/10/15/4, a Keep and a Runner | won 81, lost 18: 8th | won 83, lost 12: 6th |
| Lancers | 11 Lance 8/2/10/4, the flag on a Keep | won 80, lost 19: 9th | won 84, lost 17: 8th |
| Runners | 14 Runner 2/4/10/5, the flag on a Keep | won 55, lost 39: 42nd | won 47, lost 50: 61st |
| Bulwark | 8 Wall 0/10/0/0, 4 Heavy, a Keep, a Runner and a Scout | won 7, lost 64: 96th | won 2, lost 51: 89th |

Three things follow. Breeding is a weak player: four armies written by hand
stand level with the best that 63 generations found, so a reading is the
least depth the game has. The one doctrine built to defend is in the last
fifth of both, where the two built of eleven lances are in the first ten of
both. And a flag that moves is worth a great deal where every other flag is
taken on the square it began on: the Fugitive is the Lancers with the flag on
a runner that walks the back row, and of their 24 pairings with the last band
the Lancers won 13 in each reading and the Fugitive 21 and 18. The last band
had begun to answer the Lancers - they lost 9 of those 24 in each reading and
no more than 4 with any band before - and had no answer to the flag that
walks.

## What it says of the questions still open

**Is there a ladder?** Yes, of two tiers so far. That is far from a game a
player can climb for years, and it is not nothing: the made-up game that is
all counters reads no tier at this size from 381 sets of seeds in 400, and
the one that is all ladder reads five. Whether a third tier lies past 63
generations is a question for the long size.

**Is there one army that wins everything?** No. The best single army lost 10
pairings of 99 in one reading and 3 in the other, and the second of those
holds less than one part in 100 of the mix, because what beats it is what
the mix is mostly made of. The largest share of either mix is under a quarter.

**Are lances too strong?** Units of high attack sent straight for the flag
are the best thing these rules have. A type bred from Command's soldier,
which the meter names Lance, took the flag in 60 of 100 of the first reading's
fights with a winner and in 54 of the second's, and a hunter in 32 and 34.
Eight of the ten best records of each reading field such a type at attack 9
or 10, the game's own Lancers and Fugitive are in the first ten of both, and
`r3g63` of the second reading - seven lances and a commander - lost 5 pairings
of 99. What beat it was not a defence. All five armies that did took its flag
with a hunter, on turns 9 to 15: they were quicker.

**Does anything defend?** Not that breeding found, and not as shipped. A flag
that is reached is taken where it stood, and nothing was bred that holds the
ground in front of it. The cards for it are there - an order to guard the
flag, to form a line, to meet the nearest enemy - and by the last band a few
types of each reading hold one. Cover is bought with cheap walls, and the flag
is often hidden on a wall or a turret of health 9 or 10 on the back row. A
rule that is meant to make defence pay - armour, sight - can be judged by
whether an army like the Bulwark leaves the bottom, whether fights last longer
than ten turns, and whether flags stop falling on the square they began on.

**Is it fair?** By seat, yes: one pairing in 180 changed with it in the first
reading, and one in 450 in the second.

**How big is the room for new plans?** Wider than it is deep, as far as
breeding went. The mix has several kinds in it and a run finds its own. But
every one of them is the same plan - reach the flag first - carried out by
different units from different squares. The armies at the top differ in
statistics, numbers and squares far more than in what their programs do, and
by generation 63 the breeding had only begun on the cards past the stock
lists.

**What a change is measured by.** Under the same breeding and from the same
seeds: Tiers, and the table of bands behind it; the counters of the last band;
the largest share of the mix; and besides the figures, how long a fight
lasts, where the flags fall and where a defending army places. On two readings
before and two after, since one reading differs from another by as much as is
written above.

**The sizes** stay as they are. Sixteen new armies a generation kept every run
climbing against its own past to the end, and the last doubling still won 56
and 58 in 100 against the one before, so the breeding had not run dry at 63
generations. Four runs leave the second band 24 pairings with the first, which
is too few to judge the first step by, and that step is not where the
interest is.

## What a reading is not

- **It is a floor.** Only armies of cards are bred, by small changes from
  stock types, and the best of sixteen is a weak way to search. What breeding
  did not find may still be there.
- **The smallest bands can mislead.** A run has one champion in the first band
  and two in the second. On a made-up game with no ladder at all, 19 sets of
  seeds in 400 read a tier or two at the second and third bands, and none
  read one later. Both readings here have their first tier at the third band,
  the first of them by 41 to 6; their second tiers are of 288 pairings each.
- **A program in C that loops is not held to its compute** before it is
  fielded, as a program made of cards is, because it has no dearest turn to be
  held to. The game stops it at its cap, as it does for a person who fields
  one. No army bred is written in C.
- **Nothing here is a level.** These armies were bred to beat each other at
  equal points with everything unlocked, and say nothing of what a campaign
  level allows.

## Taking it again

```
python matches/depth.py                    # the first reading
python matches/depth.py --seeds 5 6 7 8    # the second
```

Each writes its folder again: the same armies and the same results, fight for
fight, for as long as the rules and the breeding are the same, under the name
of the commit it was taken at. After a change to the rules they will differ.
This write-up is then of superseded rules and says so at its head, and the
tests hold it to that by fighting some of its results again.
