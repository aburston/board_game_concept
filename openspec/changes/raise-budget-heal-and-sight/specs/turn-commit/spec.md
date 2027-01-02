# Spec Delta

## MODIFIED Requirements

### Requirement: Two-Phase Turn Resolution

The system SHALL resolve a turn in phases, in this order: a think phase in
which every awake controller runs against the board as the turn began and
gives its unit's order; a movement phase that decides every unit's
destination from that same board, applies all those moves together, and
gathers the squares more than one unit finishes in; a combat phase that
resolves those squares; a rest phase; and a healing phase, as `flag-healing`
describes. What each unit sees SHALL be settled after healing. No unit's move SHALL be applied
before another's destination has been decided, and no controller SHALL run
after any move has been applied.

#### Scenario: Resolving a turn

- **WHEN** a turn is resolved
- **THEN** every awake controller first runs against the board as the turn began
- **AND** every unit on the board then has its destination decided against that same board
- **AND** all of those moves are then applied together
- **AND** only then is combat resolved in every contested square

#### Scenario: No unit is left mid-move

- **WHEN** the combat phase begins
- **THEN** no unit remains in the `MOVING` state

#### Scenario: No unit sees another's move before its own is decided

- **WHEN** two units are ordered such that one's destination would differ according to whether the other had already moved
- **THEN** both destinations are decided from the board as the turn began
- **AND** the outcome is the same whichever unit is processed first

#### Scenario: A unit hurt this turn

- **WHEN** a unit within reach of its flag is struck and survives
- **THEN** the blow is taken first, and the flag may heal it in the same turn

#### Scenario: Healing cannot save a unit

- **WHEN** a unit within reach of its flag is destroyed in the combat phase
- **THEN** it is destroyed, and takes nothing from the supply
