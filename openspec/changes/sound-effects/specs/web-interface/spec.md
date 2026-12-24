# Spec Delta

## MODIFIED Requirements

### Requirement: A Fight Plays At Once At One Pace

Starting a fight SHALL show it on the level's own board from its first turn,
with nothing more to press, at one pace of two turns a second. While it is
shown for the first time nothing SHALL be offered but to skip to its end and,
in the level's heading, to turn the sound up, down or off, and
nothing of the army SHALL be able to be changed. A reader who asks for reduced
motion SHALL be shown the same turns at the same pace with units placed and
not slid.

#### Scenario: Starting a fight

- **WHEN** a player starts a fight
- **THEN** its first turn is shown on the same board and each next turn follows half a second later

#### Scenario: Skipping

- **WHEN** the player skips
- **THEN** the last turn worth showing is shown at once, with the result

#### Scenario: A slow connection

- **WHEN** the next turn has not arrived when it is due
- **THEN** the turn being shown stays until it does, and no turn is left out

#### Scenario: A formation that cannot be fought

- **WHEN** a formation breaks one of its level's limits or has no flag carrier
- **THEN** the interface says which and how to mend it, and starts no fight

#### Scenario: The sound during a fight

- **WHEN** a player turns the sound off while a fight is shown for the first time
- **THEN** the sound stops and the fight goes on at its pace
