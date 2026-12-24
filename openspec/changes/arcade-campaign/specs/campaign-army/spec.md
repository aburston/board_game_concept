# campaign-army Delta

## ADDED Requirements

### Requirement: A Campaign Type Has The Sprite Its Player Chose

An account SHALL be able to give a type of its army any sprite of the fixed
set, when it adds the type or at any time after, and the type SHALL be drawn
as that sprite in the army, in formations and in fights. A name that is no
sprite's SHALL be refused with the type unchanged. A type that names none,
one kept from before included, SHALL be given what `unit-sprites` gives it.

#### Scenario: Choosing a sprite

- **WHEN** an account gives a type the sprite `crab` and fights with it
- **THEN** its units are the crab in the formation and on every turn of the fight

#### Scenario: A sprite that does not exist

- **WHEN** an account gives a type a sprite outside the set
- **THEN** it is refused and the type is as it was

#### Scenario: A kept fight keeps its sprite

- **WHEN** a type's sprite is changed after a fight
- **THEN** the kept fight is drawn with the sprite it was fought with

#### Scenario: A type from before there was a choice

- **WHEN** an account opens a campaign kept before sprites could be chosen
- **THEN** each of its types is drawn as it was before

### Requirement: A Type Is Named Where Its Player Names None

A type added without a name SHALL be given one from its sprite, and one added
without a symbol SHALL be given a letter no other type of the army has, so
long as one is free. A name given SHALL be one the army does not hold.

#### Scenario: Only a sprite is given

- **WHEN** an account adds a type with the sprite `crab` and no name or symbol
- **THEN** the army holds a type named after the crab, with a symbol of its own

#### Scenario: A second of the same sprite

- **WHEN** an account adds another type with the sprite `crab` and no name
- **THEN** it has a different name and a different symbol

### Requirement: A Type May Be Renamed

An account SHALL be able to rename a type to any name its army does not hold.
Its units SHALL stay in every formation, on their squares and with the number
each has among its type, and the flag SHALL stay with its carrier. Fights
already kept SHALL keep the name they were fought with.

#### Scenario: Renaming a type that is deployed

- **WHEN** an account renames a type whose units stand in two formations, one of them carrying the flag
- **THEN** both formations hold the same units on the same squares under the new name, numbered as they were, and the same unit carries the flag

#### Scenario: A name already held

- **WHEN** an account renames a type to the name of another
- **THEN** it is refused and nothing is changed

## MODIFIED Requirements

### Requirement: A Campaign Has One Army

A campaign SHALL hold one army: a set of unit types, each with a name, a
symbol, a sprite, its four statistics and a rule program. The army SHALL begin
empty, SHALL be the same army at every step, and SHALL be kept between
sessions.

#### Scenario: A new campaign

- **WHEN** an account begins its campaign
- **THEN** its army holds no types

#### Scenario: One army for every step

- **WHEN** a type is changed while one step is being prepared
- **THEN** the type is changed for every step

#### Scenario: Coming back

- **WHEN** an account signs out and in again
- **THEN** its army is as it left it

### Requirement: Any Type May Be Changed At Any Time

An account SHALL be able to change a type's name, symbol, sprite, statistics
and program, and to remove a type, at any time, whatever steps it has won. No
change SHALL lock a step that is unlocked or alter a fight already kept.
Removing a type SHALL remove its units from every formation, and where one of
them carried the flag that formation SHALL be left with no carrier.

#### Scenario: Changing a type after winning with it

- **WHEN** an account changes a type it won the third step with
- **THEN** the third step is still unlocked and its kept fights replay as they were fought

#### Scenario: Removing a type

- **WHEN** an account removes a type
- **THEN** no formation holds a unit of it, and the room it took may be used for another type

#### Scenario: Removing the flag carrier's type

- **WHEN** the removed type's unit carried the flag in a step's formation
- **THEN** that formation has no carrier and cannot be fought until one is chosen
