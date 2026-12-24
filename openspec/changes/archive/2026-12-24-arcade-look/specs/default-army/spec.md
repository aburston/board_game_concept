# Spec Delta

## ADDED Requirements

### Requirement: Each Catalogue Type Has A Sprite Of Its Own

Each of the eight catalogue types SHALL name a sprite, and no two of them
SHALL name the same one, so that a player who changes nothing can tell every
type of the default army by its picture.

#### Scenario: A player is registered

- **WHEN** a player is given the default catalogue
- **THEN** each of its eight types has a sprite
- **AND** the eight sprites are all different
