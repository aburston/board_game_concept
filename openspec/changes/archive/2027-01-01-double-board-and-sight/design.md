# Design

## Context

See proposal.md for why. What shapes the approach:

- The default size is two constants in `domain/army.py`, which the campaign also uses.
  The limit of 10 is asserted in `domain/board.py` and repeated in text in `armoury.js`.
- `unit.seen_by` records who met whom. It decides what is published, and also
  what a program's `contact()` answers, which is defined as the enemy fought last turn.
- `ArmyMap` keeps `visited` (squares stood on) and `enemies`, each stamped with a turn.
  `state_record` in `service/turn.py` leaves out the stamps of squares a friend stands
  on, so that a game nothing changes in is seen to repeat.
- Shipped armies are written as `[type, name, column, depth]` with columns 0 to 7. Three
  places in `service/campaign.py` read them. `matches/arena.py` reads the doctrines itself.
- An order's place is packed into one number as `column * 16 + row`, with both from 1.
  Row 16 does not fit that.
- The board is an SVG scaled to its pane, so it fits a phone at any size. At 360 pixels wide
  a 16-wide board has squares of about 21 pixels, where an 8-wide one has about 42.

## Goals / Non-Goals

**Goals:**

- The size, the centring and the reach of sight are each set in one place, so that they can
  be changed between rounds of play testing.
- Resolution stays a pure function of the board and the orders.

**Non-Goals:**

- Retuning levels, targets, reference armies, lessons, default programs or the places in
  shipped orders. Replaying the match series.
- Migrating or detecting saves and formations from the 8×8 board.
- New program words or rule cards for sight, or line of sight past other units.
- Zooming or panning the board.

## Decisions

**Sight is worked out once, at the end of resolution.** After the fighting and before the
maps are updated, `Board.commit` compares every pair of standing enemy units and records
those within `SIGHT_RANGE = 1`, counted as the larger of the column and row differences.
It uses final positions, so it does not depend on the order units are held in.
Checking during movement as well was rejected: it would show enemies that had already
passed, on squares they no longer hold.

**Sightings are kept apart from fights.** Units gain `sighted_by` beside `seen_by`, cleared
at the same moment. Publishing views, `contacts_on` and the map read both. `contact()`,
waking and the `I fought last turn` card go on reading `seen_by` alone. Adding
sightings to `seen_by` would be less code, but every unit beside an enemy would then
believe it had been attacked. Neither list is stored by itself, so no document changes.

**Sight teaches the map about squares, not only enemies.** Each standing unit marks the
squares in its range as known on this turn and clears any enemy remembered there, and then
the enemies in contact are written. Recording only enemies would leave a unit walking at
the mark of an enemy it can see has gone. `visited` keeps its name, though it
now means stood on or seen. Scouts explore faster as a result.

**Repeats are still noticed.** Squares in sight are stamped every turn, so `state_record`
leaves out every `visited` square in a friendly unit's range. It also leaves out the turn of
an enemy standing in contact now, while keeping the square and the design. Without this, two
units side by side would run on until the quiet cap.

**Centring is one function.** `army.first_column(size_x)` gives `(size_x - 8) // 2`, never
below 0. `army.placements`, the three readers in `campaign.py`, `_flag_square` and
`_fill_squares` use it, and so does `matches/arena.py`. The tables and YAML files keep
columns 0 to 7. Rewriting some forty files was rejected: it is harder to undo after
testing and ties them to one size. `_fill_squares` fills the array's own eight columns first
and then the flanks, rank by rank.

**An order packs its place by 32.** `column * 32 + row` is used in the C helpers and in
`message`, from one named constant. `ROW` becomes `(1, army.DEFAULT_SIZE_X)`. Report
messages are told apart by their second number and are not affected.

**A finger marks the square before it chooses.** For touch pointers on the formation board,
`board.js` handles the press itself: it marks the square under the finger and passes it to
`level.js`, which names it in the line under the board. On release it chooses that square,
and swallows the click that follows. The marking writes to the page without a redraw, as dragging
already does. Mouse and keyboard are unchanged. Zooming was rejected because the board is to fit whole.

**The drag threshold is measured on the glass.** It is 4 of the board's own units now, which
on a phone at 16 wide is 2 pixels, so most taps on a unit would become drags. It becomes
8 CSS pixels for touch and 4 for a mouse.

**Tests that judge balance are marked, not deleted or retuned.** Those that assert a level is
won, loses to some army, or meets a target get `xfail(strict=False)` with one shared reason,
and `SPEC_COVERAGE.md` lists the requirements they cover as known divergences. Tests of
geometry, sight and the rules are updated and must pass.

## Risks / Trade-offs

- **Two units can still meet unseen.** Both move one square a turn, so two that walk at each
  other with one free square between them collide without a sighting first. With two
  free squares between them they see each other, then fight. → `SIGHT_RANGE` is one constant.
  At 2 a unit always sees what walks straight at it. This is the first thing to judge in play.
- **Levels play differently.** Armies start 12 empty rows apart rather than 4, so energy
  and turn targets tuned for the old board may not hold. → Accepted by the user.
- **Shipped orders and programs that name squares go to odd places.** References that
  send squads to rows 7 and 8 now stop mid-board, and the `Screen` doctrine, used only in match
  series, looks for its old rows and columns. → Left for the retuning.
- **Sleeping units are not woken by sight**, so a Keep does nothing until it is struck. →
  Changing it is one line in `_wake`, if play shows it is wanted.
- **Old data breaks.** A formation saved on 8×8 has rows that are now the opponent's. →
  Clear the app's data, or use a new games folder, before testing.
- **Blocks for health and energy are too fine to count on a phone.** → Choosing the unit
  gives its figures, which it does already.
- **Four times the squares are redrawn each turn, and `nearest_unknown` searches as many.** →
  Time a fight on the phone. Nothing is optimised ahead of that.

## Migration Plan

None. Build the app, clear its data and play. Going back is reverting the change and
clearing the data again.
