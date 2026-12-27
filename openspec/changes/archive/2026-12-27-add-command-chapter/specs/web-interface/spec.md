# Spec Delta

## MODIFIED Requirements

### Requirement: A Player Arrives In The Campaign

A player who signs in, or opens the interface at no particular address, SHALL
arrive where a save is chosen, and from there at the furthest level of Basics,
Workshop or Command open in the save they choose, or at the map
once the last of Command is won in it. The observer and
the administrator SHALL arrive in the lobby. An address that names a screen
SHALL open that screen. Where multiplayer is offered the campaign SHALL offer the
way to the lobby and the lobby the way to the campaign.

#### Scenario: A new player

- **WHEN** a player signs in for the first time and chooses a save
- **THEN** the first level of Basics is shown

#### Scenario: A returning player

- **WHEN** a player who has won three levels of Workshop in a save chooses it
- **THEN** the fourth is shown, whatever they have won of Basics

#### Scenario: A player who has won them all

- **WHEN** a player who has won the last level of Command in a save chooses it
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

#### Scenario: A player who had finished before Command

- **WHEN** a player chooses a save in which the last level of Workshop was won before there was Command
- **THEN** the first level of Command is shown

### Requirement: What Follows A Fight Is One Press

When a fight has been shown the interface SHALL offer one thing first: after a
win the next level, which after the last of Basics is the first of Workshop, after the last of
Workshop is the first of Command, or the map after the last of Command or any of
Freeplay, and otherwise to try again.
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

### Requirement: A Rule Is A Card Of Icons

A rule SHALL be drawn as a card holding the icon of its condition and the icon
of its action, with the number, signal, squad, order or place either has. Cards SHALL be added,
changed, taken out and put in order. Each part SHALL be chosen from a tray of
the icons the campaign has unlocked and no others. Nothing SHALL be typed as
code.

#### Scenario: Adding a card

- **WHEN** a player adds a card and chooses the icon for low energy and the icon for sleep
- **THEN** the card shows both, with a number for each that asks for one

#### Scenario: Only what is unlocked is offered

- **WHEN** a player opens the tray on the first level
- **THEN** it holds two conditions and two actions

#### Scenario: Putting cards in order

- **WHEN** a player drags the third card above the first, or moves it there from the keyboard
- **THEN** it is first, and is tried first in the next fight

#### Scenario: Moving a card to another page

- **WHEN** a player holds a dragged card over the button that turns the page
- **THEN** the page turns with the card still held, and it can be let go among the cards there

#### Scenario: Starting from a doctrine

- **WHEN** a player starts a type's cards from a stock doctrine that is unlocked
- **THEN** the cards are that doctrine's, and may be changed

#### Scenario: Giving an order

- **WHEN** a player adds an order, chooses the Lance's sprite, chooses `go to a square` and presses a square of the board
- **THEN** the card shows the Lance, the order and the square, and reads in words "order the Lances to go to" that square

#### Scenario: A squad that is not here

- **WHEN** a card names a type with no unit in this level's formation
- **THEN** the card says so by more than colour, and the level can still be fought
