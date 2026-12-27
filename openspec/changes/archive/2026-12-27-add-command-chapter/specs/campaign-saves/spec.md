# Spec Delta

## MODIFIED Requirements

### Requirement: The Saves Can Be Told Apart

An account SHALL be able to read its three saves without changing which is being
played. For each it SHALL be told whether it is empty, whether it is being
played, the chapter and level it has reached, how many levels it has won, and
its stars out of those there are, for each chapter and in all.

#### Scenario: Reading the list

- **WHEN** a player whose save 1 has reached level 4 of Workshop reads the list while playing save 2
- **THEN** save 1 shows Workshop, level 4 and its stars, save 2 is marked as being played, and save 3 is shown as empty

#### Scenario: A finished game

- **WHEN** the last level of Command has been won in a save
- **THEN** the save says that Freeplay has been reached

#### Scenario: A save that cannot be read

- **WHEN** what is kept of one save is damaged
- **THEN** that save says so and can be cleared, and the others are listed and played as usual

### Requirement: Another Save Can Be Played

A player SHALL be able to play any of the saves that is not being played.
Choosing an empty one SHALL begin a new game in it. Either SHALL take the player
to the furthest level open in that save, or to the map once the last level of
Command is won.

#### Scenario: Beginning a second game

- **WHEN** a player chooses an empty save
- **THEN** the first level of Basics is shown, no other level is open and the army is empty

#### Scenario: Changing back

- **WHEN** a player chooses a save that has reached level 6 of Basics
- **THEN** level 6 of Basics is shown as that save left it

#### Scenario: A change not yet kept

- **WHEN** a player changes a formation and at once changes to another save
- **THEN** the change is kept in the save it was made in
