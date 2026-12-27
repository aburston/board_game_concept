# Spec Delta

## Purpose

An account's three saves: separate games of the campaign, each keeping how far
it has got and every star it has earned, one of them being played, and how a
player begins, changes between and clears them.

## ADDED Requirements

### Requirement: An Account Has Three Saves

Every account that may have a campaign SHALL have three saves, numbered 1 to 3,
each empty or holding one campaign. One SHALL always be the save being played,
and everything the campaign shows, changes and fights SHALL be that save's.

#### Scenario: A new account

- **WHEN** an account reads its campaign for the first time
- **THEN** save 1 is being played, at the first level of Basics, and saves 2 and 3 are empty

#### Scenario: A fourth

- **WHEN** a save numbered 4 is asked for
- **THEN** it is refused, and nothing is changed

### Requirement: Each Save Is A Whole Campaign

A save SHALL keep its own levels won, stars, best scores, counts of fights, army,
formations and kept fights. Nothing done in one save SHALL change, open or be
shown in another.

#### Scenario: Stars apart

- **WHEN** a player with three stars on a level in save 1 wins the same level with one star in save 2
- **THEN** save 1 has three stars for it and save 2 has one

#### Scenario: Coming back

- **WHEN** a player plays save 2 for a while and then plays save 1 again
- **THEN** save 1 has every level, star, type, formation and kept fight it had when it was left

#### Scenario: A level open in one save

- **WHEN** Workshop is open in save 1 and save 2 has just been begun
- **THEN** Workshop is not open in save 2

### Requirement: A Save Is Kept As It Is Played

A save SHALL hold everything done in it as soon as it is done, with nothing to
press to save. Which save is being played SHALL be kept with the account, and
SHALL be the same after the game or the server is started again.

#### Scenario: Closing the game

- **WHEN** a player wins a level in save 2 and closes the game straight after the result is shown
- **THEN** opening it again plays save 2, with that win and its stars

#### Scenario: Either backend

- **WHEN** the same requests about saves are made of a deployment on each backend
- **THEN** both give the same answers

### Requirement: The Saves Can Be Told Apart

An account SHALL be able to read its three saves without changing which is being
played. For each it SHALL be told whether it is empty, whether it is being
played, the chapter and level it has reached, how many levels it has won, and
its stars out of those there are, for each chapter and in all.

#### Scenario: Reading the list

- **WHEN** a player whose save 1 has reached level 4 of Workshop opens settings while playing save 2
- **THEN** save 1 shows Workshop, level 4 and its stars, save 2 is marked as being played, and save 3 is shown as empty

#### Scenario: A finished game

- **WHEN** the last level of Workshop has been won in a save
- **THEN** the save says that Freeplay has been reached

#### Scenario: A save that cannot be read

- **WHEN** what is kept of one save is damaged
- **THEN** that save says so and can be cleared, and the others are listed and played as usual

### Requirement: Another Save Can Be Played

A player SHALL be able to play any of the saves that is not being played.
Choosing an empty one SHALL begin a new game in it. Either SHALL take the player
to the furthest level open in that save, or to the map once its last step is
won.

#### Scenario: Beginning a second game

- **WHEN** a player chooses an empty save
- **THEN** the first level of Basics is shown, no other level is open and the army is empty

#### Scenario: Changing back

- **WHEN** a player chooses a save that has reached level 6 of Basics
- **THEN** level 6 of Basics is shown as that save left it

#### Scenario: A change not yet kept

- **WHEN** a player changes a formation and at once changes to another save
- **THEN** the change is kept in the save it was made in

### Requirement: A Save Can Be Cleared

A player SHALL be able to clear any save that holds a game. Everything it held
SHALL be gone and SHALL NOT be able to be read again. Clearing the save being
played SHALL begin it again at the first level of Basics and show that level;
clearing another SHALL leave it empty and the player where they are.

#### Scenario: Starting again

- **WHEN** a player who has reached Freeplay clears the save they are playing
- **THEN** the first level of Basics is shown, every other level is locked, and there are no stars, types or kept fights

#### Scenario: Clearing another save

- **WHEN** a player playing save 1 clears save 3
- **THEN** save 3 is empty and save 1 is still being played, unchanged

#### Scenario: What is not cleared

- **WHEN** a player clears all three saves, one after another
- **THEN** the volume, the account and its multiplayer games are as they were

#### Scenario: What a new game shows for the first time

- **WHEN** a player clears a save and plays it until a level unlocks new cards
- **THEN** the cards are shown as new, as they were the first time

#### Scenario: Interrupted

- **WHEN** the server stops while a save is being cleared
- **THEN** once it is started again the save is either as it was or cleared, and never part of each

### Requirement: Clearing Is Asked Twice

The interface SHALL clear a save only after a second press, on a question that
names the save, says what will be lost and says that it cannot be undone. The
answer that keeps it SHALL be the one the keyboard is on.

#### Scenario: The question

- **WHEN** a player presses clear on save 1, which has reached level 4 of Workshop with 25 stars
- **THEN** they are asked whether to clear save 1 and told that level 4 of Workshop and 25 stars will be lost for good
- **AND** nothing has been cleared yet

#### Scenario: Thinking better of it

- **WHEN** the player answers that they will keep it, or closes settings
- **THEN** nothing is cleared

### Requirement: What Is Meant For One Save Is Not Done To Another

A request SHALL be able to say which game it is meant for. Where that game is no
longer the one being played, or has been cleared, the request SHALL be refused
and SHALL change nothing. A request that does not say SHALL be meant for the save
being played. The interface SHALL always say.

#### Scenario: Two tabs

- **WHEN** a player changes to save 2 in one tab and then places a unit in another tab that still shows save 1
- **THEN** no save is changed, and the second tab says that another save is being played and shows it

#### Scenario: Cleared in another tab

- **WHEN** a save is cleared in one tab and a fight is asked for in another that still shows the game as it was
- **THEN** it is refused, and the new game is unchanged

#### Scenario: A client that knows nothing of saves

- **WHEN** a client written before there were saves reads the campaign and fights a level
- **THEN** it is answered as before, for the save being played

### Requirement: A Campaign From Before There Were Saves Is Save One

An account's campaign kept from before there were saves SHALL be its save 1, and
the one being played, with everything it had.

#### Scenario: Updating the game

- **WHEN** a player who has won all of Basics updates the server or the app and opens the game
- **THEN** they are where they were, and settings shows that game as save 1 and two empty saves
