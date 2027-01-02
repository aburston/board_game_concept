## MODIFIED Requirements

### Requirement: A Card Has Arrows That Move It

Every card in a type's list that can be changed SHALL show an up and a down
arrow at its right-hand end, each of which moves it one place, without opening it
and keeping it in sight. An arrow that cannot move its card SHALL stay where it is,
greyed out, and do nothing. Dragging and the keyboard SHALL move cards as well.

#### Scenario: Where the arrows are

- **WHEN** a player looks at a list in which one card has its cost shown, one a warning and one neither
- **THEN** the arrows are the last thing at the right of every card, one above the other and in line from card to card, with the cost and the warning to their left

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
