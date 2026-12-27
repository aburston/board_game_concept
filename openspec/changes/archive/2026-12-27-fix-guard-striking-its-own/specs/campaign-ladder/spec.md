# Spec Delta

## ADDED Requirements

### Requirement: An Opponent Does Not Step Onto Its Own

No opponent the campaign ships, in any of its three chapters, SHALL order a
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

### Requirement: A Shipped Solution Takes The Flag Itself

The formation shipped as the proof that a level of Basics or a step of Workshop
can be won SHALL win it by destroying the enemy flag carrier with a blow of its
own. A win in which only the enemy's own units strike the carrier on the turn
it falls SHALL NOT count as that proof.

#### Scenario: The last blow

- **WHEN** a level is fought with its shipped solution
- **THEN** on the turn the enemy flag carrier falls, at least one of the solution's units strikes it

#### Scenario: A flag the enemy destroys

- **WHEN** a shipped solution wins and only the enemy's own units struck the carrier on that turn
- **THEN** the system's own tests fail, naming the level
