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

### Requirement: Two Fingers Zoom The Board

On a level whose board can be zoomed in on, moving two fingers apart or together on it SHALL zoom in and out, between the whole board and 8 by 8 squares. What is between the fingers SHALL stay between them as far as the board's edges allow. The pinch SHALL choose, place and move nothing, and SHALL leave the size of the page alone.

#### Scenario: Pinching in

- **WHEN** a player moves two fingers apart on the whole board and lifts them
- **THEN** the squares that were between them are in view, larger, and the part in view settles on whole squares

#### Scenario: No closer than 8 squares

- **WHEN** the fingers are moved further apart than 8 by 8 squares would take
- **THEN** 8 by 8 squares are in view

#### Scenario: Pinching out

- **WHEN** a player moves two fingers together until the whole board is in view
- **THEN** the board is no longer zoomed in on

#### Scenario: A finger on a unit

- **WHEN** the first finger of a pinch comes down on one of the player's units
- **THEN** the unit is neither moved nor chosen

### Requirement: The Boards Of A Multiplayer Game Are Zoomed With Two Fingers

On the board an army is set up on, the board shown while setups are waited for and the board of a replay, where it is more than 8 squares either way, two fingers SHALL zoom as they do on a level, and a button SHALL go back to the whole. Dragging a zoomed board SHALL move the view, and units SHALL be worked with as on the whole board. The part in view SHALL last until another game is opened.

#### Scenario: Setting up an army

- **WHEN** a player pinches in on the board they are setting up, from one of their units
- **THEN** the squares between their fingers are larger, and no unit is moved or taken back

#### Scenario: Through a replay

- **WHEN** a replay is zoomed in on and the next turn is shown
- **THEN** the same squares are in view

#### Scenario: A choice made elsewhere

- **WHEN** a unit that is out of view is chosen from the list, or the keyboard's square leaves the view
- **THEN** the view moves as little as brings it in

#### Scenario: A board that is not square

- **WHEN** a board of 16 by 10 is zoomed in on
- **THEN** the board takes the same room on the page as before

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
