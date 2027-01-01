# Proposal

**Closed on 1 January 2027, and not adopted.** The readings its judging asked for were
taken, and the seat failed on both sets of seeds. Nothing of this change was built: the
game and its specifications are as they were. What follows is the proposal as it stood,
with what the readings found. They are kept under `readings/`.

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

## Why

Attack reaches 10 and health stops at 10, so every unit there is falls to one blow of 10
or to two of 5. A unit can be made to strike harder than anything can stand, and none can
be made to stand. The only answer to a heavy blow is a heavier one, struck first.

The cap binds where play is strongest. In the two readings the meter keeps, 16 and 13 of
the 24 armies of the last band field a unit that strikes with 10 health, the most there
is, and 39 and 13 in 100 of their units that strike stand there.

And one point past it changes who wins. Two armies of nine soldiers were written that
differ by one point: attack 6 and energy 14 in both, health 10 in one and 11 in the
other. The first loses both its fights to the campaign's nine Lances and their Post. The
second wins both. A soldier of 11 is still standing after two blows of 5, or one of 10,
and today no unit may be.

A bigger pool of health, with attack left where it is, gives the game a second answer
and adds no statistic to it. This takes the place of armour, which was proposed as a
fifth statistic for the same end and is withdrawn.

It was read as its judging asks, on two sets of seeds, and it is not adopted. Three of
the four things asked of it held. The fourth did not: with the cap, the seat an army sits
in changed 66 and 191 pairings of 6,105, where today's rules changed 25 and 12 and no
more than 61 were allowed. The readings also found that the plainest army of the new
rule, nine soldiers of 11 health that walk to the flag, stands 2nd and 10th of 118, above
nearly every army bred under it. See How it is judged.

## What Changes

- **Health runs from 1 to 20.** Attack stays at 0 to 10. No single blow destroys a unit
  built with 11 or more, and two blows of 10 still destroy anything there is.
- **A point of health costs a point, as now.** A type costs what its statistics add up
  to.
- **Weight goes on as it does now.** A step costs a quarter of the health a type was
  built with, rounded up. That is 3 for health 9 to 12, 4 for 13 to 16 and 5 for 17 to
  20, against the 2 energy a unit rests back in a turn.
- **A type of 10 health or less is what it was.** Every army, level, save and kept fight
  of today resolves as it did. The stock army, the doctrines and the levels are not
  changed.
- **The card `my health is below N` takes a number up to 20.**
- **Twenty is the most wherever health is set**: the armoury, the workshop, a setup at
  the command line and one sent through the API.
- **Health above ten is drawn in tens and ones, as energy is**, so that what a unit has
  left can still be counted in a square of the widest board on a phone. A unit built
  with ten or less is drawn as now, a block to a point with the lost ones empty.
- **In the campaign it is there wherever a type is designed.** No level brings it, and
  no level is changed here.

### How it is judged

The cap is kept only if readings of the depth meter bear it out. The meter now has its
bench (`give-the-meter-a-bench`), and the readings the cap is judged against are the two
kept under `matches/depth/usual-1-2-3-4` and `matches/depth/usual-5-6-7-8` and written up
in `matches/RESULTS-DEPTH.md`. They were bred with every new army fighting the bench and
a run begun from fresh armies alone, which is the breeding the meter has. Each found one
tier, 86 and 85 of their fights in 100 had a winner, the seat changed 25 and 12 pairings
of 6,105, and their champions are past plain play. Two readings are taken with the cap,
on the same seeds, and are taken again with the armies under `armies/` entered. A
reading whose champions are short of plain play says nothing of the cap either way.

| The readings with the cap show | Then |
|---|---|
| All of: no fewer tiers than without it; the seat changes fewer than one pairing in a hundred; at least four fights in five have a winner; and of the last band's units that strike, a tenth or more are above ten health and fewer than a third stand at twenty | It is kept |
| The first three, but fewer than a tenth of those units are above ten, or a third or more stand at twenty | Twenty is the wrong number or a point the wrong price, and it is read again with another |
| Fewer tiers on one set of seeds and not on the other | A third set is read under both rules, and it is kept if it has no fewer on two of the three |
| Fewer tiers on both, or the seat or the fights with no winner fail | It is not adopted, and this proposal is closed with the readings kept |

