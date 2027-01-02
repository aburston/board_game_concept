## MODIFIED Requirements

### Requirement: Where The Fighting Was Is Marked On The Board

The system SHALL mark, on the squares themselves, where the last turn was
fought, what it cost this seat there, and where a unit fell.

A figure marked on a square SHALL be the health units lost there, counting for
each unit no more than the health it had when it was struck.

A coordinate in a list is not a picture of a battle, and the board is what a
player is looking at.

#### Scenario: A square that was fought over

- **WHEN** a turn resolves having fought over a square the seat can see
- **THEN** that square is marked as fought over
- **AND** the health the seat's own units lost there is shown on it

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
- **THEN** the health lost is given as the same figure the square is marked with

#### Scenario: A turn recorded without the health of the units struck

- **WHEN** a turn recorded before attacks carried that health is replayed
- **THEN** the square is marked with the damage recorded, uncapped

#### Scenario: A quiet turn

- **WHEN** a turn resolves with no fighting the seat can see
- **THEN** no square is marked
