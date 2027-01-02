# Spec Delta

## MODIFIED Requirements

### Requirement: A Square Is Known By Standing, Fighting Or Seeing

The map SHALL hold, for each square: that it is unknown; that it was known
empty, with the last turn a friendly unit stood on it or saw it empty; that a friend stands
on it; or that an enemy was met on it, with the turn it was met and the
attack and health its type was designed with. It SHALL hold the square of
the army's own flag and of every enemy flag `flag-carrier` says its player knows. A square SHALL become known only by a friendly unit
standing on it, fighting on it, or ending a turn with it in sight, as `visibility`
says what a unit sees: nothing further off is sensed. A square seen with no enemy on it
SHALL no longer hold one remembered there.

#### Scenario: A square walked on

- **WHEN** a friendly unit ends a turn on a square where it met nothing
- **THEN** every controller of that army reads the square as known empty, as of that turn, from the next turn on

#### Scenario: The map is not a sensor

- **WHEN** an enemy stands on a square no friendly unit has stood on, fought on or seen
- **THEN** every controller of that army reads the square as unknown

#### Scenario: Stale knowledge stays stamped

- **WHEN** an enemy was met on a square five turns ago and no friendly unit has stood there or seen it since
- **THEN** the map still reads the square as holding that enemy, met five turns ago
- **AND** a program can tell how old the sighting is from the turn it reads

#### Scenario: Friends are always on the map

- **WHEN** a controller reads the square of any of its army's units
- **THEN** it reads a friend there, as of the turn being resolved

#### Scenario: An enemy seen beside a unit

- **WHEN** a turn ends with an enemy on a square beside a friendly unit
- **THEN** from the next turn every controller of that army reads that square as holding that enemy, with its design and that turn

#### Scenario: An empty square seen

- **WHEN** a friendly unit ends a turn beside a square that nothing stands on
- **THEN** from the next turn every controller of that army reads the square as known empty, as of that turn

#### Scenario: A remembered enemy that has gone

- **WHEN** the map holds an enemy on a square and a friendly unit ends a turn beside that square with no enemy on it
- **THEN** the map no longer holds an enemy there

#### Scenario: Seeing is not fighting

- **WHEN** a unit ended last turn beside an enemy and fought nothing
- **THEN** `contact` gives -1 -1 -1 -1
- **AND** `nearest-enemy` gives that enemy's square

#### Scenario: What a scout sees the army knows

- **WHEN** a unit of sight 6 ends a turn in the middle of empty ground
- **THEN** from the next turn every controller of its army reads each square within six of it as known empty

### Requirement: The Sensors

`pos ( -- x y )`, `health`, `energy`, `flag?` (-1 if I carry the flag),
`me` (my number among my type's units), `turn`, `extent ( -- w h )` and
`dist ( x y -- n )`, the Manhattan distance from my square, SHALL cost 1
tick. `flag-supply ( -- n )`, what the army's flag has left to heal with, and
`flags-left ( -- n )`, how many enemy flags stand, found or not, SHALL each cost 1.
`my-flag` and `enemy-flag ( -- x y )`, giving -1 -1 if there is none the army
knows of,
and `contact ( -- x y attack health )`, giving -1 -1 -1 -1 if I fought
nothing last turn, SHALL cost 2.

#### Scenario: Reading myself

- **WHEN** the third unit of a type, in name order, runs `me`
- **THEN** the stack holds 2, and the first unit's holds 0

#### Scenario: The flags

- **WHEN** a program runs `enemy-flag` and its army knows of two standing enemy flags
- **THEN** the stack holds the square of the nearer, and the line cost 2 ticks

#### Scenario: Last turn's fight

- **WHEN** a unit that fought an enemy last turn runs `contact`
- **THEN** the stack holds that enemy's square, its attack and its health

#### Scenario: A flag not yet found

- **WHEN** a program runs `enemy-flag` and its army has found no enemy flag
- **THEN** the stack holds -1 -1, and the line cost 2 ticks

#### Scenario: Reading the supply

- **WHEN** a program runs `flag-supply` after its flag has healed four units from a supply of 9
- **THEN** the stack holds 5

#### Scenario: Telling a hidden flag from a fallen one

- **WHEN** one enemy flag stands, the army has not found it, and a program runs `enemy-flag` and `flags-left`
- **THEN** the first gives -1 -1 and the second 1

### Requirement: Thinking Is Paid For Through The Meter

The system SHALL keep, for each unit with a controller, a tick meter whose
capacity is the ticks a point of compute buys times the type's compute. Ticks
a program spends SHALL be added to it; each time it reaches capacity the unit
SHALL pay 1 energy and the meter SHALL be reduced by its capacity, carrying
the remainder across turns, so that no tick is free. The energy SHALL be
charged in the think phase, before movement. A type SHALL still cost what
`point-budget` says, and the ticks a point buys SHALL be one published
number for the whole game.

#### Scenario: A small program over several turns

- **WHEN** a point buys a hundred ticks and a unit with compute 2 spends 60 ticks on each of four turns
- **THEN** it pays 1 energy on the fourth turn, when the meter reaches 200
- **AND** 40 ticks carry into the fifth turn

#### Scenario: Thinking leaves less for the fare

- **WHEN** a unit with 1 energy pays 1 energy to the meter and has ordered a move whose fare is 1
- **THEN** the move is refused for want of energy, as a move the unit cannot pay for is

#### Scenario: Compute buys ticks

- **WHEN** a point buys a hundred ticks and two units run the same 300-tick program every turn, one with compute 3 and one with compute 6
- **THEN** the first pays 1 energy a turn and the second 1 energy every two turns
