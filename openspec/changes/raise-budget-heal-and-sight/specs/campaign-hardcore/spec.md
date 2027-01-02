# Spec Delta

## MODIFIED Requirements

### Requirement: A Hardcore Player Is Told Only Where The Flag Is Before A Fight

Before a level of a hardcore save that shows flags is fought, its player SHALL be shown
the square the opponent's flag stands on. On a level that hides them they SHALL be told
that it has to be found, and no square. They SHALL NOT be told what carries it, where any other
opposing unit stands, what types there are, their statistics or pictures, or how many
units there are. The level's name, its one line, its
lesson, its budget, its targets and the opponent's name SHALL be told as in any save.

#### Scenario: Opening a level

- **WHEN** a player opens a level of a hardcore save that shows flags
- **THEN** the opponent's half of the board is drawn as unknown, with no unit, and their flag is drawn on its square

#### Scenario: Pressing the flag

- **WHEN** the player chooses the square the opponent's flag stands on
- **THEN** they are told that it is their flag, and that what carries it is not known

#### Scenario: Pressing the unknown

- **WHEN** the player chooses any other square of the opponent's half
- **THEN** they are told that nothing is known there, whether or not an enemy will stand there

#### Scenario: After losing

- **WHEN** a level that has been fought is prepared again
- **THEN** the opponent's half is again drawn as unknown, but for the flag where the level shows it

#### Scenario: Opening a level that hides flags

- **WHEN** a player opens the first level of Command in a hardcore save
- **THEN** the whole of the opponent's half is drawn as unknown, and they are told the flag has to be found
- **AND** nothing the client is sent tells where it is

### Requirement: A Hardcore Fight Shows What The Army Knows

Each turn of a fight of a hardcore save SHALL be shown as the player's army knew the
board after it: the player's own units; each opposing unit that one of theirs met - fought
or had in sight - on that turn, as `visibility` says what contact discloses; the enemies remembered from earlier
turns, where and when they were met; the squares the army has stood on or seen; and the square of
each standing flag the player knows, as `flag-carrier` says. Every other square SHALL be shown as unknown. An enemy destroyed in a
fight the player's units were in SHALL be told as fallen.

#### Scenario: Nothing met yet

- **WHEN** the first turn of a fight is shown and no units have met
- **THEN** the player's units are shown, the enemy flag's square where the level shows flags, and no opposing unit

#### Scenario: Meeting an enemy

- **WHEN** a player's unit fights an opposing unit
- **THEN** that unit is shown on that turn with its type, attack, health and energy

#### Scenario: Losing sight of it

- **WHEN** on the next turn none of the player's units meets it
- **THEN** it is not shown as a unit, and a mark says where and on which turn it was met

#### Scenario: The only unit that saw it falls

- **WHEN** a player's unit is destroyed by an enemy no other unit has met
- **THEN** the enemy is shown on that turn, and from the next is neither shown nor remembered

#### Scenario: What carries the flag

- **WHEN** the enemy flag is shown and its carrier has not been met
- **THEN** the flag's square is told, and nothing of the unit that carries it

#### Scenario: An enemy comes into sight

- **WHEN** a turn ends with an opposing unit beside one of the player's and they have not fought
- **THEN** that unit is shown on that turn with its type, attack, health and energy, and is among the enemies met

#### Scenario: The ground around a unit

- **WHEN** a turn of a fight is shown
- **THEN** the squares each of the player's units sees are not drawn as unknown