**Read as the table asks, it is not adopted.** The four readings are kept under
`readings/`. Against the table, on seeds 1 to 4 and then on seeds 5 to 8:

| Asked of the readings with the cap | Today's rules | With the cap | |
|---|---|---|---|
| No fewer tiers | 1 and 1 | 2 and 1 | Holds |
| The seat changes fewer than one pairing in a hundred: no more than 61 of 6,105 | 25 and 12 | 66 and 191 | Fails on both |
| At least four fights in five have a winner: 9,768 of 12,210 | 10,526 and 10,319 | 10,273 and 10,136 | Holds |
| Of the last band's units that strike, a tenth or more are above ten health | None | 155 of 181, and 61 of 187 | Holds |
| Fewer than a third of them stand at twenty | None | 20 of 181, and none of 187 | Holds |

Neither reading is short of plain play as the meter counts it. The last band won 88 and
lost 18 of its 120 pairings with the bench on seeds 1 to 4, and won 99 and lost 10 on
seeds 5 to 8, and it won more than it lost against the armies held back on both. So the
readings count, the seat fails on both sets of seeds, and by the last row of the table
the cap is not adopted. Nothing of this change is built.

The trials taken before the meter had its bench are under What was tried before. One of
them had a third of its fights without a winner, and the readings do not. That trial was
bred with every run begun from the whole bench, which is not the breeding kept.

### What the readings found

The game was copied at commit `44960a9` and three lines of it changed: the most health a
type may have, the largest number the card `my health is below` takes, and the range
breeding draws health from. `readings/health-to-20.patch` is that change, and
`readings/README.md` says how a reading is taken again. Each set of seeds was read at the
usual size by the meter as it is, with its bench and its breeding, and read again with
the seven armies under `armies/` entered.

Each reading is set beside the reading of today's rules from the same seeds.

| | Today, seeds 1-4 | Today, seeds 5-8 | Health to 20, seeds 1-4 | Health to 20, seeds 5-8 |
|---|---|---|---|---|
| Tiers, of 5 | 1 | 1 | 2 | 1 |
| Fair: pairings the seat changed, of 6,105 | 25 | 12 | 66 | 191 |
| Of those, each army won one of the two fights | 7 | 7 | 7 | 81 |
| Decided: fights with a winner, of 12,210 | 10,526 | 10,319 | 10,273 | 10,136 |
| Fights that stopped after fifty turns in which nothing happened | 1,294 | 1,399 | 1,544 | 1,622 |
| Champions that never take a flag left undefended, of 100 | 6 | 0 | 2 | 0 |
| Counters, in 100: among all champions, and in the last band | 15.3, 15.4 | 10.9, 13.9 | 8.9, 13.0 | 14.2, 13.9 |
| Bench: the last band against the bench, of 120 pairings | won 67, lost 36 | won 86, lost 16 | won 88, lost 18 | won 99, lost 10 |
| The last band against the armies held back, of 144 | won 72, lost 53 | won 114, lost 26 | won 103, lost 27 | won 95, lost 40 |
| Turns of a fight that was won: the middle one, and 19 in 20 over by | 13, 61 | 10, 22 | 20, 37 | 16, 43 |
| Units an army of the last band fields, on average | 13.1 | 16.8 | 7.6 | 11.2 |
| Of the last band's units that strike, in 100: above ten health | 0 | 0 | 86 | 33 |
| The same: at the most health there is | 39 | 13 | 11 | 0 |
| Health of the last band's flag carriers, on average | 8.0 | 6.8 | 16.2 | 14.2 |

Each army entered fought the 117 others from both seats. It is given as pairings won and
lost with its place of 118, and then as what the 24 champions of the last band won and
lost of their pairings with it.

