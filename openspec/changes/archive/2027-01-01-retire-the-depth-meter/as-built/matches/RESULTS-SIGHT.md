# Whether units should see: the readings of sight

Readings of the depth meter, `matches/depth.py`, with sight in the game as the
change `let-units-see` proposes it. A unit type may buy a sight of one, two or
three steps for 4, 12 or 24 points. A unit of it sees where enemies stand
within that many steps, and not what they are unless its army has fought
their type. A type that sees gives up moving, fighting or thinking: one that
sees, strikes and thinks is a sentry, and is never moved. The readings are set
beside the two of today's rules that `matches/RESULTS-DEPTH.md` keeps, from
the same seeds, and beside a third of each taken for this.

Sight is not adopted. The change was closed on 1 January 2027 and is
archived with its readings, under
`openspec/changes/archive/2027-01-01-let-units-see/`. The rule is not in the
game: it was built so that it could be read, and taken out again when the
change was closed. What was built is kept beside the readings, as
`readings/sight-as-built.patch`.

What they say, in short. By the table of the proposal, sight as proposed is
not adopted. From three sets of seeds the game with sight reads a tier
deeper than today's once, the same once and a tier shallower once. The
ladders could not have said more than that. A sight that costs what sight
costs and does nothing reads a tier deeper too, each round robin fought
again with nobody seeing has the ladder it had, and today's game read three
times finds one tier, one and two.

What was measured directly is plainer. Seeing changed no fight for half of
the armies that bought it, and of the rest nearly twice as many were worse
for it as better. Three armies written by hand to use sight did no better
than themselves blindfolded, and none did better than a twin that sees
nothing. Neither of the two plainer rules reads deeper. Giving nothing up
for sight bred the same armies, and two steps of sight for every unit
changed one fight in six of today's champions and left the ladder where it
was.

The reason is in the rules as they stand. Every flag is shown to everybody
from the first turn, so an attacker has nothing to look for. A sighting says
where an enemy stood a turn ago, so a defender sent at it by a card arrives
where the enemy was. And a program that does better than a card, and goes to
stand where a seen enemy will step, was written and tried: it is better for
seeing, and no better than the same guard standing still and seeing nothing.
On this board the squares beside a flag can be held by standing on them.

## What was measured

**The code.** Commit `7e3611f` (1 January 2027), which has sight as the
change proposes it in the rules, the command line and the served interface,
and a meter that breeds units that see. The workshop, the board and the
campaign know nothing of sight at that commit: they were to be built only if
sight was kept. It is the commit before it, `bc8aa06`, with
`readings/sight-as-built.patch` on it, and the commit that closed the change
has the game of `bc8aa06` again.

**The commands.** At that commit, `python matches/depth.py` and the same with
`--seeds 5 6 7 8`. They took 41 and 62 minutes on four cores, the second with
other work beside it. Each was then taken again with
`--enter openspec/changes/archive/2027-01-01-let-units-see/armies/*.yaml`,
without breeding its champions a second time: a fight the first reading had
fought was given the result it had there. A third reading, with
`--seeds 9 10 11 12`, took 46 minutes, and today's game was read from those
seeds too, at commit `bc8aa06`, the last before sight.

| | |
|---|---|
| board, budget, breeding, bench, held back, size | as the readings of today's rules: 8 x 8, 320 points a side, breeding 4, the five armies of `matches/bench/`, the six doctrines held back, and the usual size of 4 runs of 63 generations of 16 new armies |
| seeds | 1, 2, 3, 4 for the first reading, 5, 6, 7, 8 for the second, and 9, 10, 11, 12 for the third, which the judging came to ask for |
| fights | 112,562 a reading, and 113,924 with the six armies entered |
| kept | `openspec/changes/archive/2027-01-01-let-units-see/readings/`, with a README that says what each folder is |

**What the breeding was given.** Where the game has sight, a fresh army may
begin with three more kinds of type: a scout that sees, with the explorer's
cards and no attack; a watch post, which does nothing but see; and a sentry,
a headquarters that sees and strikes back, with the alarm of Command 7 first
among its cards. A change to an army may move how far a type sees, as it may
move any statistic. Nothing else of the breeding is changed.

**A blindfold.** The figures of a reading say how the armies it bred stand to
each other. They do not say why. So one more thing was measured, with a
script kept beside the readings, `patches/blindfold.py`: a seat can be
blindfolded. Its army is the same army, at the same cost, its sentries are
still never moved, and its units see nothing. An army that sees was fought
again blindfolded against every other army of its round robin, and the
difference between its two records is what seeing was worth to it. And a
whole round robin was fought again with both seats blindfolded, which is the
same armies in a game where sight is bought and does nothing.

## How it was to be judged

The proposal adopts sight if the reading shows more tiers than no sight or a
steeper climb between the same bands, with counters still at the top and
armies that see and armies that do not both in the mix. Before any reading
was taken that was made countable, and committed with the code:

- **Deeper, on one set of seeds.** More tiers than today's reading of those
  seeds, or as many and a climb at least 5 points in 100 steeper. The climb
  is what later bands won of the pairings with earlier ones that had a
  winner.
- **More of a ladder.** Deeper on both sets of seeds. Deeper on one and no
  shallower on the other settles nothing, and both rules are then read from
  a third set of seeds, 9 to 12.
- **Counters still at the top.** At least half of today's share of threes
  that beat each other in a circle, in the last band.
- **Both in the mix.** Armies that see hold between 10 and 90 parts in 100 of
  the mix no army beats.
- **Bred well enough to say.** A reading whose champions are short of plain
  play, or lose to the last band of today's reading from the same seeds, is
  taken again at the long size before it is judged.
- And the two things the health cap was held to: the seat changes fewer than
  1 pairing in 100, and at least 4 fights in 5 have a winner.

## The figures

