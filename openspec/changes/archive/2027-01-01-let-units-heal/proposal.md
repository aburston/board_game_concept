# Proposal

**Closed on 1 January 2027, and not adopted.** This was a trial, and nothing of it was
built. The rule was tried in a copy of the game at commit `bc8aa06`, and the copy was
thrown away: the game, its tests and its specifications are as they were. What follows is
the idea as it was put, how it was tried and what the trial found. What is kept of it is
under `readings/`.

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

## Why

A unit that is struck stays struck. Health only goes down, so a fight is a count of
blows, and a unit that has been hurt is only nearer to being destroyed. Two things were
asked of the game that this stands in the way of: something that stops lances, and a
defence that is more than a row of walls.

The idea was to let health come back, with health left at 10 and no statistic added for
defence, and to let a hurt unit run away to heal. A hurt unit would be worth saving, so a
player would have a reason to pull it out of a fight and send it in again, and a defender
that rests behind its line would outlast an attacker that has to keep coming.

Healing can only matter to a unit that outlasts a blow, and today a blow of 10 destroys
anything there is. So a second idea was joined to it for the trial, one that had been put
before as a way of making attack and health unequal: cap attack at 5 and leave health at
10, so that no blow destroys a unit built to stand and there is always something left to
bring back.

It came after two other ways of giving a defender more to do had been read and closed: a
higher cap on health (`raise-the-health-cap`) and sight (`let-units-see`). The question
put was whether this one would add depth.

It would not, in any form tried. Armies bred with health that comes back do not use it:
they strike blows that destroy, and fight as well with the rule turned off. Given to
today's armies, it leaves more fights without a winner than the mark allows and moves
fights toward the armies that strike hardest, which is the opposite of what was asked.
With attack capped at 5 too few fights have a winner, and with both the seat misses its
mark. And in every field and under every rule tried, an army whose hurt units leave a
fight to heal did worse than the same army whose units stay in it. See What the trial
found.

## What Changes

Nothing. No rule, card, statistic, level or file of the game is changed, and nothing is
proposed.

What was tried, in the copy:

- **Health that comes back.** A unit below the health of its type gets 1 of it back at
  the end of a turn in which it planned no step and was in no exchange of blows. A wall
  heals as any unit does.
- **The same, when a step does not stop it.** A unit heals in any turn it was in no
  exchange of blows. Only the armies written by hand fought under it.
- **Attack from 0 to 5**, with everything else as it is: alone, and with health that
  comes back.

`readings/regeneration-trial.patch` is the whole of the change, and `readings/README.md`
says how each reading is taken again.

### How it was tried

The health cap and sight taught what a reading can say. The meter breeds armies under a
rule and reads figures off a round robin of them, and those figures say how the armies
stand to each other. Two breedings from the same seeds under two rules breed different
armies, so setting their figures side by side does not say which rule is better. Three
things do, and the trial asked all three:

- **The same armies under both rules.** A round robin that is kept is fought again by
  the same armies with the rule turned on, or off, and what changes is counted.
- **One army with the thing and without it.** Armies were written by hand in pairs that
  differ only in whether a hurt unit leaves the fight, and each fought every army of a
  field. A bred army that carries a card that reads its health fought its round robin
  again with the card taken out.
- **The last band of one breeding against the last band of another**, under both rules.

Two marks were carried over from the changes closed before it. At least 80 fights in 100
have a winner, and fewer than 1 pairing in 100 changes with the seat an army sits in.

Each breeding was two runs of the usual length, from seeds 1 and 2: a round robin of 61
armies, which is 50 champions, the 5 armies of the bench and the 6 doctrines held back,
and 3,660 fights. Two runs are too few for the meter to read Tiers: a tier wants 20
pairings with a winner against the tier below, between armies of different runs, and two
runs have at most 12 against the first band. The climb is read in their place: of the
pairings with a winner between armies of different runs, how many in 100 the army of the
later band won.

