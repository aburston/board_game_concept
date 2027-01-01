# Proposal

**Archived on 1 January 2027, and not built.** It came out of an exploration of how to
make the game deeper, which was closed with no rule adopted. None of its tasks was begun,
so it changed nothing in the game, and what it asks of the specifications was not folded
into them. It was written for the 8 by 8 board, before the game moved to a board of 16 by
16 on which every unit sees the squares around it (`double-board-and-sight`). The campaign
was balanced again for that board, so the figures below are of the levels as they were,
and would have to be taken again. What follows is the proposal as it stood. To take it up
again, move this folder back to `openspec/changes/check-no-one-plan-wins`.

## Why

The campaign is meant to build an army a lesson at a time, so each level has to ask for
something the levels before it did not. Every level of Command and of Freeplay's harder
half is proven winnable, and proven to need its own cards against a charge and against
Workshop's doctrines. Nothing sets a level against the other lessons, or against a plain
plan that is not a charge.

Measured, it shows. A headquarters and as many Lances as the budget buys, told to line up
on the last row and then take the flag, won every one of 60 scattered starts on eleven
of those sixteen levels. Fourteen of the sixteen are won by another level's shipped
solution, and eight by the solution of an earlier level. A player who finds one such
plan need never learn another.

## What Changes

- **A measure of the levels against each other**, `python matches/variety.py`, for
  Command and Freeplay 9 to 16. It prints two tables:

  | Table | What is fought |
  |---|---|
  | Plain plans | A few armies of one kind of soldier and a headquarters with one plan, each filling a level's budget, on every level, over scattered starts |
  | Each other's solutions | Every level's shipped solution on every other level, as it stands and filled out to that level's budget |

- **The plain plans are a short, fixed list**: four soldiers, among them the Lance of
  Command, and four plans - everyone charge, a line on row 4 and go, a line on the last
  row and go, and both edges and go. A plan found to win too much is added to the list
  by name, so it is never forgotten.
- **Each level gets two figures**: the most starts any plain plan wins on it, and which
  other levels' solutions win it.
- **Today's tables are written up** as `matches/RESULTS-VARIETY.md`.
- **No bar is set and no level changes.** Today's levels would fail any bar worth
  setting. `harden-the-top-levels` sets the bars and rebuilds the levels to meet them,
  with this measure as its proof.

### Not included

- Basics and Workshop. Their armies are given or grow a type at a time, and Workshop's
  last opponent is the stock army.
- Armies found by search. The best all-rounder of a depth reading can be added to the
  plain plans by hand, once `add-depth-meter` is built.

## Capabilities

### New Capabilities

- `campaign-variety`: how the campaign's levels are measured against each other - the plain plans every level is fought with, each level's solution on the others, and the figures a level is given

### Modified Capabilities

None.

## Impact

- `matches/variety.py`, new, and `matches/RESULTS-VARIETY.md`, new.
- `tests/command_check.py`: the scattering of a formation and the fighting of a level,
  which the new measure shares.
- `tests/test_level_variety.py`, new: the plans are what the list says, a small sample
  measures the same twice, and the write-up's figures are the measure's.
- `README.md`, `SPEC_COVERAGE.md`.
- Nothing under `src/`. No level, rule, save or served answer changes.
