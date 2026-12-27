# Design

## Context

See `proposal.md` for what was found.

- A program sees the board as the turn began. `map(x, y).kind == FRIEND` is how
  the other programs ask whether a square is held by their own.
- The guard steps along the longer axis, and along the row when the two are
  equal. On Raiders the Heavies stand at (2, 0) and (4, 0) with the Keep
  between them at (3, 0). An attacker at (3, 1) is diagonal to both, so both
  step along the row, onto the Keep. Two blows of 5 are its whole health.
- Friendly fire is total by rule R5.7, so the engine is doing what it should.

## Goals / Non-Goals

**Goals:**

- The same opponents, no longer beating themselves.
- A test that finds the next program written with this mistake.

**Non-Goals:**

- Making the guard cleverer, or any level harder on purpose.
- Two units of one side meeting in an empty square. A program cannot see
  another's order for the same turn, so avoiding it takes the radio or a rule
  of precedence. It would also change Basics 6, whose difficulty is measured.

## Decisions

### 1. A blocked guard rests; it does not go round

Both were first fought in scratch copies of the programs, against the same 120
formations of step 7, and with the shipped solution:

| Guard | Formations that win | Undecided | Shipped solution |
|---|---|---|---|
| today | 57 | 8 | turn 11 |
| rests | 54 | 7 | turn 13 |
| tries the other axis | 42 | 17 | turn 12 |

Resting keeps the step as hard as it was. Going round makes it harder and
doubles the fights nobody wins. The most a guard thinks in a turn goes from 66
ticks to 111, of the 400 its compute allows. The program as it was built gives
the same figures as the scratch copy that rests.

### 2. The fugitive rests too

It could turn round instead, but its heading is kept between turns, and a unit
of its own either side would have it turn for ever. With both programs fixed,
the 60 variations of step 6's solution gave no own-flag blow. They won 39 where
they win 42 today, and the shipped solution's result was unchanged.

### 3. The rule is tested on what opponents do, not on their text

The test fights every level and compares each order in the turn's traces with
where the opponent's units stood at the end of the turn before. Looking for
`FRIEND` in the source would pass a program that asks and ignores the answer.

Each level is fought with its shipped solution and a few fixed formations.
That is enough to fail on step 7 and Bulwark as they are today. Step 6 failed
only 3 times in 120, so the two programs are also tested directly, each with a
friend on the square it would take.

### 4. Freeplay is put back in order

Seven armies and the 200 formations of the last Basics level were fought again.
The method gives today's recorded figures exactly for both doctrines.

| Doctrine | Today | Both fixed |
|---|---|---|
| Bulwark | 6 of 7, 37.5% | 5 of 7, 29.5% |
| Fugitive | 0 of 7, 10.5% | 0 of 7, 10.5% |

Advance is at 5 of 7 and 30%, and Garrison at 3 of 7 and 22%; neither uses these
programs. So the order becomes Advance, Bulwark, Garrison, and the rest as they
are. It is settled by the share, and by one formation of the 200: the two are
all but even, and either could stand first without a player noticing.

These are of the programs as built. The scratch copies gave Bulwark 4 of 7 and
31%: asking after a square in other words costs other ticks, which is enough to
rest a Heavy a turn sooner or later. A program worded afresh is measured
afresh.

### 5. Step 7's targets stay

Its solution meets the turn target of 13 with nothing to spare. That is what
the ladder requires, and moving the target would change stars already earned.

## Risks / Trade-offs

- [Step 7 has no spare turn, so a later change that slows its solution fails
  the ladder's test] → The failure is loud, and the target can be moved then.
- [An army that beat step 7 only by the enemy's mistake no longer does] → The
  win is kept and later levels stay open. Fighting it again is a real fight.
- [Basics 6 becomes harder or easier] → Its share was measured at 24.5% before
  and after, and `test_each_level_is_harder_than_the_last` measures it again.
- [Fights take time in the suite] → A few formations a level, on SQLite only.
