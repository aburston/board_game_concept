# Design

## Context

See proposal.md for why. A level with no formation kept for it is given one by
`Campaign._proposal`, every time it is read, until it is changed or fought. For most
levels that is the formation of the level before, then the newest type on every free
square of two ranks while the budget pays. For Basics it is the `opens_with` of the
level's file. Every chapter, and both kinds of save, go through this one place.

## Goals / Non-Goals

**Goals:** no unit on the board that the player did not put there, wherever the player is
able to put units there themselves.

**Non-Goals:** a button that copies the formation of the level before; any change to
budgets, targets, opponents or the stock army of a multiplayer seat.

## Decisions

**Empty, and not the level before's units without the fill.** Carrying the last formation
over would stop the worst of the crowding, but it still puts units there that were not
asked for. The request is for the player to add the units themselves.

**The first level of Workshop and of Hacker is empty too.** One unit there is no crowd,
but one rule for every level is simpler to learn and to keep. Choosing a first type
leaves it chosen, so one press of a square places it.

**Basics splits by whether units can be added.** `exact` already says so. Levels 1 to 4
refuse a unit added or taken back, so an empty board there could never be filled, and
they go on being copied from `opens_with`. Levels 5 to 8 begin empty.

**`opens_with` stays in the files of levels 5 to 8.** `matches/basics.py` and the tests
measure how hard each level is over arrangements of those units. It is no longer what
those levels open with, so the comment in `campaign/__init__.py` says what it is for.

**The first unit placed on an empty board carries the flag.** A formation with no carrier
cannot be fought, and every level would otherwise need a second step that has only one
possible answer. It is done in `place`, so the page and the routes agree. It applies only
where the formation has no units: taking back a carrier while others stand still leaves
none, as now.

**Reset stays where it is and keeps its route.** `DELETE …/formation` forgets the kept
formation, and what is then read is empty or, on an exact level, the units as they began.
Only the words for a reader change: "Take every unit back".

**The version offered is the one the workshop's rule already gives.** With no units on
the board, a level offers a version made on it, or else the last one made. The proposal
used to follow the version of the level before. The two differ only after going back to
an earlier level and making a version there, and **Use here** brings in any other.

## Risks / Trade-offs

- [A large army must be placed by hand on every level, sixteen units on the last of
  Basics] → It is what was asked for. If it proves tedious, a button that copies the
  last level's formation can be proposed; it would place nothing until pressed.
- [A beginner meets an empty board at level 5 of Basics] → The line under the board
  already says to choose a square to place a unit, and the hint of level 5 says that from
  here on the player places their own.
- [An opened level of a save already begun loses the units shown there] → Only where they
  were never touched or fought with. Nothing the player arranged is lost.
- [Many tests lean on a filled board] → They place their units instead, through one
  helper, and no check is dropped except those of the filling itself.
