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
