# Spec Delta

## MODIFIED Requirements

### Requirement: Each Level Brings Its Cards

Each level of Command SHALL unlock cards of `command-cards` when it may first be
fought, SHALL show them as new, and SHALL need at least one of them in its shipped
solution. By the last level every such card SHALL be unlocked. A card once
unlocked MAY be used on any level of Workshop, Command or Freeplay. The sixth level
SHALL unlock the order to form a line on a column with the order to go to a square.

#### Scenario: A card too soon

- **WHEN** an account on the second level of Command gives a type the card `a squad has formed up`
- **THEN** it is refused, naming the card and the level that unlocks it

#### Scenario: An order too soon

- **WHEN** an account on the first level opens the choice of orders
- **THEN** it is offered `take their flag` and `hold` and no others

#### Scenario: A column too soon

- **WHEN** an account on the fifth level orders a squad to form a line on a column
- **THEN** it is refused, naming the order and the sixth level

#### Scenario: The sixth level

- **WHEN** an account first reads the sixth level
- **THEN** `go to` a square and `form a line on a column` are both shown as new
