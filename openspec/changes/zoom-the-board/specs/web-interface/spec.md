# Spec Delta

## ADDED Requirements

### Requirement: The Board Can Be Zoomed In On

On a level whose board is more than 8 squares either way, a player SHALL be able to zoom in on 8 by 8 squares of it at a place they choose, and to zoom out to the whole board. The choice SHALL last until the player changes it or opens another level.

#### Scenario: Choosing where

- **WHEN** a player presses Zoom in and then a place on the board
- **THEN** the 8 by 8 squares around that place fill the board's room, moved as little as keeps them on the board

#### Scenario: On a phone

- **WHEN** the board is zoomed in on in a window of 360 by 640
- **THEN** each square is at least 40 pixels wide and nothing scrolls

#### Scenario: Zooming out

- **WHEN** the player presses Zoom out
- **THEN** the whole board is in view again

#### Scenario: Through a fight

- **WHEN** a fight is started, shown and studied while the board is zoomed in on
- **THEN** the same squares stay in view, except while an attack is being explained

#### Scenario: From the keyboard

- **WHEN** a player on the board presses Z
- **THEN** it is zoomed in around the keyboard's square, or zoomed out if it was zoomed in, and the view follows that square as it moves

### Requirement: A Zoomed Board Can Be Moved And Played On

While the board is zoomed in on, dragging it SHALL move the view, and a small map SHALL show the whole board, where its units are and which part is in view. Pressing the map SHALL move the view there. A unit SHALL be chosen, placed and dragged as on the whole board, and nothing out of view SHALL be chosen.

#### Scenario: Looking elsewhere

- **WHEN** a player drags the board from a square with none of their units to be moved
- **THEN** the view follows, settles on whole squares within the board, and nothing is chosen or placed

#### Scenario: Moving a unit across the board

- **WHEN** a player picks a unit up, drags the board and presses a square that was out of view
- **THEN** the unit stands on that square

#### Scenario: Dropping a unit out of view

- **WHEN** a unit is dragged past the edge of what is in view and let go
- **THEN** it stands where it was

#### Scenario: Pressing the map

- **WHEN** a player presses a place on the small map
- **THEN** the squares around that place are in view
