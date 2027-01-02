# campaign-basics Delta

## MODIFIED Requirements

### Requirement: Basics Grows From One Unit To A Full Army

The first level of Basics SHALL give one unit. Each later level SHALL give the
types of the level before and one more, so that the eighth gives all eight of
the game's stock types, and SHALL give no less to spend. The eighth's budget
SHALL be the default budget of a game, which pays for a full army of sixteen
units. No level SHALL give more to spend than the Workshop step of the same
number.

#### Scenario: The first level

- **WHEN** an account opens the first level
- **THEN** it has one unit of one type, carrying the flag

#### Scenario: The last level

- **WHEN** an account opens the eighth level
- **THEN** it has eight types to place, the default budget of a game, and no units on the board

#### Scenario: A type at a time

- **WHEN** the levels are read in order
- **THEN** each gives every type the one before gave, unchanged, and one that is new

### Requirement: The Last Four Levels Give A Roster And A Budget

Each of the last four levels SHALL give a roster of types and a budget, and SHALL
open with no units on the board. The account SHALL be able to place, move and take
back units of the roster's types, as many of each as it likes, and SHALL be refused
a fight whose units cost more than the budget. What such a level says of itself
SHALL NOT speak of units of the player's as already placed.

#### Scenario: Opening a level with a roster

- **WHEN** an account wins the fourth level and opens the fifth
- **THEN** the fifth has no units on the board, and its types and budget are there to be used

#### Scenario: Choosing from the roster

- **WHEN** an account takes back two units of one type and places one of another
- **THEN** the formation holds them, with what it costs against the budget

#### Scenario: Over budget

- **WHEN** a formation costing more than the level's budget is fought
- **THEN** it is refused, saying by how much

### Requirement: A Level Opens Ready To Be Fought

Each of the first four levels of Basics SHALL open with a formation that may be
fought unchanged, and SHALL be able to be put back to it at any time. The first
level's SHALL win. Each other's SHALL NOT win, so that no later level is opened
without its player having changed something. The system's own tests SHALL prove both.

#### Scenario: The first fight

- **WHEN** a new account opens the first level and fights without changing anything
- **THEN** it wins

#### Scenario: Pressing fight is not enough

- **WHEN** the second, third or fourth level is opened and fought without changing anything
- **THEN** the fight is fought and not won, and the next level stays locked

#### Scenario: Starting again

- **WHEN** an account that has moved the units of one of these levels puts the formation back
- **THEN** it is the one the level opened with
