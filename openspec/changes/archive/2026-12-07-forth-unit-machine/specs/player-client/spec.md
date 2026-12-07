# player-client Delta

## MODIFIED Requirements

### Requirement: Setting A Type's Program

The system SHALL let a player set the program of one of their own types
during setup via `set program <type> <file>`, reading it from the named file,
and SHALL list it back with `show program <type>` with each line's tick cost
and each definition's total. A program the word set refuses SHALL be refused
naming the line, with the type's program unchanged. Setting a program on a
type that is not the player's, or has compute 0, or after the setup is
committed, SHALL be refused saying why.

#### Scenario: Setting a program

- **WHEN** the player runs `set program Runner hunter.fs` during setup and the file holds a legal program
- **THEN** the type `Runner` carries that program
- **AND** the client lists it with the tick cost of each line

#### Scenario: A program with a bad line

- **WHEN** the file holds a word the set does not accept
- **THEN** the client refuses, naming the line
- **AND** the type's program is as it was

#### Scenario: A program on a type with no controller

- **WHEN** the player sets a program on a type with compute 0
- **THEN** the client refuses, saying the type has no controller

#### Scenario: After commit

- **WHEN** the player runs `set program` after committing their setup
- **THEN** the client refuses, saying their setup is committed

#### Scenario: Reading a program back

- **WHEN** the player runs `show program Keep`
- **THEN** the program is listed line by line with each line's ticks, each definition's total and the total of a straight run
- **AND** the listing says the type's compute, how many ticks an energy buys it, and the per-turn cap
