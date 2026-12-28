# Spec Delta

## ADDED Requirements

### Requirement: A Question Nobody Answers Is Known

The system SHALL say of a condition about a squad that the squad does not report,
where the squad has a unit in the level's formation and no version of it there has
a `report to headquarters` that could act. Where the squad has nobody in the
formation it SHALL say only that, as it does.

#### Scenario: Soldiers with no report

- **WHEN** a headquarters asks whether the Lances have formed up and no card of the Lance reports
- **THEN** the question is said to be about a squad that does not report

#### Scenario: Given the card

- **WHEN** the Lance is then given "always, report to headquarters" as its first card
- **THEN** nothing is said of the headquarters' question

#### Scenario: One version of two reports

- **WHEN** a level has units of two versions of the Lance and only one has the report
- **THEN** nothing is said of a question about the Lances

#### Scenario: A squad that is not here

- **WHEN** the squad asked about has no unit in the formation and no report either
- **THEN** the card says only that nobody of it is on the board

### Requirement: A Report That Comes Too Late Is Known

The system SHALL say of a `report to headquarters` that it comes too late where a
rule above it is `do as I was told` with the condition `always` or the very
condition the report has, and SHALL name that rule. Such a report SHALL count as
none where a condition asks whether the squad has formed up, and as a report where
one asks how many of it are left, as a unit still on its way may be counted by it.

#### Scenario: Reporting below obeying

- **WHEN** a soldier has "always, do as I was told" above "always, report to headquarters"
- **THEN** the report is said to come too late, because of the card above, and a question whether that squad has formed up is said to be about a squad that does not report

#### Scenario: Reporting above obeying

- **WHEN** the report is moved above it
- **THEN** nothing is said of either

#### Scenario: How many are left, of late reports

- **WHEN** a headquarters asks whether the Lances have fewer than 2 left and the Lance has its report below "always, do as I was told"
- **THEN** the report is said to come too late, and nothing is said of the question

### Requirement: An Order Nobody Carries Out Is Known

The system SHALL say of an order that nobody carries it out, where the squad has a
unit in the level's formation and no version of it there has a card that could act
and goes by its orders: `do as I was told`, `I have no orders` or `I have heard no
order for N turns`. An order to everyone SHALL be said so of where that is true of
every squad.

#### Scenario: Soldiers that do not obey

- **WHEN** a headquarters orders the Lances to take the enemy flag and the Lance's cards are "always, report to headquarters" and "always, hold"
- **THEN** the order is said to have nobody to carry it out

#### Scenario: Obeying that is never reached

- **WHEN** the Lance has "always, do as I was told" below "always, hold"
- **THEN** the order is said to have nobody to carry it out, and the Lance's card is said never to act

#### Scenario: An order used as a sign

- **WHEN** the Lance has no `do as I was told`, and has "when I have no orders, step forward, not onto my own"
- **THEN** nothing is said of the order

#### Scenario: Everyone, of whom some obey

- **WHEN** a headquarters orders everyone and one squad of two has `do as I was told`
- **THEN** nothing is said of the order
