# Spec Delta

## ADDED Requirements

### Requirement: The Map Is Read By Chapter

The map SHALL show one chapter at a time, under its name, with a way to each of
the others. It SHALL open on the chapter the player has got to. A chapter that
is not open SHALL be shown with its levels locked and SHALL say what opens it.

#### Scenario: A new player's map

- **WHEN** a new player opens the map
- **THEN** Basics is shown with its first level offered and seven locked
- **AND** turning to Workshop shows eight locked levels and says that winning Basics opens them

#### Scenario: From the keyboard

- **WHEN** a player turns from one chapter to another with the keyboard
- **THEN** a reader is told the chapter now shown, and the keyboard is on the way to it

### Requirement: A Level With Given Units Shows Them To Be Read

On a level of Basics the workshop SHALL show the given types, one at a time,
with their statistics and cards as they are read in a fight that is studied. It
SHALL offer no way to change, add, name or remove a type. A card SHALL be read
out in words as any card is.

#### Scenario: Reading a card

- **WHEN** a player on the third level of Basics points at a given unit's first card
- **THEN** its sentence is shown, and nothing offers to change it

#### Scenario: Nothing to design

- **WHEN** a level of Basics is open
- **THEN** no statistic can be pressed and no tray of icons or sprites is offered

### Requirement: Given Units Are Arranged On The Board

Units of a Basics level SHALL be moved and given the flag as any are. Where the
level gives an exact set the interface SHALL offer neither to add a unit nor to
take one back, and SHALL show no budget. Where it gives a roster it SHALL offer
both, with the budget in blocks.

#### Scenario: An exact set

- **WHEN** a player presses an empty square on the second level with no unit chosen
- **THEN** no unit is added

#### Scenario: A roster

- **WHEN** a player chooses a type on the fifth level and presses a free square of their half
- **THEN** a unit of it stands there and the budget is less by its cost

## MODIFIED Requirements

### Requirement: The Lobby Offers The Campaign

The lobby SHALL offer the campaign to every account that may hold a seat,
beside the games and not in place of them, saying which chapter and level the
account has got to. It SHALL NOT offer it to the observer. The campaign SHALL
have an address of its own, so that it can be returned to directly.

#### Scenario: A player's lobby

- **WHEN** a registered account opens the lobby
- **THEN** the campaign is offered with the chapter and level the account has reached, and the games are listed as before

#### Scenario: The observer's lobby

- **WHEN** the observer opens the lobby
- **THEN** no campaign is offered

#### Scenario: Returning by address

- **WHEN** the campaign's address is opened again
- **THEN** the campaign is shown as it was left

### Requirement: A Player Arrives In The Campaign

A player who signs in, or opens the interface at no particular address, SHALL
arrive at the furthest level of Basics or Workshop open to them, or at the map
once the last of Workshop is won. The observer and
the administrator SHALL arrive in the lobby. An address that names a screen
SHALL open that screen. The campaign SHALL offer the way to the lobby and the
lobby the way to the campaign.

#### Scenario: A new player

- **WHEN** a player signs in for the first time
- **THEN** the first level of Basics is shown

#### Scenario: A returning player

- **WHEN** a player who has won three levels of Workshop signs in
- **THEN** the fourth is shown, whatever they have won of Basics

#### Scenario: A player who has won them all

- **WHEN** a player who has won the last level of Workshop signs in
- **THEN** the map is shown, at Freeplay

#### Scenario: The administrator and the observer

- **WHEN** either signs in
- **THEN** the lobby is shown

#### Scenario: An address that names a game

- **WHEN** a player signs in at the address of a seat they hold
- **THEN** that seat is shown and not the campaign

#### Scenario: Going to the lobby

- **WHEN** a player chooses multiplayer from the campaign
- **THEN** the lobby is shown and stays shown when the page is reloaded

### Requirement: The Campaign Is A Map Of Levels

The interface SHALL call a step of the campaign a level, and SHALL show the
levels of each chapter in order on one map, each with its number, its name and the stars it
has, or a lock where it is not open. A locked level SHALL say which level opens
it and offer nothing to do. A level SHALL be drawn with as many stars as it has
targets, and a level of Freeplay with none. Where the map does not fit the window a button at
the bottom SHALL turn to the rest of it.

#### Scenario: Reading the map

- **WHEN** a player who has won two levels of a chapter opens the map
- **THEN** two levels show their stars, the third is offered to be played and the rest are locked

#### Scenario: A locked level by its address

- **WHEN** the address of a level that is not open is opened
- **THEN** the interface says which level must be won first and offers no fight

#### Scenario: Stars are told by more than colour

- **WHEN** a level has two of its three stars
- **THEN** the two are drawn whole and the third in outline, and a reader is told two of three

#### Scenario: A map of more than one page

- **WHEN** a player whose furthest level is on the map's second page opens the map
- **THEN** the second page is shown, and a button at the bottom turns to the other

### Requirement: What Follows A Fight Is One Press

When a fight has been shown the interface SHALL offer one thing first: after a
win the next level, which after the last of Basics is the first of Workshop, or
the map after the last of Workshop or any of Freeplay, and otherwise to try again.
Trying again SHALL return to the workshop with the army, the formation and the
type shown as they were left. Fighting again and studying the fight SHALL be
offered beside it.

#### Scenario: After a win

- **WHEN** a player has won level two and presses the first thing offered
- **THEN** level three is shown

#### Scenario: After a loss

- **WHEN** a player has lost and presses the first thing offered
- **THEN** the level is shown ready to be changed, with everything as it was before the fight

#### Scenario: Room for a new type

- **WHEN** a win makes room for another type
- **THEN** the level it opens shows that a type may be added

#### Scenario: The end of Basics

- **WHEN** a player has won the last level of Basics for the first time and presses the first thing offered
- **THEN** the first level of Workshop is shown, where they are offered a sprite to begin a type with

### Requirement: A Level Says Only What It Asks

An open level SHALL show the one line saying what it asks and the points it
gives. The longer statement of what it teaches and its targets SHALL be
shown when the player asks for a hint, and not before. The first time a level
is opened it SHALL show the icons it unlocks, each with its words, until the
player puts them away.

#### Scenario: Opening a level

- **WHEN** a player opens a level
- **THEN** its one line is shown and its longer lesson is not

#### Scenario: Asking for the hint

- **WHEN** the player asks for the hint
- **THEN** the lesson and the targets it has, for points, turns and thinking, are shown, and can be put away

#### Scenario: New icons

- **WHEN** a player opens for the first time a level that unlocks three entries
- **THEN** three icons are shown with the words of each
- **AND** they are not shown again the next time the level is opened in that browser
