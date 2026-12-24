# Twenty games with the programs in C

The `programs-in-c` change made the language a player writes a subset of C,
compiled by the game into the Forth the unit machine runs. The machine is as
the ninth series left it; what changed is every program in the game: the
four default programs the catalogue ships (the hunter, the explorer, the
vanguard and the warden) and the eleven programs the match doctrines run were
rewritten in C, each keeping its doctrine, and `tests/test_default_army.py`
holds the defaults to theirs clause by clause. These games were played to see
what the whole draw does under the compiled programs, through the real roles,
whether any controller is ever stopped, and what a turn of thinking now costs
in ticks - which is what the ticks a point of compute buys was to be set by.

## What was played

**The code.** Branch `ccr-ab4868e2-ax1gla` with the change applied, at
commit `abf90ec`. Nothing under `src/` or the doctrine files was changed to play
these games.

**The board and the seats.** As in every series since the seventh:
`bgcserver` registers player 1 and player 2 and commits, and that is the
whole of the administrator's setup. 8 x 8 board, 320 points a seat, the
stock array with the catalogue's programs for a stock seat, flag on `keep1`.
The rest rule is `rest-for-everyone`: every standing unit recovers 2 energy a
turn.

**The draw.** The twenty pairings of the eighth and ninth series, numbered
321 to 340: the four games with a Garrison seat, Flag Hunt against each of
the six rebuilt doctrines, the rebuilt doctrines against one another, and the
two mirrors.

**The ticks a point of compute buys.** A point of compute buys 100 ticks a
turn, as it did before the change. The design left the number to be read off
the programs once they were written: the straight run of every default and
every doctrine program was measured against its type's cap, and 100 was the
smallest round number under which each fits with the margin the
cap-on-every-turn test asks for. The table below is what the games then
showed.

## Results

| Game | Player 1 | Player 2 | Outcome |
|---|---|---|---|
| 321 | Garrison | Garrison | undecided on turn 2, its state repeated (as it stood after turn 1) |
| 322 | Advance | Garrison | undecided on turn 10, its state repeated (as it stood after turn 9) |
| 323 | Flag Hunt | Garrison | undecided on turn 73, nothing happened for fifty turns (since turn 23) |
| 324 | Screen | Garrison | undecided on turn 59, nothing happened for fifty turns (since turn 9) |
| 325 | Flag Hunt | Lancers | a draw on turn 14 |
| 326 | Flag Hunt | Heavies | player 2 wins on turn 12 |
| 327 | Flag Hunt | Runners | player 1 wins on turn 14 |
| 328 | Flag Hunt | Bulwark | player 1 wins on turn 21 |
| 329 | Flag Hunt | Executioner | player 2 wins on turn 7 |
| 330 | Flag Hunt | Fugitive | player 2 wins on turn 14 |
| 331 | Lancers | Heavies | player 2 wins on turn 8 |
| 332 | Lancers | Runners | player 1 wins on turn 9 |
| 333 | Lancers | Bulwark | player 1 wins on turn 17 |
| 334 | Heavies | Runners | player 1 wins on turn 9 |
| 335 | Heavies | Bulwark | player 1 wins on turn 16 |
| 336 | Runners | Bulwark | player 1 wins on turn 15 |
| 337 | Executioner | Lancers | player 2 wins on turn 9 |
| 338 | Fugitive | Executioner | player 1 wins on turn 9 |
| 339 | Flag Hunt | Flag Hunt | undecided on turn 73, nothing happened for fifty turns (since turn 23) |
| 340 | Advance | Advance | undecided on turn 9, its state repeated (as it stood after turn 8) |

No controller halted in any of the twenty games: no trace in any log names a
halt, whether at the cap, at the meter or at a fault. Every program ran
within its type's cap on every turn, as `tests/test_match_harness.py` also
holds for each doctrine against the Garrison.

## What a turn of thinking costs

Every trace in the twenty logs, by the program that ran it. The cap is the
type's compute times the 100 ticks a point buys; the ticks are the least and
the most any one turn of that program cost.

| Program | Runs on | Cap | Ticks a turn | Worst turn as a share of the cap |
|---|---|---|---|---|
| hold (`hold.c`) | every stock type under Garrison, Advance and Screen | 300 to 800 | 0 | 0 % |
| warden (catalogue, and `warden.c`) | Keep | 800 | 2 | 0 % |
| vanguard (catalogue) | Pawn | 300 | 31 to 67 | 22 % |
| advance (`advance2.c`, `advance8.c`) | Pawn, Heavy | 300, 400 | 18 to 73 | 24 % |
| guard (`guard8.c`) | Heavy | 400 | 7 to 66 | 17 % |
| hunter (catalogue, and `hunter3.c` to `hunter11.c`) | Runner, Line, Lance, Heavy, Exec | 400, 500 | 7 to 142 | 36 % |
| fugitive (`fugitive.c`) | Runner | 500 | 83 to 110 | 22 % |
| screen (`screen.c`) | Scout | 600 | 54 to 134 | 22 % |
| explorer (catalogue) | Scout | 600 | 50 to 250 | 42 % |

