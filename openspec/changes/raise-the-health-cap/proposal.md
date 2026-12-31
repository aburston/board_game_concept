# Proposal

## Why

Attack reaches 10 and health stops at 10, so every unit there is falls to one blow of 10
or to two of 5. A unit can be made to strike harder than anything can stand, and none can
be made to stand. The only answer to a heavy blow is a heavier one, struck first.

The cap binds where play is strongest. When breeding was made to fight plain armies (see
`give-the-meter-a-bench`), 21 of the 24 armies of its last band came to field soldiers of
attack 10 and health 10: the most there is of both.

And one point past it changes who wins. Two armies of nine soldiers were written that
differ by one point: attack 6 and energy 14 in both, health 10 in one and 11 in the
other. The first loses both its fights to the campaign's nine Lances and their Post. The
second wins both. A soldier of 11 is still standing after two blows of 5, or one of 10,
and today no unit may be.

A bigger pool of health, with attack left where it is, gives the game a second answer
and adds no statistic to it. This takes the place of armour, which was proposed as a
fifth statistic for the same end and is withdrawn.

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

The cap is kept only if readings of the depth meter bear it out, and they are taken once
the meter has its bench (`give-the-meter-a-bench`). The readings first kept were bred
without one. They ranked the Lances first, and found two tiers where a reading bred
against the bench found four. Two readings are taken with the cap, on the seeds of the
two kept without it, and are taken again with the armies under `armies/` entered.

| The readings with the cap show | Then |
|---|---|
| All of: no fewer tiers than without it; the seat changes fewer than one pairing in a hundred; at least four fights in five have a winner; and of the last band's units that strike, a tenth or more are above ten health and fewer than a third stand at twenty | It is kept |
| The first three, but fewer than a tenth of those units are above ten, or a third or more stand at twenty | Twenty is the wrong number or a point the wrong price, and it is read again with another |
| Fewer tiers on one set of seeds and not on the other | A third set is read under both rules, and it is kept if it has no fewer on two of the three |
| Fewer tiers on both, or the seat or the fights with no winner fail | It is not adopted, and this proposal is closed with the readings kept |

The trials below were bred without a bench. By them the seat, the fights with a winner
and the use made of the room all hold, and tiers are fewer on one set of seeds. The cap
has not yet been read with a bench.

### What was tried

Two copies of the game were made with one rule changed in each: health up to 20 in one,
attack no higher than 5 in the other. Each was read at the usual size with breeding 1.
These are trials, taken from a game that was not committed, and their folders are not
kept. The armies written by hand for them are, under `armies/`.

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

### Choices made

- **Twenty: twice the heaviest blow.** Nothing can be made proof, since two blows of 10
  destroy any unit. Eleven outlasts one blow of 10 or two of 5, and sixteen outlasts
  three of 5. It is the one number that was read.
- **A point a point.** Dearer health above ten was not needed in the trials. Weight
  already rises with it, and breeding left one unit that strikes in seven, or fewer, at
  the cap.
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
| A cap of 15, or of 30 | Not read. The judging says when another number is tried |
| More than ten health only for what does not move | The unit that answers the Lances walks, and a line that stands does not win at 20 |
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
