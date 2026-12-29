# Spec Delta

## MODIFIED Requirements

### Requirement: The Saves Can Be Told Apart

An account SHALL be able to read its three saves without changing which is being
played. For each it SHALL be told whether it is empty, whether it is being
played, the chapter and level it has reached, how many levels it has won, and
its stars out of those there are, for each chapter and in all, and whether it is
hardcore.

#### Scenario: Reading the list

- **WHEN** a player whose save 1 has reached level 4 of Workshop reads the list while playing save 2
- **THEN** save 1 shows Workshop, level 4 and its stars, save 2 is marked as being played, and save 3 is shown as empty

#### Scenario: A finished game

- **WHEN** the last level of Command has been won in a save
- **THEN** the save says that Freeplay has been reached

#### Scenario: A save that cannot be read

- **WHEN** what is kept of one save is damaged
- **THEN** that save says so and can be cleared, and the others are listed and played as usual

#### Scenario: A hardcore save

- **WHEN** a player with one hardcore save reads the list
- **THEN** that save alone is marked as hardcore, in words and not by colour alone

### Requirement: A Save Is Chosen When The Game Is Opened

A player who opens the interface at no particular address, or signs in there,
SHALL be asked which save to play before anything of a campaign is shown. All
three SHALL be shown, each with the chapter and level it has reached and its
stars, or as empty, and the one last played SHALL be marked and have the keyboard. An empty save
SHALL offer to be begun as an ordinary game first and as a hardcore one beside it, with
a line saying what hardcore hides.

#### Scenario: A new player

- **WHEN** a player opens the game for the first time
- **THEN** three empty saves are shown, and one press on any of them begins a game in it

#### Scenario: A returning player

- **WHEN** a player who last played save 2 opens the game
- **THEN** all three saves are shown with how far each has got, and one press plays save 2 from the furthest level open in it

#### Scenario: Reloading a level

- **WHEN** the page is reloaded on a level
- **THEN** that level is shown, in the save being played, and no save is asked for

#### Scenario: Beginning a hardcore game

- **WHEN** a player chooses hardcore on an empty save
- **THEN** one press begins a hardcore game in it
