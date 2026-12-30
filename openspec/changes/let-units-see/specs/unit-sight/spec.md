# Spec Delta

## ADDED Requirements

### Requirement: Sight Is A Statistic Of A Type

A unit type SHALL have a fifth statistic, **sight**: an integer from 0 to 3, the number of
steps within which each of its units sees. It SHALL be fixed with the type's other
statistics when the type is defined, and SHALL be 0 where a definition names none. A type
with sight 0 SHALL be, under every rule of the game, the type it was before there was
sight.

#### Scenario: A type that sees

- **WHEN** a type is created with attack 0, health 4, energy 6, compute 2 and sight 2
- **THEN** the type is created
- **AND** each of its units sees two steps

#### Scenario: A definition that names no sight

- **WHEN** a type is created from a definition that names no sight
- **THEN** its sight is 0

#### Scenario: Sight must be 0 to 3

- **WHEN** a type is created with sight 4, or with a sight below 0
- **THEN** creation fails

#### Scenario: A game in which nothing sees

- **WHEN** a game in which no type has sight is resolved
- **THEN** every turn of it is recorded as it was before there was sight

### Requirement: A Type That Sees Gives Up Moving, Fighting Or Thinking

A type with sight above 0 SHALL lack at least one of the three things a unit does, by its
other statistics. With **no attack** it lands no blow. With **no compute** it is a
**watch post**: it has no controller, so it is never ordered and never moves. With **an
attack and compute** it is a **sentry**: it thinks and strikes back, and it SHALL never
move, as `unit-movement` states. A type with no sight SHALL give up nothing.

#### Scenario: A scout that sees

- **WHEN** a type is created with attack 0, health 4, energy 6, compute 2 and sight 3
- **THEN** its units move as their program orders and think as any unit does
- **AND** they land nothing on a square they step onto

#### Scenario: A watch post

- **WHEN** a type is created with attack 0, health 1, energy 0, compute 0 and sight 1
- **THEN** the type is created
- **AND** its units stand where they were placed, and see

#### Scenario: A turret that sees

- **WHEN** a type is created with attack 3, health 6, energy 6, compute 0 and sight 2
- **THEN** its units are never ordered, strike back at whatever contests their square, and see

#### Scenario: A sentry

- **WHEN** a type is created with attack 1, health 5, energy 5, compute 11 and sight 2
- **THEN** the type is created
- **AND** its units think, strike back and see, and none of them ever moves

#### Scenario: No unit that sees carries a fight to another square

- **WHEN** any game is resolved
- **THEN** no unit of a type with sight has landed a blow on a square it stepped onto

#### Scenario: A type with no sight

- **WHEN** a type is created with attack 5, health 8, energy 14, compute 8 and no sight
- **THEN** its units move, fight and think as they did
- **AND** its army learns of an enemy from them only by their meeting it

### Requirement: A Unit Sees The Squares Within Its Sight

When a turn has been resolved, each unit standing on the board SHALL see every square of
the board within its type's sight of its own, counted in steps. Nothing SHALL block
sight. A unit SHALL see asleep or awake, whatever it did in the turn and whatever energy
it has left, and seeing SHALL cost it no energy and no ticks. A unit destroyed in a turn
SHALL see nothing in it.

#### Scenario: The squares seen

- **WHEN** a unit with sight 2 stands on (3, 3) at the end of a turn
- **THEN** it sees (3, 5), (4, 4) and (1, 3)
- **AND** it does not see (5, 4) or (3, 6)

#### Scenario: At the edge of the board

- **WHEN** a unit with sight 3 stands in a corner
- **THEN** it sees the nine other squares within three steps of it, and nothing off the board

#### Scenario: Nothing blocks sight

- **WHEN** an enemy stands two steps from a unit with sight 2, with another unit on the square between them
- **THEN** the enemy is seen

#### Scenario: A sleeper sees

- **WHEN** a unit with sight is asleep, or has no energy left
- **THEN** it sees as it does awake
- **AND** its energy is what it would have been with no sight

#### Scenario: A unit that falls

- **WHEN** a unit with sight is destroyed in a turn
- **THEN** nothing that it alone would have seen at the end of that turn is learned

### Requirement: What Is Seen Goes On The Army's Map

