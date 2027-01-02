# Spec Delta

## ADDED Requirements

### Requirement: Healing Is Shown Where It Happens

The system SHALL show, on any board drawn during a fight or a replay, each flag's supply and the squares it heals, wherever the reader may see them, and SHALL mark each unit healed on the turn shown. Where healing was stopped it SHALL say whether an enemy stood too near or the supply was too low. None of it SHALL be told by colour alone.

#### Scenario: A unit is healed

- **WHEN** a turn is shown on which a flag healed two units
- **THEN** both are marked as healed and the supply shown is 2 lower

#### Scenario: An enemy stands too near

- **WHEN** a turn is shown on which an enemy stood within two squares of a flag with hurt units round it
- **THEN** the flag is shown as stopped, and words say an enemy is too near

#### Scenario: On a phone

- **WHEN** a fight is shown on a screen 360 by 640
- **THEN** the supply can be read and nothing scrolls

### Requirement: Healing And Sight Are Explained Where They Are First Met

Where a turn being shown for the first time carries an account of healing or of sight, the fight SHALL wait on it and speech bubbles over the board SHALL explain it as they explain the first attack: for healing, what hurt the unit and whether it was healed, whom the flag heals, where and when not, and the supply; for sight, how far the unit sees against most, and that what one unit sees the whole army knows. What is told of SHALL be marked on the board meanwhile.

#### Scenario: The level about guarding

- **WHEN** a player fights the fourth level of Basics unchanged
- **THEN** the fight waits when a unit is first hurt, and bubbles say why it was not healed and what the flag heals
- **AND** it waits again when one is first healed, and says what the supply paid for it

#### Scenario: The level that brings the Scout

- **WHEN** a player fights the sixth level of Basics unchanged
- **THEN** the fight waits when the Scout first sees an enemy, with the squares it sees marked, and two bubbles explain its sight and who now knows

#### Scenario: On a phone

- **WHEN** either is gone through at 360 by 640
- **THEN** each bubble is whole, the unit it points at is in sight and nothing scrolls

### Requirement: What A Unit Sees Is Shown When It Is Chosen

The system SHALL mark, when a player chooses one of their own units on a board, every square that unit would see from where it stands.

#### Scenario: Choosing a scout

- **WHEN** a player chooses a unit of sight 6 while placing their army
- **THEN** the squares within six of it are marked

## MODIFIED Requirements

### Requirement: The Armoury Shows What A Design Costs As It Is Designed

The system SHALL let a player design unit types and deploy units from them
during setup, and SHALL show the cost of a design as it is being chosen rather
than only when it is refused.

It SHALL show the player's budget, what they have spent and what is left, and
SHALL show which of their types they can still afford to deploy.

#### Scenario: The cost moves with the design

- **WHEN** a type's attack, health, energy, compute or sight is being chosen
- **THEN** the cost shown is what `point-budget` says the design costs as currently chosen

#### Scenario: The budget is shown before it is spent

- **WHEN** the armoury is shown
- **THEN** the player's budget, spend and remainder are shown
- **AND** each type says whether another unit of it is affordable

#### Scenario: A deployment that cannot be afforded

- **WHEN** a unit is deployed that the remaining budget cannot pay for
- **THEN** the refusal is shown against the deployment
- **AND** the budget and the board are unchanged

#### Scenario: A type that can never be deployed

- **WHEN** a type is defined that costs more than the player's whole budget
- **THEN** it is defined, since defining is free
- **AND** it is shown as unaffordable rather than as deployable

### Requirement: Every Flag Is Drawn On The Board

The system SHALL draw every flag the seat knows of on the square it was last
known to stand on, whoever it belongs to and whether or not its carrier has been
met, SHALL say of an enemy flag not yet found that it has not been, and SHALL
say in the roster which unit carries the player's own flag.

A flag drawn for a carrier the seat has not met SHALL show the square and the
owner and nothing else: no symbol, no type and no statistics.

#### Scenario: An enemy flag out of contact

