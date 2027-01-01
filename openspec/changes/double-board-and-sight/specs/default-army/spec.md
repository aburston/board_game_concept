# Spec Delta

## MODIFIED Requirements

### Requirement: A New Game Has A Default Board

The system SHALL give a created game a board of the default size, which SHALL
be 16 squares by 16 squares, rather than leaving it unsized.

The board SHALL be an ordinary board in every other respect: the administrator
can resize it, and resize it again, until setup is committed.

#### Scenario: A game is created

- **WHEN** a game is created
- **THEN** its board is 16 by 16
- **AND** it is reported with that size wherever games are listed

#### Scenario: The administrator resizes the default board

- **WHEN** the administrator sizes the board of a created game to 12 by 6
- **THEN** the board is 12 by 6
- **AND** the default size is not restored

### Requirement: A Two-Player Game Is Given A Default Deployment

The system SHALL deploy a default array of sixteen units for each player of a
two-player game, and SHALL set that player's flag on one of its Keeps.

The array SHALL be symmetric about the middle of the board: whatever stands in
a column SHALL stand in that column's mirror. An army that is stronger on one
flank than the other before anybody has moved is an accident rather than a
design, and it is what forces a pair of Keeps - an eight-column row has no
middle square to stand a single one on. Which of the pair carries the flag
SHALL be fixed by the rules rather than left to the order a list is held in.

The array SHALL be described by depth from the player's own edge of the board,
and SHALL be laid out the same way for both players, so that each faces a
mirror of the other. Depth 0 is the row at the player's own edge; depth 1 is
the row in front of it. Columns SHALL be the same for both players.

The array's eight columns SHALL be the middle eight of the board, so that as many
columns are free on its left as on its right. Where an odd number of columns is
left over, the odd one SHALL be on the right. In the table `c0` is the first of
the array's own columns, which on the default board is column 4.

| Depth | c0     | c1    | c2   | c3   | c4   | c5   | c6    | c7     |
|-------|--------|-------|------|------|------|------|-------|--------|
| 1     | Pawn   | Pawn  | Line | Heavy| Heavy| Line | Pawn  | Pawn   |
| 0     | Runner | Scout | Wall | Keep | Keep | Wall | Scout | Runner |

The front rank SHALL be made of units whose default programs leave it, so
that the rank behind is not boxed in by it: nothing in the array's back rank
SHALL stand behind a unit that never moves. The Walls SHALL stand beside the
Keeps, where what they cannot do - move - is what a flag's flanks want.

The array SHALL cost 308 points, and SHALL use only types the catalogue holds.
It SHALL NOT be required to use every one of them: eight pairs of eight
different types cost more than the default budget covers.

#### Scenario: Both players are given the array

- **WHEN** a two-player game is created and both players are registered
- **THEN** each player's seat opens holding the sixteen units of the array, deployed

#### Scenario: The array is placed where the player may place

- **WHEN** the array is deployed for a player
- **THEN** every unit of it stands inside the rows that player may deploy in

#### Scenario: A player is told only about their own army

- **WHEN** a player opens their seat holding the array
- **THEN** they see their own sixteen units and none of the other player's

#### Scenario: The array is a mirror of itself

- **WHEN** the array is deployed
- **THEN** the unit in each column of each row is of the same type as the unit in that column's mirror

#### Scenario: A Keep carries the flag

- **WHEN** the array is deployed for a player
- **THEN** that player's flag is on the Keep in the lower-numbered of the array's two middle columns

#### Scenario: The array is committed as it stands

- **WHEN** a player commits without changing the array
- **THEN** the commit is accepted and every unit of the array is published

#### Scenario: Nothing stands behind a unit that never moves

- **WHEN** the array is deployed
- **THEN** every unit in the back rank with a controller stands behind a unit whose default program moves it

#### Scenario: The array stands in the middle of the default board

- **WHEN** the array is deployed for both players on a board of the default size
- **THEN** each player's units stand in columns 4 to 11, in the two rows at that player's own edge
- **AND** four columns are free on each side

#### Scenario: A board as wide as the array

- **WHEN** the array is deployed on a board 8 columns wide
- **THEN** it stands in columns 0 to 7

#### Scenario: A board with an odd column left over

- **WHEN** the array is deployed on a board 11 columns wide
- **THEN** it stands in columns 1 to 8
