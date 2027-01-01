# Spec Delta

## ADDED Requirements

### Requirement: Shipped Armies Stand In The Middle Columns

Every army the campaign ships - each level's opponent, its reference army and
the formation it opens with - SHALL stand in the middle eight columns of the
board, in the arrangement it was written in and at the same depth from its own
edge. The player SHALL be able to place units in any column of their half.

#### Scenario: An opponent on the larger board

- **WHEN** a level whose opponent is one unit in the fourth of its eight columns, at its own edge, is opened
- **THEN** that unit stands in column 7 of the board, in the row at the opponent's edge

#### Scenario: What a level opens with

- **WHEN** the first level of Basics is opened
- **THEN** its Pawn stands in the same column as the opponent's unit, in the row at the player's own edge

#### Scenario: A unit placed on the flank

- **WHEN** the player places a unit in column 0 or column 15 of their half
- **THEN** it is accepted
