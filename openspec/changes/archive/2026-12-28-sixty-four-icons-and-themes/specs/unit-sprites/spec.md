# Spec Delta

## MODIFIED Requirements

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
