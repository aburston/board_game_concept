# Spec Delta

## MODIFIED Requirements

### Requirement: Unit Type Definition

The system SHALL define a unit type from a name, a display symbol, five
integer statistics - attack, health, energy, compute and sight - and a program,
which MAY be empty. Compute SHALL be an integer from 0 to 20, and sight
an integer from 0 to 3, as `unit-sight` describes. A type with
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

#### Scenario: Defining a type that sees

- **WHEN** a unit type is created with attack 0, health 4, energy 6, compute 2 and sight 2
- **THEN** the type is created with those values

### Requirement: Walls And Scouts

The system SHALL allow a type with **no attack**, with or without energy, and
SHALL allow a type with **no compute**, with or without attack and energy.

With **no energy** and no attack it is a **wall** - health standing on a
square. A wall SHALL never be able to move, because a move costs a quarter of
its health in energy and it has none, and regeneration gives nothing to a type
designed with none. It SHALL land no attacks: an exchange in which only walls
stand lands no attacks and destroys nobody. It SHALL block a square and be
destroyable like any other unit, and it SHALL cost its health and nothing
else but the price of its sight, where it has any. A wall SHALL have no compute: there is nothing for a controller to do
with a unit that cannot act.

With **energy above 0** and no attack it is a **scout**: it moves like any
other unit and lands nothing when it arrives, taking whatever is dealt to it.
A scout SHALL be a unit like any other in every other respect - it blocks a
square, it may carry its player's flag, and because it has energy it can act,
so it SHALL keep its owner in the game where a wall does not.

With **no compute** but attack and energy above 0 it is a **turret**: it has
no controller, so it is never ordered and never moves, but it strikes back at
whatever contests its square if it can pay its attack, and it rests like any
unit that did nothing. A turret SHALL keep its owner in the game, because it
can act. A type with no compute SHALL be exempt from the rule that a type's
energy is at least its movement cost, since it can never be ordered to move.

What the system SHALL refuse is **energy 0 with an attack above 0**: an attack
the type could never pay for is a wall that was charged for a weapon.

A type with **no energy at all** SHALL be exempt from the rule that a type's
energy is at least its movement cost: 0 energy against a movement cost it can
never pay is what makes a wall, and requiring otherwise would abolish it. A
scout with compute SHALL be held to that rule like anything else that means
to move.

A wall, a scout or a turret MAY be given sight, as `unit-sight` describes. It
SHALL then see, and SHALL be in every other respect the wall, scout or turret
it was.

#### Scenario: A wall is defined

- **WHEN** a type is created with attack 0, health 10, energy 0 and compute 0
- **THEN** the type is created
- **AND** it costs 10 points to deploy

#### Scenario: A scout is defined

- **WHEN** a type is created with attack 0, health 4, energy 6 and compute 2
- **THEN** the type is created
- **AND** it costs 12 points to deploy, its attack adding nothing to the price

#### Scenario: A turret is defined

- **WHEN** a type is created with attack 3, health 6, energy 6 and compute 0
- **THEN** the type is created
- **AND** it costs 15 points to deploy
- **AND** units of it are never ordered to move

#### Scenario: A turret in a fight

- **WHEN** a unit steps onto a square held by a turret that can pay its attack
- **THEN** both pay for and land their attacks
- **AND** the turret rests on turns in which nothing contests its square

#### Scenario: A turret need not afford a move

- **WHEN** a type is created with attack 5, health 10, energy 1 and compute 0
- **THEN** the type is created, energy below its movement cost notwithstanding

#### Scenario: A wall with compute

- **WHEN** a type is created with attack 0, energy 0 and compute above 0
- **THEN** creation fails

#### Scenario: An attack that could never be paid for

- **WHEN** a type is created with energy 0 and an attack above 0
- **THEN** creation fails

#### Scenario: A scout that could never afford a move

- **WHEN** a type is created with attack 0, compute above 0 and energy above 0 but below its movement cost
- **THEN** creation fails

#### Scenario: A wall in a fight

- **WHEN** a unit steps onto a square held by a wall
- **THEN** the attacker pays for and lands its attack
- **AND** the wall lands none and pays nothing

#### Scenario: A scout in a fight

- **WHEN** a scout steps onto a square an enemy holds
- **THEN** the scout lands no attack and pays nothing for one
- **AND** it takes the damage the enemy deals it
- **AND** it is destroyed if that damage exhausts its health

#### Scenario: A wall is ordered to move

- **WHEN** a turn resolves
- **THEN** no wall has been ordered to move, having no controller to order it
- **AND** every wall is where it was

#### Scenario: A scout is ordered to move

- **WHEN** a scout's program orders a move it has the energy for
- **THEN** it moves, and pays the fare like any other unit

#### Scenario: A wall never recovers

- **WHEN** a turn resolves in which a wall took no action
- **THEN** its energy is still 0

#### Scenario: A scout keeps its owner in the game

- **WHEN** a player's only remaining unit is a scout
- **THEN** that player is not eliminated for having nothing that can act

#### Scenario: A wall that sees

- **WHEN** a type is created with attack 0, health 10, energy 0, compute 0 and sight 1
- **THEN** the type is created
- **AND** it costs 14 points to deploy, and stands and falls as a wall does
