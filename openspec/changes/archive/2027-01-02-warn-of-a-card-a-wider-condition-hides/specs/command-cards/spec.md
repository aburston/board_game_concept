## MODIFIED Requirements

### Requirement: A Report That Comes Too Late Is Known

The system SHALL say of a `report to headquarters` that it comes too late where a
rule above it is `do as I was told` with the condition `always` or one that
holds whenever the report's does, and SHALL name that rule. Such a report SHALL count as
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

#### Scenario: Below obeying on a wider condition

- **WHEN** a soldier has "when it is turn 3 or later, do as I was told" above "when it is turn 6 or later, report to headquarters"
- **THEN** the report is said to come too late, because of the card above
