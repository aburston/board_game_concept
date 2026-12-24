# Spec Delta

## ADDED Requirements

### Requirement: A Sprite Is Disclosed Where A Symbol Is

The system SHALL give a session a type's or a unit's sprite exactly where it
gives that type's or unit's symbol, and nowhere else.

#### Scenario: A design that has been met

- **WHEN** a player reads the enemy designs they have met
- **THEN** each is given with its sprite as well as its symbol

#### Scenario: An enemy flag whose carrier has not been met

- **WHEN** a player is shown an enemy flag's square and has not engaged its carrier
- **THEN** no sprite is given for it

### Requirement: A Unit's Number Is Not A Count Of The Enemy

The number that tells a unit from others of its type SHALL be given to a
session for its own units, and for every unit once the game is resolved or to
a session entitled to the whole game. Before that it SHALL NOT be given for
an enemy unit, since it would say how many of the type there are.

#### Scenario: An enemy before the game is resolved

- **WHEN** a seat's published view holds an enemy unit and the game is not resolved
- **THEN** no number is given for that unit

#### Scenario: A resolved game

- **WHEN** any seat reads a turn of a resolved game's record
- **THEN** every unit in it is given with its number