| Figure | Today, seeds 1-4 | Sight, seeds 1-4 | Today, seeds 5-8 | Sight, seeds 5-8 |
|---|---|---|---|---|
| **Fair**: pairings that changed with the seat | 25 of 6,105 | 6 of 6,105 | 12 of 6,105 | 21 of 6,105 |
| **Decided**: fights that had a winner | 10,526 of 12,210 (86.2 in 100) | 10,692 of 12,210 (87.6 in 100) | 10,319 of 12,210 (84.5 in 100) | 10,927 of 12,210 (89.5 in 100) |
| **Tiers** | 1 of 5: band 5 | 2 of 5: bands 3 and 5 | 1 of 5: band 6 | 1 of 5: band 6 |
| **Climb**: what later bands won of earlier ones | 66.7 in 100 (1,723-862) | 71.0 in 100 (1,894-772) | 68.4 in 100 (1,730-800) | 63.6 in 100 (1,709-976) |
| **Counters**, all champions | 16,468 of 107,656 threes (15.3 in 100) | 14,279 of 110,443 threes (12.9 in 100) | 10,803 of 99,247 threes (10.9 in 100) | 16,865 of 120,165 threes (14.0 in 100) |
| **Counters**, the last band | 177 of 1,147 threes (15.4 in 100) | 284 of 1,258 threes (22.6 in 100) | 178 of 1,282 threes (13.9 in 100) | 231 of 1,544 threes (15.0 in 100) |
| **Best all-rounder** | `r1g38`, won 88 and lost 6 of 110 | `r4g44`, won 88 and lost 11 of 110 | `r3g63`, won 102 and lost 6 of 110 | `held-executioner`, won 98 and lost 10 of 110 |
| **Mix** | 14 armies, the largest share 10.9 in 100 | 8 armies, the largest share 21.7 in 100 | 6 armies, the largest share 23.0 in 100 | 9 armies, the largest share 22.0 in 100 |
| **Bench**: the last band against the bench | won 67 and lost 36 of 120 | won 88 and lost 25 of 120 | won 86 and lost 16 of 120 | won 75 and lost 33 of 120 |
| **Bench**: the last band against the armies held back | won 72 and lost 53 of 144 | won 72 and lost 66 of 144 | won 114 and lost 26 of 144 | won 57 and lost 69 of 144 |
| **Sight**: champions that see | none to buy | 25 of 100, and 480 points spent on it | none to buy | 47 of 100, and 1,044 points |
| **Sight**: of the last band | none to buy | 7 of 24, and 92 points | none to buy | 13 of 24, and 204 points |
| **Sight**: the share of the mix that is armies that see | none to buy | 42.8 in 100 | none to buy | 37.2 in 100 |

The ladder with sight, each band against each earlier one, with the cells
that made a tier in bold. Seeds 1, 2, 3, 4:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 13-9 | | | | |
| 3 | 4 to 7 | 16 | **30-12** | 41-36 | | | |
| 4 | 8 to 15 | 24 | 48-10 | 84-35 | 149-94 | | |
| 5 | 16 to 31 | 24 | 63-6 | 106-16 | **210-48** | 253-155 | |
| 6 | 32 to 63 | 24 | 64-8 | 113-13 | 225-41 | 274-112 | 221-177 |

Seeds 5, 6, 7, 8:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 12-11 | | | | |
| 3 | 4 to 7 | 16 | 17-28 | 36-40 | | | |
| 4 | 8 to 15 | 24 | 35-30 | 63-55 | 137-112 | | |
| 5 | 16 to 31 | 24 | 44-23 | 80-45 | 168-93 | 246-163 | |
| 6 | 32 to 63 | 24 | **50-14** | 88-33 | 181-54 | 286-119 | 266-156 |

**By the judging as it was written.** On seeds 1 to 4 sight reads deeper: two
tiers against one. On seeds 5 to 8 it reads the same: one tier each, and a
climb 4.8 points lower, which is inside the 5 that count as the same. The
counters are still at the top, armies that see hold 43 and 37 parts in 100 of
the mix, the seat changed 1 and 3 pairings in a thousand, and 87.6 and 89.5
fights in 100 had a winner. So every bar that can be passed on one reading
was passed, and the ladder is deeper on one set of seeds and no shallower on
the other, which by what was written settles nothing and asks for a third set
of seeds.

The second reading is also not bred well enough to say. Its last band lost
more pairings than it won against the armies held back, 57 to 69, where
today's won 114 and lost 26, and the best all-rounder of its round robin is a
doctrine the game ships. Fought against the last band of today's reading in
the game with sight, the last band with sight won 340 pairings and lost 170
from seeds 1 to 4, and won 138 and lost 389 from seeds 5 to 8. So one
breeding with sight in it bred armies that beat today's two pairings to one,
and the other bred armies that lost to today's nearly three to one.

What follows is what was done to find out whether the tier gained and the
strength lost are sight's doing. Neither is: a breeding in which nothing was
ever seen gained the tier and lost the strength as well.

## The same armies with nobody seeing

Each round robin was fought again by the same 111 armies with both seats
blindfolded.