What a unit sees SHALL be written to its army's map when the turn is resolved, stamped
with that turn, and SHALL be read by the army's controllers from the next turn, as
`unit-program` states of all the map holds. An enemy standing on a square that is seen
SHALL be held on that square. A square seen with no enemy on it SHALL be held as known
empty, and an enemy remembered on it SHALL be forgotten. A square no longer seen SHALL
keep what was last known of it.

#### Scenario: An enemy comes into sight

- **WHEN** an enemy that has met nothing ends turn 6 two steps from a unit with sight 2
- **THEN** from turn 7 every controller of that unit's army reads that square as holding an enemy, as of turn 6

#### Scenario: An empty square that is seen

- **WHEN** a square no friendly unit has stood on is seen at the end of turn 6 with nothing on it
- **THEN** from turn 7 it is read as known empty, as of turn 6

#### Scenario: An enemy that moves while it is watched

- **WHEN** an enemy seen on a square at the end of turn 6 has stepped to another seen square by the end of turn 7
- **THEN** the map holds it on the square it stepped to, as of turn 7
- **AND** the square it left is read as known empty

#### Scenario: An enemy that leaves sight

- **WHEN** an enemy seen at the end of turn 6 is within no friendly unit's sight after it
- **THEN** the map still holds an enemy on the square it was seen on, as of turn 6

#### Scenario: A watch post feeds the map

- **WHEN** a unit of a type with compute 0 and sight sees an enemy
- **THEN** its army's map holds that enemy from the next turn
- **AND** the watch post itself reads nothing

#### Scenario: The watcher falls

- **WHEN** the only unit that saw an enemy is destroyed on a later turn
- **THEN** the map keeps where and when the enemy was last seen

### Requirement: Seeing Tells Where And Fighting Tells What

An enemy that is seen SHALL be held on the map with the attack and health its type was
designed with only where a unit of the same army has met a unit of that type, in that
game, by the end of that turn. Otherwise it SHALL be held as an enemy of unknown design,
and `enemy-at` SHALL answer -1 -1 for its square. Seeing SHALL NOT be a contact: it
SHALL disclose no unit and no type, as `visibility` states, and SHALL wake nobody.

#### Scenario: A type never met

- **WHEN** an army sees a unit of a type none of its units has met
- **THEN** `map` reads its square as an enemy's, with the turn
- **AND** `enemy-at` answers -1 -1 for it

#### Scenario: A type met before

- **WHEN** an army that has fought one Runner sees another
- **THEN** the map holds the second with the attack and health a Runner was designed with

#### Scenario: Met and seen on the same turn

- **WHEN** one unit of an army first meets a unit of a type on the turn another of its units sees a second unit of that type
- **THEN** the second is held with the type's attack and health

#### Scenario: A decoy

- **WHEN** an army sees units of two types and has met neither
- **THEN** the map reads the same for both: an enemy of unknown design

#### Scenario: What was seen before the type was met

- **WHEN** an enemy was last seen before its type was met, and its square has not been seen since
- **THEN** it is still held as an enemy of unknown design

#### Scenario: A sleeper is not woken by what it sees

- **WHEN** an enemy comes within the sight of a sleeping unit and strikes nothing
- **THEN** the unit sleeps on

### Requirement: What Is Seen Is Read As What Was Met Is

Every word and every card that reads the army's map SHALL answer for an enemy that was
seen as it answers for one that was met: `map` and `nearest-enemy`, and each condition,
step and order of `rule-programs` and `command-cards` that speaks of a known enemy. No
word and no card SHALL be added for reading what is seen.

#### Scenario: The nearest enemy is one that is seen

- **WHEN** a program runs `nearest-enemy` and the only enemy on its army's map is one that was seen
- **THEN** the stack holds that enemy's square and its distance

#### Scenario: An alarm before the first blow

- **WHEN** a headquarters that sees two steps carries the flag, and its first rule is "when the nearest enemy is within 2 squares of my flag, order everyone to meet the nearest enemy"
- **AND** an enemy that has met nothing ends a turn two steps from it
- **THEN** on the next turn the headquarters gives that order

#### Scenario: The same headquarters with no sight

- **WHEN** that headquarters has no sight
- **THEN** it gives the order only once one of its army has met an enemy that near the flag
