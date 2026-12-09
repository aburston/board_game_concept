# player-client Delta

## ADDED Requirements

### Requirement: Reading A Type's Machine Code

`show machine <type>` SHALL print the compiled machine code of one of the
player's own types, each source line as a comment above the words it became,
and SHALL be the only command of the client that shows it. The observer MAY
read any type's.

#### Scenario: Asking for the machine code

- **WHEN** the player runs `show machine Runner`
- **THEN** the client prints the Forth the program compiled to, with the source lines as comments

#### Scenario: It is not in the listing

- **WHEN** the player runs `show program Runner`
- **THEN** no machine word is printed

#### Scenario: Another player's type

- **WHEN** the player runs `show machine` naming a type that is not theirs
- **THEN** the client refuses, as it does for `show program`

## MODIFIED Requirements

### Requirement: Setting A Type's Program

The system SHALL let a player set the program of one of their own types
during setup via `set program <type> <file>`, reading C from that file, and
SHALL list it back with `show program <type>` with each line's tick cost and
each function's total. A program the compiler refuses SHALL be refused with
its message naming the line, the type's program unchanged. Setting a program
on a type that is not the player's, or has compute 0, or after the setup is
committed, SHALL be refused saying why.

#### Scenario: Setting a program

- **WHEN** the player runs `set program Runner hunter.c` during setup and the file holds a legal program
- **THEN** the type `Runner` carries that program
- **AND** the client lists it with the tick cost of each line

#### Scenario: A program with a bad line

- **WHEN** the file holds a line the compiler refuses, such as one missing its semicolon
- **THEN** the client refuses with the compiler's message, naming the line
- **AND** the type's program is as it was

#### Scenario: A program on a type with no controller

- **WHEN** the player sets a program on a type with compute 0
- **THEN** the client refuses, saying the type has no controller

#### Scenario: After commit

- **WHEN** the player runs `set program` after committing their setup
- **THEN** the client refuses, saying their setup is committed

#### Scenario: Reading a program back

- **WHEN** the player runs `show program Keep`
- **THEN** the program is listed line by line with each line's ticks, each function's total and the total of a straight run
- **AND** the listing says the type's compute, how many ticks an energy buys it, and the per-turn cap
