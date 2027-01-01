# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: A Square Is Known Only By Standing Or Fighting On It`
- TO: `### Requirement: A Square Is Known By Standing On It, Fighting On It Or Seeing It`

## MODIFIED Requirements

### Requirement: The Army Shares One Map

The system SHALL keep, for each player, one map of the board as that player's
army knows it, and SHALL give every unit of the army with a controller the
same map to read. The map SHALL be updated when the turn resolves, from what every
friendly unit stood on, met and saw at once, and read by every controller as it stood
when the turn began. Holding it SHALL cost nothing; reading it SHALL cost the
ticks the instruction set says. A type with compute 0 SHALL contribute to the
map and read nothing from it.

#### Scenario: An enemy met by one unit is known to all

- **WHEN** one unit of an army fights an enemy on a square
- **THEN** on the next turn every controller of that army reads that square as holding that enemy, with its design and the turn it was met

#### Scenario: The map is read as the turn began

- **WHEN** a unit walks onto a square this turn
- **THEN** no controller reads the square as known until the next turn

#### Scenario: A turret feeds the map

- **WHEN** a unit of a type with compute 0 fights an enemy
- **THEN** its army's map holds that enemy from the next turn
- **AND** the turret itself reads nothing

#### Scenario: An enemy seen by one unit is known to all

- **WHEN** one unit of an army sees an enemy on a square, as `unit-sight` describes
- **THEN** on the next turn every controller of that army reads that square as holding an enemy, with the turn it was seen

### Requirement: A Square Is Known By Standing On It, Fighting On It Or Seeing It

The map SHALL hold, for each square: that it is unknown; that it was known
empty, with the last turn a friendly unit stood on it or saw it; that a friend stands
on it; or that an enemy was met or seen on it, with the turn and, where
`unit-sight` says its design is known, the attack and health its type was
designed with. It SHALL hold the square of
every standing flag. A square SHALL become known only by a friendly unit
standing on it, fighting on it or seeing it: a unit with no sight senses
nothing from a distance.

#### Scenario: A square walked on

- **WHEN** a friendly unit ends a turn on a square where it met nothing
- **THEN** every controller of that army reads the square as known empty, as of that turn, from the next turn on

#### Scenario: The map is not a sensor

- **WHEN** an enemy stands on a square no friendly unit has stood on, fought on or seen
- **THEN** every controller of that army reads the square as unknown

#### Scenario: Stale knowledge stays stamped

- **WHEN** an enemy was met on a square five turns ago and nothing has stood there since
- **THEN** the map still reads the square as holding that enemy, met five turns ago
- **AND** a program can tell how old the sighting is from the turn it reads

#### Scenario: Friends are always on the map

- **WHEN** a controller reads the square of any of its army's units
- **THEN** it reads a friend there, as of the turn being resolved

#### Scenario: A square that is seen

- **WHEN** a friendly unit with sight ends a turn two steps from a square it has never stood on, with nothing on it
- **THEN** every controller of that army reads the square as known empty, as of that turn, from the next turn on
