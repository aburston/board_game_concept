## 1. The board

- [x] 1.1 Draw a window of the board in `board.js`, clipped, and let it be dragged. Verify in a walk that squares are at least 40 pixels wide at 360 by 640 and that a drag settles on whole squares
- [x] 1.2 Show where the window would go, and choose it with a press. Verify at a corner, where it is moved onto the board

## 2. The level

- [x] 2.1 Add the button, the small map and the Z key to `level.js` in every phase. Verify that the window lasts from preparing to studying, and that `campaign_fits` finds nothing out of place
- [x] 2.2 Verify in a walk, with a mouse, a finger and the keyboard, that a unit is chosen, moved across the board and dropped out of view as the spec says

- [x] 2.3 Zoom with two fingers, to any size from 8 squares to the whole. Verify by the browser's own touch events that what is pinched stays in place, that it stops at both ends, and that a pinch begun on a unit leaves it alone
- [x] 2.4 Give two fingers to the boards of a multiplayer game. Verify in a walk, while setting up and in a replay, on a square board, one that is not and one of 8 by 8

## 3. Finish

- [x] 3.1 Describe it in `README.md` if the screens are described there, and in `SPEC_COVERAGE.md`. Verify with the full suite on both backends and every browser walk
- [x] 3.2 Build the APK by the workflow and give the user the link