| Figure | Seeing, seeds 1-4 | Blindfolded, seeds 1-4 | Seeing, seeds 5-8 | Blindfolded, seeds 5-8 |
|---|---|---|---|---|
| **Fair** | 6 of 6,105 | 6 of 6,105 | 21 of 6,105 | 21 of 6,105 |
| **Decided** | 10,692 of 12,210 | 10,682 of 12,210 | 10,927 of 12,210 | 10,781 of 12,210 |
| **Tiers** | 2 of 5: bands 3 and 5 | 2 of 5: bands 3 and 5 | 1 of 5: band 6 | 1 of 5: band 5 |
| **Climb** | 71.0 in 100 (1,894-772) | 71.0 in 100 (1,888-772) | 63.6 in 100 (1,709-976) | 64.3 in 100 (1,691-939) |
| **Counters**, the last band | 284 of 1,258 threes (22.6 in 100) | 244 of 1,206 threes (20.2 in 100) | 231 of 1,544 threes (15.0 in 100) | 241 of 1,512 threes (15.9 in 100) |
| **Best all-rounder** | `r4g44`, 88 and 11 | `r4g44`, 88 and 11 | `held-executioner`, 98 and 10 | `held-executioner`, 98 and 10 |
| **Mix** | 8 armies, the largest 21.7 in 100 | 12 armies, the largest 13.6 in 100 | 9 armies, the largest 22.0 in 100 | 9 armies, the largest 22.0 in 100 |
| **Bench**: the last band against the bench | 88 and 25 | 87 and 26 | 75 and 33 | 75 and 33 |
| **Bench**: against the armies held back | 72 and 66 | 73 and 65 | 57 and 69 | 57 and 69 |
| The last band against the last band of today's reading, of 576 pairings | 340 and 170 | 345 and 170 | 138 and 389 | 139 and 388 |
| The share of the mix that is armies that field a unit that sees | 42.8 in 100 | 40.6 in 100 | 37.2 in 100 | 37.2 in 100 |

The ladder is the same ladder. The two tiers from seeds 1 to 4 are there
with nobody seeing, and no cell of the ladder moved by more than 8
pairings. From seeds 5 to 8 no cell moved by more than 13, and the one tier
is found a band earlier, on a cell that stood at the edge: the fifth band
won 44 pairings of the first and lost 23 seeing, and won 43 and lost 20
blindfolded, which is twice as many. The champions from seeds 5 to 8 lose
to plain play and to today's champions by the same margins with nobody
seeing. And the armies that field a unit that sees hold the same share of
the mix when it sees nothing: they are in the mix for what else they are.

So the judging written down beforehand would pass a statistic that does
nothing. That was then tried outright, and it did: see *A sight that does
nothing* below. The third reading was fought again in the same way, and is
under *A third set of seeds*.

## What seeing was worth to the armies that see

Each of the 106 champions of the three readings that field a unit that sees
fought its 110 pairings again blindfolded.

| | Seeds 1-4 | Seeds 5-8 | Seeds 9-12 |
|---|---|---|---|
| Champions that see | 25 | 47 | 34 |
| Of them, those with no fight that ended otherwise blindfolded | 17 | 22 | 15 |
| Their fights that ended otherwise blindfolded | 434 of 5,500 | 733 of 10,340 | 1,290 of 7,480 |
| Of those, with another winner | 148 | 328 | 408 |
| Champions for which seeing won more pairings, net, than it lost | 3 | 2 | 10 |
| Champions for which it lost more | 2 | 19 | 8 |
| What seeing was worth in all, in pairings won less pairings lost | 0 | 131 fewer | 47 more |

Over the three, 54 of the 106 had no fight end otherwise, 15 were better for
seeing and 29 worse, and seeing was worth 84 pairings fewer in all.

What a champion did with what it saw depends on its cards, and the armies
sort into four kinds by them:

| What its cards do with what the army knows | Champions | Worth in all | Better for seeing | Worse |
|---|---|---|---|---|
| Nothing: no card asks after an enemy, and none explores | 33 | 0 | 0 | 0 |
| A card explores, and none asks after an enemy | 44 | 38 more | 12 | 12 |
| A card asks whether an enemy is near, or steps towards or away from one | 7 | 0 | 1 | 2 |
| The alarm: a card orders a squad to meet the nearest enemy | 22 | 122 fewer | 2 | 15 |

- **For many it is weight.** Thirty-three champions carry a unit that sees
  and have no card that reads what it sees. Their sight cost them 4 to 72
  points and changed no fight. A third of them are one run from seeds 1 to
  4, which had a watch post by its ninth generation and kept one to its
  last.
- **Where a card explores, seeing moves the explorer about.** A square that
  has been seen is no longer unknown, so a unit that walks at what is
  unknown walks somewhere else. In five later champions of that same run
  the explorer carries the flag, so seeing moves the flag. It was worth 14,
  13 and 1 pairings to three of them, cost a fourth 25, and left the fifth
  level. From seeds 9 to 12 it came out ahead, by 45 pairings over 22
  champions, and all 45 are three armies: the first three champions of one
  run, which won 4, 4 and 8 of their 110 pairings blindfolded and 10, 10
  and 15 seeing. The other nineteen come to nothing between them, six
  better and eight worse. Over the three readings as many champions of
  this kind were worse for seeing as better. That is no use of a sighting.
- **The alarm makes its army worse.** The sentry the breeding is given has
  the card Command 7 teaches: when an enemy is near my flag, everyone is to
  meet it. All 22 champions that have it are from seeds 5 to 8, sixteen of
  them one run that carried it from its first generation to its last. Of
  the 22, 15 were worse for seeing and two better, by 122 pairings fewer
  in all. With sight the alarm rings for an enemy that has only been seen,
  and the army turns round. Against the Heavies, one of these champions
  had its last lance a step from the enemy flag on turn 10. Its sentry had
  seen a heavy two squares off, the alarm called the lance home, and its
  own flag fell on turn 13. Blindfolded, the lance took the enemy flag on
  turn 11.

The alarm is not why that reading's champions are weak. They are as weak
with nobody seeing, as the table above has it. Against the last band of
today's reading the run that carried the alarm did worst, 12 pairings won
and 126 lost, and the other three lost as well: 32 to 98, 40 to 91 and 54
to 74.

## The armies written by hand

Breeding is a weak player, and the stock doctrines it starts from have no
card that asks what the army knows. So six armies were written by hand
before any reading was taken, and entered in both: three that use sight, each
beside a twin that spends the same budget and sees nothing. Each record is
of 116 pairings. *Blindfolded* is the army that sees, fought again seeing
nothing.

