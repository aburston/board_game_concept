# Proposal

## Why

Units are meant to move from square to square as a replay plays, and they do
not: every turn rebuilds the board, so the slide never starts. Measured in a
browser, a fight and three replays ran no transitions at all. A replay also
falls behind its own speed, because each turn's wait begins only when the last
has been read and drawn: at two turns a second a turn takes about 545 ms on a
local server, a whole turn lost in eleven. Both are wrong today, and a
soundtrack can keep time with neither.

## What Changes

- **Units slide** from their old squares to their new ones when a replay or a
  fight goes from one turn to the next one, forwards or back.
- **What was fought is marked when the units arrive**, not while they are still
  on their way.
- **Turns keep a steady beat** of 120 to the minute. The speeds a replay
  already offers are each a whole number or a half of beats a turn, so none of
  them changes.
- **A turn that comes late is shown on the next beat**, and the ones after it
  keep time from there. None is left out or hurried.
- **A replay reads ahead** as a first showing of a fight already does, so that
  its pace does not depend on how long an answer takes.
- **A page that is not being looked at waits**, and goes on when it is.

Non-goals:

- Any sound. `sound-effects` and `soundtrack` follow, and build on this.
- Any change to the speeds offered, the rules, or what is kept or served.
- Showing a unit that is destroyed walk to where it fell. It leaves the board
  as its last turn is drawn, as it does now.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `web-interface`: units slide between neighbouring turns, a fight is marked as
  they arrive, and playback keeps a steady beat whatever the connection does.

## Impact

- `http/static/`: a new module for the beat; `turns.js`, `board.js`, `play.js`,
  `level.js` and `style.css`.
- The browser walks, which gain one that measures movement and pace;
  `test_static_serving.py`, which today finds the slide in the source and does
  not notice that it never runs.
- `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No change to the server, the storage or the HTTP contract, and no new
  dependency.
