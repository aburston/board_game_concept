# Spec Delta

## MODIFIED Requirements

### Requirement: Where An Order Leads

A unit told to form a line on a row SHALL go to the nearest free square of it,
stepping aside where its own is taken, and one told to guard the flag or go to a
square SHALL go within one step of it. One told to fall back SHALL go to its army's first
two rows. Having arrived it SHALL hold. Rows SHALL be
counted from the army's own edge, for either seat.

#### Scenario: Two in one column

- **WHEN** two units in one column are told to form a line on a row with free squares beside that column
- **THEN** both come to stand on the row

#### Scenario: Meeting the enemy

- **WHEN** a squad is told to meet the nearest enemy and the army knows of none
- **THEN** its units pass on to their next card

#### Scenario: A flag nobody has found

- **WHEN** a squad is told to take the enemy flag and its army knows of none
- **THEN** its units pass on to their next card, and take the order up once the flag is found
