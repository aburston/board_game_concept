## MODIFIED Requirements

### Requirement: Where The Fighting Was Is Marked On The Board

The system SHALL mark, on the squares themselves, where the last turn was
fought, what was lost there, and where a unit fell.

A figure marked on a square SHALL be the health units lost there, counting for
each unit no more than the health it had when it was struck.

A coordinate in a list is not a picture of a battle, and the board is what a
player is looking at.

#### Scenario: A square that was fought over

- **WHEN** a turn resolves having fought over a square the seat can see
- **THEN** that square is marked as fought over
- **AND** the health the seat's own units lost there is shown on it, unless only other units fell there

#### Scenario: A unit destroyed

- **WHEN** a unit is destroyed on a square
- **THEN** the square is marked as one where a unit fell

#### Scenario: A unit struck for more than it had

- **WHEN** the seat's unit of 3 health is struck for 10 and for 3 on one square, and no other unit of the seat is struck there
- **THEN** the figure on that square is 3

#### Scenario: Two units struck on one square

- **WHEN** the seat's unit of 2 health is struck for 5 and its unit of 8 health is struck for 5 on the same square
- **THEN** the figure on that square is 7

#### Scenario: A unit struck twice on one square in a turn

- **WHEN** the seat's unit of 5 health is struck for 2, survives, and is struck for 10 in a second exchange marked on the same square
- **THEN** the figure on that square is 5

#### Scenario: Only other units were hurt

- **WHEN** the seat lost no health on a square and the figure shown is for other units
- **THEN** that figure is capped in the same way, for each unit struck

#### Scenario: Units of one name on both sides

- **WHEN** two players' units of the same name strike each other
- **THEN** the health each lost is counted to its own player

#### Scenario: A fought-over square is described

- **WHEN** the square is pointed at or read out
- **THEN** the health lost is given for each side that lost any, the side marked on the square with the same figure

#### Scenario: A fallen unit is named once

- **WHEN** a square is described where a unit fell, and the turn's record repeats its destruction
- **THEN** that unit is named once among those destroyed there

#### Scenario: A turn recorded without the health of the units struck

- **WHEN** a turn recorded before attacks carried that health is replayed
- **THEN** the square is marked with the damage recorded, uncapped

#### Scenario: A quiet turn

- **WHEN** a turn resolves with no fighting the seat can see
- **THEN** no square is marked

## ADDED Requirements

### Requirement: A Fallen Unit And The Figure Beside It Are Of One Side

The system SHALL mark a fought-over square for one side, in that side's
colour: the seat's own where a unit of its own fell, or where no unit fell and
it lost health there, and the others' otherwise. The figure on the square and
the mark of a fallen unit SHALL both be about that side.

#### Scenario: Only an enemy fell, and the seat was hurt

- **WHEN** the seat's unit loses 2 health on a square and survives, and destroys an enemy of 5 health there
- **THEN** the square is marked with a fallen unit and the figure 5, both in the colour of the others' loss

#### Scenario: Both sides lost a unit

- **WHEN** a unit of the seat's own and an enemy are both destroyed on a square
- **THEN** the square is marked with a fallen unit and the health the seat's own units lost, both in the colour of the seat's loss

#### Scenario: Nobody fell

- **WHEN** units are hurt on a square, the seat's own among them, and none is destroyed
- **THEN** the figure is the health the seat's own units lost, and no fallen unit is marked

#### Scenario: An enemy fell to blows the seat was not told of

- **WHEN** only another player's unit fell on a square, and the seat was told of no blow on any unit but its own
- **THEN** the square is marked with a fallen unit in the colour of the others' loss, and with no figure

#### Scenario: Somebody watching

- **WHEN** the replay is read by somebody who has no units in the game
- **THEN** the figure is the health every unit lost on the square, in the colour of the others' loss
