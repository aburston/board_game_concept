## Why

The figure beside the blades or the skull on a fought-over square adds up the full attack value of every blow landed there. A Pawn of health 3 struck for 10 and for 3 is marked with a skull and -13. It reads as health lost, and no unit can lose more health than it had.

The skull and the figure can also be about different units. A seat that destroys an enemy and is hurt doing it sees a skull for the enemy beside its own loss, as if they were one fact.

A unit is also recorded as destroyed again for every blow that lands after the one that killed it. The account of the turn repeats its death, and the words for the square read "pawn, pawn destroyed here".

## What Changes

- The figure marked on a square is the health units lost there. A unit's share of it is never more than the health it had when it was struck.
- The words given when the square is pointed at or read out use the same figure, and say what the fight cost in health.
- The cap is applied to each unit before the square is added up, so two units hurt on one square still both count.
- The skull and the figure are always about the same side. Where a unit of the seat's own fell, they are the seat's loss. Where only others fell, they are the others' loss, even if the seat was hurt there too.
- The skull takes the colour of its figure: one colour for the seat's own loss, another for the others'.
- Each attack recorded in a turn also says what health the struck unit had as the exchange began, and whose unit it was.
- A unit's destruction is recorded once, however many blows land on it. The words for a square name each fallen unit once, in turns already recorded too.
- The account of the turn still gives the full strength of each blow: "a attacks pawn for 10".
- A game recorded before this is still marked, with the uncapped figure it has always had.
- No rule of combat changes, nor how any turn resolves.

## Capabilities

### New Capabilities

### Modified Capabilities

- `web-interface`: the figure on a fought-over square is health lost, capped for each unit, and is about the same side as the skull beside it.
- `game-persistence`: a recorded attack carries the struck unit's health and owner, and a destruction is recorded once.

## Impact

- `domain/unit.py`: two more details on the `attacked` event, and one `destroyed` event for each unit destroyed.
- `http/static/play.js` (`marksFrom`) and its callers in `play.js`, `level.js` and `turns.js`.
- `http/static/board.js`: the words describing a fight, and which side `drawFight` shows.
- `http/static/style.css`: the colour of a skull.
- Tests of the event, the feed, the marks and the drawing. The stores need no migration.