Every fight of the trial was stopped at turn 100, where the game stops at 500. With
health that comes back, some armies can never finish each other, and such a fight runs
to the cap and is slow to resolve. The cost of stopping early was measured on 400 fights
of today's champions that were resolved for 500 turns. Without the rule, 2 of the 352
that had a winner had it after turn 100. With it, none of the 333 did, and 29 ran to
turn 500. Today's kept readings are set beside the trial's as they stand at turn 100,
which is exact, since a fight goes the same way every time: the reading of seeds 1 to 4
has 10,470 fights with a winner read so, where it has 10,526 at the game's cap.

### What the trial found

#### Today's armies, with health that comes back

The 111 armies of `matches/depth/usual-1-2-3-4` fought their round robin again with the
rule turned on.

| | Today | With health that comes back |
|---|---|---|
| Fights with a winner, of 12,210 | 10,470, which is 85.7 in 100 | 9,616, which is 78.8 |
| Fights stopped at turn 100 | 162 | 1,202 |
| Pairings the seat changed, of 6,105 | 25 | 21 |
| Climb, in 100 | 66.4 | 61.5 |
| Counters in the last band, in 100 | 15.2 | 11.8 |
| The last band against the bench, of 120 pairings | won 64, lost 36 | won 58, lost 43 |
| The last band against the armies held back, of 144 | won 68, lost 53 | won 55, lost 53 |
| The best army | `r1g38`, 88-6 of 110 | `r1g38`, 87-5 |

3,405 of the 12,210 fights ended otherwise, and 1,837 of them with another winner: 497
went to the other army, 1,097 that had a winner have none, and 243 that had none have
one. Of the 1,202 fights stopped at turn 100, 1,025 had a winner today. It misses the
mark for fights with a winner.

Who gains is the armies that strike hardest. The armies are put here by the mean attack
of their units that strike, and each is given its fights won less its fights lost, and
its fights with no winner of the 220 it fights.

| Mean attack | Armies | Won less lost: today | With the rule | No winner: today | With the rule |
|---|---|---|---|---|---|
| 3 or less | 27 | -27.7 | -65.5 | 39.3 | 89.2 |
| Above 3, to 5 | 20 | -34.9 | -35.5 | 28.7 | 28.4 |
| Above 5, to 7 | 29 | -1.7 | +16.9 | 31.3 | 37.7 |
| Above 7, to 9 | 33 | +43.0 | +57.3 | 28.1 | 33.5 |
| Above 9 | 2 | +37.0 | +48.0 | 5.0 | 6.0 |

A blow that destroys leaves nothing to heal, and a point of health back between blows is
half of a blow of 2 and a tenth of a blow of 10. The armies of many light strikers can no
longer finish what they start. The six armies most often in the fights stopped at turn
100 are champions of run 2, which field nine to thirteen hunters of attack 2 and health
10, and `r2g31` is in 123 of its 220. The rule was wanted as an answer to the heavy blow,
and it is the heavy blow it helps.

#### Leaving a fight to heal

The chargers are eight strikers in the front row that walk at the enemy flag and never
leave a fight. The armies of the three rows under them in the table are the same army,
with the same units on the same squares, whose hurt strikers leave: they step away from
the enemy and rest until they have healed, or they stop pressing and rest where they
stand. Ten forms of it were tried, which differ in how hurt a striker is when it leaves
and how healed when it comes again. The standing guards and the relief guards are a
second pair: three guards in front of a keep that hold their squares, and the same three
that step back a square when hurt and forward again when healed.

Each is given as the pairings it won and lost. The fields are today's 111 armies and the
61 armies of each breeding with attack capped at 5.

| Army | Today's: today's rules | With healing | Bred with the cap: the cap alone | With healing | Bred with both: the cap alone | With healing |
|---|---|---|---|---|---|---|
| The chargers, which never leave | 98-5 | 95-9 | 26-31 | 40-19 | 28-30 | 37-21 |
| The best of those that step away | 82-18 | 86-19 | 23-32 | 33-26 | 26-30 | 31-27 |
| The best of those that rest where they stand | 75-17 | 87-17 | 22-35 | 36-22 | 27-31 | 34-25 |
| The raiders, which leave below 6 health and come again at 10 | 67-23 | 81-21 | 14-32 | 26-29 | 17-35 | 25-34 |
| The standing guards | 48-50 | 54-47 | 20-13 | 22-11 | 22-16 | 23-15 |
| The relief guards | 49-48 | 55-46 | 20-10 | 24-10 | 22-13 | 24-12 |

