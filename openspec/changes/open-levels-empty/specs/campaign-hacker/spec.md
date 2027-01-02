# campaign-hacker Delta

## MODIFIED Requirements

### Requirement: A Level Begins With Something That Runs

A level of Hacker opened for the first time SHALL be given copies of the types
the level before it holds, and the first level SHALL be given one type whose
short program runs and is explained in its comments. Its formation SHALL begin
empty, as one of Workshop does.

#### Scenario: The first level

- **WHEN** a new account opens the first level of Hacker
- **THEN** it reads one type with a program that compiles, and may fight once it has placed a unit of it

#### Scenario: Carrying on

- **WHEN** an account opens the third level for the first time
- **THEN** its types are those of the second level as they then are, and later changes to either do not reach the other
- **AND** no units are on its board