| Army | What it fields | Seeds 1-4 | The last band | Seeds 5-8 | The last band |
|---|---|---|---|---|---|
| `sturdy` | 9 soldiers 6/11/14/2 that walk to the flag, the flag on a wall of 20 | 95-13, 2nd | 7-16 | 77-29, 10th | 10-13 |
| `nine-of-eleven` | The same nine, the flag on one of two walls of 10 | 91-17, 9th | 7-16 | 58-49, 59th | 17-7 |
| `nine-of-ten` | The same, with 10 health | 58-41, 46th | 8-10 | 44-65, 87th | 16-8 |
| `fort` | 6 hunters 9/11/20/2, the flag walled into a corner by walls of 20 | 70-32, 33rd | 11-10 | 93-18, 4th | 1-23 |
| `glass` | 10 soldiers 10/4/13/2, the flag on a wall of 20 | 47-51, 60th | 14-10 | 58-43, 47th | 12-5 |
| `lances-and-post` | 9 Lance 5/8/14/7 that obey a Post 1/5/5/1, which carries the flag | 29-81, 100th | 22-1 | 18-88, 111th | 21-3 |
| `tanks` | 9 units 4/20/8/0 that stand on the front row and strike back | 9-62, 101st | 16-0 | 14-31, 82nd | 11-0 |

- **The seat is what fails.** Of the 66 pairings it changed on seeds 1 to 4, 59 were won
  from one seat and had no winner from the other. Of the 191 on seeds 5 to 8, 110 were,
  and in 81 each army won one fight, 64 of them with both fights won from the second
  seat. Neither seat is the better over a whole reading: the first won 5,156 fights and
  the second 5,117 on seeds 1 to 4, and 5,014 and 5,122 on seeds 5 to 8. The pairings
  gather in families, since the champions of a run are close copies of each other: 16 of
  the 66 are two champions of one run against eight of another. And it is not only the
  early champions. Between two of the last band the seat changed 1 and 5 pairings of
  276, where today's rules changed 3 and none.
- **The fights did not stall.** 84 and 83 fights in 100 had a winner, against 86 and 85.
  Two champions of the 200 never take a flag left undefended, where today's readings
  have six.
- **Breeding uses the room, and does not pile onto the cap.** Of the last band's units
  that strike, 155 of 181 and 61 of 187 are above ten health, and 20 and none stand at
  twenty. Its flag carriers average 16.2 and 14.2 health, against 8.0 and 6.8.
- **What it breeds beats what today's rules breed.** The last band bred with the cap was
  fought against the last band bred without it from the same seeds, with the cap in
  force. It won 404 pairings of 576 and lost 107 on seeds 1 to 4, and won 305 and lost
  204 on seeds 5 to 8.
- **Armies are smaller and fights longer.** An army of the last band fields 7.6 and 11.2
  units, against 13.1 and 16.8. The middle fight that was won lasts 20 and 16 turns,
  against 13 and 10.
- **The Lances fall further.** The nine Lances and their Post stand 100th and 111th of
  118, and the last band lost 1 and 3 of its 24 pairings with them. Under today's rules
  the same army, on the bench, stands 53rd and 86th of 111.
- **The plainest army of the new rule stands above nearly everything bred under it.**
  `sturdy` is 2nd and 10th of 118, and the last band lost 16 and 13 of its 24 pairings
  with it. `fort` is 4th on seeds 5 to 8, where the last band lost 23 of 24. Against the
  seven in sum the last band won 85 and lost 63 of 168, and won 88 and lost 59, so it is
  not short of them as the meter counts. But the bench that every new army fights has
  no unit above ten health, so no run was held to the plain armies of the cap. Under
  today's rules the best army in no band stands 16th and 24th of 111.
- **Defence pays no better.** `matches/RESULTS-DEPTH.md` names three signs of a rule that
  makes defence pay. The Bulwark, the one doctrine built to defend, stays at the bottom:
  108th and 111th of 111, where it was 109th and 110th. Of the flags that fell, 76 and 98
  in 100 fell on the square they began on, against 88 and 94. On seeds 1 to 4 that is
  fewer, and it is not defence: every flag that had moved was carried by a unit that
  strikes, and 14 in 100 of the flags that fell did so in the other army's half, where 1
  in 100 did. And the fights with a winner held, as above.
