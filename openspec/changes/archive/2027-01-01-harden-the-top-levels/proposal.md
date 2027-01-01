# Proposal

**Archived on 1 January 2027, and not built.** It came out of an exploration of how to
make the game deeper, which was closed with no rule adopted. It got no further than this
proposal, so nothing of it was begun and it changed nothing in the game. It was written
for the 8 by 8 board, before the game moved to a board of 16 by 16 on which every unit
sees the squares around it (`double-board-and-sight`). The campaign was balanced again for
that board, so the figures below are of the levels as they were, and would have to be
taken again. What follows is the proposal as it stood. To take it up again, move this
folder back to `openspec/changes/harden-the-top-levels`.

## Why

The top of the campaign is meant to be hard, and it can be walked through. Over twenty
scattered starts, some army of a headquarters, one kind of soldier and one plan won every
start on fourteen of the sixteen levels of Command and of Freeplay's harder half. One
of them - Lances told to line up on the last row and then take the flag - won at least
half its starts on thirteen of the fourteen levels from Command 3 up. Fourteen of the
sixteen are also won by another level's shipped solution.

The levels are alike where it matters:

- All sixteen opponents keep the flag on the same square, the middle of the back row,
  with its sides open. An army that goes round arrives beside it.
- In Command 3 to 6 nothing of the opponent's moves.
- A defender learns of an attacker only by being struck, so it cannot answer one that
  goes round.
- The plans that win leave their own flag alone at home. Nothing makes a player defend.

A level that can be won without its lesson teaches nothing, and the lessons are what a
player builds a final army from.

## What Changes

- **Command 3 to 8 and Freeplay 9 to 16 are rebuilt**: new opponents, solutions and
  targets, level by level. Each keeps its name, what it asks and the cards it brings.
  Basics, Workshop, the first two levels of Command, Freeplay 1 to 8 and Hacker are not
  touched.
- **Each rebuilt level is held to two bars**, measured as `campaign-variety` measures
  and proven by the system's tests:

  | Bar | What it asks of a level |
  |---|---|
  | No plain plan | No plain plan wins more than one scattered start in five |
  | No borrowed lesson | No earlier level's solution, fitted to the level's budget, wins as many as half |

  Each is still proven winnable by a shipped solution with three stars, and still needs
  its cards, as now.
- **Opponents are built differently:**

  | Today | Rebuilt |
  |---|---|
  | The flag is on the middle square of the back row | It stands somewhere else from level to level: a corner, a side, behind its own lines |
  | Its sides are open | It is closed in, so that the way to it is the way the level teaches |
  | Most opponents wait | From Command 7 on, part of every opponent comes for the player's flag, soon enough to take one left alone |
  | A defender answers only what strikes it | Defenders answer what their army knows: an alarm from their headquarters |

- **The last four opponents may be outspent.** The opponents of Freeplay 13 to 16 may
  cost up to a quarter more than the player is given: 400 points against 320. Every
  briefing says what its opponent cost, in a hardcore save too.
- **A level won before stays won**, and everything it opened stays open. Its stars are
  earned again, because they were scored against another opponent. Kept fights are
  records and play as they were.

### What was tried

Opponents were laid out roughly and fought outside the repository: sixteen plain armies,
eight scattered starts each, and then random armies of two squads at 320 points.

| Opponent | Its points | Won by the plain armies, of 128 fights | Random armies that beat it |
|---|---|---|---|
| Freeplay 12 as shipped | 307 | 54 | not tried |
| Flag closed in at the middle | 307 | 49 | not tried |
| Flag walled into a corner, three raiders | 285 | 28 | 61 of 610 |
| A fortress in the corner with a reserve | 400 | 0 | 13 of 610 |
| Flag closed in at the middle, raiders, more of everything | 441 | 15 | 48 of 460 |

- Closing the flag in is not enough at equal points. A soldier of attack 10 breaks a wall
  in one blow, and won 26 of the 28 against the walled corner.
- More points held every plain army out, and one random army in fifty still won. That
  is the room a hard level needs: closed to a plain plan, open to a made one.
- With walls that took two off every blow, and were charged nothing for it, the two
  closed layouts that cost no more than the player fell from 49 to 10 and from 28 to
  none. That was armour, which was withdrawn for a cap on health of 20. A wall of 20
  health takes as many blows of 5 or of 10 to break as a wall of 10 that takes two off
  each, four and two, and costs ten points more. The cap was read and is not adopted
  (`raise-the-health-cap`, archived), so no wall takes more than two blows of 5, and
  those layouts were not fought with walls of 20.

### Choices made

- **On the rules as they are.** This waited on sight and on the cap on health, since
  opponents that see, or that field more than ten health, are built differently and
  sixteen levels should be rebuilt once. Both are settled: each was read and is not
  adopted (`let-units-see` and `raise-the-health-cap`, archived). No opponent sees and
  none fields more than ten health, so the levels are rebuilt on today's rules with the
  extra points.
- **More points, said openly.** The other ways to make an opponent stronger are hidden
  ones: rules the player does not have. Points are the game's own measure, and the
  briefing states them.
- **Only the last four.** Up to Freeplay 12 a player is still learning, and a fight they
  lose should be one they could have won on equal terms.
- **Stars are earned again.** Keeping stars scored against an opponent that no longer
  exists would leave a total that cannot be explained.

### Not included

- A new level, card or chapter. One army for all eight is `add-the-gauntlet`.
- Any change to how a level is opened, scored or briefed, but for the opponent's points.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-command`: the levels from the third on, and Freeplay's harder half, are held to the two bars; the last four opponents of Freeplay may cost more than the player's budget
- `campaign-ladder`: an opponent may cost more than its level's budget where a level says so; a briefing gives the opponent's points
- `campaign-variety`: the bars a level is held to, and the test that holds it
- `campaign-progress`: the stars of a level whose opponent was rebuilt are earned again
- `web-interface`: the opponent's points in a briefing

## Impact

- `campaign/command/3.yaml` to `8.yaml` and `campaign/freeplay/9.yaml` to `16.yaml`: the
  opponents, their programs in C, the solutions and the targets.
- `service/campaign.py`: the check that an opponent costs no more than its budget, the
  briefing, and the stars of a rebuilt level in an older save.
- `tests/test_command_levels.py` holds the bars; `matches/RESULTS-VARIETY.md` is measured
  again and says so at its head.
- `level.js`: the opponent's points. `README.md` where it describes the levels.
- Nothing in `domain/`: no rule of the game changes here.
- Depends on `check-no-one-plan-wins`. `let-units-see` and `raise-the-health-cap` are
  settled: neither is adopted.
