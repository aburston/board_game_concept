# Spec Delta

## ADDED Requirements

### Requirement: A Card Has Arrows That Move It

Every card in a type's list that can be changed SHALL show an up and a down arrow, each
of which moves it one place, without opening it and keeping it in sight. An arrow that
cannot move its card SHALL stay where it is, greyed out, and do nothing. Dragging and the
keyboard SHALL move cards as well.

#### Scenario: Moving a card up

- **WHEN** a player presses the up arrow of the third card
- **THEN** it is the second, the card that was second is the third, no card is opened, and the next fight tries them in that order

#### Scenario: The ends of the list

- **WHEN** a player looks at a list of three cards
- **THEN** each card has both arrows, and only the up arrow of the first and the down arrow of the third are greyed out

#### Scenario: An arrow that is greyed out

- **WHEN** a player presses the up arrow of the first card
- **THEN** the order is as it was and no card is opened

#### Scenario: Only one card

- **WHEN** a type has one card
- **THEN** it shows both arrows, both greyed out

#### Scenario: Onto another page

- **WHEN** a player presses the up arrow of the first card of the second page
- **THEN** the card is moved one place up and the page it is now on is shown

#### Scenario: On a phone

- **WHEN** a list holding the widest card there can be is shown in a window of 360 by 640
- **THEN** both arrows are on every card, nothing on a card is cut off and nothing on the screen scrolls

#### Scenario: Cards that cannot be changed

- **WHEN** a player studies a fight and reads the cards a unit fought with
- **THEN** they have no arrows

## MODIFIED Requirements

### Requirement: What Is Opened Takes The Workshop's Place

The hint, a level's new icons, a card being changed, a type's looks, the
choice of a sprite, the stock doctrines, the C and the machine code SHALL each
fill the workshop while open, one at a time, with a button that closes it.
Closing it SHALL show the workshop as it was. On a card being changed that button
SHALL say that the player is done, as each change is already kept, and SHALL have the
icon of something confirmed and not that of something closed.

#### Scenario: Changing a card

- **WHEN** a player presses a card
- **THEN** the workshop shows that card, its sentence, the icons to choose from and what can be done with it, and no other card

#### Scenario: Going back

- **WHEN** the player closes it
- **THEN** the page that card is on is shown again

#### Scenario: The hint on a phone

- **WHEN** a player on the board's side asks for the hint and then puts it away
- **THEN** the hint fills the workshop's side, and the board's side is shown again afterwards

#### Scenario: Done with a card

- **WHEN** a player opens a card, changes its number and looks at the button that leaves it
- **THEN** it says "DONE" with a tick, and pressing it shows the list with the card as it was changed

#### Scenario: What is only read

- **WHEN** a player opens the hint or the C
- **THEN** the button that puts it away says "CLOSE"

### Requirement: Some Buttons Are A Picture Alone

Only these buttons MAY show no words: a sprite, type or squad to choose by its
picture; a pair that makes what stands beside it smaller or larger; a pair of
arrows that moves what it stands on up or down a list; a number or
signal to choose; and, in a window less than 900 wide, the settings button. Each
SHALL be named to a reader.

#### Scenario: Setting a statistic

- **WHEN** a player looks at the buttons either side of a statistic's blocks
- **THEN** each shows a minus or a plus, and a reader is told which statistic it lowers or raises

#### Scenario: Settings on a wide screen

- **WHEN** a player looks at the settings button in a window of 1280 by 720
- **THEN** it shows the gear and the word "Settings"

#### Scenario: The arrows of a card

- **WHEN** a reader reaches the arrows of the second card
- **THEN** it is told that one moves rule 2 up and the other moves rule 2 down
