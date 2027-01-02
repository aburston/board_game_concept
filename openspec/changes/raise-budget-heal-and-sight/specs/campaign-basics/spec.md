# Spec Delta

## MODIFIED Requirements

### Requirement: Basics Grows From One Unit To A Full Army

The first level of Basics SHALL give one unit. Each later level SHALL give the
types of the level before and one more, so that the eighth gives all eight of
the game's stock types, and SHALL give no less to spend. The eighth's budget
SHALL be the default budget of a game, and it SHALL open with a full army of
twenty-two units. No level SHALL give more to spend than the Workshop step of the
same number.

#### Scenario: The first level

- **WHEN** an account opens the first level
- **THEN** it has one unit of one type, carrying the flag

#### Scenario: The last level

- **WHEN** an account opens the eighth level
- **THEN** it has eight types to place, the default budget of a game, and twenty-two units on the board

#### Scenario: A type at a time

- **WHEN** the levels are read in order
- **THEN** each gives every type the one before gave, unchanged, and one that is new

### Requirement: Given Types Are The Stock Types

Each given type SHALL have the name, sprite and five statistics of a type every
multiplayer army is handed, and a rule program that plays as that type's does.
Neither SHALL be able to be changed on any level of Basics.

#### Scenario: Meeting the same type later

- **WHEN** a player who has finished Basics opens a multiplayer armoury
- **THEN** its stock types are the eight they have played with, with the same statistics
