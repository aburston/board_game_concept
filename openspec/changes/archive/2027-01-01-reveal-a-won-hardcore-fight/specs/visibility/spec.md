# Spec Delta

## ADDED Requirements

### Requirement: A Hardcore Fight Of A Won Level Is Shown Whole On Request

A campaign fight of a hardcore save SHALL stop being an exception to the whole board
once its level has been won: its player SHALL then be shown, where they ask for it,
every unit on the board at every turn, as the seat of a finished game is. Until the
level is won, and wherever the whole board is not asked for, the fight SHALL be shown
as the player's army knew it.

#### Scenario: A level that is won

- **WHEN** the player of a hardcore save asks for the whole board of a turn of a fight of a level they have won
- **THEN** every unit on the board after that turn is shown, whichever side it belongs to

#### Scenario: A level that is not

- **WHEN** the player of a hardcore save asks for the whole board of a turn of a fight of a level they have not won
- **THEN** only what their army knew after that turn is shown

#### Scenario: Not asked for

- **WHEN** the player of a hardcore save reads a turn of a fight of a level they have won, and asks for nothing more
- **THEN** only what their army knew after that turn is shown
