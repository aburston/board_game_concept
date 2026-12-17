# Twenty games under the Forth machine

The `forth-unit-machine` change replaced the register machine inside each
unit with a Forth stack machine - two stacks, a memory of cells, a word set
of fifty-odd words each with one published price - and retired the C-style
preprocessor, since `: name ... ;`, `constant` and `variable` are Forth's own
macro system. Every program in the game was rewritten for it: the four
default programs the catalogue ships (the hunter, the explorer, the vanguard
and the warden) and the eleven programs the match doctrines run. The rewrite
was to keep each program's doctrine, and `tests/test_default_army.py` holds
the defaults to theirs clause by clause; these games were played to see what
the whole draw does under the new programs, through the real roles, and
whether any controller is ever stopped.

## What was played

**The code.** Branch `ccr-ab4868e2-ax1gla` with the change applied, at
commit `e1fd059`. Nothing under `src/` or the doctrine files was changed to play
these games.

**The board and the seats.** As in every series since the seventh:
`bgcserver` registers player 1 and player 2 and commits, and that is the
whole of the administrator's setup. 8 x 8 board, 320 points a seat, the
stock array with the catalogue's programs for a stock seat, flag on `keep1`.
The rest rule is `rest-for-everyone`: every standing unit recovers 2 energy a
turn.

**The draw.** The twenty pairings of the eighth series (games 251 to 270),
numbered 301 to 320: the four games with a Garrison seat, Flag Hunt against
each of the six rebuilt doctrines, the rebuilt doctrines against one another,
and the two mirrors.

## Results

| Game | Player 1 | Player 2 | Outcome |
|---|---|---|---|
| 301 | Garrison | Garrison | undecided on turn 2, its state repeated (as it stood after turn 1) |
| 302 | Advance | Garrison | undecided on turn 10, its state repeated (as it stood after turn 9) |
| 303 | Flag Hunt | Garrison | undecided on turn 73, nothing happened for fifty turns (since turn 23) |
| 304 | Screen | Garrison | undecided on turn 59, nothing happened for fifty turns (since turn 9) |
| 305 | Flag Hunt | Lancers | a draw on turn 14 |
| 306 | Flag Hunt | Heavies | player 2 wins on turn 12 |
| 307 | Flag Hunt | Runners | player 1 wins on turn 13 |
| 308 | Flag Hunt | Bulwark | player 1 wins on turn 22 |
| 309 | Flag Hunt | Executioner | player 2 wins on turn 7 |
| 310 | Flag Hunt | Fugitive | player 1 wins on turn 12 |
| 311 | Lancers | Heavies | player 2 wins on turn 8 |
| 312 | Lancers | Runners | player 1 wins on turn 9 |
| 313 | Lancers | Bulwark | player 1 wins on turn 17 |
| 314 | Heavies | Runners | player 1 wins on turn 9 |
| 315 | Heavies | Bulwark | player 1 wins on turn 16 |
| 316 | Runners | Bulwark | player 1 wins on turn 15 |
| 317 | Executioner | Lancers | player 2 wins on turn 9 |
| 318 | Fugitive | Executioner | player 1 wins on turn 9 |
| 319 | Flag Hunt | Flag Hunt | undecided on turn 73, nothing happened for fifty turns (since turn 23) |
| 320 | Advance | Advance | undecided on turn 8, its state repeated (as it stood after turn 7) |

No controller halted in any of the twenty games: no trace in any log names a
halt, whether at the cap, at the meter or at a fault. Every program ran
within its type's cap on every turn, as `tests/test_match_harness.py` also
holds for each doctrine against the Garrison.

## Did the rewrite change anything?

Four of the pairings were played under the current rules before, in the
readable-programs series (games 281 to 285): the stock mirror (281, now 319),
Flag Hunt against Garrison (282, now 303), against Lancers (284, now 305) and
against Heavies (285, now 306). Advance against Flag Hunt (283) is not in the
twenty-game draw.