| Army | What it is | Seeds 1-4: as written | Blindfolded | Blind twin | Seeds 5-8: as written | Blindfolded | Blind twin |
|---|---|---|---|---|---|---|---|
| alarm | Lances sent at the flag, three spears that guard a keep, and a keep that sees three steps and calls the spears out to meet what comes within three squares. The twin's keep sees nothing | 37-52 | 40-55 | 40-55 | 61-42 | 60-41 | 60-41 |
| pickets | Thirteen cheap soldiers that walk at the flag and turn on an enemy known within three squares, and two watch posts that see three steps. The twin has fifteen soldiers and a second wall | 36-75 | 33-73 | 57-47 | 33-68 | 50-56 | 53-56 |
| outriders | Eight hunters that go at the nearest known enemy within six squares and at the flag when there is none, and two scouts that see two steps. The twin's scouts see nothing, and it has a ninth hunter | 21-91 | 28-73 | 33-67 | 32-72 | 52-60 | 53-59 |

No army did better for seeing. The alarm, written to call out only the
guards, came out level with itself blindfolded. The pickets are worse two
ways. From seeds 1 to 4 the two watch posts cost them two soldiers and a
wall, and they stand 50 pairings behind their twin with or without what the
posts see. From seeds 5 to 8 the posts cost them little and the seeing cost
them 29: soldiers that turn on what is seen do not get to the flag. For the
outriders it is the seeing both times, 25 and 32 pairings. A pack that goes
at what its scouts find is slower to the flag: in 40 of its fights from
seeds 5 to 8, its hunters stood further from the enemy flag over turns 3 to
10 in 19 when they could see, and nearer in 12.

## Why seeing is worth so little here

These are readings of the rules and of the fights, not figures of the meter.

**There is nothing to look for.** A flag is the one thing shown without
contact (**R6.5**): every army knows where every flag stands from the first
turn, and the fight is a race to it. What an attacker would scout for, it is
told.

**A sighting is a turn old.** A unit sees when a turn has been resolved, and
every unit moves at once on the next. So a defender sent at an enemy that
was seen steps to where it stood. One fight shows it: the bench's lances in
the first seat against the alarm army, which lost on turn 10. At the end of
turn 7 its keep saw the last lance three squares off, with the last spear
standing on the square beside it. On turn 8 the spear stepped onto the
square the lance had just left. On turn 9 it did so again. On turn 10 it did
so a third time, and the lance took the flag from the square in front of
it.

**No card stands in the way.** The cards that use a known enemy are *an
enemy is known within N squares*, *the nearest enemy is near my flag*, *step
towards* and *away from the nearest known enemy*, and the order *meet the
nearest enemy*. Each goes to where an enemy is known to be or leaves it. None
puts a unit on the square an enemy must come through, which is the one
thing seeing a turn early could buy. And a unit that walks at a flag by the
cards takes its last step down the flag's column, unless it set out from
the flag's own row or one of its own was in its way. So a wall on the
square in front of the flag is in its way without anybody seeing anything.

**The swap leaves little to see with.** A type that sees and fights cannot
move, so the unit that could act on a sighting is never the one that has it.
The breeding found the swap easy to live with: it made watch posts of walls
and sentries of headquarters and turrets, which stand still anyway. It found
nothing to do with what they saw.

## A guard that stands where a seen enemy will step

The reasons above say what cards cannot do with a sighting. A program can
do more: one written in C reads everything its army knows, and a unit that
walks at a flag takes the longer leg first, so where it will step next can
be worked out from where it stands. So one more army was written, after the
readings, to give sight the use the cards cannot. It has a keep that sees,
five lances sent at the flag, walls, and three guards by the keep whose
program works out where the enemy nearest them will step on its way to the
flag, and goes to stand there.

Beside it are two others with the same units on the same squares. In one
the keep sees nothing and the points are in walls. In the other the guards
have no program to speak of: they stand where they began. Each fought the
117 armies of each round robin in both seats, and those that see fought
them again blindfolded. The armies, the two programs and the records are
under `openspec/changes/archive/2027-01-01-let-units-see/readings/guards`.

| The guards | The keep sees | Walls | Seeds 1-4: won and lost | Blindfolded | Seeds 5-8: won and lost | Blindfolded |
|---|---|---|---|---|---|---|
| go where the enemy will step | three steps | 2 | 48-46 | 42-57 | 75-27 | 70-31 |
| go where the enemy will step | two steps | 3 | 55-35 | 47-41 | 81-21 | 75-25 |
| go where the enemy will step | one step | 4 | 56-35 | 53-39 | 75-27 | 72-29 |
| go where the enemy will step | nothing | 4 | 53-39 | | 72-29 | |
| stand where they began | nothing | 4 | 55-33 | | 74-25 | |
| stand where they began | nothing | 3 | 57-34 | | 79-21 | |
| stand where they began | nothing | 2 | 52-37 | | 75-24 | |

Seeing pays this guard every time, by 5 to 17 pairings of 117 over itself
blindfolded. At one step and at two it also beats the twin that sees nothing
and has the points in walls, on both sets of seeds. So a program can use a
sighting where a card cannot.

And standing still does as well. With the same walls, the guards that never
move and see nothing came out within three pairings, won less lost, of the
guards that see and move in five of the six comparisons, and thirteen ahead
in the sixth. What seeing bought the moving guard is what moving had cost
it. One fight shows it, against the bench's lances. The guard that stood
still was walked into by the last lance on turn 8, and the lance fell there.
The guard that moved without seeing had gone after lances its army had
fought, and was five squares from its keep when the flag fell behind it on
turn 10. The guard that moved and saw was still on its square when the
lance came, and the fight ended as it did for the guard that never left.

It is one army and one program, written by the hand that wrote this, and a
better program may do more. What it shows is why the cards are not the whole
of the reason. The keep has three squares beside it, a wall holds one for
10 points, and whatever comes at the flag comes through one of them. There
is nothing for a guard to be told that standing there does not already
answer.

## A sight that does nothing