- **One point still decides.** The nine soldiers stand 9th and 59th with 11 health, and
  46th and 87th with 10.
- **A line that stands still does not win.** `tanks` won 9 and 14 of its 117 pairings
  and lost 62 and 31, and the rest had no winner. The last band won 16 and 11 of its 24
  pairings with it and lost none.
- **Nothing written or bred beats everything.** `sturdy` lost to 13 and 29 armies, and
  `tanks` is among them both times.
- **It is not shown to be a deeper game.** The readings found two tiers and one, where
  today's found one and one. On seeds 5 to 8 the one tier is the second band over the
  first, and no later band beat the second twice as often as it lost: the last won 79
  pairings and lost 44. Among all champions 8.9 and 14.2 threes in 100 beat each other in
  a circle, against 15.3 and 10.9.

### What was tried before

Before the meter had its bench, two copies of the game were made with one rule changed in
each: health up to 20 in one, attack no higher than 5 in the other. These are trials,
taken from a game that was not committed, and their folders are not kept. The armies
written by hand for them are, under `armies/`.

#### Bred without a bench

Each copy was read at the usual size with breeding 1.

| | Today, seeds 1-4 | Today, seeds 5-8 | Health to 20, seeds 1-4 | Health to 20, seeds 5-8 |
|---|---|---|---|---|
| Fair: pairings the seat changed, of 4,950 | 27 | 11 | 8 | 30 |
| Decided: fights with a winner, of 9,900 | 9,220 | 8,755 | 8,962 | 8,605 |
| Tiers | 2 | 2 | 2 | 1 |
| Counters in the last band, in 100 | 16.3 | 9.9 | 16.9 | 17.5 |
| Turns of a fight that was won: the middle one, and 19 in 20 over by | 10, 21 | 10, 20 | 14, 34 | 14, 37 |
| Of the last band's units that strike, in 100: above ten health | 0 | 0 | 44 | 68 |
| The same: at the most health there is | 4 | 18 | 7 | 14 |
| Health of the last band's flag carriers, on average | 6.4 | 8.0 | 14.6 | 13.6 |

Each army below was fought against the hundred champions of a reading, from both seats.
It is given as pairings won and lost, with how many champions had a better record.

| Army | What it fields | Today, 1-4 | Today, 5-8 | To 20, 1-4 | To 20, 5-8 |
|---|---|---|---|---|---|
| `lances-and-post` | 9 Lance 5/8/14/7 that obey a Post 1/5/5/1, which carries the flag | 86-11, none | 79-13, 3 | 63-29, 25 | 45-42, 50 |
| `sturdy` | 9 soldiers 6/11/14/2 that walk to the flag, the flag on a wall of 20 | refused | refused | 95-3, none | 93-6, none |
| `fort` | 6 hunters 9/11/20/2, the flag walled into a corner by walls of 20 | refused | refused | 96-2, none | 94-3, none |
| `glass` | 10 soldiers 10/4/13/2, the flag on a wall of 20 | 84-11, 2 | 85-6, 2 | 84-12, 1 | 88-3, none |
| `tanks` | 9 units 4/20/8/0 that stand on the front row and strike back | refused | refused | 2-32 | 5-26 |

`glass` under today's rules was fought with its flag on a wall of 10.

- **The Lances fall, and were never as strong as they looked.** Among these champions
  none and three did better than they did, and with the cap at 20 a quarter and a half
  do. But today's rules already hold armies that beat them. Ten soldiers of attack 10,
  and seven hunters of 9/10/20, each win both fights against them, and against champions
  bred with a bench they won 1 pairing of 100. What the cap adds is an answer that
  stands, where today's answers strike first.
- **Breeding uses the room, and does not spend everything on it.** The armies of the last
  band spent 34 and 38 points in 100 on health, where they had spent 25 and 24. Of their
  units that strike, 44 and 68 in 100 are above ten, spread from 11 to 20, and 7 and 14
  stand at twenty.
- **Fights last four turns longer and are as fair.** The seat changed 8 and 30 pairings
  of 4,950, against 27 and 11.
