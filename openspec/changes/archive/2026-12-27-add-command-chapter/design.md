# Design

## Context

See proposal.md for the motivation. What shapes the approach:

- Cards become C with no loop in it, which is what lets the game say beforehand the
  most a turn can cost.
- A message is three numbers, arrives next turn, does not say who sent it, and
  waits for a sleeper. `say` names one unit, or `"all"`.
- A unit may think compute x 100 ticks a turn, with compute at most 10. Reaching
  that halts it with no order given.
- Workshop's army, versions, formations, stars and card unlocking all exist.

### What a prototype showed

The cards were built roughly, as the C they would become, and fought with the real
rules. Seven units and a headquarters cost 243 points of 320.

Each figure is fights won of 20, over random formations with no two units in one
column. "Six guards" is a Keep with six Heavies round it.

| Orders | Garrison | Keep and four Heavies | Six guards | Guards and raiders | Flag Hunt |
|---|---|---|---|---|---|
| Everyone charge | 14 | 18 | 17 | 6 | 0 |
| Form a line, then go | 18 | 20 | 20 | 4 | 3 |
| Two waves | 17 | 20 | 20 | 7 | 1 |

What follows from it:

- **The cards work**, and in most of these planning wins more often than charging.
  Blows struck on the army's own units fell too, from 102 to 24 against six guards
  with two waves.
- **The gap is not wide enough to teach with.** With five soldiers against six
  guards it was 13 against 17. None of these opponents *needs* command. Enemies
  that do have to be made; the first is under "What level 3 showed".
- **Single fights mislead.** One formation against Flag Hunt was won by forming up
  and lost by charging; over 25 random formations forming up won once and charging
  three times.
- **A line must be able to step aside.** In the first version two units in a column
  never formed up, and the army waited for ever.

## Goals / Non-Goals

**Goals:**

- Teach acting together one idea at a time, with cards as readable as Workshop's.
- Leave every program made today exactly as it is, tick for tick.

**Non-Goals:**

- A language for inventing orders. Seven are fixed.
- Changing the radio or how a fight is resolved.

## Decisions

### Orders stand; they are not steps

A headquarters that steered each unit every turn would be two turns out of date,
and in trials written in C it reached its thinking limit at six soldiers. A
standing order ("form a line on row 5") lets the soldier find its own way, costs
little, and outlives the headquarters, which is what level 8 is about.

### A squad is a type

A type already has a sprite, so "order the Lances" is a picture. Squads chosen unit
by unit on the board were considered; they would make a program depend on which
unit runs it, and need a second thing to be drawn on every unit. Two squads of one
design are two types. That costs a place among the types, which later levels allow
for.

### The first order to a squad stands

It matches how cards are read already: the first that settles things wins. It also
makes a plan in stages read from the top, with the last stage first.

### `Has formed up` is remembered

If it held only while they stood in line, the order to go would break the line, the
condition would stop holding, and they would be called back. Holding from then on is
what a player means by it.

### Orders go to all, reports only to those who ask

Seven units reporting to everyone would fill every soldier's inbox and crowd out
orders. So a report is sent by name to each unit whose cards ask about a squad. The
names and the squads' numbers come from the formation, which is why what a rule list
becomes may now depend on it. The workshop prices cards for the formation shown.
Programs with no command card do not look at it.

### The message

The first number stays the signal, and is 0 for an order or a report. The second
holds the squad and the order, the third the place. A signal's second number is 0,
so neither can be taken for the other.

### Compute up to 20, for everyone

In the prototype a headquarters of sixteen cards commanding three squads could need
2,122 ticks and did use 916 with eight soldiers. A soldier could need 1,384 and used
about 400 to 500. So a full headquarters is close to today's limit in practice and
past it on paper, and the workshop would warn about it.

| Way | Why or why not |
|---|---|
| Compute up to 20 (chosen) | Changes nothing made today; more thinking costs more points, so it balances itself |
| More ticks for each point | Every unit in the game would think for less energy, and every level's targets would move |
| A special limit for a headquarters | A rule for one kind of unit, where today there are none |
| More than one headquarters | Allowed as well, and level 8 teaches it, but two are not needed to make one work |

The generated C is also written tightly, and unrolled where a loop would be. Priced
with the real cards:

| Program | Worst case it is priced at | Most seen in 600 random turns |
|---|---|---|
| Sixteen cards, three squads, obeying and reporting as well | 2,434 | 1,529 |
| Eleven cards, two squads, every question | 1,667 | |
| Two stages for one squad | 864 | 745 |
| A soldier that reports and obeys | 728 | 598 |

So only a program that does everything at once is over the most compute there is, on
paper and not in the runs tried. The workshop says so, as it does today.

Twenty blocks of compute are drawn in two rows of ten.

### The levels are the ladder carried on, in a chapter of their own

Command uses the step format, with keys `command-1` to `command-8`, and the army
that Workshop built. Cards are unlocked by the furthest level open. Because the army
is shared, a type changed here gets a version of its own, as it does between steps.

