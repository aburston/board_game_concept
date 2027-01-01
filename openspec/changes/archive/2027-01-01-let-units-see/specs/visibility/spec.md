# Spec Delta

## ADDED Requirements

### Requirement: A Sighting Is Not A Contact

An enemy unit within the sight of a player's unit SHALL NOT be listed for that player for
having been seen, and its type SHALL NOT be disclosed. A sighting SHALL disclose that an
enemy stood on a square on a turn, and the attack and health of its type where the player
has met that type, and nothing else: not the unit's name, health or energy. It SHALL be
shown where the player's map is shown, and nowhere else. Nothing SHALL be disclosed to
the owner of a unit that is seen.

#### Scenario: An enemy seen and never met

- **WHEN** a player's unit sees an enemy unit that none of their units has met
- **THEN** that enemy unit is not among the units listed for the player, and its type is not among the types
- **AND** the player's map holds an enemy of unknown design on its square

#### Scenario: An enemy seen whose type has been met

- **WHEN** a player's unit sees an enemy unit of a type the player has met
- **THEN** the unit is still not listed
- **AND** the player's map holds an enemy on its square with that type's attack and health

#### Scenario: The unit that is seen learns nothing

- **WHEN** a player's unit sees an enemy unit
- **THEN** nothing of the unit that saw it is listed for, drawn for or mapped by the enemy's owner

#### Scenario: The observer

- **WHEN** the observer reads the game
- **THEN** it reads every unit, as it did, and may read each seat's map

### Requirement: A Type's Sight Is Disclosed With Its Other Statistics

Wherever contact discloses a type's attack, health and energy, it SHALL disclose the sight
that type was designed with, and a design that is remembered SHALL be remembered with it.
Sight SHALL be disclosed by contact alone: a type SHALL NOT be known to see because one of
its units saw, or was seen.

#### Scenario: A watch post just fought

- **WHEN** a player's unit fights an enemy watch post and its type is disclosed
- **THEN** the disclosure holds its attack, health, energy and sight
- **AND** neither its compute nor its program

#### Scenario: A watch post never met

- **WHEN** an enemy watch post has seen a player's units and none of them has met it
- **THEN** the player is told nothing of it, nor that they were seen

#### Scenario: A design met before there was sight

- **WHEN** a design remembered from a game stored before there was sight is read
- **THEN** it reads with no sight

## MODIFIED Requirements

### Requirement: An Army Remembers Where It Has Been And What It Met

The system SHALL keep for each player, beside the view it publishes, a map of
the board as that player's army knows it, as `unit-program` describes, and
SHALL give it to the player's controllers and to nobody else's. The map SHALL
disclose nothing that a contact or a sighting did not disclose at the time: what it adds is
memory, stamped with the turn.

#### Scenario: What the map holds

- **WHEN** a player's map is read
- **THEN** it holds the squares friendly units have stood on or seen and when, the enemies they have fought with where and when and the design contact revealed, the enemies they have seen with where and when, and every standing flag

#### Scenario: The map is the army's

- **WHEN** a player's unit fights an enemy on a square
- **THEN** that player's map holds that enemy, its design and the turn, on that square, from the next turn
- **AND** no other player's map does

#### Scenario: The map outlives contact

- **WHEN** a player's units lose contact with an enemy
- **THEN** the published view no longer lists it
- **AND** the player's map still holds where and when it was last met

#### Scenario: The map is not shown to another seat

- **WHEN** another seat, or an enemy controller, reads anything the game offers
- **THEN** nothing of this player's map is in it

#### Scenario: A sighting is the army's

- **WHEN** a player's unit sees an enemy on a square, as `unit-sight` describes
- **THEN** that player's map holds an enemy on that square, with the turn, from the next turn
- **AND** no other player's map does
