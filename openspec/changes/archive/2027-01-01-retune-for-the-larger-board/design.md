## Decisions

**The smallest change that wins.** For each solution that lost, one thing was varied at a time: the turn
of an order, the row of a line, the squares of a "go to", then where units stand. What is asked of the
player in a level, and its lesson, are left alone. Level 6 of Basics is still won by sending out the Scout
and level 8 by one Heavy ahead of the rest.

**Targets follow the old rule.** Turns are the solution's and two more, ticks the solution's and about an
eighth more, rounded up to a hundred. A level of Hacker keeps its step's points and turns and asks for less
than half its ticks.

**Difficulty is measured as before**, by `matches/basics.py` (200 formations drawn at random a level) and by
`tests/command_check.py` (the solution and the plainer plans from scattered formations). Both now draw
formations from the eight columns an army opens in.

| Basics level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 8 by 8, % won | 100 | 63.5 | 42 | 32 | 27.5 | 24.5 | 15.5 | 9.5 |
| 16 by 16, before | 99 | 82 | 30 | 26.5 | 30.5 | 8.5 | 39 | 13 |
| 16 by 16, now | 99 | 82 | 46.5 | 38 | 30.5 | 21 | 17 | 13 |

Of 24 scattered formations of each Command level:

| Command level | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- |
| the solution wins | 11 | 17 | 24 | 13 | 17 | 12 |
| the best plainer plan wins | 1 | 7 | 2 | 1 | 0 | 0 |

**The doctrines were played against each other, and nothing was changed for it.** All ten, each against each
from both seats:

| | 8 by 8 | 16 by 16 |
| --- | --- | --- |
| undecided, of 100 | 32 | 34 |
| won by seat 1 and by seat 2 | 34, 34 | 33, 33 |
| turns to a win, median and most | 12, 21 | 20, 30 |
| most wins | Fugitive 16, Executioner 14, Heavies 14, Lancers 12 | Executioner 14, Fugitive 14, Lancers 14, Heavies 10 |

## Risks

- Formations spread over all sixteen columns win less often: orders such as "form a line" assume an army
  that starts together. The Command figures hold for armies in the eight middle columns.
- The tables are of the shipped solutions, not of people. Playing the levels may show one to be too easy
  or too hard in a way these do not.
