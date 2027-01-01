## Why

On a 16 by 16 board a square is about 21 pixels wide on a phone. It is hard to choose a unit, and hard to see what happens in a fight. The bigger board is worth keeping, so the board stays as it is and a player looks closer.

## What Changes

- On a level, a player can zoom in on 8 by 8 squares of the board, at a place they choose, and zoom out to the whole of it.
- On a touch screen, two fingers zoom in and out to any size between the two.
- Two fingers do the same on the boards of a multiplayer game, while setting up and in the replay.
- While zoomed in, the board is dragged to look elsewhere, and a small map shows which part is in view and can be pressed to go there.
- Everything done on the board works zoomed in: choosing, placing and dragging units, a fight being shown, and studying one.
- Nothing in the rules, the record or the server changes.

## Capabilities

### New Capabilities

### Modified Capabilities

- `web-interface`: a level's board can be zoomed in on.

## Impact

`static/board.js`, `static/level.js`, `static/sprites.js` and `static/style.css`, and a browser walk. `static/zooming.js` is new. `static/armoury.js` and `static/play.js` give it to the boards of a multiplayer game.
