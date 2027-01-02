# Design

## Context

See proposal.md for why. `Campaign._proposal` gives a level its formation until the player
changes or fights it: the units of the level before, then the newest type on every free
square of two ranks while the budget pays. Workshop, Command, Freeplay and Hacker, in both
kinds of save, go through it. Basics copies `opens_with` from the level's file instead.

An armoury in multiplayer already has "Clear board", behind a browser dialog. A campaign
level has none. `PUT …/formation` already replaces a formation whole, and accepts an empty one.

## Goals / Non-Goals

**Goals:** no unit added that the player did not place on some level; one way to an empty
board that cannot be pressed by accident.

**Non-Goals:** opening levels empty; any change to Basics, to budgets or to targets; asking
before Reset, which does not ask today.

## Decisions

**Only the filling goes.** The units of the level before are still copied, in the versions
this level uses, so long as its budget and types allow. The loop over free squares goes, with
`_fill_squares` and `_newest`, which nothing else uses. The first level's single unit stays:
it is one unit whatever it costs, and with it a new type can be fought at once.

**Clear keeps an empty formation; Reset forgets the one kept.** So a cleared level is still
empty when the player comes back to it, and Reset still brings back what it began with. Clear
sends an empty formation by the route there is, so it is one change and not one for each unit.

**It asks in the bar, not in a browser dialog.** Removing a type already asks on the page,
with the keyboard put on the answer that keeps it. Clear does the same where the level's line
is: "Take all 12 units back?", then **Clear** and **Keep**. `Esc`, or anything else pressed,
keeps the units.

**Clear stands beside Reset.** They differ, so each says what it does to a reader: "Take every
unit back" and "Put back the formation this level began with".

## Risks / Trade-offs

- [One more button beneath the board at 360 by 640, beside Hint, Study, Reset and the zoom] →
  It is measured with all of them there, and the small map, before it is settled; the tools
  are drawn closer together if they do not fit.
- [A level begins with points unspent, and is easily fought short of strength] → The budget
  is drawn beside the board, and the types to spend it on are beneath or beside it.
- [Clearing a level already won means the next, if never opened, begins with nothing] → It
  copies the level before as it stands, as it does today.
- [A cleared board has no flag carrier] → The line says that a unit must carry the flag, as it
  does today once the carrier is taken back.