Against the 61 armies bred with health that comes back, fought with it, the chargers won
22 and lost 30, the raiders 17 and 33, the standing guards 12 and 42 and the relief 12
and 41. When a step does not stop the healing, against today's armies, the chargers won
95 and lost 9 and the best of the four others tried won 88 and lost 17.

In no field and under no rule did an army that leaves do as well as the one that stays.
Healing helps the armies that leave, and it narrows what they give up: against today's
armies the best of them wins 16 pairings fewer than the chargers without it and 8 fewer
with it. It does not close it. The guards that step back win no more than 2 pairings more
than the guards that stand and lose 1 to 3 fewer, and that is the same with healing as
without it, so what little the step back is worth is not the healing.

#### Armies bred with it

Each breeding is set beside runs 1 and 2 of today's reading of seeds 1 to 4, read to turn
100.

| | Today | Healing | Attack to 5 | Attack to 5, with healing |
|---|---|---|---|---|
| Fights with a winner, of 3,660, in 100 | 87.5 | 89.4 | 75.0 | 82.0 |
| Pairings the seat changed, of 1,830 | 12 | 3 | 3 | 20 |
| Climb, in 100 | 64.6 | 86.4 | 65.0 | 55.8 |
| Counters among all champions, in 100 | 11.3 | 4.0 | 1.9 | 1.2 |
| Armies that hold 2 parts in 100 of the mix, and the largest share | 8, 21.5 | 6, 28.1 | 1, 99.9 | 1, 100.0 |
| The best army, of 60 pairings | `r1g38` 45-5 | `held-fugitive` 55-3 | `r2g57` 43-0 | `r2g63` 48-0 |
| The last band against the bench, of 60 | 34-16 | 52-5 | 49-1 | 43-2 |
| The last band against the armies held back, of 72 | 32-26 | 49-22 | 58-3 | 68-3 |
| Units an army of the last band fields | 11.5 | 25.3 | 13.1 | 14.9 |
| Walls among the last band's units | 2 of 138 | 209 of 304 | 19 of 157 | 58 of 179 |
| Mean attack of its units that strike | 5.0 | 8.3 | 4.5 | 4.4 |
| Meetings in 100 where one blow destroys the unit struck | 40 | 92 | 4 | 5 |
| Champions with a card that reads health, of 50 | 2 | 1 | 0 | 0 |
| The turn the middle fight with a winner ends on | 13 | 10 | 12 | 11 |
| Fought again under the other rule: fights that ended otherwise, of 3,660 | | 236 | 920 | 669 |
| Of those, with another winner | | 122 | 316 | 188 |

The other rule is today's for the armies bred with healing, the cap with healing for
those bred with the cap alone, and the cap alone for those bred with both.

**Health that comes back, alone.** The armies bred with it keep both marks, and they do
not use it. Their last band is walls and hunters: `r1g63` is 25 walls of 2 health and 6
hunters of attack 10 and 8 health, with its flag on a wall, and 125 of the band's 209
walls have 1 health. No unit of the band has more than 8 health and 69 of its 95 units
that strike have attack 10, so there is seldom anything left to heal. One champion of 50
carries a card that reads its health, and with the card taken out it wins and loses the
same pairings and no fight of its 120 ends otherwise. Turned off under them, the rule
changes 236 of 3,660 fights and the climb moves from 86.4 to 87.0.

They are strong armies all the same, with the rule or without it. Their last band of 12
fought the last band of each of today's kept readings, 24 armies each, from both seats.

| Against today's last band | Fought with healing | Fought under today's rules |
|---|---|---|
| Seeds 1 to 4 | won 220, lost 44 of 288 | won 209, lost 49 |
| Seeds 5 to 8 | won 216, lost 61 | won 213, lost 62 |

What they learned is not healing. See What else it showed.

**Attack to 5, alone.** It misses the mark for fights with a winner. 915 fights of 3,660
have none, and 845 of them stopped before turn 100, because nothing had happened for
fifty turns or the whole state had come round again. Among the fights with a winner, none
ended later than turn 52. One army holds the whole of the mix and almost no three armies
counter each other. The armies are about a dozen units, most of them strikers of attack
5: `r2g57`, the best, is 4 lances, 3 wardens and 4 posts.

