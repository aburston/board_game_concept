# Spec Delta

## MODIFIED Requirements

### Requirement: A Unit Type Costs The Sum Of Its Statistics

The system SHALL price a unit type at `attack + health + energy + compute`
plus the price of its sight, taken from the type as it was designed. Sight
SHALL be priced by the squares it reaches on an open board, so that each
further step costs more than the last: 4 points for a sight of 1, 12 for 2
and 24 for 3, and nothing for none. The cost SHALL be computed rather
than stored, so that a type and its price cannot disagree. A program SHALL
add nothing to the price: what a program costs is paid in energy, by the
meter, as it runs.

A unit's cost SHALL be its type's cost, read from the design the unit was made
from rather than from the values play has worn down. A unit that has lost
health or spent energy SHALL still cost what it cost when it was deployed.

Defining a type SHALL be free. A player may define a type they cannot afford
to deploy; what a budget refuses is the deployment.

#### Scenario: Costing a type

- **WHEN** a type is defined with attack 1, health 10, energy 10 and compute 4
- **THEN** that type costs 25 points

#### Scenario: The cheapest and the dearest type

- **WHEN** a type is defined with attack 1, health 1, energy 1 and compute 0
- **THEN** it costs 3 points
- **WHEN** a type is defined with attack 10, health 10, energy 100 and compute 10
- **THEN** it costs 130 points

#### Scenario: A program is free to define

- **WHEN** two types are defined with the same four statistics, one with a long program and one with none
- **THEN** they cost the same

#### Scenario: A worn unit costs what its type cost

- **WHEN** a unit deployed from a type costing 25 has lost health and spent
  energy in combat and in thinking
- **THEN** the unit still costs 25 points

#### Scenario: Defining a type is free

- **WHEN** a player defines a type costing more than their whole budget
- **THEN** the type is defined
- **AND** nothing is spent
- **AND** deploying a unit of that type is refused

#### Scenario: Costing a type that sees

- **WHEN** a type is defined with attack 0, health 4, energy 6, compute 2 and sight 2
- **THEN** that type costs 24 points: 12 for its other statistics and 12 for its sight

#### Scenario: Each further step of sight costs more

- **WHEN** three types are defined that differ only in their sight, of 1, 2 and 3
- **THEN** they cost 4, 12 and 24 points more than the same type with none

#### Scenario: A watch post

- **WHEN** a type is defined with attack 0, health 1, energy 0, compute 0 and sight 1
- **THEN** it costs 5 points
