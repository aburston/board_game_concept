# Spec Delta

## ADDED Requirements

### Requirement: A Kept Fight Says Whether It May Be Read Whole

A kept fight SHALL say whether its turns may be read whole: always in an ordinary
save, and in a hardcore save where its level has been won. A turn of a kept fight of
a hardcore save SHALL be read whole only where that is so and the whole is asked for,
and SHALL then be what an ordinary save reads of that turn.

#### Scenario: An ordinary save

- **WHEN** an account reads a kept fight of an ordinary save
- **THEN** it is told that the fight may be read whole

#### Scenario: A hardcore save, before the level is won

- **WHEN** an account reads a kept fight of a level it has not won in a hardcore save
- **THEN** it is told that the fight may not be read whole

#### Scenario: A hardcore save, once the level is won

- **WHEN** an account reads a turn of a kept fight of a level it has won in a hardcore save, and asks for the whole board
- **THEN** it reads what an ordinary save reads of that turn

#### Scenario: Not asked for

- **WHEN** an account reads a turn of a kept fight of a level it has won in a hardcore save and asks for nothing more
- **THEN** it reads what its army knew after that turn