**Games 319 and 303 are games 281 and 282 move for move.** Every order, every
step, every blow and every unit destroyed is the same on the same turn; the
only lines of the logs that differ are the traces (how many ticks each
controller thought) and, following from them, a few energy totals. The
default programs make the choices they made before, on every board the stock
army reaches in these two games.

**Games 305 and 306 end as 284 and 285 did, on the same turn, and differ in
one decision each.** In game 305 the first order to differ is on turn 10,
where `heavy2`, which stepped south in game 284, holds; in game 306 it is
also turn 10, where `heavy5`, which stepped north in game 285, holds. In each
case the unit is a hunter, and a hunter's first question is whether it can
afford a step and the strike that may follow; the unit had one energy less
than it had at the same moment of the earlier game, so it rested where before
it stepped. The fights that follow are then a turn or a square apart, and the
games reach the same end by a slightly different road.

**Where the energy went.** The Forth programs cost more ticks a turn than the
register programs did, because every value moved is a word and every word is
a tick: on turn 2 of the mirror a Keep thinks 2 ticks where it thought 1, a
Pawn 36 or 37 where it thought 21, a Heavy or a Line 65 or 66 where it
thought 32, a Runner 78 where it thought 43, and a Scout 127 where it thought
78 - between one and a half and two times the old bill. The meter therefore
fills sooner: it charged 4 energy over the whole of game 281 and
10 over game 319, 4 over game 282 and 11
over game 303, none at all over games 284 and 285 and 8 and
8 over games 305 and 306. Each charge is an energy, and an
energy is exactly what a hunter counts before it steps. The doctrine is
unchanged; the price of thinking is not, and the game shows it as a unit
resting a turn it used to march. Every default program still fits its cap
several times over (the hunter's straight run is 174 ticks against a Runner's
500), so the cost is in energy a point at a time, never in a turn without an
order.

## What the games show about the doctrines

The sixteen other pairings have no earlier game under the current rest rule
to stand beside: the eighth series played them with energy returning only to
a unit that rested, and under that rule every decided game ran between turn
20 and turn 89, where these end between turn 7 and turn 22. What can be read
off this series on its own:

- **The Garrison games stop quiet, early.** Two Garrisons repeat their state
  on turn 2 (301, as 251 did). Advance walks into a Garrison that gives no
  orders, loses the two Pawns that reach it, and the position is frozen by
  turn 9 (302); the Screen puts its Scouts on the frontier row and the game
  is quiet from turn 9 (304); Flag Hunt's hunters are spent against the
  standing Heavies and Lines by turn 23 and the game stops on turn 73 (303,
  as 282 did).
- **Flag Hunt** beats Runners (307), Bulwark (308) and Fugitive (310), draws
  with Lancers (305) by trading Keeps on turn 14, and loses to Heavies (306)
  and to Executioner (309), whose attack-10 hunters take the Keep on turn 7
  - the quickest decision of the series.
- **Bulwark loses all four of its games** (308, 313, 315, 316). Eight Walls
  across the frontier cost anything that hunts a few turns of striking, and
  under two energy a turn the hunters have the energy to strike again; the
  Walls never attack, the four Heavies behind them guard only what comes
  within two squares, and the Keep falls between turn 15 and turn 22.
- **Among the hunting doctrines**, Heavies beat Lancers (311) and Runners
  (314); Lancers beat Runners (312); Executioner beats Lancers (317); and
  the Fugitive's moving flag beats Executioner (318) on turn 9 while losing
  to Flag Hunt (310) on turn 12. A unit whose strike is its whole budget -
  the Lance at attack 8 and health 2, the Exec at attack 10 and health 4 -
  decides a game in under ten turns one way or the other.
- **The Advance mirror** (320) freezes on turn 7, where under the old rest
  rule (270) it ran to turn 59: with two energy a turn the two lines reach
  the frontier at once, the Pawns in front trade blows until neither can
  afford another step, and a line that holds does not change the state.

## Reproducing

```
matches/series.sh 301 302 303 304 305 306 307 308 309 310 311 312 313 314 315 316 317 318 319 320
```

Each game's log is `matches/logs/game_<n>.log`, beside the roles'
transcripts and the turn-by-turn history in JSON.
