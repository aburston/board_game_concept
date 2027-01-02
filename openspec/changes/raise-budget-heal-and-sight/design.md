# Design

## Context

See `proposal.md` for why. What shapes the work:

- Resolution is deterministic and decided from the board and the orders alone. Supply,
  refill and found flags are therefore part of a game's state, its record and the state
  compared when a game is stopped for repeating itself.
- Sight is one constant, `SIGHT_RANGE`, read by `Board._look` and `Board.seenBy`. Flags
  reach programs through `Snapshot` and people through the published flags and the briefing.
- All but a handful of the shipped hunters walk at `enemy_flag()` and stand still when it
  answers -1 -1. Hiding flags without teaching them to search ends nearly every fight
  undecided.
- `let-units-see` and `let-units-heal` were built and closed. Their patches and readings in
  the archive show every place a statistic has to be carried. Their rules differ from these.

## Goals / Non-Goals

**Goals:**

- One set of rules for both seats, every interface and both storage backends.
- A hidden flag's square is never sent to a client that may not know it.
- Every campaign level stays winnable by its shipped solution, within its targets.

**Non-Goals:**

- Proving the new rules deep. They are adopted on the user's judgement.
- Opponents written to answer healing or to out-scout a player. They search, and no more.

## Decisions

### The supply belongs to the flag, not to its carrier's energy

The trials paid for healing out of the energy of a carrier that did nothing else. Real
carriers move, strike and think, and every unit gets 2 energy back a turn, which is the fast
refill that made holding best. A separate supply of 9 keeps healing slow whatever carries the
flag, and a player need not design a carrier round it. The alternative, charging the
carrier's energy, would make a large-energy carrier an unlimited healer.

### 9, refilled 1 every 16 turns, at any budget

At 480 points the trials used 9, and at 320 they used 6. Below 5 a rush won everything, and
from 12 waiting did. One figure is easier to learn than one that follows the budget. Small
early levels get more healing for their size than was tried, so they are checked level by
level. The figures are named constants in one place.

The trials refilled on turns 16, 32 and so on. Here the sixteen turns are counted from the
turn the supply stops being full. A full supply then carries no clock, so two idle armies
still stop as a repeated state, and a state that does repeat really can never change.

### Healing comes after rest and before seeing

It reads the board as the turn left it, so a unit that gets home is healed that turn and an
enemy that arrives stops it that turn. A unit destroyed is gone first. Every flag is settled
from the same board, so no order matters. Any enemy still in the game stops healing, a Wall
included; the units of a player who is out do not, or a dead army could shut a flag for good.

### The carrier and types with no energy are not healed

The carrier was not healed in the trials, and one that mends itself would be hard to remove.
A Wall is left out because a turn heals all or none: chipped Walls beside the flag, where the
stock army puts them, would use up the supply or stop it for everyone. This was not tried.

### Sight is a fifth statistic that any type may buy

Cost is `2 * (sight - 1)`, so the 1 every type has is free and 6 costs 10. The closed
`let-units-see` made a type give up moving, fighting or thinking to see. That was to keep
sight special; here the price does it, and only scouts were tried. If sight on every soldier
turns out best the price is the first thing to change.

Sight is not mutual when two units see different distances: `sighted_by` is filled from the
seer's own range. What is seen is disclosed as a neighbour is today, statistics and all.

### Whether flags are hidden is fixed in the game's setup

One stored field, absent meaning shown, so a stored game keeps the rule it was played by. New
multiplayer games are made with flags hidden, and a level's file says which it is. What each
seat has found is kept beside its map with the square and the turn. The published flags
become one answer per seat; the whole-board answer stays for the observer, the administrator
and a resolved game.

`enemy_flag()` still answers -1 -1 when there is nothing to answer, so a program that checks
for it needs no change. The card `no enemy flag is left` must not hold for a flag merely not
found, or an army would stop fighting on turn 1.

### The line is drawn at Workshop 6

