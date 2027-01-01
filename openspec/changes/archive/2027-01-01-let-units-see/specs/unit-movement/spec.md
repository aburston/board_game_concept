# Spec Delta

## ADDED Requirements

### Requirement: A Sentry Is Never Moved

A unit of a type with sight, an attack and compute all above 0 SHALL never move. An order
to move given by its controller SHALL be dropped once the controllers have run: the unit
SHALL stay on its square and pay no fare, and its trace SHALL say that the order was
dropped because the unit is a sentry. It SHALL still pay for its thinking, strike back at
whatever contests its square, say and hear messages, sleep and rest, as any unit does.

#### Scenario: A sentry ordered to move

- **WHEN** a sentry's program orders a move it has the energy for
- **THEN** the sentry is where it was when the turn is resolved, and has paid no fare
- **AND** its trace for that turn says the order was dropped, and why

#### Scenario: A sentry in a fight

- **WHEN** a unit steps onto a square held by a sentry that can pay its attack
- **THEN** both pay for and land their attacks

#### Scenario: A sentry gives orders

- **WHEN** a sentry's program says a message to its army
- **THEN** it is delivered as any unit's is

#### Scenario: The same type with no sight

- **WHEN** a type with the same attack, health, energy, compute and program has no sight
- **THEN** its units move as they are ordered
