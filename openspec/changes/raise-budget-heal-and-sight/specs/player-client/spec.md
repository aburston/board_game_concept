# Spec Delta

## MODIFIED Requirements

### Requirement: Defining Unit Types

The system SHALL let a player define unit types during setup via
`add type <name> <symbol> <attack> <health> <energy> [<compute> [<sight>]]`, a
compute not given being 0 and a sight not given 1.

#### Scenario: Defining a type

- **WHEN** the player runs `add type` with a name, symbol, attack, health, and energy
- **THEN** the type is recorded against that player

#### Scenario: Wrong argument count

- **WHEN** `add type` is given fewer than five arguments or more than seven
- **THEN** the client reports what it takes and does nothing

#### Scenario: Defining a type after setup

- **WHEN** `add type` is run after the first turn has been resolved
- **THEN** the client refuses, reporting that types cannot be added after the first turn

#### Scenario: Invalid statistics

- **WHEN** `add type` is given statistics outside their permitted ranges
- **THEN** the client reports the error and takes no action

#### Scenario: Defining a type that sees further

- **WHEN** the player runs `add type Eye e 0 2 12 6 6`
- **THEN** the type is recorded with sight 6, and is listed as costing 30 points

### Requirement: Client Display Commands

The system SHALL let a player inspect the game within the limits of their
visibility, showing nothing the player has not seen. Each subject SHALL be
shown as a table by default and as a JSON document when the command ends in
`json`, both as `cli-output` describes them, and the JSON form SHALL be held to
the same visibility limit as the table.

#### Scenario: Showing the board

- **WHEN** the player runs `show board`
- **THEN** the board is rendered from that player's perspective, with a legend
  of the symbols they can see
- **AND** squares holding units they have not seen are drawn as empty

#### Scenario: Showing the board before one exists

- **WHEN** `show board` is run before a board exists
- **THEN** the client reports that the board must be created first

#### Scenario: Showing types

- **WHEN** the player runs `show types`
- **THEN** the player's own types are listed as a table, together with the types of enemy units they have seen
- **AND** no type of a player they have made no contact with is listed

#### Scenario: Showing units

- **WHEN** the player runs `show units`
- **THEN** the player's own units are listed as a table, together with any enemy units they have seen
- **AND** the player's destroyed units are listed with their state reading destroyed and no position
- **AND** no storage-internal field is shown

#### Scenario: Showing players

- **WHEN** the player runs `show players`
- **THEN** the registered player numbers are listed as a table
- **AND** any player known to be eliminated is marked as such in their status

#### Scenario: Showing a subject as JSON

- **WHEN** the player enters any show subject the client accepts followed by `json`
- **THEN** that subject is written as a single JSON document
- **AND** it holds nothing the table form would have withheld

#### Scenario: Incomplete show command

- **WHEN** `show` is given without a subject, with an unrecognised one, or with
  a trailing word other than `json`
- **THEN** the client reports the command as invalid

#### Scenario: Showing the flags

- **WHEN** the player runs `show flags`
- **THEN** every flag in the game is listed with the player it belongs to and
  the square it is on
- **AND** an enemy flag the player has not found is listed as standing and not
  found, with no square
- **AND** a fallen flag is listed as fallen, with no square
