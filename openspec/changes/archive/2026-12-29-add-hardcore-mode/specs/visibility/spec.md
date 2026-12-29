# Spec Delta

## MODIFIED Requirements

### Requirement: The Replay Shows The Whole Board Once The Game Is Resolved

The system SHALL show every seat, once the game has been resolved to its end,
the whole board at every turn of the record - every unit of every player as
the observer sees them - because nothing a finished game shows can be used
against anyone. A seat SHALL also be able to read, for any turn, the board as
its own army knew it at that turn, so that a player can see what their
programs saw. A campaign fight of a hardcore save is the exception: its
opponent is met again, so what it shows can be used, and it SHALL be shown only
as `campaign-hardcore` describes.

#### Scenario: A seat replays a finished game

- **WHEN** a player reads turn 12 of a finished game's record
- **THEN** every unit on the board after turn 12 is shown, whichever player it belongs to

#### Scenario: What my army knew

- **WHEN** a player asks for turn 12 as their army knew it
- **THEN** they are shown their map as it stood when turn 12 was resolved: known squares, remembered enemies with their stamps, friends and flags, and nothing else

#### Scenario: A hardcore fight

- **WHEN** the player of a hardcore save reads a turn of a finished fight
- **THEN** only what their army knew after that turn is shown
