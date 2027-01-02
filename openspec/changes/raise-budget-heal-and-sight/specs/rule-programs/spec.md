# Spec Delta

## MODIFIED Requirements

### Requirement: Conditions About What The Army Knows

The vocabulary SHALL hold these conditions, each read from the army's map
and the flags as the turn began: `one of my own is ahead of me`, ahead being
the next square towards the enemy's edge; `an enemy is known within N
squares`; `the enemy flag is within N squares`; `no enemy flag has been found`;
`no enemy flag is left`; `my flag's supply is below N`; and `nothing unknown is
left`. `no enemy flag is left` SHALL hold only when none stands, found or not. Distance SHALL be counted in steps.

#### Scenario: A friend ahead

- **WHEN** one of a unit's own stands on the next square towards the enemy's edge
- **THEN** `one of my own is ahead of me` holds, for either seat

#### Scenario: Only a known enemy counts

- **WHEN** an enemy stands two squares away on a square the army has never stood or fought on
- **THEN** `an enemy is known within 3 squares` does not hold

#### Scenario: The flag is always known

- **WHEN** a game shows flags and an enemy flag stands four steps from a unit that has met no enemy
- **THEN** `the enemy flag is within 4 squares` holds

#### Scenario: A flag still to be found

- **WHEN** an enemy flag stands and the army has not found it
- **THEN** `no enemy flag has been found` holds
- **AND** `no enemy flag is left` and `the enemy flag is within 18 squares` do not

#### Scenario: A supply running out

- **WHEN** a unit's flag has 2 left to heal with
- **THEN** `my flag's supply is below 3` holds

### Requirement: Steps That Fight

The vocabulary SHALL hold the actions `step forward, not onto my own`,
`step back, not onto my own`, `step left, not onto my own`, `step right,
not onto my own`, `step towards the enemy flag, not onto my own`, `step
towards my flag, not onto my own` and `step towards the nearest known
enemy, not onto my own`. Left and right SHALL be as the unit faces the
enemy's edge. Each SHALL order one step and settle the turn. None SHALL
step onto a square one of the unit's own stands on, or off the board, and
each SHALL say so in its words; any other square may be taken, an enemy's
included. A step towards a square SHALL try the direction of the longer gap
first and then the other.

#### Scenario: Left is as the unit faces

- **WHEN** a unit of the bottom seat and a unit of the top seat each run `step left, not onto my own`
- **THEN** the first orders a step west and the second a step east

#### Scenario: Forward is towards the enemy's edge

- **WHEN** units of both seats run `step forward, not onto my own`
- **THEN** each orders a step towards the other's edge of the board

#### Scenario: Going round its own

- **WHEN** a unit runs `step towards the enemy flag, not onto my own` with one of its own on the square in the direction of the longer gap
- **THEN** it orders a step in the other direction towards the flag

#### Scenario: Walking into an enemy

- **WHEN** the square towards the enemy flag holds a known enemy
- **THEN** the unit orders the step onto it

#### Scenario: Nothing to walk at

- **WHEN** a unit runs `step towards the enemy flag, not onto my own` and its army knows of no enemy flag, none being left or none found
- **THEN** no step is ordered and the rule passes on

### Requirement: The Stock Doctrines Are Offered As Rule Lists

The hunter, explorer, vanguard and warden SHALL each be offered as a rule
list a player may give a type and then change. Each SHALL keep the doctrine
`default-army` states for the stock program of its name, and SHALL be
offered once every condition and action it uses is unlocked.

#### Scenario: The hunter as rules

- **WHEN** a type is given the hunter's rule list
- **THEN** its units explore while no enemy flag is known, walk at the enemy flag round their own once one is, and sleep a turn when they cannot afford a step and a strike or when their own stand both ways round

#### Scenario: Changing a doctrine

- **WHEN** a player gives a type the vanguard's rule list and removes a rule
- **THEN** the type carries the list as changed, and the vanguard offered to other types is as it was
