# Spec Delta

## MODIFIED Requirements

### Requirement: A Hardcore Fight Shows What The Army Knows

Each turn of a fight of a hardcore save SHALL be shown as the player's army knew the
board after it: the player's own units; each opposing unit that one of theirs met on that
turn, as `visibility` says what contact discloses; the enemies its units saw on
that turn and those remembered from earlier turns, each as a mark of where and when it
was met or seen; the squares the army has stood on or seen; and the square of
each standing flag. Every other square SHALL be shown as unknown. An enemy destroyed in a
fight the player's units were in SHALL be told as fallen.

#### Scenario: Nothing met yet

- **WHEN** the first turn of a fight is shown and no units have met
- **THEN** the player's units and the enemy flag's square are shown, and no opposing unit

#### Scenario: Meeting an enemy

- **WHEN** a player's unit fights an opposing unit
- **THEN** that unit is shown on that turn with its type, attack, health and energy

#### Scenario: Losing sight of it

- **WHEN** on the next turn none of the player's units meets it
- **THEN** it is not shown as a unit, and a mark says where and on which turn it was met

#### Scenario: The only unit that saw it falls

- **WHEN** a player's unit is destroyed by an enemy no other unit has met or sees
- **THEN** the enemy is shown on that turn, and from the next is neither shown nor remembered

#### Scenario: What carries the flag

- **WHEN** the enemy flag is shown and its carrier has not been met
- **THEN** the flag's square is told, and nothing of the unit that carries it

#### Scenario: An enemy that is seen

- **WHEN** an opposing unit that none of the player's units has met ends a turn within the sight of one of them
- **THEN** it is not shown as a unit on that turn
- **AND** a mark says that an enemy of unknown design stood there on that turn
