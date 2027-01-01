## Context

The board is one SVG with a `viewBox`, and every pointer position goes through the SVG's own matrix. Showing part of it is a smaller `viewBox`, and everything else goes on working.

## Goals / Non-Goals

**Goals:** squares as large as on the old 8 by 8 board; one place, chosen by the player, that stays until they change it.

**Non-Goals:** other sizes of zoom, a view that follows the fighting, pinching, and the multiplayer screens.

## Decisions

- **A button, then a press.** Zoom in is pressed, a frame of 8 by 8 squares is shown on the whole board, and the next press says where it goes. A pinch would leave the size to the player's fingers and is not available to a mouse or the keyboard. Z does the same about the keyboard's square.
- **The window is state of the level** (`level.zoom`, its top left square), so it lasts from preparing through the fight to the study of it, and goes when another level is opened.
- **A drag that does not begin on a unit that can be moved pans.** It follows the finger and settles on whole squares. While zoomed in a square is as wide as a finger, so the sliding choice of the whole board is not needed and a tap is an ordinary press.
- **What lies outside the window is clipped**, so that it is not pressed or dropped on. A unit dropped outside goes back.
- **The first attack's bubbles** are placed on the whole board, so the whole board is shown while they are up.

## Risks / Trade-offs

- A fight may move out of view → the small map shows every unit, and one press moves the window there.
