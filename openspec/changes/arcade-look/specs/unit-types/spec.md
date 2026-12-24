# Spec Delta

## MODIFIED Requirements

### Requirement: Unit Type Definition

The system SHALL define a unit type from a name, a display symbol, four
integer statistics - attack, health, energy and compute - and a program,
which MAY be empty. Compute SHALL be an integer from 0 to 10. A type with
compute 0 SHALL have no controller and SHALL carry no program. A definition
MAY also name a sprite, as `unit-sprites` describes; every type SHALL have
one, given where none was named, and SHALL still have a symbol.

#### Scenario: Defining a valid type

- **WHEN** a unit type is created with name `Attacker`, symbol `A`, attack 3, health 5, energy 100, compute 4
- **THEN** the type is created with those values
- **AND** its state is `INITIAL` and its direction is `NONE`
- **AND** it is not destroyed and not on the board

#### Scenario: Defining a type with a program

- **WHEN** a unit type is created with compute above 0 and a program
- **THEN** the type is created and every unit of it runs that program

#### Scenario: Defining a type without a controller

- **WHEN** a unit type is created with compute 0
- **THEN** the type is created
- **AND** setting a program on it is refused

#### Scenario: Every unit has its type's sprite

- **WHEN** a unit is deployed from a type
- **THEN** the unit has the sprite the type has

#### Scenario: Setting a program keeps the sprite

- **WHEN** a type that names a sprite is given a program
- **THEN** its sprite is unchanged
