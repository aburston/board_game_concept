## Context

The board is one SVG with a `viewBox`, and every pointer position goes through the SVG's own matrix. Showing part of it is a smaller `viewBox`, and everything else goes on working.

## Goals / Non-Goals

**Goals:** squares as large as on the old 8 by 8 board; one place, chosen by the player, that stays until they change it.

**Non-Goals:** a view that follows the fighting, and a small map or a Zoom in button on the multiplayer screens.

## Decisions

- **A button, then a press.** Zoom in is pressed, a frame of 8 by 8 squares is shown on the whole board, and the next press says where it goes. It works with a mouse and the keyboard as well as a finger. Z does the same about the keyboard's square.
- **Two fingers zoom too**, to any size from 8 squares to the whole board. What is between them stays between them, and the part settles on whole squares when one is lifted. A second finger cancels what the first began, so a pinch that starts on a unit does not move it. The page itself does not zoom.
- **The window is state of the level** (`level.zoom`, its top left square and its size), so it lasts from preparing through the fight to the study of it, and goes when another level is opened.
- **A drag that does not begin on a unit that can be moved pans.** It follows the finger and settles on whole squares. While zoomed in a square is as wide as a finger, so the sliding choice of the whole board is not needed and a tap is an ordinary press.
- **What lies outside the window is clipped**, so that it is not pressed or dropped on. A unit dropped outside goes back.
- **The first attack's bubbles** are placed on the whole board, so the whole board is shown while they are up.

- **The multiplayer screens take the same two fingers**, from one module, `zooming.js`. Those pages scroll, so one finger scrolls over a whole board and moves a zoomed one. A board there need not be square: the part in view has the board's shape, so the page around it does not move. A button goes back to the whole board without a second finger.

## Risks / Trade-offs

- A fight may move out of view → the small map shows every unit, and one press moves the window there.
