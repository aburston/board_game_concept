# campaign-ladder Delta

## ADDED Requirements

### Requirement: A Step Publishes Three Targets

Each step SHALL publish three targets for its fight: a number of points, a
number of turns and a number of ticks of thinking. The points target SHALL be
less than the step's budget, so that it is never earned by any win. Targets SHALL be readable by an account that
may fight the step, and SHALL be the same for every account. A doctrine SHALL
have none.

#### Scenario: Reading a step's targets

- **WHEN** an account reads the briefing of a step it may fight
- **THEN** it reads a target for points, for turns and for ticks

#### Scenario: The points star is not free

- **WHEN** a step is won with a formation that spends its whole budget
- **THEN** the target for points is not met

#### Scenario: A step not yet open

- **WHEN** an account reads a step it may not yet fight
- **THEN** it reads no target

#### Scenario: A doctrine has no targets

- **WHEN** an account reads the briefing of a doctrine
- **THEN** no target is in it

### Requirement: A Step Says In One Line What It Asks

Each step and each doctrine SHALL have, beside the statement of what it
teaches, one line of no more than sixty characters saying what it asks. The
line SHALL be readable with the briefing of a step that is open.

#### Scenario: Reading the line

- **WHEN** an account reads the briefing of a step it may fight
- **THEN** it reads one line of at most sixty characters and the longer statement of what the step teaches

## MODIFIED Requirements

### Requirement: Every Step Is Proven Winnable

Each step SHALL ship with a reference army: types with rule programs and a
formation, held to the step's budget and number of types and using only
vocabulary unlocked by that step and the steps before it. The reference
army SHALL win its step within all three of the step's targets, and the
system's own tests SHALL prove it.

#### Scenario: A reference army wins its step

- **WHEN** a step is fought with its reference army
- **THEN** the fight is decided in the reference army's favour

#### Scenario: A reference army meets every target

- **WHEN** a step is fought with its reference army
- **THEN** the points it cost, the turns it took and the ticks it thought are each no more than the step's target

#### Scenario: A reference army uses only what is unlocked

- **WHEN** a step's reference army is read
- **THEN** every condition and action it uses is unlocked by that step or an earlier one, and its formation is within the step's budget and types
