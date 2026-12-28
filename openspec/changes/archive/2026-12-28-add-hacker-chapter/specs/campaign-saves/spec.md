# Spec Delta

## MODIFIED Requirements

### Requirement: Another Save Can Be Played

A player SHALL be able to play any of the saves that is not being played.
Choosing an empty one SHALL begin a new game in it. Either SHALL take the player
to the furthest level open in that save, or to the map once the last level of
Command is won.

#### Scenario: Beginning a second game

- **WHEN** a player chooses an empty save
- **THEN** the first level of Basics is shown, no other level but the first of Hacker is open and the army is empty

#### Scenario: Changing back

- **WHEN** a player chooses a save that has reached level 6 of Basics
- **THEN** level 6 of Basics is shown as that save left it

#### Scenario: A change not yet kept

- **WHEN** a player changes a formation and at once changes to another save
- **THEN** the change is kept in the save it was made in

### Requirement: A Save Can Be Cleared

A player SHALL be able to clear any save that holds a game. Everything it held
SHALL be gone and SHALL NOT be able to be read again, and no other save SHALL be
changed. Clearing the save being played from settings SHALL show the first level
of Basics, begun again; clearing one where a save is chosen SHALL leave it empty
and the player where they are.

#### Scenario: Starting again

- **WHEN** a player who has reached Freeplay clears the save they are playing from settings
- **THEN** the first level of Basics is shown, every other level but the first of Hacker is locked, and there are no stars, types, programs or kept fights

#### Scenario: Clearing another save

- **WHEN** a player who last played save 1 clears save 3 where a save is chosen
- **THEN** save 3 is shown as empty and save 1 is unchanged and still the one last played

#### Scenario: What is not cleared

- **WHEN** a player clears all three saves, one after another
- **THEN** the volume, the account and its multiplayer games are as they were

#### Scenario: What a new game shows for the first time

- **WHEN** a player clears a save and plays it until a level unlocks new cards
- **THEN** the cards are shown as new, as they were the first time

#### Scenario: Interrupted

- **WHEN** the server stops while a save is being cleared
- **THEN** once it is started again the save is either as it was or cleared, and never part of each