The explorer's worst turn, 250 ticks of a 600 cap, is the nearest any program
comes; the hunter's 142 is the longest path through a program with no loop,
so it is also the most a hunter can ever cost. Nothing is within a factor of
two of its cap, which is the margin the number was chosen for.

**The compiled programs cost about twice what the hand-written Forth did.**
On turn 2 of the mirror a Keep thinks 2 ticks as it did, a Pawn 67 where it
thought 37, a Heavy or a Line 109 where it thought 66, a Runner 134 where it
thought 78 and a Scout 241 where it thought 127. The compiler spends a cell's
address and a fetch on every variable read where a Forth programmer kept the
value on the stack, stores every field of a sensor's answer where the Forth
dropped what it did not need, and takes each argument into a cell where the
Forth left it where it lay. The meter therefore fills about twice as fast: it
charged 10 energy over the whole of game 319 and 48 over game 339, 11 over
game 303 and 23 over game 323, 8 over game 305 and 15 over game 325, and 8
over game 306 and 18 over game 326. The change took this toll on purpose - a
language players can read was worth more than the ticks - and left the
optimiser for later; the machine-code view shows where the ticks go.

## Did the rewrite change anything?

Every pairing was played under the Forth programs in the ninth series (games
301 to 320), on the same board under the same rules, so the two series can
be laid side by side.

**Three games are the same move for move:** the Garrison mirror (321, as
301), Runners against Bulwark (336, as 316) and Executioner against Lancers
(337, as 317). Every order, every step, every blow and every unit destroyed
is the same on the same turn.

**Sixteen games reach the same end by a slightly different road.** Each
departs from its ninth-series game between turn 6 and turn 17, and in each
the first thing to differ is an energy total or an order that follows from
one: a unit that thought twice as many ticks has paid an energy the earlier
game had not yet charged, and a hunter's first question is whether it can
afford a step and the strike that may follow. Where a Pawn stepped and
struck on turn 6 of game 319, the same Pawn in game 339 has one energy
fewer, cannot pay the fare, and the contest it was in is undecided instead.
Thirteen of the sixteen end as before and on the same turn. Three end on a
neighbouring turn: Flag Hunt beats Runners on turn 14 rather than 13 (327),
beats Bulwark on turn 21 rather than 22 (328), and the Advance mirror
freezes after turn 8 rather than turn 7 (340).

**One game changes hands: Flag Hunt against Fugitive (330).** In game 310
the Fugitive's Runner, carrying the flag, walked west into a Lance and the
hunt took the flag on turn 12. In game 330 it turns east on turn 6, keeps its
flag out of reach, and its Lances take Flag Hunt's Keep on turn 14. This is
not the cost of thinking but a correction in the rewrite: the fugitive's
doctrine is to turn away from an enemy its army knows of within two columns,
and the Forth program compared the enemy's row with its own column - `drop
nip` where `nip drop` was meant - so it never turned away from anything. The
C program does what the comment always said, and the doctrine is the better
for it: the Fugitive now beats Flag Hunt as well as Executioner (338, as
318).

## What the games show about the doctrines

Read on its own, the series says what the ninth said:

- **The Garrison games stop quiet, early.** Two Garrisons repeat their state
  on turn 2 (321). Advance walks into a Garrison that gives no orders, loses
  the two Pawns that reach it, and the position is frozen by turn 9 (322);
  the Screen puts its Scouts on the frontier row and the game is quiet from
  turn 9 (324); Flag Hunt's hunters are spent against the standing Heavies
  and Lines by turn 23 and the game stops on turn 73 (323).
- **Flag Hunt** beats Runners (327) and Bulwark (328), draws with Lancers
  (325) by trading Keeps on turn 14, and loses to Heavies (326), to
  Executioner (329), whose attack-10 hunters take the Keep on turn 7 - the
  quickest decision of the series - and now to Fugitive (330).
- **Bulwark loses all four of its games** (328, 333, 335, 336), between turn
  15 and turn 21: eight Walls across the frontier cost anything that hunts a
  few turns of striking, but under two energy a turn the hunters have the
  energy to strike again, and the Heavies behind the Walls guard only what
  comes within two squares.
- **Among the hunting doctrines**, Heavies beat Lancers (331) and Runners
  (334); Lancers beat Runners (332); Executioner beats Lancers (337); the
  Fugitive's moving flag beats Executioner (338) on turn 9. A unit whose
  strike is its whole budget decides a game in under ten turns one way or the
  other.
- **The Advance mirror** (340) freezes after turn 8: the two lines reach the
  frontier at once, the Pawns in front trade blows until neither can afford
  another step, and a line that holds does not change the state.

## Reproducing

```
matches/series.sh 321 322 323 324 325 326 327 328 329 330 331 332 333 334 335 336 337 338 339 340
```

Each game's log is `matches/logs/game_<n>.log`, beside the roles'
transcripts and the turn-by-turn history in JSON.