The blindfold says what seeing is worth to armies once they are bred. It
does not say what seeing did to the breeding. So the breeding of sight as
proposed was taken again, from seeds 1 to 4 and from seeds 5 to 8, with both
seats blindfolded from the first fight to the last (48 and 50 minutes). A
type buys sight at the same prices, the breeding is given the same three
kinds of fresh type, a sentry is never moved, and nobody ever sees anything.
It is sight as a statistic that costs points and does nothing.

Seeds 1, 2, 3, 4:

| Figure | Today | Sight as proposed | Sight that does nothing |
|---|---|---|---|
| **Fair** | 25 of 6,105 | 6 of 6,105 | 16 of 6,105 |
| **Decided** | 10,526 of 12,210 (86.2 in 100) | 10,692 of 12,210 (87.6 in 100) | 11,006 of 12,210 (90.1 in 100) |
| **Tiers** | 1 of 5: band 5 | 2 of 5: bands 3 and 5 | 2 of 5: bands 4 and 6 |
| **Climb** | 66.7 in 100 (1,723-862) | 71.0 in 100 (1,894-772) | 70.6 in 100 (1,943-809) |
| **Counters**, the last band | 177 of 1,147 threes (15.4 in 100) | 284 of 1,258 threes (22.6 in 100) | 145 of 1,154 threes (12.6 in 100) |
| **Best all-rounder** | `r1g38`, 88 and 6 | `r4g44`, 88 and 11 | `r2g57`, 88 and 9 |
| **Mix** | 14 armies, the largest 10.9 in 100 | 8 armies, the largest 21.7 in 100 | 7 armies, the largest 21.5 in 100 |
| **Bench**: the last band against the bench | 67 and 36 | 88 and 25 | 76 and 22 |
| **Bench**: against the armies held back | 72 and 53 | 72 and 66 | 71 and 63 |
| Champions that field a unit with sight | none to buy | 25 of 100, and 480 points | 51 of 100, and 824 points |
| The share of the mix that is such armies | none to buy | 42.8 in 100 | 42.6 in 100 |
| The last band against today's last band, of 576 pairings | | 340 and 170 | 422 and 114 |

Seeds 5, 6, 7, 8:

| Figure | Today | Sight as proposed | Sight that does nothing |
|---|---|---|---|
| **Fair** | 12 of 6,105 | 21 of 6,105 | 15 of 6,105 |
| **Decided** | 10,319 of 12,210 (84.5 in 100) | 10,927 of 12,210 (89.5 in 100) | 10,516 of 12,210 (86.1 in 100) |
| **Tiers** | 1 of 5: band 6 | 1 of 5: band 6 | 2 of 5: bands 4 and 6 |
| **Climb** | 68.4 in 100 (1,730-800) | 63.6 in 100 (1,709-976) | 68.2 in 100 (1,759-822) |
| **Counters**, the last band | 178 of 1,282 threes (13.9 in 100) | 231 of 1,544 threes (15.0 in 100) | 64 of 1,078 threes (5.9 in 100) |
| **Best all-rounder** | `r3g63`, 102 and 6 | `held-executioner`, 98 and 10 | `r4g38`, 99 and 4 |
| **Mix** | 6 armies, the largest 23.0 in 100 | 9 armies, the largest 22.0 in 100 | 10 armies, the largest 22.4 in 100 |
| **Bench**: the last band against the bench | 86 and 16 | 75 and 33 | 56 and 39 |
| **Bench**: against the armies held back | 114 and 26 | 57 and 69 | 61 and 69 |
| Champions that field a unit with sight | none to buy | 47 of 100, and 1,044 points | 40 of 100, and 712 points |
| The share of the mix that is such armies | none to buy | 37.2 in 100 | 40.5 in 100 |
| The last band against today's last band, of 576 pairings | | 138 and 389 | 142 and 362 |

From seeds 1 to 4 a sight that does nothing reads a tier deeper than
today's game, as the sight that works does. It passes every bar of the
judging that was written. Twice as many champions carry it as carry the
sight that works, and it holds the same share of the mix. Its last band
beat today's nearly four pairings to one. With sight working for both, it
beat the last band bred with a sight that works by 297 pairings to 196. And
when its round robin is fought again with the sight working, 311 fights of
12,210 end otherwise, 97 with another winner: the tiers are the same two,
the climb is 70.6 in 100 still, and the counters at the top are the same
145 threes.

From seeds 5 to 8 it reads a tier deeper than today's game again, two
against one, where the sight that works read the same. So by its ladders a
statistic that does nothing is deeper on both sets of seeds, which is what
the judging calls more of a ladder and is more than the sight that works
showed. It does not pass: from these seeds its counters at the top are 5.9
in 100, under half of today's, and its champions are short of plain play.

They are short of it as the champions bred with a sight that works were.
Against the armies held back the last band won 61 pairings and lost 69,
where the sight that works won 57 and lost 69 and today's game won 114 and
lost 26. Against today's last band it won 142 and lost 362, where the sight
that works won 138 and lost 389. So the strength lost on those seeds was
not lost to seeing either. A breeding that is given sight's three kinds of
fresh type bred as weak there when nothing was ever seen. The two are not
strangers to each other: 41 of their 100 champions are the same army.

So the tier gained from seeds 1 to 4 came with the breeding and not with
the seeing. Run by run it can be seen how. With sight in the game the breeding
is given three more kinds of fresh type, so every draw falls differently,
and none of the four runs has a champion in common with today's from the
first generation on. Between the sight that works and the sight that does
nothing, from those seeds, one run is the same armies champion for
champion, one is the same until generation 32, and two differ from the
first generation. What a run ends with turns on what it happened on early.

How far that goes can be measured under one rule. The last band of today's
reading from seeds 5 to 8 won 418 pairings and lost 100 against the last
band of today's reading from seeds 1 to 4: the same game, the same meter,
other seeds. Every difference in strength between two breedings in this
document is inside that.

