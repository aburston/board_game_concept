# Spec Delta

## ADDED Requirements

### Requirement: A Unit Sees The Squares Around It

At the end of each turn every unit standing on the board SHALL see the eight
squares around its own, diagonals included, as far as they are on the board.
An enemy unit standing on one of them SHALL be in contact with it as one it
fought that turn is, and SHALL be disclosed on the same terms. Sight SHALL NOT
depend on the unit's type, energy or orders, nor on whether it sleeps.

#### Scenario: An enemy comes alongside

- **WHEN** a turn ends with two enemy units on neighbouring squares, and they have not fought
- **THEN** each player's view holds the other's unit, with its type, attack, health and energy

#### Scenario: An enemy at a corner

- **WHEN** a turn ends with an enemy unit one column and one row from a player's unit
- **THEN** that player's view holds the enemy unit

#### Scenario: Two squares away

- **WHEN** a turn ends with an enemy unit two columns from the nearest of a player's units, which fought nothing
- **THEN** that player's view does not hold the enemy unit

#### Scenario: A wall keeps watch

- **WHEN** an enemy unit ends a turn beside a Wall
- **THEN** the Wall's player is shown that unit

#### Scenario: An enemy passes on

- **WHEN** an enemy that was in sight ends the next turn two squares or more from every unit of the player, having fought none of them
- **THEN** the player's view no longer holds it

#### Scenario: Both step onto the square between them

- **WHEN** two enemy units with one free square between them both step onto it
- **THEN** they fight there on that turn, neither having been shown to the other's player before it

### Requirement: Sight Is Not A Fight

Seeing an enemy SHALL cost no energy, strike no blow and wake no sleeping unit.
It SHALL NOT be reported as an event of the turn, and SHALL NOT count as
something happening when a quiet game is stopped.

#### Scenario: A sleeping unit

- **WHEN** an enemy ends a turn beside a sleeping unit and does not fight it
- **THEN** the unit sleeps on
- **AND** its player is shown the enemy

#### Scenario: Two units that stand side by side

- **WHEN** two enemy units stand beside each other, neither moves or fights, and nothing else on the board changes
- **THEN** the game stops as one whose state repeated

## MODIFIED Requirements

### Requirement: Enemy Units Are Hidden Until Contact

The system SHALL hide enemy units from a player until one of that player's units
has engaged them or has them in sight, as `A Unit Sees The Squares Around It`
describes. Either is contact.

The one exception is a flag: the square a flag carrier stands on, and the
player it belongs to, SHALL be shown to every player without contact, as
`flag-carrier` describes. Nothing else about that unit SHALL be shown - not
its name, its type, its symbol or its statistics - so what is disclosed is
where to go rather than what will be met.

#### Scenario: Unseen enemy is not listed

- **WHEN** a player lists units and no unit of theirs has engaged a given enemy unit or has it in sight
- **THEN** that enemy unit is not included

#### Scenario: Unseen enemy is not drawn

- **WHEN** a player renders the board
- **THEN** squares holding enemy units they have not seen are drawn as empty

#### Scenario: An enemy flag is shown without contact

- **WHEN** a player lists the flags and has made no contact
- **THEN** each enemy flag's square and owner are given

#### Scenario: The unit carrying it is still hidden

- **WHEN** a player is shown an enemy flag's square and has made no contact with the
  unit carrying it
- **THEN** that unit is not among the units they are shown
- **AND** the square is drawn as holding a flag rather than as holding a unit

### Requirement: An Army Remembers Where It Has Been And What It Met

The system SHALL keep for each player, beside the view it publishes, a map of
the board as that player's army knows it, as `unit-program` describes, and
SHALL give it to the player's controllers and to nobody else's. The map SHALL
disclose nothing a contact did not disclose at the time: what it adds is
memory, stamped with the turn.

#### Scenario: What the map holds

- **WHEN** a player's map is read
- **THEN** it holds the squares friendly units have stood on or seen and when, the enemies they have fought or seen with where and when and the design contact revealed, and every standing flag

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
