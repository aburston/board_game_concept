# Spec Delta

## ADDED Requirements

### Requirement: A Program Can Read Its Flag's Supply

`unit.h` SHALL declare `int supply(void)`, answering what the unit's own flag has left to heal with as the turn began, at the cost of the machine word `supply`. No function SHALL answer what an enemy's flag has left.

#### Scenario: Going home only when it is worth it

- **WHEN** a program runs `if (health() < 4 && supply() > 0) go_home();`
- **THEN** a hurt unit goes home while its flag can still heal