- **It is not shown to be a deeper game.** The readings found two tiers and one, where
  today's found two and two, and two fights in a hundred fewer had a winner.
- **A line that stands still cannot win, but it can now hold.** `tanks` won 2 and 5
  pairings of 100 and lost 32 and 26: most of its fights had no winner. Yet it won both
  fights against every hand-written army that walks, and the Lances had no winner
  against it. In the first reading the flag still fell on the square it began on in four
  won fights of five.
- **Nothing written beats everything.** `sturdy` beats the Lances, `glass` and `fort` in
  both fights and loses both to `tanks`. `tanks` loses to champions that `sturdy` beats.
  `fort` beats 96 champions of 100 and loses both fights to nine soldiers of health 10.
- **A hand-written army did better than every bred champion in each of the four
  readings.** The bred ladder is short of what a person finds in an afternoon, under
  either rule, which is what `give-the-meter-a-bench` is for.
- **Capping attack gained nothing.** With attack no higher than 5 and health as today,
  one reading on seeds 1 to 4 found the same two tiers, and the seat changed 253
  pairings of 4,950 where it had changed 27.
- **The levels are no easier in sum, and not the same.** The plan that wins them, a line
  on the last row and then the flag, was fought at the sixteen levels of Command and
  Freeplay from twenty starts each. It won 275 of 320 with the Lance, and 276, 252 and
  260 with as many soldiers of 5/11/14, 6/11/14 and 5/16/18 as a level's budget buys.
  But Freeplay 14, the one level it never won with Lances, fell 17, 19 and 19 times in
  20, and Freeplay 9, which it won 12 times, held it to 3, 6 and 2.

#### Bred against the bench, every run begun from the whole of it

The copy with health up to 20 was then bred with every new army fighting the bench and
every run begun from the whole bench, on seeds 1 to 4, and is set beside today's rules
bred the same way. That was the breeding then proposed for the meter, and it is not the
one kept.

| | Today | Health to 20 |
|---|---|---|
| Decided: fights with a winner, of 9,900 | 9,492 | 6,522 |
| Tiers, of 5 | 4 | 2 |
| Fair: pairings the seat changed, of 4,950 | 41 | 23 |
| Counters in the last band, in 100 | 8.6 | 14.4 |
| Champions that never take a flag left undefended, of 100 | 0 | 19 |
| Fights with no winner between two champions that do take one, in 100 | 4 | 19 |
| Turns of a fight that was won: the middle one, and 19 in 20 over by | 16, 29 | 20, 41 |
| Of the last band's units that strike, in 100: above ten health | 0 | 70 |
| The same: at the most health there is | 50 | 7 |
| The last band against the six doctrines, of 144 pairings | won 93, lost 35 | won 108, lost 21 |

- **A third of the fights had no winner.** Of 120 of them fought again, 112 ended
  because nothing had moved or been struck for fifty turns.
- **An army that never moves was bred at once, and is hard to beat.** Nineteen of the
  hundred champions never take a flag left undefended. One of them, nine units of
  7/12/14 whose program never steps, won 21 of its 99 pairings, lost 6, and had no
  winner in either fight of the other 72. Of the twelve best champions one beat it.
- **One point of health is the difference.** The same nine were entered with less
  health. With 11 they did as well. With 10 they lost 21 pairings, and under today's
  rules, against today's champions bred with the bench, they lost 48.
- **The rule behind it is the exchange.** A unit that steps onto another fights one
  exchange and falls back if both still stand. A square held by a unit that no blow
  destroys at once takes two steps or more to win, each paid for again, and the unit
  that stands pays only for its blows. With health no higher than the heaviest blow
  there is always a blow that takes a square at once, and every champion in today's
  column comes for the flag.
- **The armies that do attack finish fewer fights too**: 19 in 100 with no winner, where
  today has 4.
- **What it bred is strong, and more varied.** Its last band beat the doctrines more
  often than today's did, has more counters, and did not end as one family: 3 of its 24
  armies have the flag on a wall, where 21 of today's do.
