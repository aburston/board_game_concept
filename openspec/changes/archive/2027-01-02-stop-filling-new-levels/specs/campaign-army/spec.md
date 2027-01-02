# campaign-army Delta

## ADDED Requirements

### Requirement: A New Step Begins With The Formation Before It

Where an account has not yet arranged a step, the campaign SHALL propose the
formation of the step before, in the versions that step uses unless this one has
its own, and SHALL add no unit to it, however much of the budget is left. The
first step's SHALL be one unit carrying the flag. A proposal SHALL be within its
step's budget and types, leaving out units where it would not be.

#### Scenario: The first formation

- **WHEN** an account with one type reads the first step's formation without having arranged it
- **THEN** it holds one unit of that type, carrying the flag

#### Scenario: Going up a step

- **WHEN** an account wins a step with five units and opens the next for the first time
- **THEN** it holds those five units on the same squares, with the same flag carrier, and no others

#### Scenario: A cheap new type

- **WHEN** an account that has won a step adds a type costing 1 point and reads the next step's formation
- **THEN** it holds no unit of the new type, and the rest of the budget is unspent

#### Scenario: A proposal can be fought

- **WHEN** a proposed formation with a flag carrier is fought unchanged
- **THEN** it is not refused for its budget or its number of types

#### Scenario: The latest work goes on

- **WHEN** the sixth step was won with Runner-II and the seventh is opened for the first time
- **THEN** the seventh is proposed with units of Runner-II and none of Runner

#### Scenario: A version made on an earlier step

- **WHEN** an account goes back to the second step, is given a new version there, and then opens a step it has not arranged
- **THEN** the proposal is what it would have been without that version

### Requirement: A Formation May Be Cleared

An account SHALL be able to take every unit of a step's formation back at once.
The formation SHALL then be kept with no units until its account places some or
puts it back to what the campaign proposes. No other formation already arranged
SHALL be changed, nor any type. A level that gives an exact set of units SHALL
refuse it.

#### Scenario: Clearing

- **WHEN** an account clears a formation of twelve units and comes back to the step later
- **THEN** it holds no units, all of its budget is unspent, and the army holds the types it held

#### Scenario: Putting it back

- **WHEN** an account puts a cleared formation back to what the campaign proposes
- **THEN** it holds the units the step began with

#### Scenario: An exact set

- **WHEN** an account asks to clear the second level of Basics
- **THEN** it is refused and the units stand where they stood

## REMOVED Requirements

### Requirement: The Campaign Fills In A Formation

**Reason**: Spending the rest of the budget on the newest type floods the board with units the player did not ask for.
**Migration**: "A New Step Begins With The Formation Before It" keeps the rest of it. Formations already changed or fought with are kept.
