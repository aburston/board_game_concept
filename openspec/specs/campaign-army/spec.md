# campaign-army Specification

## Purpose

The army a player keeps through a campaign: the types they design and the
rule programs those types carry, how the army grows a type at a time, how
any of it may be changed, and the formation each step is fought in.

## Requirements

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

### Requirement: The Army Grows A Type At A Time

The army SHALL hold no more types than are allowed by the furthest step its
account may fight, so that winning a step is what makes room for another
type. Adding a type beyond that SHALL be refused, saying which step makes
room for it. Once the last step has been won the army SHALL hold as many
types as its account likes.

#### Scenario: The first type

- **WHEN** an account that may fight only the first step adds a type
- **THEN** the army holds it

#### Scenario: No room yet

- **WHEN** that account adds a second type
- **THEN** it is refused, saying the second step makes room for it

#### Scenario: Room after a win

- **WHEN** the account has won the first step and adds a second type
- **THEN** the army holds both

#### Scenario: After the ladder

- **WHEN** an account that has won the last step adds a ninth type
- **THEN** the army holds it

### Requirement: A Campaign Type Is Designed As Any Type Is

A campaign type's statistics SHALL be held to the ranges and the rules
`unit-types` sets for any type, and it SHALL cost what `point-budget` says
any type costs. A design the game would refuse in a multiplayer setup SHALL
be refused in the army for the same reason, and one it would accept SHALL be
accepted.

#### Scenario: A legal design

- **WHEN** an account adds a type with attack 2, health 4, energy 10 and compute 2
- **THEN** the army holds it and it costs 18 points

#### Scenario: An illegal design

- **WHEN** an account adds a type with an attack and no energy
- **THEN** it is refused as it would be in any setup, and the army is unchanged

#### Scenario: A name already used

- **WHEN** an account adds a type under the name of one its army holds
- **THEN** it is refused, saying the army has a type of that name

### Requirement: A Type Carries A Rule Program

A type with compute above 0 SHALL carry a rule program as `rule-programs`
defines one, and no other kind of program. A program SHALL use only
conditions and actions the campaign has unlocked; one that uses another
SHALL be refused, naming it and the step that unlocks it, with the type's
program unchanged.

#### Scenario: Giving a type a program

- **WHEN** an account gives a type the program "always, step forward, not onto my own"
- **THEN** the type carries it

#### Scenario: A locked entry

- **WHEN** an account that may fight only the first step gives a type a rule using `explore, not onto my own`
- **THEN** it is refused, naming `explore, not onto my own` and the step that unlocks it, and the type's program is as it was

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

### Requirement: Each Step Has Its Own Formation

For each step it may fight an account SHALL have a formation: units of its
army's types on squares of its half of the board, one of them carrying the
flag. A formation SHALL be kept for its step until its account changes it,
and changing one step's SHALL NOT change another's.

#### Scenario: Formations are separate

- **WHEN** an account moves a unit in the fourth step's formation
- **THEN** the third step's formation is as it was

#### Scenario: A formation is kept

- **WHEN** an account fights a step, changes nothing and returns to it later
- **THEN** the formation is the one it fought with

### Requirement: The Campaign Fills In A Formation

Where an account has not yet arranged a step, the campaign SHALL propose a
formation for it: the formation of the step before, with units of the type
most recently added placed on free squares of the default deployment's two
ranks for as long as the step's budget pays for another. The first step's
SHALL be one unit carrying the flag. A proposal SHALL be within its step's
budget and types.

#### Scenario: The first formation

- **WHEN** an account with one type reads the first step's formation without having arranged it
- **THEN** it holds one unit of that type, carrying the flag

#### Scenario: A new type fills in

- **WHEN** an account that has won a step adds a type and reads the next step's formation
- **THEN** it holds the units of the step before and as many of the new type as the larger budget pays for

#### Scenario: A proposal can be fought

- **WHEN** a proposed formation is fought unchanged
- **THEN** it is not refused for its budget or its number of types

### Requirement: A Formation May Be Rearranged

An account SHALL be able to place a unit of any type its army holds, move a
unit, take one back and choose the flag carrier in a step's formation, at
any time. A placement outside the account's half of the board or onto a
square already taken SHALL be refused saying why, as it would be in any
setup.

#### Scenario: Placing and taking back

- **WHEN** an account places a unit on a free square of its half and then takes another back
- **THEN** the formation holds the first and not the second

#### Scenario: A square that is not theirs

- **WHEN** an account places a unit in the other half of the board
- **THEN** it is refused, saying the square is outside its half

### Requirement: A Formation Is Held To Its Step When It Is Fought

A formation SHALL be fought only if its units cost no more than the step's
budget, it uses no more types than the step allows, and exactly one of its
units carries the flag. One that breaks any of these SHALL be refused,
saying which and by how much, and nothing SHALL be fought.

#### Scenario: Over budget

- **WHEN** a formation costing 50 points is fought at a step whose budget is 45
- **THEN** it is refused, saying it costs 5 more than the step allows

#### Scenario: Too many types

- **WHEN** a formation using three types is fought at a step that allows two
- **THEN** it is refused, saying the step allows two types

#### Scenario: No flag carrier

- **WHEN** a formation with no flag carrier is fought
- **THEN** it is refused, saying a unit must carry the flag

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