**Attack to 5, with health that comes back.** Fights with a winner keep their mark, and
the seat misses its: 20 pairings of 1,830 change with it, where 18 is the most allowed.
Fought again without healing, the same armies change 23. One army holds the whole of the
mix, and no champion carries a card that reads its health. And breeding with healing made
the armies no better at it: their last band lost to the last band bred with the cap
alone, 38 pairings to 76 of 144 when fought with healing and 27 to 77 without.

#### What it comes to

A rule adds depth when it opens a choice that is worth making differently against
different armies. The choice this one was meant to open is whether a hurt unit stays or
leaves, and everything read says there is one answer to it: stay. Breeding does not take
the choice up, in any of the three forms. Written by hand and tried ten ways, leaving
loses to staying in every field. Where the rule does change who wins, it is by making
light blows harmless, which favours the heavy blow that an answer was wanted to, and by
leaving fights without an end.

### What else it showed

Two things came out of the trial that are not about healing, and both are about today's
game.

**The plainest rush beats the field the depth readings are read from.** The chargers were
written as the army that does nothing clever: eight strikers of attack 5 and health 10
across the front row, which walk at the enemy flag. Under today's rules they won 98 of
their 111 pairings with the armies of `matches/depth/usual-1-2-3-4` and lost 5. The best
army that reading bred, `r1g38`, won 88 of its 110 and lost 6. Both sides set up on four
rows of a board of eight, so the front rows stand next to each other when a fight begins.

**Breeding under another rule found armies that beat today's best, under today's
rules.** Two runs with healing bred walls and hunters that beat the last bands of both
kept readings about four to one under today's rules, as the table above says. Those
last bands are what eight runs of today's rules came to. Why two runs under another rule
came to armies that beat them was not looked into.

Both say the same of the meter's readings of today's game: they are read off what its
breeding found, and its breeding leaves strong armies unfound. A reading is a measure of
the armies that were bred, and whatever is read off the meter has to reckon with that.
The chargers are kept as `readings/armies/chargers.yaml`, and the walls and hunters among
the armies of `readings/bred/regeneration/usual-1-2`.

### What was not tried

- Another rate of healing than 1 a turn, healing by a share of a unit's health, or
  healing only in some place, such as beside the flag or out of an enemy's reach.
- Walls that do not heal. The patch can turn it off, and no reading was taken with it.
- A defence that takes turns, with a reserve that steps in while the hurt heal. The
  armies written by hand send single strikers away and bring them back, and the relief
  guards step back one square with nothing to take their place.
- Healing that a step does not stop was fought by the armies written by hand and was not
  bred.
- More than two runs a breeding. Nothing is said of Tiers, and the seat of the third form
  missed its mark by two pairings of 1,830, which two more seeds might put on either
  side.
- Fights past turn 100.

### How it sits with the two closed before it

Three rules have now been read that were each meant to give a defender more to do:
health to 20, sight, and health that comes back. None is adopted. Health to 20 failed
the seat, and the plainest army of the rule stood above nearly every army bred under it.
Sight was worth nothing or less to the armies that bought it. Health that comes back is
not used by the armies bred with it.

What the three have in common is a reading of them, and was not measured. Each pays off
in a long fight, and fights here are short: in every field read, the middle fight with a
winner ends on turn 10 to 13, and nine in ten of them are over by turn 17 to 52. A rule
that changes what a unit can do later in a fight changes little where there is seldom a
later. That points away from what a unit can do once a fight is joined and toward what
decides the first blows, which is where armies begin, how far apart, and what a blow
costs. Nothing of that kind was tried here.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Nothing the game does is changed. `skip_specs`.

## Impact

- None on the game. Nothing under `src/`, `tests/` or `matches/` is changed, and no
  specification is.
- The meter and its bench are as they were. The bench is five army files under
  `matches/bench` that the meter reads, and nothing under `src/` names it.
- `readings/` holds the patch, the three readings that were bred, the four round robins
  that were fought again, today's readings as they stand at turn 100, the armies written
  by hand, the tools, and what the tools printed.
- No open change is touched by this.
