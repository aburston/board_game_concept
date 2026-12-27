# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: The Campaign Has Three Chapters`
- TO: `### Requirement: The Campaign Has Four Chapters`

## MODIFIED Requirements

### Requirement: The Campaign Has Four Chapters

A campaign SHALL be four chapters in a fixed order - Basics, Workshop, Command
and Freeplay - each of levels numbered from one: sixteen in Freeplay and eight in
each of the others. Basics SHALL be the levels of
`campaign-basics`, Workshop the eight steps, Command those of `campaign-command`,
and Freeplay the sixteen doctrines. Every level SHALL have a key that no other has.

#### Scenario: Reading the campaign

- **WHEN** an account reads its campaign
- **THEN** it reads four chapters in order, each with its name and its levels, and whether each level is won, open or not yet open

#### Scenario: Two levels of one number

- **WHEN** an account wins the third level of Basics
- **THEN** the third step of Workshop is neither won nor opened by it

### Requirement: The Doctrines Are Offered After The Ladder

Once the last step has been won, eight scripted doctrines SHALL each be offered as an open fight at the default budget, with no
limit on the number of types. They SHALL be in a fixed order from the easiest,
and SHALL be neither the stock army nor two that play alike. Every one SHALL be offered at once; winning
one SHALL unlock nothing, and none SHALL be offered before the last step is
won. The eight harder ones of `campaign-command` SHALL follow them.

#### Scenario: After the last step

- **WHEN** an account has won the last step
- **THEN** eight doctrines are offered, and may be fought in any order

#### Scenario: Before the last step

- **WHEN** an account has not won the last step
- **THEN** no doctrine may be fought

#### Scenario: A doctrine no longer offered

- **WHEN** an account that has fought Screen reads its campaign
- **THEN** Screen is not among its levels, and everything else it has won and kept is as it was

### Requirement: A Step Unlocks Vocabulary

Each step SHALL name the conditions and actions of `rule-programs` it
unlocks, and an entry that neither a step nor a level of Command names SHALL NOT exist. The first step SHALL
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
- **THEN** every condition and action a step names is unlocked, and none that a level of Command names

#### Scenario: Before Workshop

- **WHEN** an account has not won the last level of Basics
- **THEN** nothing is unlocked
