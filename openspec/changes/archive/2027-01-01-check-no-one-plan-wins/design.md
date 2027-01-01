# Design

## Context

See proposal.md for why. What shapes the approach:

- `tests/command_check.py` already fights a level's solution over formations scattered
  by a seed, with the solution's cards and with plainer ones, and `test_command_levels.py`
  holds every level from Command 3 up to it. It changes the cards and keeps the units,
  so it never tries another kind of soldier, another number of them, or a plan the
  level's author did not think of.
- `matches/basics.py` measures Basics the same way and is run by hand; its figures are
  held by a test.
- A level's `reference` and a plain plan are the same kind of thing: types with cards,
  units on squares, a flag.

### What a measure showed

Plain armies were built outside the repository and fought with the real rules. Each was
a headquarters and as many soldiers of one kind as the level's budget bought, over 20
scattered starts. The figure is how many of the fourteen levels from Command 3 up the
plan won at least half its starts on.

| Soldier: attack, health, energy | Everyone charge | Line on row 4, go | Line on the last row, go | Both edges, go |
|---|---|---|---|---|
| 5, 8, 14: the Lance of Command | 0 | 5 | 13 | 3 |
| 10, 4, 12 | 7 | 10 | 12 | 4 |
| 10, 1, 11 | 1 | 2 | 9 | 1 |
| 5, 10, 16 | 1 | 4 | 12 | 7 |

- On fourteen of all sixteen levels some plain plan won all 20 starts, and on the other
  two it won 18 and 16.
- **Even a charge wins**, with the right soldier: units of attack 10 and health 4 won
  half or more of their starts on seven levels with no plan at all. The levels are
  proven against a charge by their own solution's units, and by no others.
- Each level's shipped solution was also fought once on every other level. Fourteen
  levels were won by a solution not their own, eight of them by an earlier level's. The
  solutions of Freeplay 9, 10 and 11 won the same ten levels, and that of Freeplay 16
  won eleven others.

## Goals / Non-Goals

**Goals:**

- Two tables that say, for each level, whether a plan from elsewhere wins it.
- A list of plain plans that is easy to add to, and never shrinks by accident.

**Non-Goals:**

- A bar, or any change to a level. Those are `harden-the-top-levels`.
- Finding the best plain plan. The list holds what a player tries first.

## Decisions

### The measure lives in `matches/`, and shares one copy of the scattering

`matches/variety.py` is run by hand, as `matches/basics.py` is, and its write-up is a
`RESULTS` file beside the others. `tests/command_check.py` moves to
`matches/command_check.py`, so that the two measures and the tests fight a level and
scatter a formation by the same code. The tests reach `matches/` already.

### A plain plan is data

The list is a file, `matches/plain_plans.yaml`: each soldier by its statistics, and each
plan by the headquarters' cards. An entry may also be a whole army, written as a level's
reference is, for a plan that is more than one soldier and one idea. Every soldier has
the cards of Command's ready made one, with the report.

| Way | Why or why not |
|---|---|
| A file (chosen) | A plan found by a player or by a depth reading is added without touching code, and a test can require that none was removed |
| A list in the code | Nothing to read beside the write-up |
| Found by search each time | A measure that changes its questions cannot be compared with itself |

### A plain plan fills the level's budget

The headquarters stands where the ready made one does and carries the flag. Soldiers are
added while the budget buys one, to sixteen at most, one to a column while there are
columns. Each start scatters them over the three rows behind the front, as
`command_check` does. A plan of two squads is not fought on a level that allows too few
types for it.

### A plan is fought wherever it fits, and the table says where it is early

A card once unlocked may be used on any level, so a player who comes back to Command 3
may bring the cards of Command 8. A player reaching it for the first time may not. Every
plan is fought on every level it fits, and the table marks the levels where it needs a
card not yet unlocked there. A bar can then be set for either reader.

### A solution is fitted to the level it visits

A solution that costs more than the level's budget loses units from the end of its list
until it fits. One that costs less gains units of its most numerous type while the
budget buys one. It is then fought over the same scattered starts as a plain plan. Its
flag carrier and headquarters stay where they are.

### Two figures for each level

- **Plain:** the most starts any plain plan wins on it, and which plan.
- **Borrowed:** the other levels whose solutions win at least half its starts, with the
  earlier levels named apart, since those are the lessons a player already has.

### Twenty starts by default

Twenty starts for sixteen plans and sixteen solutions on sixteen levels is about ten
thousand fights, some six minutes on four cores. Sixty can be asked for. The tests
measure two levels over four starts.

## Risks / Trade-offs

- [The list misses the plan a player actually finds] → It is added when it is found, and
  stays. The depth meter's best all-rounder is a second source.
- [A level looks safe because its plain plans are early there] → The table says which
  are, and gives the figure with and without them.
- [Scattered starts are unkind to a solution made for one formation] → The same starts
  are used for every army, and `campaign-command` already measures solutions so.
- [Six minutes is too long for the suite] → The suite runs a small sample for
  sameness; the write-up is made by hand, as a series is.
