# campaign-basics Specification

## Purpose

The first chapter of the campaign: eight levels fought with units the game
gives, which teach the board, the flag and how a fight plays itself out before
a player designs a unit of their own.

## Requirements

### Requirement: Basics Is Eight Levels Fought With Given Units

Basics SHALL be eight levels in a fixed order, the same for every account, each
on a board of the default size against one fixed opponent. Each SHALL give the
types the player fights with, their statistics and rule programs set. Those
types SHALL NOT be part of the account's army, and nothing done in Basics SHALL
change the army.

#### Scenario: Reading a level

- **WHEN** an account reads the briefing of a Basics level it may fight
- **THEN** it reads what the level asks and teaches, the opponent as any briefing shows one, and each given type's sprite, statistics and rules

#### Scenario: The army is untouched

- **WHEN** an account with an army fights a Basics level that gives a type of the same name as one of its own
- **THEN** the given type fights, and the account's own is as it was

#### Scenario: A given type cannot be changed

- **WHEN** an account asks to change the statistics or rules of a given type
- **THEN** it is refused and the level is as it was

### Requirement: Basics Grows From One Unit To A Full Army

The first level of Basics SHALL give one unit. Each later level SHALL give the
types of the level before and one more, so that the eighth gives all eight of
the game's stock types, and SHALL give no less to spend. The eighth's budget
SHALL be the default budget of a game, and it SHALL open with a full army of
sixteen units. No level SHALL give more to spend than the Workshop step of the
same number.

#### Scenario: The first level

- **WHEN** an account opens the first level
- **THEN** it has one unit of one type, carrying the flag

#### Scenario: The last level

- **WHEN** an account opens the eighth level
- **THEN** it has eight types to place, the default budget of a game, and sixteen units on the board

#### Scenario: A type at a time

- **WHEN** the levels are read in order
- **THEN** each gives every type the one before gave, unchanged, and one that is new

### Requirement: Given Types Are The Stock Types

Each given type SHALL have the name, sprite and four statistics of a type every
multiplayer army is handed, and a rule program that plays as that type's does.
Neither SHALL be able to be changed on any level of Basics.

#### Scenario: Meeting the same type later

- **WHEN** a player who has finished Basics opens a multiplayer armoury
- **THEN** its stock types are the eight they have played with, with the same statistics

### Requirement: Given Rules Can Be Read Before They Are Unlocked

A given type's rules SHALL be served as conditions and actions and as
sentences, whatever the campaign has unlocked. Reading them SHALL unlock
nothing.

#### Scenario: A rule from a later step

- **WHEN** a Basics level gives a type that steps towards the enemy flag
- **THEN** the account reads that rule in words, and the action is still locked in its own vocabulary

### Requirement: The First Four Levels Give An Exact Set

Each of the first four levels SHALL give an exact number of units, all on the
board from the start. The account SHALL be able to move them within its half
and choose which carries the flag, and SHALL NOT be able to add a unit or take
one back.

#### Scenario: Moving a unit

- **WHEN** an account moves a given unit to a free square of its half
- **THEN** it stands there, and the formation is kept for that level

#### Scenario: Taking a unit back

- **WHEN** an account takes back a unit on the third level
- **THEN** it is refused, saying that every unit is fought with

### Requirement: The Last Four Levels Give A Roster And A Budget

Each of the last four levels SHALL give a roster of types and a budget. The
account SHALL be able to place, move and take back units of the roster's types,
as many of each as it likes, and SHALL be refused a fight whose units cost more
than the budget.

#### Scenario: Choosing from the roster

- **WHEN** an account takes back two units of one type and places one of another
- **THEN** the formation holds them, with what it costs against the budget

#### Scenario: Over budget

- **WHEN** a formation costing more than the level's budget is fought
- **THEN** it is refused, saying by how much

### Requirement: A Level Opens Ready To Be Fought

Each Basics level SHALL open with a formation that may be fought unchanged, and
SHALL be able to be put back to it at any time. The first level's SHALL win. Each
other's SHALL NOT win, so that no later level is opened without its player
having changed something. The system's own tests SHALL prove both.

