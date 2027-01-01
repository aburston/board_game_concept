# Spec Delta

## ADDED Requirements

### Requirement: The Largest Board Fits A Phone

The whole of a 16 by 16 board SHALL be in view at once on a level, without
scrolling or zooming, in a window of 360 by 640, in a browser and in the
Android app. It SHALL be as wide as the window allows.

#### Scenario: Preparing a level on a phone

- **WHEN** a level is opened in a window of 360 by 640 on the side that shows the board
- **THEN** all 256 squares are in the window, each square is at least 20 pixels wide, and nothing scrolls

#### Scenario: Watching a fight on a phone

- **WHEN** a fight is shown in a window of 360 by 640
- **THEN** all 256 squares stay in the window throughout

#### Scenario: Choosing where an order leads

- **WHEN** the card for an order to go to a square is opened in a window of 360 by 640
- **THEN** the small board on it shows all 16 columns and rows within the card, and nothing scrolls

### Requirement: A Finger Shows The Square It Is On

Where units are placed on a level, a finger held on the board SHALL mark the
square under it and name its column and row where the finger does not cover them.
The choice SHALL be made where the finger is lifted, and lifting it off the board
SHALL choose nothing.

#### Scenario: Correcting a press

- **WHEN** a player presses a square, slides to the one beside it and lifts the finger there
- **THEN** the unit is placed on the square the finger was lifted from, and not on the one first pressed

#### Scenario: Changing one's mind

- **WHEN** a player presses a square and lifts the finger outside the board
- **THEN** nothing is placed, moved or chosen

#### Scenario: Dragging a unit

- **WHEN** a unit is dragged with a finger
- **THEN** the square it would be dropped on is marked and named in the same way

#### Scenario: A quick tap

- **WHEN** a player taps a square
- **THEN** that square is chosen as it was before

## MODIFIED Requirements

### Requirement: Every Point Is Its Own Block

The system SHALL draw a statistic as separate blocks with a visible gap
between each, one block to a point, and never as a continuous bar. A value of
ten or more in energy SHALL be drawn as tens and ones, a ten's block differing
from a one's in shape. Zero SHALL be drawn as a mark that is not a block.

#### Scenario: A small value

- **WHEN** a statistic of 4 is drawn
- **THEN** four separate blocks are drawn

#### Scenario: Energy in tens and ones

- **WHEN** an energy of 34 is drawn
- **THEN** three blocks worth ten and four worth one are drawn

#### Scenario: Nothing left

- **WHEN** a unit's energy is 0
- **THEN** no block is drawn and a mark shows that it is nothing rather than unknown

#### Scenario: The widest board on a phone

- **WHEN** a board sixteen squares wide is drawn on a screen 360 pixels wide
- **THEN** each unit's sprite and whose it is can be told apart, and choosing the unit shows its health and energy as figures

### Requirement: What A Seat's Army Knew Is Shown On Request

The system SHALL let a seat switch the replay's board, at any turn, between
the whole board and the board as that seat's army knew it after that turn:
known-empty squares, friends, remembered enemies with the turn they were met,
flags, and unknown squares drawn as unknown. The observer and the
administrator SHALL be able to choose any seat's knowledge.

#### Scenario: What my army knew

- **WHEN** a seat switches turn 12 to what its army knew
- **THEN** only squares its army had stood on, fought on or seen are drawn as known
- **AND** a remembered enemy is drawn with the turn it was met

#### Scenario: Back to the whole board

- **WHEN** the seat switches back
- **THEN** every unit on the board after turn 12 is drawn
