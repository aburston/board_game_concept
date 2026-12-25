# Spec Delta

## ADDED Requirements

### Requirement: The Campaign Has Three Chapters

A campaign SHALL be three chapters in a fixed order - Basics, Workshop and
Freeplay - each of eight levels numbered from one. Basics SHALL be the levels of
`campaign-basics`, Workshop the eight steps, and Freeplay the eight doctrines
offered after them. Every level SHALL have a key that no other has.

#### Scenario: Reading the campaign

- **WHEN** an account reads its campaign
- **THEN** it reads three chapters in order, each with its name and its eight levels, and whether each level is won, open or not yet open

#### Scenario: Two levels of one number

- **WHEN** an account wins the third level of Basics
- **THEN** the third step of Workshop is neither won nor opened by it

### Requirement: Steps Keep Their Keys

Each step and each doctrine SHALL keep the key it had before there were
chapters, so that a kept formation, score or fight, and an address that names
one, still belongs to the same level.

#### Scenario: A campaign from before

- **WHEN** an account whose campaign was kept before there were chapters reads it
- **THEN** each step it won is won in Workshop, with its stars, formation and kept fights

## MODIFIED Requirements

### Requirement: The Campaign Is A Ladder Of Steps On The Default Board

Workshop SHALL be a ladder of eight steps in a fixed order, the same for every
account, each fought on a board of the default size. A step SHALL have a
number, a name and a statement of what it teaches.

#### Scenario: Reading the ladder

- **WHEN** an account reads the Workshop chapter
- **THEN** it reads eight steps in order, each with its number, name and what it teaches

#### Scenario: Every step is on the default board

- **WHEN** any step is fought
- **THEN** the board is the size a newly created game is given

### Requirement: A Step Unlocks Vocabulary

Each step SHALL name the conditions and actions of `rule-programs` it
unlocks, and an entry no step names SHALL NOT exist. The first step SHALL
unlock walking forward and waiting for energy, and nothing else. What a
step unlocks SHALL be unlocked when the step may first be fought, and SHALL
stay unlocked.

#### Scenario: The first step's vocabulary

- **WHEN** Workshop opens to an account
- **THEN** the conditions `always` and `my energy is below` and the actions `step forward, not onto my own` and `sleep` are unlocked and nothing else is

#### Scenario: Reaching a step unlocks its vocabulary

- **WHEN** an account wins the first step
- **THEN** what the second step unlocks may be used, before the second step is fought

#### Scenario: By the last step everything is unlocked

- **WHEN** an account may fight the last step
- **THEN** every condition and action of the vocabulary is unlocked

#### Scenario: Before Workshop

- **WHEN** an account has not won the last level of Basics
- **THEN** nothing is unlocked

### Requirement: The Doctrines Are Offered After The Ladder

Once the last step has been won, eight scripted doctrines SHALL each be offered as an open fight at the default budget, with no
limit on the number of types. They SHALL be in a fixed order from the easiest,
and SHALL be neither the stock army nor two that play alike. Every one SHALL be offered at once; winning
one SHALL unlock nothing, and none SHALL be offered before the last step is
won.

#### Scenario: After the last step

- **WHEN** an account has won the last step
- **THEN** eight doctrines are offered, and may be fought in any order

#### Scenario: Before the last step

- **WHEN** an account has not won the last step
- **THEN** no doctrine may be fought

#### Scenario: A doctrine no longer offered

- **WHEN** an account that has fought Screen reads its campaign
- **THEN** Screen is not among its levels, and everything else it has won and kept is as it was