#### Scenario: The first fight

- **WHEN** a new account opens the first level and fights without changing anything
- **THEN** it wins

#### Scenario: Pressing fight is not enough

- **WHEN** any of the other seven is opened and fought without changing anything
- **THEN** the fight is fought and not won, and the next level stays locked

#### Scenario: Starting again

- **WHEN** an account that has moved its units puts the formation back
- **THEN** it is the one the level opened with

### Requirement: Each Basics Level Is Harder Than The Last

Basics SHALL rise in difficulty from its first level to its last. Each level
after the first SHALL cost its opponent no less than the level before, and SHALL
be won by a smaller share of the formations it allows, measured the same way for
every level over a fixed sample. The first step up SHALL be gentle: the second
level SHALL be winnable by moving one unit.

#### Scenario: Reading the levels in order

- **WHEN** the same measure is taken of all eight levels
- **THEN** the share of formations that win falls from each level to the next, and no opponent costs less than the one before

#### Scenario: The second level

- **WHEN** one unit of the second level's opening formation is moved to the right square
- **THEN** the fight is won

### Requirement: Every Basics Level Is Proven Winnable

Each level SHALL ship with a formation of its given units that wins it within
every one of its targets. A Basics opponent SHALL cost no more than the units or
the budget the player is given. The system's own tests SHALL prove both.

#### Scenario: The shipped formation wins

- **WHEN** a level is fought with its shipped winning formation
- **THEN** it is won with every star the level has

#### Scenario: A fight is never outspent

- **WHEN** any Basics opponent is priced
- **THEN** it costs no more than what the player is given

### Requirement: Basics Levels Publish The Targets They Can

The first four levels SHALL publish two targets, for turns and for ticks, since
every formation of them costs the same. The last four SHALL publish three, as
steps do.

#### Scenario: A level with an exact set

- **WHEN** an account reads the briefing of the second level
- **THEN** it reads a target for turns and one for ticks, and none for points

#### Scenario: A level with a roster

- **WHEN** an account reads the briefing of the sixth level
- **THEN** it reads all three, the points target less than the budget

### Requirement: The First Level Accounts For Its First Attack

A kept fight of the first level of Basics SHALL carry, with the first turn on which
a blow was struck and with no other, an account of what that turn did to the compute
and energy of the player's unit and to the health of both. Each value SHALL be given
as it was before the turn, with everything added to it and taken from it, and as it
was after. No other level's fight SHALL carry one.

#### Scenario: The level as it opens

- **WHEN** the first level is fought unchanged and its fifth turn is read
- **THEN** the account says that the Pawn held 2 energy, paid 0 for thinking, 1 for its step and 1 for its strike, got 2 back and holds 2
- **AND** that the Pawn's health went from 4 to 3 and the enemy's from 2 to 1, each by a strike of 1

#### Scenario: Any other turn or level

- **WHEN** another turn of that fight, or any turn of a fight of the second level, is read
- **THEN** it carries no account

### Requirement: The Account Is True Wherever The Unit Began

The account SHALL be what the turn did, for every square the unit can be put on: each
value before it, with what was added and taken, SHALL come to the value after it. A
step not taken and a strike that could not be paid for SHALL be said to be so.

#### Scenario: Every square

- **WHEN** the level is fought from each square of the player's half
- **THEN** every sum of the account comes to what the record holds after the turn

#### Scenario: Thinking took the energy of the strike

- **WHEN** the Pawn's meter fills on the turn of the first attack and its step takes the last of its energy
- **THEN** the account says that it paid 1 for thinking and 1 for its step, that it had nothing left to strike with, and that the enemy's health is as it was

#### Scenario: Struck where it stood

- **WHEN** the enemy steps onto a Pawn that gave no order
- **THEN** the account says that the Pawn paid nothing for a step

### Requirement: The Account Tells Nothing Of How The Enemy Thinks

Of the opponent's unit the account SHALL give its type, its attack and its health, and
SHALL NOT give its compute, its ticks, its meter or its energy.

#### Scenario: Reading the account

- **WHEN** an account of an attack is read
- **THEN** nothing in it says what the opponent's unit thought or paid
