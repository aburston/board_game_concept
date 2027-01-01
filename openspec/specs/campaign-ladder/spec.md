# campaign-ladder Specification

## Purpose

The steps a campaign is climbed by: what each step sets and whom it sets the
player against, the order they come in from a single unit to a full army,
what a step tells the player before it is fought, and the proof that every
step can be won.

## Requirements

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

### Requirement: A Step Sets A Budget And A Number Of Types

Each step SHALL set the point budget the player fights it with and how many
types the player's formation for it may use. The first step SHALL allow one
type and each step one more than the step before, so that the last allows
eight. No step's budget SHALL be lower than the step before's, and the last
step's SHALL be the default budget of a game.

#### Scenario: The first step

- **WHEN** an account reads the first step
- **THEN** it allows one type

#### Scenario: The last step

- **WHEN** an account reads the last step
- **THEN** it allows eight types and its budget is the default budget of a game

#### Scenario: The army grows with the ladder

- **WHEN** the steps are read in order
- **THEN** each allows one more type than the one before and no smaller a budget

### Requirement: A Step Names Its Opponent

Each step SHALL name one opponent: a whole setup of types with their
programs, units on their squares and a flag carrier, fixed and the same for
every account and every fight. An opponent SHALL cost no more than its
step's budget. The last step's opponent SHALL be the stock army with the
programs the catalogue gives it.

#### Scenario: The same opponent every time

- **WHEN** a step is fought twice
- **THEN** the opponent's types, programs, units and flag are the same both times

#### Scenario: A fight is never outspent

- **WHEN** any step's opponent is priced
- **THEN** it costs no more than the budget the step gives the player

#### Scenario: The last opponent

- **WHEN** the last step is fought
- **THEN** the player faces the sixteen units of the default deployment running their default programs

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

### Requirement: A Step Is Briefed Before It Is Fought

For a step it may fight an account SHALL be able to read, before fighting:
the step's budget, the types it allows, what it unlocks, where each of the
opponent's units stands and which carries the flag, and each opposing type's
symbol, attack, health and energy. It SHALL NOT be shown an opposing type's
compute or program. A step it may not yet fight SHALL be shown by number and
name alone. In a hardcore save the opponent's units and types SHALL be left out,
and the square of their flag told without what carries it, as `campaign-hardcore` describes.

#### Scenario: Reading a briefing

- **WHEN** an account reads the briefing of a step it may fight
- **THEN** it reads the budget, the types allowed, the vocabulary unlocked, the opponent's formation and each opposing type's attack, health and energy

#### Scenario: How the opponent thinks is withheld

- **WHEN** an account reads a briefing
- **THEN** no opposing type's compute or program is in it

#### Scenario: A step not yet reached

- **WHEN** an account reads a step it may not yet fight
- **THEN** it reads the step's number and name and nothing of its opponent

#### Scenario: A hardcore save

- **WHEN** an account reads the briefing of a step in a hardcore save
- **THEN** it reads the budget, the types allowed and the vocabulary unlocked, and of the opponent its name and the square of its flag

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

### Requirement: The Campaign Has Five Chapters

A campaign SHALL be five chapters in a fixed order - Basics, Workshop, Command,
Freeplay and Hacker - each of levels numbered from one: sixteen in Freeplay and eight in
each of the others. Basics SHALL be the levels of
`campaign-basics`, Workshop the eight steps, Command those of `campaign-command`,
Freeplay the sixteen doctrines, and Hacker those of `campaign-hacker`. Every level SHALL have a key that no other has.

#### Scenario: Reading the campaign

- **WHEN** an account reads its campaign
- **THEN** it reads five chapters in order, each with its name and its levels, and whether each level is won, open or not yet open

#### Scenario: Two levels of one number

- **WHEN** an account wins the third level of Basics
- **THEN** the third step of Workshop is neither won nor opened by it

### Requirement: An Opponent Does Not Step Onto Its Own

No opponent the campaign ships, in any of its chapters, SHALL order a
unit onto a square where another of its own units stood when the turn began.
Two of its units ordered into the same empty square are not held to this.

#### Scenario: An enemy on the far side of a friend

- **WHEN** a guard's step towards the nearest known enemy would take it onto the unit carrying its own flag
- **THEN** it is not ordered onto that square, and the flag carrier is not struck by it

#### Scenario: A flag carrier that walks

- **WHEN** a flag carrier walking its own edge has one of its own units on the next square
- **THEN** it does not step onto that square

#### Scenario: The way is clear

- **WHEN** a guard can afford a step and a strike, knows of an enemy within two squares, and none of its own stands on the square it would step to
- **THEN** it steps towards that enemy

#### Scenario: Every opponent shipped

- **WHEN** each level of each chapter is fought
- **THEN** no order of its opponent is onto a square one of the opponent's own units stood on when the turn began

### Requirement: A Shipped Solution Takes The Flag Itself

The formation shipped as the proof that a level of Basics or a step of Workshop
can be won SHALL win it by destroying the enemy flag carrier with a blow of its
own. A win in which only the enemy's own units strike the carrier on the turn
it falls SHALL NOT count as that proof.

#### Scenario: The last blow

- **WHEN** a level is fought with its shipped solution
- **THEN** on the turn the enemy flag carrier falls, at least one of the solution's units strikes it

#### Scenario: A flag the enemy destroys

- **WHEN** a shipped solution wins and only the enemy's own units struck the carrier on that turn
- **THEN** the system's own tests fail, naming the level

### Requirement: Shipped Armies Stand In The Middle Columns

Every army the campaign ships - each level's opponent, its reference army and
the formation it opens with - SHALL stand in the middle eight columns of the
board, in the arrangement it was written in and at the same depth from its own
edge. The player SHALL be able to place units in any column of their half.

#### Scenario: An opponent on the larger board

- **WHEN** a level whose opponent is one unit in the fourth of its eight columns, at its own edge, is opened
- **THEN** that unit stands in column 7 of the board, in the row at the opponent's edge

#### Scenario: What a level opens with

- **WHEN** the first level of Basics is opened
- **THEN** its Pawn stands in the same column as the opponent's unit, in the row at the player's own edge

#### Scenario: A unit placed on the flank

- **WHEN** the player places a unit in column 0 or column 15 of their half
- **THEN** it is accepted
