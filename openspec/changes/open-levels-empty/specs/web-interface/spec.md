# web-interface Delta

## ADDED Requirements

### Requirement: A Step's Formation Is The Player's To Place

For an open step the interface SHALL show the formation on the board as its
account left it, or an empty half where it has placed nothing, with the points
it costs against the step's budget and the types it uses against those the step
allows. The account SHALL be able to place, move and take back units and choose
the flag carrier, by dragging and by choosing a square. The squares it may not
place on SHALL be greyed out.

#### Scenario: Rearranging

- **WHEN** an account drags a unit of the formation to another square of its half
- **THEN** the unit stands there, and it is the same unit

#### Scenario: Over the step's limits

- **WHEN** a formation costs more than the step's budget or uses more types than it allows
- **THEN** the interface says which and by how much, and does not offer to fight

### Requirement: An Empty Board Says How To Begin

With no unit of the player's on the board the interface SHALL say how one is
placed and SHALL NOT offer to fight.

#### Scenario: Going up a level

- **WHEN** a player goes on from a level they have won to one they have not opened
- **THEN** none of their units is on the board, their types are there to choose from, and they are told to choose a square to place one

#### Scenario: Ready to fight

- **WHEN** a player places one unit their budget pays for on an empty board
- **THEN** it is shown carrying the flag and the fight is offered

### Requirement: Reset Takes Every Unit Back

Resetting a formation SHALL take every unit back, and SHALL be named so to a
reader. On a level that gives an exact set it SHALL put the units back as the
level began.

#### Scenario: A level that began empty

- **WHEN** a player resets a formation on a level that began empty
- **THEN** every unit is taken back and the types are as they were

#### Scenario: An exact set

- **WHEN** a player resets the second level of Basics after moving a unit
- **THEN** its units stand where they stood when the level was first opened

## MODIFIED Requirements

### Requirement: A Type Begins With A Sprite

Where the army has room the workshop SHALL offer to add a type, by choosing a
sprite and nothing else. The type SHALL then be in the army with a name, a
symbol and lawful statistics, and with no rules, and SHALL be the one chosen to
be placed. No unit of it SHALL be put on the board. Where the army is full it
SHALL say which level makes room and offer no type to add.

#### Scenario: The first type

- **WHEN** a player whose army is empty opens the first level
- **THEN** the workshop offers the sprites, and choosing one shows the new type, with no unit of it on the board until the player chooses a square

#### Scenario: A full army

- **WHEN** the army holds as many types as it may
- **THEN** the interface says which level makes room for another, and offers none to add

## REMOVED Requirements

### Requirement: A Step's Formation Is Filled In And Can Be Changed

**Reason**: The campaign no longer fills a formation in.
**Migration**: "A Step's Formation Is The Player's To Place" keeps what it said of changing a formation; "An Empty Board Says How To Begin" says what a new level shows.