- **The hand-written armies fall behind.** `sturdy`, which no champion had bettered, won
  55 pairings and lost 36, and 20 champions did better. `fort` won 20 and lost 72. The
  Lances won 4 and lost 83.

### Choices made

- **Twenty: twice the heaviest blow.** Nothing can be made proof, since two blows of 10
  destroy any unit. Eleven outlasts one blow of 10 or two of 5, and sixteen outlasts
  three of 5. It is the one number that was read.
- **A point a point.** Dearer health above ten was not needed in the trials. Weight
  already rises with it, and breeding left one unit that strikes in seven, or fewer, at
  the cap. In the readings it left one in nine, and none.
- **Attack is left alone.** The asymmetry comes from the pool growing. Every type there
  is stays legal, where a cap on attack would refuse every type of attack 6 to 10 in
  every save.
- **No level brings it.** A range is not a card. The types a level hands out and the
  armies it fields are as they were, so the early levels play as they do today, and a
  level that teaches the sturdy soldier is built with the top levels.
- **Armour is withdrawn, and not kept beside this.** Two answers to the same question
  would have to be priced against each other.

### Other ways considered

| Way | Why not |
|---|---|
| Armour: a fifth statistic, 0 to 4, taken off every blow | A wall of 20 takes as many blows of 5 or of 10 to break as a wall of 10 with armour 2 would have: four, and two. Armour needs a price, a row on every screen, and a place in what is disclosed and in what a program reads; this moves one bound. What armour alone does, bite hardest on the cheapest blow, can be proposed again if small blows turn out to rule |
| Attack no higher than 5 | Read, above. It makes the seat matter and refuses stored types |
| A cap of 15, or of 30 | Not read. The nine that stalled the trial with a bench have 12 health and did as well with 11, so a lower cap above ten is not expected to mend it |
| More than ten health only for what does not move | The unit that answers the Lances walks, and what stalled the trial with a bench is a line that does not move |
| The cap together with a rule that ends a quiet fight against whoever held back | Not read. It is a second rule, with its own judging. The readings did not stall, so it would not mend what failed |
| The cap read again with `sturdy` and `fort` on the bench | Not read. The bench is what holds breeding to plain play, and under the cap it held it to none of the cap's own. It would be a bench that today's rules cannot have, so the two rules would no longer be read alike |
| Health above ten at two points a point | Not read. It is what is tried next if every unit goes to the cap |

### Not included

- New levels, or any change to a level's opponent, budget or target. The top levels are
  rebuilt by `harden-the-top-levels`, which follows this and must look again at Freeplay
  9 and 14.
- Any change to attack, energy, compute, the budget or what a point buys.
- New cards.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `unit-types`: health is an integer from 1 to 20
- `unit-movement`: the fare is still a quarter of the health a type was built with, and
  now runs to 5: 3 for health 9 to 12, 4 for 13 to 16, 5 for 17 to 20
- `web-interface`: the design fields take health up to 20; health above ten is drawn in
  tens and ones; what the widest board on a phone must still let a reader count

## Impact

- `domain/unit.py`: the range, and what is said of the fare. `domain/rule_program.py`:
  the range of `my health is below`.
- `http/static/armoury.js` and `workshop.js`: the bounds. `blocks.js`: tens and ones for
  health, on the board and in a list. The Android app is built from the same files.
- `matches/depth.py`: the range breeding draws health from, which is the game's and is
  no new breeding. `matches/RESULTS-DEPTH.md` says at its head that it was taken under
  superseded rules, and the readings under the cap are written up and kept beside it.
- `GAME_RULES.md`: the range, the table of fares and the rules that quote them.
  `RULE_LANGUAGE.md`: the card. `README.md` where it says how health is drawn.
- Tests that hold the old range: `test_basic.py`, `test_movement_cost.py`,
  `test_rule_program.py`, `test_static_serving.py`, `test_campaign_service.py`,
  `test_campaign_http.py`.
- No save, level, doctrine or stored game changes, and no field is added anywhere.
- Replaces `add-armour`, which is removed. `harden-the-top-levels` follows this.
- Depends on `give-the-meter-a-bench`, whose readings it is judged against.
