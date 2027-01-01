# Spec Delta

## ADDED Requirements

### Requirement: An Order Can Name Any Square Of The Board

An order to form a line on a row SHALL take any row of the campaign's board, and
an order to go to a square any column and any row of it, each counted from 1 and
so from 1 to 16. A place outside them SHALL be refused.

#### Scenario: The far corner

- **WHEN** a squad is ordered to go to column 16, row 16
- **THEN** its units walk towards the square in the last column of the row at the enemy's own edge

#### Scenario: The last row

- **WHEN** a squad is ordered to form a line on row 16
- **THEN** its units walk towards the row at the enemy's own edge

#### Scenario: A row that is not there

- **WHEN** a card is given row 17
- **THEN** it is refused, saying which rows there are
