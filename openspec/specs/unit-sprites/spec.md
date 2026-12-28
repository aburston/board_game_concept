# unit-sprites Specification

## Purpose

Sprites are the pictures units are drawn with in the web interface. This
capability owns the fixed set of them, which one a type has, and the promise
that a picture never changes how the game is played.

## Requirements

### Requirement: There Is One Fixed Set Of Sprites

The system SHALL provide one fixed set of at least sixty-four named sprites,
shipped with the game and the same for every player. It SHALL offer no way to
add, draw or upload another.

#### Scenario: Every name has a picture

- **WHEN** the sprites a type may name are compared with the pictures the interface holds
- **THEN** each name has exactly one picture and each picture has a name

#### Scenario: A name is kept

- **WHEN** a type is defined with a sprite from the set
- **THEN** that type reads back with the same sprite name

#### Scenario: A new installation

- **WHEN** the game is installed with nothing added to it and the sprites are counted
- **THEN** there are at least sixty-four

#### Scenario: A game saved when there were sixteen

- **WHEN** a game or campaign saved before the set grew is opened
- **THEN** every type has the sprite it had, drawn as it was

### Requirement: Sprites Can Be Told Apart Without Colour

No two sprites in the set SHALL have the same shape, in either of their
frames, so that types can be told apart by a player who cannot tell their
colours. Any two SHALL differ in at least eight of their ninety-six pixels.

#### Scenario: Two sprites compared

- **WHEN** any two sprites of the set are compared in one colour
- **THEN** their pictures differ in at least eight pixels, whichever frame of each is taken

### Requirement: Each Sprite Has Colours Of Its Own

Each sprite SHALL be drawn in at least two colours, and no two sprites SHALL
have the same set of colours. A sprite SHALL NOT use a colour that says whose
a unit is, and SHALL look the same whichever player's unit it is drawn for.

#### Scenario: Two types side by side

- **WHEN** units of two catalogue types stand beside one another
- **THEN** they are drawn in different colours as well as different shapes

#### Scenario: The same type in two armies

- **WHEN** both players have a unit of the default `Runner`
- **THEN** both are drawn with the same picture, colours and way up

### Requirement: A Type May Name Its Sprite

The system SHALL accept an optional sprite name when a type is defined, and
SHALL refuse a name that is not in the set, saying which names are. Two types
MAY name the same sprite.

#### Scenario: A sprite from the set

- **WHEN** a type is defined naming a sprite that is in the set
- **THEN** the type is defined with that sprite

#### Scenario: A sprite that is not in the set

- **WHEN** a type is defined naming a sprite the set does not hold
- **THEN** the definition is refused and the refusal lists the names that may be used
- **AND** the player's types are unchanged

#### Scenario: Two types with one sprite

- **WHEN** a player defines two types naming the same sprite
- **THEN** both are defined

### Requirement: A Type That Names No Sprite Is Given One

A type defined without a sprite SHALL be given its catalogue sprite where its
name is a default catalogue type's. Otherwise it SHALL be given the wall's
sprite if it has no attack and no energy, the scout's if it has no attack, and
the general fighter's if it has an attack. Nothing else SHALL be consulted.

#### Scenario: A type defined at the command line

- **WHEN** a player runs `add type Raider R 4 3 12 4`
- **THEN** the type has the general fighter's sprite

#### Scenario: A catalogue name redefined

- **WHEN** a player redefines `Heavy` and names no sprite
- **THEN** it has the sprite the catalogue gives `Heavy`

#### Scenario: The choice discloses no compute

- **WHEN** two types differ only in compute and neither names a sprite nor has a catalogue name
- **THEN** both are given the same sprite

### Requirement: A Sprite Never Affects Play

A sprite SHALL NOT change what a type costs, what it may do, or how any turn
resolves, and SHALL NOT be readable by a program.

#### Scenario: The same game with other sprites

- **WHEN** two games are set up alike but for the sprites their types name
- **THEN** both cost the same and resolve to the same turns and outcome
