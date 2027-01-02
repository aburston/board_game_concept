# campaign-army Delta

## ADDED Requirements

### Requirement: A Formation Begins Empty

Where an account has not yet arranged a step its formation SHALL hold no units,
whichever chapter the step is in and whichever kind of save it is played in. The
campaign SHALL NOT place units on it from the step before, from the army or from
the budget. Only a level of Basics that gives an exact set of units SHALL open
with units. The first unit placed in a formation that holds none SHALL carry the
flag. An account SHALL be able to put a formation back to how its step began.

#### Scenario: Going up a level

- **WHEN** an account wins a step with five units and opens the next for the first time
- **THEN** the next step's formation holds no units, and every type of the army may be placed in it

#### Scenario: A new type

- **WHEN** an account adds a type before it has arranged a step
- **THEN** no unit of it is in the step's formation until the account places one

#### Scenario: A hardcore save

- **WHEN** a step of a hardcore save is opened for the first time
- **THEN** its formation holds no units

#### Scenario: The first unit placed

- **WHEN** an account places a unit in an empty formation and then a second
- **THEN** the first carries the flag and the second does not

#### Scenario: Nothing placed

- **WHEN** an empty formation is fought
- **THEN** it is refused, saying a unit must carry the flag

#### Scenario: Starting again

- **WHEN** an account puts back a formation it has arranged on a step that began empty
- **THEN** the formation holds no units, and no other step's is changed

#### Scenario: A formation from before

- **WHEN** an account opens a step it had changed or fought before levels began empty
- **THEN** the formation is as it was left

## MODIFIED Requirements

### Requirement: A Version Keeps Its Units In Place

Where a step is given a new version, its units of the old one SHALL become
units of the new, on the same squares, with the same numbers among their type
and the same flag carrier. A step not yet arranged SHALL stay empty, and SHALL
use the new version for the old when units are placed.

#### Scenario: An arranged formation

- **WHEN** a step's formation has three units of Runner, one carrying the flag, and the step is given Runner-II
- **THEN** the three stand where they stood as Runner-II, numbered as they were, and the same one carries the flag

#### Scenario: A step with no units

- **WHEN** a step not yet arranged is given Runner-II in place of Runner
- **THEN** its formation still holds no units, and Runner-II is what it offers to place

#### Scenario: A proposal that costs more

- **WHEN** a statistic is raised on a step not yet arranged
- **THEN** the step has no units to cost more, and each one placed costs what the new version does

### Requirement: A Removed Type Is Kept For The Steps That Use It

A type removed on a step while other steps use it SHALL be kept for them alone:
it SHALL take no room, SHALL NOT be able to be placed on any other step, and its
name SHALL stay taken. A type no step uses any longer SHALL be gone, with all its
versions. Removing a type without naming a step SHALL remove it from every
formation.

#### Scenario: A removed type is not proposed

- **WHEN** a type is removed on the sixth step and the seventh is opened for the first time
- **THEN** the seventh does not offer it, and placing a unit of it there is refused

#### Scenario: The last step to use it

- **WHEN** a type kept for the third step alone is removed there
- **THEN** the army holds no version of it and its name may be used again

#### Scenario: Removing a type from every step

- **WHEN** an account removes a type and names no step
- **THEN** no formation holds a unit of any version of it, and the army holds none

## REMOVED Requirements

### Requirement: The Campaign Fills In A Formation

**Reason**: It fills each new level with units the player did not ask for and has to take back.
**Migration**: A step not yet arranged begins empty, by "A Formation Begins Empty". Formations already changed or fought with are kept.