- **WHEN** the seat knows of an enemy flag on a square it cannot otherwise see
- **THEN** the square is drawn with a flag mark naming the player it belongs to
- **AND** no unit, type or statistics are drawn for it

#### Scenario: The seat's own flag

- **WHEN** the seat's own units are listed
- **THEN** the one carrying the flag is marked as the carrier

#### Scenario: A flag that has fallen

- **WHEN** a flag carrier has been destroyed
- **THEN** no flag is drawn on any square for that player

#### Scenario: A flag still to be found

- **WHEN** a board is drawn as a seat's army knew it and that army had not found the enemy's flag
- **THEN** no flag is drawn for that enemy, and the seat is told in words that it has not been found

### Requirement: Each Statistic Has Its Own Icon, Colour And Row

Attack, health, energy, compute and sight SHALL each have an icon and a colour, the
same on every screen, and SHALL each be drawn in a row apart from the others.
Where there is no room for icons, as on the board, health SHALL always be
above energy. Each icon SHALL have its statistic's name in words for a reader
and on a touchscreen.

#### Scenario: Reading a design

- **WHEN** a type is listed in the armoury
- **THEN** each of its five statistics has its own icon and row of blocks, with its figure beside it

#### Scenario: On a touchscreen

- **WHEN** the armoury or the forces list is used with no pointer
- **THEN** what each icon stands for can be read

#### Scenario: An enemy's compute

- **WHEN** an enemy unit or design is listed for a seat
- **THEN** its attack, health, energy and sight are drawn and nothing is said of its compute

### Requirement: A Statistic Is Set By Its Blocks

Each statistic of the type shown SHALL be drawn as its blocks and its figure,
and SHALL be raised and lowered by a press, with attack, health, compute
and sight also set by pressing the block wanted. What cannot be raised or lowered
further SHALL say so before it is tried. The budget SHALL be drawn as blocks
beside them, and SHALL follow every change.

#### Scenario: Raising a statistic

- **WHEN** a player presses to raise health from 4
- **THEN** five blocks are lit, the figure reads 5, and the budget is less by a point for each unit of the type deployed

#### Scenario: Pressing a block

- **WHEN** a player presses the seventh block of a type's attack of 3
- **THEN** its attack is 7

#### Scenario: A change the rules refuse

- **WHEN** a change would make a design no setup accepts, such as an attack with no energy
- **THEN** the statistic stays as it was and the interface says why

#### Scenario: Compute with rules to run

- **WHEN** a player lowers the compute of a type that has rules to its last point
- **THEN** it goes no lower, and the interface says the rules must be taken out first

#### Scenario: Raising sight

- **WHEN** a player presses to raise a type's sight from 1 to 2
- **THEN** two blocks are lit, the figure reads 2, and the budget is less by two points for each unit of the type deployed

#### Scenario: Sight not yet brought

- **WHEN** the workshop is open on a campaign that has not reached the sixth step
- **THEN** sight is not offered

### Requirement: The Opponent Is Read Off The Board

An open level of an ordinary save SHALL draw the opponent's units where they will stand, with
their flag on a level that shows flags, and no table of them. Choosing one SHALL show its type's name,
sprite, attack, health, energy and sight in the workshop's place, as blocks with
their figures, and SHALL say that how it thinks is not shown. In a hardcore save the opponent's half SHALL be drawn as
unknown, told apart from an empty square by more than colour, with their flag on its square on a level that shows flags. On a
level that hides them the player SHALL be told that the flag has to be found. An opposing unit shown
while a hardcore fight is studied SHALL be able to be chosen in the same way.

#### Scenario: Choosing an enemy

- **WHEN** a player chooses an opposing unit
- **THEN** its attack, health, energy and sight are shown as blocks and figures, and no compute and no rule

#### Scenario: Going back to work

- **WHEN** the player then chooses one of their own units
- **THEN** the workshop shows that unit's type

#### Scenario: A hardcore save

- **WHEN** a player opens a level of a hardcore save
- **THEN** every square of the opponent's half is drawn as unknown, but the one with their flag where the level shows it, and a reader is told so
