# Spec Delta

## ADDED Requirements

### Requirement: A Step On A Sentry Passes On

On a type that never moves because it is a sentry, as `unit-sight` describes, every action
that steps SHALL pass on to the rule below it, as an action that cannot be carried out
does. The system SHALL say of each such rule, where rules are shown, that it never acts on
this type and why. Nothing SHALL be said of it on a type that moves.

#### Scenario: A sentry's step

- **WHEN** a sentry's list has "always, step forward, not onto my own" above "always, hold"
- **THEN** on every turn the first passes on and the second settles the turn
- **AND** the first is said never to act, because a unit that sees, strikes and thinks is never moved

#### Scenario: An order is not a step

- **WHEN** a sentry's list has "always, order everyone to take their flag"
- **THEN** the order is given, and nothing is said of the rule

#### Scenario: The same list on a type with no sight

- **WHEN** the same list is given to a type with no sight
- **THEN** its units step, and nothing is said of the rule

## MODIFIED Requirements

### Requirement: Conditions About What The Army Knows

The vocabulary SHALL hold these conditions, each read from the army's map
and the flags as the turn began: `one of my own is ahead of me`, ahead being
the next square towards the enemy's edge; `an enemy is known within N
squares`; `the enemy flag is within N squares`; `no enemy flag is left`; and
`nothing unknown is left`. Distance SHALL be counted in steps.

#### Scenario: A friend ahead

- **WHEN** one of a unit's own stands on the next square towards the enemy's edge
- **THEN** `one of my own is ahead of me` holds, for either seat

#### Scenario: Only a known enemy counts

- **WHEN** an enemy stands two squares away on a square the army has never stood on, fought on or seen
- **THEN** `an enemy is known within 3 squares` does not hold

#### Scenario: The flag is always known

- **WHEN** an enemy flag stands four steps from a unit that has met no enemy
- **THEN** `the enemy flag is within 4 squares` holds

#### Scenario: An enemy that is seen counts

- **WHEN** an enemy that has met nothing stands two squares from a unit, on a square one of its army sees
- **THEN** from the next turn `an enemy is known within 3 squares` holds for that unit
