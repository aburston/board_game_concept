# Proposal

## Why

Going up a level spends whatever the larger budget leaves on the player's newest type. Where
that is a simple unit costing a point or two, it floods the board with units the player did
not ask for. And there is no way to clear a board but to take units back one at a time.

## What Changes

- A level opened for the first time begins with the formation of the level before, and
  nothing is added to it. What the larger budget leaves over is left for the player.
- A type just added to the army puts no unit on a level's board until the player places one.
  The one exception stays as it is: the first level of Workshop and of Hacker begins with a
  single unit, carrying the flag.
- A level has a **Clear** button, which takes every unit back. It asks first, saying how
  many units would go, and nothing is taken back unless the player confirms.
- **Clear** is not there where there is nothing to take back, nor on the first four levels
  of Basics, whose units cannot be taken back.
- **Reset** stays, and puts a level back to what it began with, which is now the formation of
  the level before without the extra units.

Not changed: the units each level of Basics opens with, the full army of its last level
included; the ready made pair of Command; the stock army a multiplayer seat is given, which
has a button to clear it already; and any formation the player has changed or fought with.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-army`: a new level begins with the formation before it and is not filled up; a
  formation may be cleared.
- `web-interface`: a level's units are not added to, and can be cleared on one confirmation.

## Impact

- `src/board_game_concept/service/campaign.py`: the filling, and what only it uses, goes.
- `src/board_game_concept/http/static/`: `level.js`, `api.js` and perhaps `style.css`.
- `tests/`: the campaign's service, HTTP and browser tests that count on the filling.
- `README.md`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No new route, no change to what is saved, and no change to how a fight is resolved. In a
  save already begun, a level opened but neither changed nor fought loses the extra units.