`matches/RESULTS-DEPTH.md` already says that a difference of this size
between two sets of rules would mean nothing on one reading each. These
readings say it of the judging written for them: the bars set a breeding
under one rule beside a breeding under another, from the same seeds, and the
same seeds do not make two breedings a pair once anything in the breeding
is changed. What did tell sight from no sight was fighting the same armies
under both, and fighting one army with and without it. Each cost a tenth of
a reading or less.

## The two plainer rules

The proposal sets two plainer kinds of sight beside the one it proposes, so
that a reading can say what the swap and the price are worth. Neither is a
branch of the game: each is commit `7e3611f` with a script run on it, kept
under `readings/patches`.

### Two steps for every unit, for nothing

Every unit sees two steps, no type buys sight, and nothing is given up for
it. It was bred from seeds 1 to 4 (`patches/free.py`; 83 minutes with other
work beside it), and its round robin was fought again by the same armies in
the game where nobody sees. The other way about, the round robins of
today's two kept readings were fought again by the same armies with every
unit seeing two steps.

| Figure | Today, seeds 1-4 | Today's armies, all seeing | Bred all seeing, seeds 1-4 | Those armies, nobody seeing | Today, seeds 5-8 | Today's armies, all seeing |
|---|---|---|---|---|---|---|
| **Fair** | 25 of 6,105 | 26 of 6,105 | 62 of 6,105 | 49 of 6,105 | 12 of 6,105 | 16 of 6,105 |
| **Decided** | 10,526 of 12,210 | 10,477 of 12,210 | 10,339 of 12,210 | 10,405 of 12,210 | 10,319 of 12,210 | 10,264 of 12,210 |
| **Tiers** | 1 of 5: band 5 | 1 of 5: band 5 | 1 of 5: band 6 | 1 of 5: band 6 | 1 of 5: band 6 | 1 of 5: band 6 |
| **Climb** | 66.7 in 100 (1,723-862) | 66.4 in 100 (1,720-872) | 64.0 in 100 (1,652-929) | 64.5 in 100 (1,679-926) | 68.4 in 100 (1,730-800) | 67.7 in 100 (1,697-810) |
| **Counters**, the last band | 177 of 1,147 threes (15.4 in 100) | 200 of 1,220 threes (16.4 in 100) | 71 of 1,274 threes (5.6 in 100) | 104 of 1,328 threes (7.8 in 100) | 178 of 1,282 threes (13.9 in 100) | 177 of 1,215 threes (14.6 in 100) |
| **Best all-rounder** | `r1g38`, 88 and 6 | `r1g38`, 89 and 6 | `r1g28`, 98 and 7 | `r1g28`, 98 and 7 | `r3g63`, 102 and 6 | `r3g63`, 101 and 7 |
| **Mix** | 14 armies, the largest 10.9 in 100 | 12 armies, the largest 14.6 in 100 | 10 armies, the largest 15.4 in 100 | 10 armies, the largest 20.7 in 100 | 6 armies, the largest 23.0 in 100 | 7 armies, the largest 26.1 in 100 |
| **Bench**: the last band against the bench | 67 and 36 | 64 and 37 | 50 and 49 | 45 and 54 | 86 and 16 | 86 and 16 |
| **Bench**: against the armies held back | 72 and 53 | 65 and 59 | 76 and 54 | 83 and 53 | 114 and 26 | 110 and 27 |
| Fights that ended otherwise than in the column to the left | | 2,078, and 655 with another winner | | 2,530, and 722 with another winner | | 1,290, and 318 with another winner |

It is no deeper. Bred with it, the game has as many tiers as today's and a
climb 2.7 points lower. By the judging as written it also fails twice: the
counters at the top are 5.6 in 100 where half of today's is 7.7, and the
seat changed 62 pairings of 6,105, a hair over 1 in 100. Both are the
armies and not the seeing. The same armies with nobody seeing have counters
at 7.8 in 100 and 49 pairings that change with the seat, and the same
ladder. The last band bred with it won 300 pairings and lost 242 against
the last band of today's reading when every unit saw, and 306 and 237 when
none did.

What free sight does is change fights without changing who is better. One
fight in six of today's champions from seeds 1 to 4 ended otherwise when
every unit saw two steps, and one in ten from seeds 5 to 8; one in eighteen
and one in forty had another winner. No army had every fight end as
before, and the tiers, the climb, the counters and the seat of both
readings are what they were to within a point or two.

### Sight any type may buy

The same prices with nothing given up: a type that sees, strikes and thinks
is moved as it is ordered (`patches/any.py`). It was bred from seeds 1 to 4,
in 41 minutes, and from seeds 5 to 8, in 50 with other work beside it.

Seeds 1, 2, 3, 4:

| Figure | Today | Sight with the swap | Sight any type may buy | Those armies, nobody seeing |
|---|---|---|---|---|
| **Fair** | 25 of 6,105 | 6 of 6,105 | 6 of 6,105 | 6 of 6,105 |
| **Decided** | 10,526 of 12,210 | 10,692 of 12,210 | 10,674 of 12,210 | 10,664 of 12,210 |
| **Tiers** | 1 of 5: band 5 | 2 of 5: bands 3 and 5 | 2 of 5: bands 3 and 5 | 2 of 5: bands 3 and 5 |
| **Climb** | 66.7 in 100 (1,723-862) | 71.0 in 100 (1,894-772) | 70.5 in 100 (1,879-786) | 70.4 in 100 (1,873-786) |
| **Counters**, the last band | 177 of 1,147 threes (15.4 in 100) | 284 of 1,258 threes (22.6 in 100) | 278 of 1,220 threes (22.8 in 100) | 254 of 1,172 threes (21.7 in 100) |
| **Best all-rounder** | `r1g38`, 88 and 6 | `r4g44`, 88 and 11 | `r4g44`, 89 and 11 | `r4g44`, 89 and 11 |
| **Mix** | 14 armies, the largest 10.9 in 100 | 8 armies, the largest 21.7 in 100 | 14 armies, the largest 17.5 in 100 | 12 armies, the largest 17.5 in 100 |
| **Bench**: the last band against the bench | 67 and 36 | 88 and 25 | 86 and 25 | 85 and 26 |
| **Bench**: against the armies held back | 72 and 53 | 72 and 66 | 70 and 69 | 71 and 68 |
| Champions that see | none to buy | 25 of 100, and 480 points | 24 of 100, and 472 points | |
| The share of the mix that is armies that see | none to buy | 42.8 in 100 | 28.5 in 100 | 29.0 in 100 |
| The last band against today's last band, of 576 pairings | | 340 and 170 | 343 and 176 | 348 and 176 |

