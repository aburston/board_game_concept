# campaign-army Specification

## Purpose

The army a player keeps through a campaign: the types they design and the
rule programs those types carry, how the army grows a type at a time, how
any of it may be changed, and the formation each step is fought in.

## Requirements

### Requirement: A Campaign Has One Army

A campaign SHALL hold one army: a set of unit types, each with a name, a
symbol, a sprite, its four statistics and a rule program. The army SHALL begin
empty, SHALL be the one every step's formation is made from, and SHALL be kept
between sessions. A type may be held in several versions, so that steps may
use different designs of it.

#### Scenario: A new campaign

- **WHEN** an account begins its campaign
- **THEN** its army holds no types

#### Scenario: One army for every step

- **WHEN** a type is added while one step is being prepared
- **THEN** a unit of it may be placed in any step's formation

#### Scenario: Coming back

- **WHEN** an account signs out and in again
- **THEN** its army is as it left it

### Requirement: The Army Grows A Type At A Time

The army SHALL hold no more types than are allowed by the furthest step its
account may fight, so that winning a step is what makes room for another
type. Adding a type beyond that SHALL be refused, saying which step makes
room for it. The versions of a type SHALL count as one, and a type removed on a
step while others keep it SHALL not count. Once the last step has been won the army SHALL hold as many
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

#### Scenario: Versions take no room

- **WHEN** an account whose army is full edits a type that another step uses
- **THEN** the new version is made, and the army has as much room as it had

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
Removing a type on a step SHALL remove its units, of every version, from that
step's formation, and from no other; where one of them carried the flag that
formation SHALL be left with no carrier.

#### Scenario: Changing a type after winning with it

- **WHEN** an account changes a type it won the third step with
- **THEN** the third step is still unlocked and its kept fights replay as they were fought

#### Scenario: Removing a type

- **WHEN** an account removes, on the sixth step, a type the third was won with
- **THEN** the sixth step's formation holds no unit of it, and the room it took may be used for another type
- **AND** the third step's formation is as it was and can be fought

#### Scenario: Removing the flag carrier's type

- **WHEN** the removed type's unit carried the flag in the formation of the step it was removed on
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

#### Scenario: Two versions of one type

- **WHEN** a formation holds units of Runner and of Runner-II and of one other type at a step that allows two
- **THEN** it is refused, saying it uses three types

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

#### Scenario: A sprite is every version's

- **WHEN** the sprite of a type held in two versions is changed on one step
- **THEN** both versions have the new sprite and no version is made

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
each has among its type, and the flag SHALL stay with its carrier. Renaming any
version SHALL rename them all, each keeping its numeral. Fights
already kept SHALL keep the name they were fought with.

#### Scenario: Renaming a type that is deployed

- **WHEN** an account renames a type whose units stand in two formations, one of them carrying the flag
- **THEN** both formations hold the same units on the same squares under the new name, numbered as they were, and the same unit carries the flag

#### Scenario: A name already held

- **WHEN** an account renames a type to the name of another
- **THEN** it is refused and nothing is changed

#### Scenario: Renaming a type with versions

- **WHEN** Runner-II is renamed to Dasher while the army also holds Runner
- **THEN** the army holds Dasher and Dasher-II, and each formation holds the version it held

### Requirement: An Edit On One Step Leaves The Others As They Were

A change to a type's statistics or program made on a step SHALL change what
that step fights with and no other step. Where another step uses the type, the
change SHALL be made to a new version of it, used by the step in its place;
otherwise it SHALL be made to the type itself. A step uses a type when the
formation kept for it holds a unit of it, or when the version was made on it.

#### Scenario: Editing a type an earlier step was won with

- **WHEN** an account that won the second step with Runner raises Runner's health on the sixth
- **THEN** the sixth step's units of it are Runner-II with the health raised
- **AND** the second step's are Runner as it was, at the same cost, and its fight goes as it went

#### Scenario: Editing again on the same step

- **WHEN** the account then changes Runner-II's attack and its rules on the sixth step
- **THEN** Runner-II is changed and no further version is made

