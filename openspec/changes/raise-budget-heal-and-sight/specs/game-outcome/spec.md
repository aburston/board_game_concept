# Spec Delta

## MODIFIED Requirements

### Requirement: An Unchanging Game Stops

The system SHALL stop resolving a game, recording it as undecided, when the
whole state of the game after a turn is identical to its state after an
earlier turn, because controllers are deterministic and such a game can never
change again, and when `TURN_CAP` turns, which SHALL be 500, have been
resolved without a decision. An undecided game SHALL report the turn it
stopped on and why.

#### Scenario: What the state comprises

- **WHEN** two turns' states are compared
- **THEN** every unit's square, health, energy, memory, meter, sleep and inbox, every army's map, the flags each army has found, each flag's supply and, while it is not full, how long until it next rises, are what is compared

#### Scenario: Two armies that never move

- **WHEN** every controller in the game gives no order and nothing is in contact on turn 2
- **THEN** the state after turn 2 equals the state after turn 1
- **AND** the game stops after turn 2, undecided, saying its state repeated

#### Scenario: A cycle

- **WHEN** the state after turn 40 equals the state after turn 34
- **THEN** the game stops after turn 40, undecided

#### Scenario: The cap

- **WHEN** 500 turns have been resolved and the game is neither decided nor repeating
- **THEN** the game stops, undecided, saying the cap was reached

#### Scenario: A decided game is not undecided

- **WHEN** a turn decides the game
- **THEN** it is recorded as decided on that turn, whatever its state

#### Scenario: A supply still refilling

- **WHEN** nothing on the board changes but a flag's supply is below what it began with
- **THEN** the state is not one that repeats until the supply is full
