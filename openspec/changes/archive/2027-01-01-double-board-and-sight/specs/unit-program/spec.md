# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: A Square Is Known Only By Standing Or Fighting On It`
- TO: `### Requirement: A Square Is Known By Standing, Fighting Or Seeing`

## MODIFIED Requirements

### Requirement: A Square Is Known By Standing, Fighting Or Seeing

The map SHALL hold, for each square: that it is unknown; that it was known
empty, with the last turn a friendly unit stood on it or saw it empty; that a friend stands
on it; or that an enemy was met on it, with the turn it was met and the
attack and health its type was designed with. It SHALL hold the square of
every standing flag. A square SHALL become known only by a friendly unit
standing on it, fighting on it, or ending a turn beside it, as `visibility` says
what a unit sees: nothing further off is sensed. A square seen with no enemy on it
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
