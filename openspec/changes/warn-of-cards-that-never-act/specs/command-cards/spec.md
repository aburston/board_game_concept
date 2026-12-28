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
none where a condition asks whether the squad has formed up or how many of it are
left.

#### Scenario: Reporting below obeying

- **WHEN** a soldier has "always, do as I was told" above "always, report to headquarters"
- **THEN** the report is said to come too late, because of the card above, and a question whether that squad has formed up is said to be about a squad that does not report

#### Scenario: Reporting above obeying

- **WHEN** the report is moved above it
- **THEN** nothing is said of either
