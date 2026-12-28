# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: The Campaign Has Four Chapters`
- TO: `### Requirement: The Campaign Has Five Chapters`

## MODIFIED Requirements

### Requirement: The Campaign Has Five Chapters

A campaign SHALL be five chapters in a fixed order - Basics, Workshop, Command,
Freeplay and Hacker - each of levels numbered from one: sixteen in Freeplay and eight in
each of the others. Basics SHALL be the levels of
`campaign-basics`, Workshop the eight steps, Command those of `campaign-command`,
Freeplay the sixteen doctrines, and Hacker those of `campaign-hacker`. Every level SHALL have a key that no other has.

#### Scenario: Reading the campaign

- **WHEN** an account reads its campaign
- **THEN** it reads five chapters in order, each with its name and its levels, and whether each level is won, open or not yet open

#### Scenario: Two levels of one number

- **WHEN** an account wins the third level of Basics
- **THEN** the third step of Workshop is neither won nor opened by it

### Requirement: An Opponent Does Not Step Onto Its Own

No opponent the campaign ships, in any of its chapters, SHALL order a
unit onto a square where another of its own units stood when the turn began.
Two of its units ordered into the same empty square are not held to this.

#### Scenario: An enemy on the far side of a friend

- **WHEN** a guard's step towards the nearest known enemy would take it onto the unit carrying its own flag
- **THEN** it is not ordered onto that square, and the flag carrier is not struck by it

#### Scenario: A flag carrier that walks

- **WHEN** a flag carrier walking its own edge has one of its own units on the next square
- **THEN** it does not step onto that square

#### Scenario: The way is clear

- **WHEN** a guard can afford a step and a strike, knows of an enemy within two squares, and none of its own stands on the square it would step to
- **THEN** it steps towards that enemy

#### Scenario: Every opponent shipped

- **WHEN** each level of each chapter is fought
- **THEN** no order of its opponent is onto a square one of the opponent's own units stood on when the turn began