It bred the armies the swap bred. Of its 100 champions 97 are the same army
as the champion of that run and generation with the swap: two runs are the
same from first to last, one differs from generation 57 and one at its last
generation alone. So it reads as the swap reads, and what was said of that
reading holds of this one. Of its 24 champions that see, 16 had no fight
end otherwise blindfolded, three were better for seeing and two worse, and
seeing was worth 2 pairings fewer in all.

Seeds 5, 6, 7, 8:

| Figure | Today | Sight with the swap | Sight any type may buy | Those armies, nobody seeing |
|---|---|---|---|---|
| **Fair** | 12 of 6,105 | 21 of 6,105 | 22 of 6,105 | 22 of 6,105 |
| **Decided** | 10,319 of 12,210 | 10,927 of 12,210 | 10,858 of 12,210 | 10,754 of 12,210 |
| **Tiers** | 1 of 5: band 6 | 1 of 5: band 6 | 1 of 5: band 5 | 1 of 5: band 5 |
| **Climb** | 68.4 in 100 (1,730-800) | 63.6 in 100 (1,709-976) | 65.5 in 100 (1,748-919) | 65.5 in 100 (1,725-908) |
| **Counters**, the last band | 178 of 1,282 threes (13.9 in 100) | 231 of 1,544 threes (15.0 in 100) | 318 of 1,462 threes (21.8 in 100) | 318 of 1,462 threes (21.8 in 100) |
| **Best all-rounder** | `r3g63`, 102 and 6 | `held-executioner`, 98 and 10 | `held-fugitive`, 100 and 6 | `held-fugitive`, 100 and 6 |
| **Mix** | 6 armies, the largest 23.0 in 100 | 9 armies, the largest 22.0 in 100 | 9 armies, the largest 29.8 in 100 | 9 armies, the largest 29.8 in 100 |
| **Bench**: the last band against the bench | 86 and 16 | 75 and 33 | 70 and 36 | 70 and 36 |
| **Bench**: against the armies held back | 114 and 26 | 57 and 69 | 62 and 67 | 62 and 67 |
| Champions that see | none to buy | 47 of 100, and 1,044 points | 38 of 100, and 940 points | |
| The share of the mix that is armies that see | none to buy | 37.2 in 100 | 15.1 in 100 | 15.1 in 100 |
| The last band against today's last band, of 576 pairings | | 138 and 389 | 147 and 371 | 147 and 371 |

From these seeds it reads as the swap reads again: one tier, as today's game
has, and a climb 2.9 points lower, which is the same by the judging. So it
is deeper on one set of seeds and the same on the other, as the swap is. Of
its 100 champions 83 are the swap's: two runs are the same from first to
last, one differs from generation 51 and one from generation 14. Its
champions are as short of plain play as the swap's were, and lose to
today's last band as badly. Of its 38 champions that see, 21 had no fight
end otherwise blindfolded, two were better for seeing and 14 worse, and
seeing was worth 83 pairings fewer in all, 77 of them among the 19 that
have a sentry. With nobody seeing, 399 of the 12,210 fights of the round
robin ended otherwise, and the ladder is the one it was.

That says what the swap takes from an army: next to nothing. No champion
from seeds 1 to 4 has a type that sees, strikes and thinks, and when the
111 armies bred with the swap were fought again without it, not one fight
of 12,210 ended otherwise. From seeds 5 to 8 the breeding did make
sentries, 29 champions with one. Without the swap two of those cannot be
fielded at all: a card that would step a sentry is written as one that
does nothing, and with the step written in, the program costs more than
its compute buys. The other 109 armies fought again without the swap, and
45 fights of 11,772 ended otherwise, 14 with another winner. The sentries
the breeding made are headquarters and turrets, which stand where they are
put whether or not a rule holds them there.

So the swap is no cost and no defence. It does not make sight dear, and
taking it away does not make sight useful.

## A third set of seeds

Two sets of seeds settled nothing by the judging, which then asks for both
rules from a third. Today's game was read from seeds 9 to 12 in 57 minutes,
with other work beside it, and sight as proposed in 46.

| Figure | Today, seeds 9-12 | Sight, seeds 9-12 | Those armies, nobody seeing |
|---|---|---|---|
| **Fair** | 20 of 6,105 | 40 of 6,105 | 45 of 6,105 |
| **Decided** | 8,983 of 12,210 (73.6 in 100) | 10,756 of 12,210 (88.1 in 100) | 10,794 of 12,210 (88.4 in 100) |
| **Tiers** | 2 of 5: bands 3 and 4 | 1 of 5: band 6 | 2 of 5: bands 5 and 6 |
| **Climb** | 69.7 in 100 (1,552-675) | 64.2 in 100 (1,691-944) | 65.5 in 100 (1,738-916) |
| **Counters**, all champions | 5,689 of 70,030 threes (8.1 in 100) | 16,741 of 114,300 threes (14.6 in 100) | 16,403 of 115,440 threes (14.2 in 100) |
| **Counters**, the last band | 84 of 689 threes (12.2 in 100) | 132 of 947 threes (13.9 in 100) | 123 of 934 threes (13.2 in 100) |
| **Best all-rounder** | `held-executioner`, 94 and 10 | `r4g57`, 89 and 16 | `r4g57`, 92 and 13 |
| **Mix** | 8 armies, the largest 32.1 in 100 | 9 armies, the largest 18.9 in 100 | 8 armies, the largest 16.2 in 100 |
| **Bench**: the last band against the bench | 79 and 19 | 73 and 14 | 70 and 20 |
| **Bench**: against the armies held back | 63 and 59 | 82 and 42 | 84 and 42 |
| Champions that see | none to buy | 34 of 100, and 760 points | |
| The share of the mix that is armies that see | none to buy | 2.5 in 100 | none |
| The last band against today's last band, of 576 pairings | | 221 and 238 | |

