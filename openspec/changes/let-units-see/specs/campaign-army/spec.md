# Spec Delta

## MODIFIED Requirements

### Requirement: A Campaign Type Is Designed As Any Type Is

A campaign type's statistics SHALL be held to the ranges and the rules
`unit-types` sets for any type, and it SHALL cost what `point-budget` says
any type costs. A design the game would refuse in a multiplayer setup SHALL
be refused in the army for the same reason, and one it would accept SHALL be
accepted, but for a design with sight before the level that brings sight, as
`campaign-ladder` states.

#### Scenario: A legal design

- **WHEN** an account adds a type with attack 2, health 4, energy 10 and compute 2
- **THEN** the army holds it and it costs 18 points

#### Scenario: An illegal design

- **WHEN** an account adds a type with an attack and no energy
- **THEN** it is refused as it would be in any setup, and the army is unchanged

#### Scenario: A name already used

- **WHEN** an account adds a type under the name of one its army holds
- **THEN** it is refused, saying the army has a type of that name

#### Scenario: A design that sees

- **WHEN** an account that sight has been brought to adds a type with attack 0, health 4, energy 6, compute 2 and sight 2
- **THEN** the army holds it and it costs 24 points
