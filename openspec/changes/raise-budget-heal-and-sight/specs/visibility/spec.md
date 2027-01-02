# Spec Delta

## MODIFIED Requirements

### Requirement: Enemy Units Are Hidden Until Contact

The system SHALL hide enemy units from a player until one of that player's units
has engaged them or has them in sight, as `A Unit Sees The Squares Around It`
describes. Either is contact.

The one exception is a flag, where `flag-carrier` says flags are shown: the
square a flag carrier stands on, and the player it belongs to, SHALL then be
shown to every player without contact. Where flags are hidden there SHALL be no
exception. Nothing else about that unit SHALL be shown - not
its name, its type, its symbol or its statistics - so what is disclosed is
where to go rather than what will be met.

#### Scenario: Unseen enemy is not listed

- **WHEN** a player lists units and no unit of theirs has engaged a given enemy unit or has it in sight
- **THEN** that enemy unit is not included

#### Scenario: Unseen enemy is not drawn

- **WHEN** a player renders the board
- **THEN** squares holding enemy units they have not seen are drawn as empty

#### Scenario: An enemy flag is shown without contact

- **WHEN** a player of a game that shows flags lists them and has made no contact
- **THEN** each enemy flag's square and owner are given

#### Scenario: The unit carrying it is still hidden

- **WHEN** a player is shown an enemy flag's square and has made no contact with the
  unit carrying it
- **THEN** that unit is not among the units they are shown
- **AND** the square is drawn as holding a flag rather than as holding a unit

#### Scenario: A hidden flag is not shown without contact

- **WHEN** a player of a game that hides flags lists them and has made no contact
- **THEN** each enemy flag is listed as standing and not found, with its owner and no square

### Requirement: A Unit Sees The Squares Around It

At the end of each turn every unit standing on the board SHALL see every square
within its type's sight of its own, diagonals counting as one, as far as they
are on the board. An enemy unit standing on one of them SHALL be in contact
with it as one it fought that turn is, and SHALL be disclosed on the same
terms. Being seen SHALL disclose nothing to the unit seen. Sight SHALL NOT
depend on the unit's energy or orders, nor on whether it sleeps, and nothing
SHALL stand in its way.

#### Scenario: An enemy comes alongside

- **WHEN** a turn ends with two enemy units of any sight on neighbouring squares, and they have not fought
- **THEN** each player's view holds the other's unit, with its type, attack, health and energy

#### Scenario: An enemy at a corner

- **WHEN** a turn ends with an enemy unit one column and one row from a player's unit
- **THEN** that player's view holds the enemy unit

#### Scenario: Two squares away

- **WHEN** a turn ends with an enemy unit two columns from the nearest of a player's units, which have sight 1 and fought nothing
- **THEN** that player's view does not hold the enemy unit

#### Scenario: A wall keeps watch

- **WHEN** an enemy unit ends a turn beside a Wall
- **THEN** the Wall's player is shown that unit

#### Scenario: An enemy passes on

- **WHEN** an enemy that was in sight ends the next turn further from every unit of the player than that unit sees, having fought none of them
- **THEN** the player's view no longer holds it

#### Scenario: Both step onto the square between them

- **WHEN** two enemy units of sight 1 with one free square between them both step onto it
- **THEN** they fight there on that turn, neither having been shown to the other's player before it

#### Scenario: A scout sees further

- **WHEN** a turn ends with an enemy six columns and four rows from a player's unit of sight 6
- **THEN** that player's view holds the enemy unit, with its type, attack, health and energy

#### Scenario: Seeing without being seen

- **WHEN** a turn ends with a unit of sight 6 and an enemy of sight 1 five squares apart, and nothing else near
- **THEN** the first unit's player is shown the enemy
- **AND** the enemy's player is shown nothing

### Requirement: An Army Remembers Where It Has Been And What It Met

The system SHALL keep for each player, beside the view it publishes, a map of
the board as that player's army knows it, as `unit-program` describes, and
SHALL give it to the player's controllers and to nobody else's. The map SHALL
disclose nothing a contact did not disclose at the time: what it adds is
memory, stamped with the turn.

#### Scenario: What the map holds

- **WHEN** a player's map is read
- **THEN** it holds the squares friendly units have stood on or seen and when, the enemies they have fought or seen with where and when and the design contact revealed, its own flag, and the enemy flags `flag-carrier` says that player knows

#### Scenario: The map is the army's

- **WHEN** a player's unit fights an enemy, or ends a turn with one in sight
- **THEN** that player's map holds that enemy, its design and the turn, on the square it stands on, from the next turn
- **AND** no other player's map does

#### Scenario: The map outlives contact

- **WHEN** a player's units lose contact with an enemy
- **THEN** the published view no longer lists it
- **AND** the player's map still holds where and when it was last met

#### Scenario: The map is not shown to another seat

- **WHEN** another seat, or an enemy controller, reads anything the game offers
- **THEN** nothing of this player's map is in it

### Requirement: Programs Are Never Disclosed

The system SHALL never show a type's program, its compute or its units'
controller traces to any seat but its owner. Contact SHALL disclose a type's
attack, health, energy and sight, and nothing of how its units
think. The observer MAY read every seat's traces and programs, as it reads
everything.

#### Scenario: The type of an enemy just fought

- **WHEN** a player's unit fights an enemy and its type is disclosed
- **THEN** the disclosure holds its attack, health, energy and sight
- **AND** neither its compute nor its program

#### Scenario: The replay withholds the other seat's thinking

- **WHEN** a seat reads any turn of the record
- **THEN** it reads no other seat's traces, programs or compute