#### Scenario: A type nothing else uses

- **WHEN** an account edits a type that no other step uses
- **THEN** the type itself is changed and no version is made

#### Scenario: An edit that changes nothing or is refused

- **WHEN** an edit leaves a type as it was, or is refused
- **THEN** no version is made and every formation is as it was

### Requirement: A Version Keeps Its Units In Place

Where a step is given a new version, its units of the old one SHALL become
units of the new, on the same squares, with the same numbers among their type
and the same flag carrier. A step not yet arranged SHALL still be proposed, and
its proposal SHALL use the new version for the old.

#### Scenario: An arranged formation

- **WHEN** a step's formation has three units of Runner, one carrying the flag, and the step is given Runner-II
- **THEN** the three stand where they stood as Runner-II, numbered as they were, and the same one carries the flag

#### Scenario: A proposal that costs more

- **WHEN** a statistic is raised on a step not yet arranged, whose proposal then costs more than the budget
- **THEN** the step is proposed with as many units of the new version as the budget pays for

### Requirement: Versions Are Named In Roman Numerals

A version SHALL be named after its type with a hyphen and a Roman numeral: the
type itself has none, and its first new version is II. A numeral once given
SHALL NOT be given again while a later version of the type is held, and a name
the army already holds SHALL be passed over. Every version SHALL have the
type's symbol and sprite.

#### Scenario: Two versions

- **WHEN** Runner is edited on the third step and then on the fifth, each time while another step uses it
- **THEN** the army holds Runner, Runner-II and Runner-III

#### Scenario: A version of a version

- **WHEN** Runner-II is edited on a step while another uses it
- **THEN** the new version is Runner-III and not Runner-II-II

#### Scenario: A name that is taken

- **WHEN** the army holds a separate type its player named Runner-II, and Runner is given a version
- **THEN** the version is Runner-III

#### Scenario: A long name

- **WHEN** a type whose name is as long as a name may be is given a version
- **THEN** the version has the whole name with its numeral after it

### Requirement: A Version May Be Put Everywhere

An account SHALL be able to put a version's design into the version it was made
from. That one SHALL then have the design in every step that uses it, the units
of the newer version SHALL become units of it, and the newer SHALL no longer be
held. Where the one it was made from is gone it SHALL be refused.

#### Scenario: Meaning it for every step

- **WHEN** Runner-II was made from Runner on the sixth step and the account puts it everywhere
- **THEN** every step that used either holds Runner, with Runner-II's statistics and rules, and there is no Runner-II

#### Scenario: Kept fights are not changed

- **WHEN** a version is put everywhere
- **THEN** every kept fight replays with the names, statistics and rules it was fought with

#### Scenario: Nothing to put it into

- **WHEN** an account asks it of a type that is not a version of another
- **THEN** it is refused and nothing is changed

### Requirement: A Removed Type Is Kept For The Steps That Use It

A type removed on a step while other steps use it SHALL be kept for them alone:
it SHALL take no room, SHALL NOT be proposed, and its name SHALL stay taken. A
type no step uses any longer SHALL be gone, with all its versions. Removing a
type without naming a step SHALL remove it from every formation.

#### Scenario: A removed type is not proposed

- **WHEN** a type is removed on the sixth step and the seventh is opened for the first time
- **THEN** the seventh is proposed without it

#### Scenario: The last step to use it

- **WHEN** a type kept for the third step alone is removed there
- **THEN** the army holds no version of it and its name may be used again

#### Scenario: Removing a type from every step

- **WHEN** an account removes a type and names no step
- **THEN** no formation holds a unit of any version of it, and the army holds none

### Requirement: A Type May Be Changed For Every Step

An account SHALL be able to change a type without naming a step. The change
SHALL then be made to the type itself, wherever it is used, and SHALL make no
version.

#### Scenario: A change with no step named

- **WHEN** a type two steps use is changed and no step is named
- **THEN** it is changed for both and the army holds no new version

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