Workshop 3 teaches that every unit knows where the flag is, and Workshop 6 is *Out of Sight*,
which unlocks `explore`. It is where searching is already taught, and it brings bought sight and
the card `no enemy flag has been found`. Hacker retells the same eight lessons in C, so it
changes at the same number. Everything after Workshop hides flags, so the rule changes once.
Workshop 4, *The Raid*, which teaches the carrier and going home, brings `my flag's supply is
below N`.

Drawing the line before Command means its solutions must find a flag before taking it. An
order to take a flag nobody knows of passes on, so a soldier's next card can explore.

### How stock hunters search

They share the Scout's idea, `nearest_unknown`, but a crowd sent to the same nearest square
moves as one. Each crosses the board down its own column first, which the array has already
spread, waits a few turns behind its own rather than bunch, and only then goes to the nearest
unknown square. It fits the 400 ticks of the Lance and the Heavy, so no cost changed.

### Two words, not one

A flag that has fallen and a flag that has not been found both answer -1 to `enemy_flag()`,
and a hunter should rest at the first and search at the second. So a program can also ask
`flags_left()`. The word for the supply is `flag_supply()`, as `supply` was too likely to be a
name a player's own program already uses.

### Basics explains healing and sight as they happen

The first attack is already explained by stopping the fight and pointing at the units. The
same bubbles are used on the fourth level, which is about guarding, and the sixth, which
brings the Scout. Healing is told in two stops, since the hurt and the mending are on
different turns: where a unit is first hurt, and where one is first healed. The numbers come
from the server's record of that fight, so they are true wherever the units were put. The
fourth level was made again so that both are seen when it is fought as it opens.

### The stock array gains a third rank

Two Runners, two Lances and two Lines stand in front of the sixteen: 308, 10 more for each of
two Scouts, and 140 for the new six make 468. That leaves the 12 points to edit with that
there are now. A wider array would fill the flanks the larger board was made to leave free.

### Campaign levels are changed only as far as they need

Budgets below 320 stay, and so does Command 5 at 330. The last levels of Basics and Workshop
are the default by rule. Each opponent offered at the default budget is built up to at least
432 points by adding to what it already is, so that it keeps its character. Then, as in
`retune-for-the-larger-board`: fight every shipped solution, mend those that fail, and set
turn and tick targets from what they take. Solutions are mended before targets, so that no
target is loosened to hide a solution that no longer works.

The second half of Freeplay runs from the easiest, and hiding flags changed which that is:
armies that sit round their flag are now the hardest. The eight were put in a new order. A
level's key stays with its army, so a star already won stays with the opponent it was won from.

## Risks / Trade-offs

- [A hidden flag makes more fights end undecided] → Count them over the opponents and the
  stock mirror before and after. Searching is done when the share is no worse than today's.
- [A ladder that no longer gets harder level by level] → `test_campaign_basics.py` measures
  it for Basics. For the rest the order is checked with the reference armies.
- [A player learns where a campaign flag is by losing once, and walks there by column] →
  Accepted, and said in the proposal. Programs still have to find it.
- [A hidden square leaks through a briefing, a hint, an opponent's formation or the replay of
  a hardcore fight] → One test walks every answer of the HTTP API for the square.
- [Holding becomes best and battles go quiet for sixty turns] → Seen in a trial of two armies
  that both wait. Not addressed here. It is the first thing to watch for when playing.
- [Long games from healing that never ends] → A supply runs out, healing does not reset the
  quiet count, and the turn cap stands.
- [Six squares of sight for every unit slows a turn] → 169 squares a unit at most; measure a
  full game of 480 points a side against today's time.
- [Stars earned against old targets] → Kept as earned, as in the last retune.

## Migration Plan

Nothing is converted. A type with no sight reads as 1, a game with no flag rule as shown, a
record with no supply says nothing of one. A game in setup when the update lands keeps the
budget its players were registered with. A campaign save keeps its stars and formations, and
a level whose opponent changed is simply fought against the new one. To go back, restore the
earlier version and a copy of the data from before: games and armies made since hold types
and budgets it would read wrongly.
