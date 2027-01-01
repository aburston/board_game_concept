# Spec Delta

## ADDED Requirements

### Requirement: A Type's Sight Is Persisted

The system SHALL keep each type's sight with its definition and each met design's with
the design, in both kinds of store, and SHALL restore them when the game is loaded. A
stored type or design that carries no sight SHALL be read as having none: a game stored
before there was sight SHALL open, and SHALL read and resolve as it did.

#### Scenario: Saving and loading

- **WHEN** a game in which a type has sight 2 is saved and loaded
- **THEN** the type has sight 2, and its units see as they did

#### Scenario: A game stored before there was sight

- **WHEN** a game whose stored types carry no sight is opened
- **THEN** it opens, every type of it has no sight, and each turn's record reads as it did

#### Scenario: Either store

- **WHEN** the same game with a type that sees is resolved in a store of each kind
- **THEN** each turn's record reads the same from either
