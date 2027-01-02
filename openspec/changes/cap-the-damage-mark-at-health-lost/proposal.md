## Why

The figure beside the blades or the skull on a fought-over square adds up the full attack value of every blow landed there. A Pawn of health 3 struck for 10 and for 3 is marked with a skull and -13. It reads as health lost, and no unit can lose more health than it had.

## What Changes

- The figure marked on a square is the health units lost there. A unit's share of it is never more than the health it had when it was struck.
- The words given when the square is pointed at or read out use the same figure, and call it health lost.
- The cap is applied to each unit before the square is added up, so two units hurt on one square still both count.
- Each attack recorded in a turn also says what health the struck unit had as the exchange began, and whose unit it was.
- The account of the turn is unchanged: "a attacks pawn for 10" still gives the full strength of the blow.
- A game recorded before this is still marked, with the uncapped figure it has always had.
- No rule of combat changes, nor how any turn resolves.

## Capabilities

### New Capabilities

### Modified Capabilities

- `web-interface`: the figure on a fought-over square is health lost, capped for each unit.
- `game-persistence`: a recorded attack carries the struck unit's health and owner.

## Impact

- `domain/unit.py`: two more details on the `attacked` event.
- `http/static/play.js` (`marksFrom`) and its callers in `play.js`, `level.js` and `turns.js`.
- `http/static/board.js`: the words describing a fight.
- Tests of the event, the feed, the marks and the drawing. The stores need no migration.
