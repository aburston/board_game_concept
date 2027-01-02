# Spec Delta

## MODIFIED Requirements

### Requirement: Table Columns Per Subject

Each `show` subject SHALL present the columns named here, in this order, and
SHALL name them with these headers.

`types`: `PLAYER`, `NAME`, `SYMBOL`, `ATTACK`, `HEALTH`, `ENERGY`, `COST`.
`COST` SHALL be the type's point cost as `point-budget` prices it, so a player
can read what deploying one unit of the type will spend.

`units`: `PLAYER`, `NAME`, `TYPE`, `SYMBOL`, `ATTACK`, `HEALTH`, `ENERGY`,
`X`, `Y`, `STATE`, `DIRECTION`, `FLAG`. `FLAG` SHALL read `yes` for the unit
carrying its player's flag and `-` for every other unit. `ATTACK`, `HEALTH` and `ENERGY` SHALL be the
unit's current values, which play wears down, not its type's. A unit that is
not on the board SHALL read `-` for `X` and `Y`. `DIRECTION` SHALL be the
direction of the order the unit is holding, and SHALL NOT be presented as a
heading the unit keeps: a unit does not face anywhere, and an order is used
once, so a unit holding no order SHALL read `-`.

`players`: `PLAYER`, `STATUS`, `BUDGET`, `SPENT`, `LEFT`. The three point
columns SHALL be that player's point budget, what they have spent of it, and
what is left. Where the session is not entitled to know them — another
player's, seen from a player's own session — all three SHALL read `-`.

`pending`: `PLAYER`, `UNIT`, `ORDER`, `X`, `Y`. A player asking holds their
own published orders and no other player's, which is what makes this theirs
to read: it is how an army that has been committed and not yet deployed is
read back.

`events`: `TURN`, `WHAT`, `WHERE`. One row per thing the turn did, oldest
first, in the words the domain gives it - the same sentence any other client
draws for the same event. `WHERE` SHALL be the square it happened on, filled
in for the events that are reported from inside a contest and do not repeat
the square in their own words.

`designs`: `PLAYER`, `NAME`, `SYMBOL`, `ATTACK`, `HEALTH`, `ENERGY`, `COST`,
`MET`. The statistics SHALL be the design as its owner built it rather than
the state a unit of it happened to be in when it was met, and `MET` the turn
it was first met on.

`flags`: `PLAYER`, `X`, `Y`, `STANDING`. One row per flag in the game,
whatever the session's visibility, as `flag-carrier` allows. A flag whose
carrier has been destroyed SHALL read `-` for `X` and `Y` and `no` under
`STANDING`.

`board`: the existing ASCII grid, followed by a blank line and a legend table
with the columns `SYMBOL`, `PLAYER`, `TYPE`, holding one row per distinct
symbol drawn on the grid. A square holding a flag whose carrier the session
cannot see SHALL be drawn with the flag's own glyph rather than as empty, and
the legend SHALL name it as a flag and the player it belongs to rather than as
a type.

#### Scenario: Unit statistics are the unit's own

- **WHEN** a unit has lost health in combat
- **THEN** its `HEALTH` column shows what it has left, not what its type was
  built with

#### Scenario: A unit that is not on the board

- **WHEN** a unit is destroyed or has not been deployed
- **THEN** its `X` and `Y` columns read `-`

#### Scenario: A type's cost

- **WHEN** a type with attack 1, health 10 and energy 10 is listed
- **THEN** its `COST` column reads 21

#### Scenario: A player's own points

- **WHEN** a player lists the registered players and has spent 63 of a
  100-point budget
- **THEN** their own row reads 100, 63 and 37 under `BUDGET`, `SPENT` and `LEFT`

#### Scenario: Another player's points are not shown

- **WHEN** a player lists the registered players
- **THEN** another player's `BUDGET`, `SPENT` and `LEFT` columns all read `-`

#### Scenario: The administrator sees every player's points

- **WHEN** the administrator or the observer lists the registered players
- **THEN** every row carries that player's `BUDGET`, `SPENT` and `LEFT`

#### Scenario: Board legend

- **WHEN** `show board` is entered and the board holds units
- **THEN** the grid is printed as it always was
- **AND** a legend below it names the player and unit type each symbol on the
  grid stands for

#### Scenario: Board legend with an empty board

- **WHEN** `show board` is entered and no unit is visible on the board
- **THEN** the grid is printed and no legend is printed

#### Scenario: The unit carrying the flag

- **WHEN** a player lists their units and one of them carries the flag
- **THEN** that unit's `FLAG` column reads `yes` and every other reads `-`

#### Scenario: The flags table

- **WHEN** `show flags` is entered
- **THEN** every flag in the game is listed with its owner, its square where the
  reader knows it, and its supply where the reader may see it

#### Scenario: A fallen flag

- **WHEN** a flag's carrier has been destroyed
- **THEN** its row reads `-` for `X` and `Y` and `no` under `STANDING`

#### Scenario: A flag drawn on the board

- **WHEN** a player renders the board and knows of an enemy flag on a square they
  cannot otherwise see
- **THEN** that square is drawn with the flag glyph
- **AND** the legend names it as that player's flag

#### Scenario: A flag not yet found

- **WHEN** an enemy flag stands and the player has not found it
- **THEN** its row reads `?` for `X` and `Y` and `yes` under `STANDING`
- **AND** no flag glyph is drawn for it on the board
