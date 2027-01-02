# Spec Delta

## MODIFIED Requirements

### Requirement: Player And Type Persistence

The system SHALL persist each player's number, point budget and unit type
definitions - each type's name, symbol, five statistics and program - in a
per-player record, and SHALL restore all of them when the game is loaded.

A stored player record SHALL carry the budget that player was registered with.
A record read without one is malformed game data and SHALL be treated as
`Malformed Data Is Fatal` requires: the game is not opened, and the error names
the player whose record has no budget. A budget is a rule the game was set up
under, and defaulting a missing one would carry on playing a game by rules it
was not set up with. A stored type without compute SHALL be treated the same
way. A stored type without a sight SHALL be read as having sight 1, which is what
every type had.

This applies to a record a game has written. A player file offered to
`load player` is configuration rather than stored state, and `game-server`
states what a missing budget means there.

#### Scenario: Saving a player

- **WHEN** a player's data is saved
- **THEN** their number, budget and unit types, with each type's compute, sight and program, are written to their record

#### Scenario: Loading players

- **WHEN** a game is loaded
- **THEN** every player record is read, its budget restored, and its types
  reconstructed as unit types carrying their programs

#### Scenario: A stored record with no budget

- **WHEN** a game is opened holding a player record that carries no budget
- **THEN** the error is reported, naming that player
- **AND** the game is not opened

#### Scenario: A program survives a round trip

- **WHEN** a type with a program is saved and the game is opened again
- **THEN** the type carries the same program, line for line

#### Scenario: A budget survives a round trip

- **WHEN** a player registered with a budget of 150 is saved and the game is
  opened again
- **THEN** that player's budget is 150

#### Scenario: A type stored before sight

- **WHEN** a record is read whose types carry no sight
- **THEN** each of them has sight 1 and costs what it did

### Requirement: Flag Publication

The system SHALL publish, on every resolution, whether each player's flag is
still standing, as a record every player may read whatever their visibility.
The square it is on SHALL be in what a player may read only where `flag-carrier`
says that player knows it. It SHALL NOT publish the name, type or statistics
of the unit carrying it: those reach a player only through their own view, as
contact allows.

#### Scenario: Publishing the flags

- **WHEN** a turn is resolved
- **THEN** each player's flag is published with its owner, and with its square to
  those who know it

#### Scenario: A flag that has fallen

- **WHEN** a resolution destroys a flag carrier
- **THEN** that flag is published as fallen, with no square

#### Scenario: What is not published with it

- **WHEN** the published flags are read
- **THEN** no carrier's name, type, symbol or statistics are in them

#### Scenario: A player who has not found it

- **WHEN** a player reads anything the game publishes before it is resolved to its end, and has not found an enemy flag
- **THEN** nothing in it gives the flag's square

### Requirement: The Record Of Every Turn Is Persisted

The system SHALL persist, for every turn resolved, the board and every unit
as the turn left them, the flags with the supply of each, the enemy flags each
seat knew of, the turn's events and each seat's share of
them, each player's map as it stood after the turn, and every controller's
trace, against the turn's number, and SHALL keep every turn's record for the
life of the game. A session SHALL be able to read any turn's record by its
number, and the record SHALL be the same whichever backend holds it.

#### Scenario: A turn's record is written

- **WHEN** a turn is resolved
- **THEN** its board, units, flags, events, maps and traces are written against its number

#### Scenario: Any turn can be read back

- **WHEN** a session asks for turn 7 of a game resolved to turn 40
- **THEN** the board, units, flags, events and the traces that session is entitled to are read as they were after turn 7

#### Scenario: The record survives both backends alike

- **WHEN** the same game is resolved under each backend
- **THEN** each turn's record reads the same from either

#### Scenario: A record from before

- **WHEN** a turn recorded before flags had a supply is read
- **THEN** it is read as it was, and nothing is said of a supply
