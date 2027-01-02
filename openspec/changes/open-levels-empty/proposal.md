# Proposal

## Why

Going up a level fills the board for the player: the units of the level before, then as
many of the newest type as the budget pays for. The player gets a crowd of units they did
not ask for, and must take them back one at a time before they can set up what they want.

## What Changes

- A level opened for the first time has an empty board. The player places every unit.
  This holds in every chapter, and in ordinary and hardcore saves alike.
- The last four levels of Basics, which give a roster and a budget, open empty too. Their
  hints are reworded where they speak of units already standing there.
- The first four levels of Basics are not changed. Each gives an exact set of units which
  cannot be added to or taken from, so those units still stand on the board.
- The first unit placed on an empty board carries the flag, so that placing units is
  enough to be able to fight. The flag can be given to another unit as now.
- **Reset** takes every unit back, where it used to fill the board in again. On the first
  four levels of Basics it still puts the units back as the level began.
- A level whose formation the player has changed, or has fought with, keeps it.

Not changed: the types of the army, which are still there to place on every level; the
ready made pair on the first level of Command, which comes with its units only when the
player takes it; and the stock army a multiplayer seat is given.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-army`: a formation begins empty and is never filled in; what a new version and
  a removed type mean for a level not yet arranged.
- `campaign-basics`: the last four levels open empty.
- `campaign-hacker`: a level begins with types, and with no units.
- `campaign-command`: the ready made pair brings its formation with it.
- `web-interface`: the board of a level not yet arranged is empty, and what Reset does.

## Impact

- `src/board_game_concept/service/campaign.py`: the proposal and what only it uses.
- `src/board_game_concept/campaign/basics/`: the hints and comments of levels 5 to 8.
- `src/board_game_concept/http/static/level.js`: the words of Reset.
- `tests/`: the campaign's service, HTTP and browser tests, many of which begin from a
  filled board.
- `README.md`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No new route, no change to what is saved, and no change to how a fight is resolved. In
  a save already begun, a level that was opened but neither changed nor fought is empty
  when it is next opened.
