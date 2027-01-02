## ADDED Requirements

### Requirement: A Recorded Attack Says What It Landed On

The system SHALL record with every attack the health the struck unit had as the
exchange began, and the player that unit belongs to, beside the full damage of
the attack. What is recorded SHALL NOT depend on the order the blows of an
exchange are listed in.

#### Scenario: More damage than health

- **WHEN** a unit of 3 health is struck for 10
- **THEN** the attack is recorded with damage 10 and a struck unit's health of 3

#### Scenario: Several blows in one exchange

- **WHEN** a unit of 3 health is struck by two units in one exchange
- **THEN** both attacks are recorded with a struck unit's health of 3

#### Scenario: A second exchange in the turn

- **WHEN** a unit of 5 health loses 2 in one exchange and is struck again in a later one that turn
- **THEN** the later attack is recorded with a struck unit's health of 3

#### Scenario: Who is told

- **WHEN** a seat has no unit in an attack
- **THEN** that attack, and the health recorded with it, is not in that seat's record

### Requirement: A Destruction Is Recorded Once

The system SHALL record the destruction of a unit once, however many blows
landed on it in the exchange that destroyed it. Every one of those blows SHALL
still be recorded as an attack.

#### Scenario: More blows than it took

- **WHEN** a unit of 3 health is struck for 10 and for 3 in one exchange
- **THEN** both attacks are recorded
- **AND** its destruction is recorded once

#### Scenario: Several units destroyed in one exchange

- **WHEN** two units are destroyed in one exchange
- **THEN** the destruction of each is recorded once

#### Scenario: Units of one name on both sides

- **WHEN** two players' units of the same name destroy each other
- **THEN** two destructions are recorded, one for each player's unit
