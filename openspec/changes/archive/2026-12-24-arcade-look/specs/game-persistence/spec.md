# Spec Delta

## ADDED Requirements

### Requirement: A Type's Sprite Is Persisted

The system SHALL keep each type's sprite with its definition, each unit's
with the unit, and each met design's with the design, and SHALL restore them
when the game is loaded. The record of a resolved turn SHALL hold the sprite
of every unit in it.

#### Scenario: A sprite survives a round trip

- **WHEN** a type naming a sprite is saved and the game is opened again
- **THEN** the type, and every unit deployed from it, has the same sprite

#### Scenario: A replayed turn

- **WHEN** a turn of a resolved game is read back
- **THEN** each unit in it has the sprite it was deployed with

### Requirement: A Game Saved Before Sprites Still Opens

The system SHALL open a game whose record holds no sprites, on either
backend, and SHALL give each of its types and units the sprite that
`unit-sprites` gives a type naming none. Opening it SHALL change nothing else
in it. What makes an older game unreadable for other reasons SHALL still do so.

#### Scenario: A game in setup

- **WHEN** a game saved before sprites existed is opened during setup
- **THEN** it opens, its types have sprites, and setup can go on and be saved

#### Scenario: A resolved game

- **WHEN** a game resolved before sprites existed is opened
- **THEN** every turn of its record can be replayed with a sprite for each unit

#### Scenario: Two sessions open it at once

- **WHEN** two sessions open the same older game at the same moment
- **THEN** both open it

#### Scenario: A game with no compute

- **WHEN** a game whose stored types carry no compute is opened
- **THEN** it is refused as before