### Freeplay stays one chapter

A "Freeplay 2" would be another chapter to explain. Sixteen levels in one, with the
second eight locked and saying what opens them, says the same more simply. The map
already turns pages where a chapter does not fit.

### Enemies that need command

A level is made around one weakness of a plain charge:

| Level | What the enemy does to a charge |
|---|---|
| 3 | Takes two soldiers for each Wall, so none can be lost to each other on the way |
| 4 | Five Walls that take a whole line together, so that going by a clock, with some still walking, fails |
| 5 | Has the strength to break one wave and not two |
| 6 | Turns to face whoever comes first, and leaves the other side open |
| 7 | Sends raiders at a flag left alone |
| 8 | Hunts the headquarters |

The harder half of Freeplay uses enemies that command each other, written in C.

Enemies come first in the work. Level 3 is made before anything is built for the
screen, because if it cannot be made to need command the chapter has to be thought
again.

### What level 3 showed

Level 3 is four Walls in an arrowhead before the Keep. None moves. Each destroys any
Lance that strikes it and takes two Lances to break. The solution is a Post and five
Lances for 184 points. Over 100 formations, one Lance to a column, with the units
the same and only the cards changed:

| Cards | Won |
|---|---|
| Form a line, go on turn 8 | 41 |
| Everyone charge | 11 |
| The best stock doctrine, hunter | 6 |
| The other three doctrines | 0 |

- **What the line does is stop them striking each other.** Over 48 formations the
  charge landed 76 blows on its own side and the plan none. Arriving together gains
  nothing by itself: a Wall takes two Lances whether they come at once or not.
- **Waiting is not enough.** In the trials that led to it, soldiers who held where
  they stood and all left on one turn won no more than a charge did.
- **The enemy was found by search and then made plain.** Random enemies that looked
  right on a few formations did much worse on new ones, so every figure here is from
  formations not used to choose the enemy.
- **It is one weakness of a charge, not all of them.** Levels 4 to 8 have their own.

### What the other levels showed

Won of 60 formations not used to choose the enemy, with the same units and only
the cards changed. The charge has everyone go for the flag, and the hunter is the
best of Workshop's doctrines.

| Level | The enemy | Solution | Charge | Hunter |
|---|---|---|---|---|
| 3 Form Up | four Walls in an arrowhead | 29 | 3 | 8 |
| 4 Ready | five Walls | 42 | 9 | 15 |
| 5 Waves | six Walls from side to side | 60 | 2 | 3 |
| 6 Two Sides | six Walls packed, open at the sides | 35 | 1 | 0 |
| 7 Alarm | four Runners after the flag, three Walls | 44 | 0 | 1 |
| 8 Silence | two Stalkers after whoever gives orders, five Walls | 44 | 0 | 0 |

The harder half of Freeplay, against eight armies that command, ten formations
each, and four plain plans, ten each:

| Level | Commanding, of 80 | Plain, of 40 |
|---|---|---|
| 9 The Sortie | 41 | 1 |
| 10 The Home Guard | 40 | 0 |
| 11 The Captain | 34 | 0 |
| 12 The Marshal | 22 | 0 |
| 13 The Reserve | 20 | 4 |
| 14 The Long Watch | 20 | 0 |
| 15 The Breakout | 10 | 0 |
| 16 The Headhunters | 8 | 0 |

- **The solution shipped is sturdier than its army's average.** Those of 9 to 15 won
  all of 32 scattered formations, and that of 16 won 18.
- **"The enemy near my flag" is judged by the enemy nearest whoever asks**, of those
  the army knows. Looking for the one nearest the flag would cost each asker a second
  search of all it knows.
- **"Fall back" is to the first two rows**, since a whole squad does not fit beside
  the flag, or in one row with a second squad there.
- **The pair ready made stands on three rows.** Two soldiers who reach a Wall on one
  turn from both sides strike each other, and the first level is not the place to
  meet that. It wins, and leaves a star to earn.

## Risks / Trade-offs

- [A level that does not need command teaches nothing] → Each enemy was measured
  before its level was written up.
  The measure is in the spec: the solution wins at least twice as often as a charge.
- [Sixteen enemies to balance] → Made in order, a few at a time, and measured over
  many formations rather than one.
- [Two turns between report and reply feels like a fault] → Level 1's hint says so,
  and studying a fight shows each order with the turn it was given.
- [A sleeping unit does not report] → A turn's gap is allowed for. Longer sleeps are
  counted as missing, and the hint of level 5 says so.
- [Higher compute is open to multiplayer] → It costs a point each and was asked for
  by nobody there; it cannot make a type cheaper than it is today.
- [Players who finished are sent to a new chapter] → It is the next thing to play,
  and the map is one press away.
- [`add-hacker-chapter` also adds a chapter] → Neither needs the other. Whichever is
  applied second has its changes to the shared requirements brought up to date first.