The ladder of today's game from these seeds:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 7-9 | | | | |
| 3 | 4 to 7 | 16 | **31-5** | 56-19 | | | |
| 4 | 8 to 15 | 24 | 37-11 | 101-12 | **146-71** | | |
| 5 | 16 to 31 | 24 | 42-13 | 107-13 | 183-67 | 186-115 | |
| 6 | 32 to 63 | 24 | 62-4 | 109-5 | 164-68 | 185-124 | 136-139 |

And with sight:

| Band | Generations | Armies | against band 1 | against band 2 | against band 3 | against band 4 | against band 5 |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | | | | | |
| 2 | 2 to 3 | 8 | 12-11 | | | | |
| 3 | 4 to 7 | 16 | 19-24 | 33-53 | | | |
| 4 | 8 to 15 | 24 | 38-31 | 69-66 | 162-106 | | |
| 5 | 16 to 31 | 24 | 44-25 | 87-46 | 149-102 | 218-178 | |
| 6 | 32 to 63 | 24 | **58-7** | 111-28 | 171-61 | 266-98 | 254-108 |

From these seeds it is today's game that reads two tiers, and sight reads
one, with a climb 5.5 points lower. That is shallower. So over three sets of
seeds sight as proposed reads deeper once, the same once and shallower
once, which by the judging is no more of a ladder. Armies that see hold 2.5
parts in 100 of this mix, under the 10 the judging asks, where they held 43
and 37. The last band bred with sight and the last band of today's game are
level, 221 pairings to 238.

The count of tiers turns on a few pairings here as well. A tier is a band
that beat the tier below it twice as often as it lost. With nobody seeing,
the fifth band of these armies won 45 pairings of the first and lost 22,
which is twice; seeing, it won 44 and lost 25, which is not. No cell of the
ladder moved by more than 10. So the same armies read one tier seeing and
two blindfolded.

And three readings of today's game, one rule read three times, found one
tier, one and two. Their fights had a winner 86, 85 and 74 times in 100,
the last of them under the four in five that a new rule is asked to keep.
The best all-rounder of the third is a doctrine the game ships. The figures
of one rule move that far with the seeds.

## What was not read

- **A reading at the long size.** The tasks of the change ask for one of
  each rule, and the judging asks for one where a reading is short of plain
  play, as the second was. None was taken. A long reading is four times the
  breeding, three to five hours a rule on this machine, and it would be one
  more breeding to set beside another, which is the comparison these
  readings found cannot tell two rules apart. What it is for, whether a
  better player than 63 generations of breeding finds a use for what is
  seen, was asked of the armies written by hand and of the guard's
  program.
- **The price at half and at double.** The table of the proposal asks for it
  where every army of the mix sees or none does, and the judging where
  armies that see hold less than 10 or more than 90 parts in 100 of the mix
  on both sets of seeds. They hold 43 and 37, and 2.5 on the third. And
  the price is not what decides: an army blindfolded has paid for its
  sight and has no use of it, and the armies that see did no better than
  that.
- **Two steps for every unit from a second set of seeds.** It was bred from
  seeds 1 to 4 alone. It read no deeper than today's game there and failed
  on the seat, so no second reading could have made it more of a ladder.
  What was read on both sets instead is today's kept armies fought again
  under it, which costs a tenth as much and says what a breeding cannot.
- **Sight any type may buy from a third set of seeds.** It reads deeper
  from the first set and the same from the second, as the swap does, which
  by the judging asks for a third. The third was read for the swap alone.
  Nearly every army this rule bred is one the swap bred.
- **The workshop, the board, the campaign level and the documents** the
  change describes. They were to be built if sight was kept.

## The verdict

By the table of the proposal, sight as proposed shows no more of a ladder
than no sight, and is not adopted. From three sets of seeds it reads deeper
once, the same once and shallower once, and what those three say is how far
a breeding moves, not what sight does. A sight that does nothing reads a
tier deeper than today's game on both sets of seeds it was bred from, which
the sight that works did on one.
Fought again with nobody seeing, the same armies have the ladders they had
but for a few pairings in a cell. Today's game reads one tier or two as the
seeds fall.

What seeing is worth was measured directly, and it is nothing or less. Of
106 champions that bought sight, 54 had no fight end otherwise for it, 15
were better for seeing and 29 worse, by 84 pairings in all. Three armies
written to use it did no better than themselves blindfolded. A guard whose
program goes to stand where a seen enemy will step is better for seeing,
and no better than a guard that stands still and sees nothing.

Neither plainer rule reads deeper. Sight any type may buy reads as the
swap reads, from both sets of seeds it was bred from. The swap takes next
to nothing from an army, and giving it up buys nothing. Two steps of sight
for every unit changes a fight in six and leaves the ladder where it was.

It is not a matter of price. The table's other row - every army of the mix
sees, or none does, so the price is wrong - does not apply by its words.
And an army that is no better for seeing than for having paid and seen
nothing would be no better for seeing cheaply.

What would give sight something to do is in the reasons it has nothing to
do now: a flag that had to be found, a unit that could stop an enemy
without standing on its very square, or more than one thing to defend.
None of those is this change.

The change was closed on this verdict, on 1 January 2027, and the rule of
sight was taken out of the game again. No specification of the game was
changed by it.
