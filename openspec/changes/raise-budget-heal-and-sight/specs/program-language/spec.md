# Spec Delta

## ADDED Requirements

### Requirement: A Program Can Read Its Flag's Supply And What Flags Are Left

`unit.h` SHALL declare `int flag_supply(void)`, answering what the unit's own flag has left to heal with as the turn began, and `int flags_left(void)`, answering how many enemy flags still stand whether or not they have been found, each at the cost of its machine word. No function SHALL answer what an enemy's flag has left.

#### Scenario: Going home only when it is worth it

- **WHEN** a program runs `if (health() < 4 && flag_supply() > 0) go_home();`
- **THEN** a hurt unit goes home while its flag can still heal

#### Scenario: Knowing that there is a flag to look for

- **WHEN** a program runs `if (enemy_flag().x < 0 && flags_left() > 0) look();`
- **THEN** it looks while an enemy flag stands unfound, and stops when none stands
