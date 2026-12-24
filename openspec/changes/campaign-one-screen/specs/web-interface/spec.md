# Spec Delta

## ADDED Requirements

### Requirement: Nothing In The Campaign Scrolls

In a window at least 360 wide and 640 high, or at least 900 wide and 480
high, a level and the map of levels SHALL each fit the window, and neither the
page nor any part of it SHALL scroll in either direction, whatever is open and however many types, cards or
levels there are. In a smaller window, or where enlarged text does not fit,
the page SHALL scroll as a whole and nothing SHALL be cut off.

#### Scenario: A full army on a phone

- **WHEN** a level with eight types, the chosen one with sixteen cards, is opened in a window of 360 by 640
- **THEN** nothing on the screen scrolls, and every type, statistic and card can be reached with buttons

#### Scenario: A low laptop window

- **WHEN** a level is opened in a window of 1366 by 600
- **THEN** nothing on the screen scrolls

#### Scenario: Something is opened on a desktop

- **WHEN** the hint, a card, or the C of a type is opened in a window of 1280 by 720
- **THEN** nothing on the screen scrolls

#### Scenario: Long lines

- **WHEN** a line of the C or of the machine code is wider than the workshop
- **THEN** it is carried on to the next line, and nothing scrolls sideways

#### Scenario: A window too small

- **WHEN** a level is opened in a window of 640 by 360
- **THEN** the page scrolls as a whole, and everything on it can be reached

### Requirement: A Narrow Level Has Two Sides

In a window less than 900 wide a level SHALL show either the board or the
workshop, and a button at the bottom of the screen SHALL flip it from one to
the other and say which it leads to. The button and the one that starts the
fight SHALL be in the same place on both sides. In a wider window both SHALL be
shown and no such button.

#### Scenario: Flipping

- **WHEN** a player on the board's side presses the button at the bottom
- **THEN** the workshop fills the screen in the board's place, and the same button now leads to the board

#### Scenario: Everything is as it was left

- **WHEN** a player opens the second page of a type's cards, flips to the board and flips back
- **THEN** the same page of the same type is shown

#### Scenario: Fighting from either side

- **WHEN** a player on the workshop's side reads the button that starts the fight
- **THEN** it is where it was on the board's side, and where the formation cannot be fought the reason is on the screen

#### Scenario: The window is widened

- **WHEN** a window showing the workshop's side is widened to 1280
- **THEN** the board and the workshop are both shown, with the same type

### Requirement: A Press Flips To What It Asks For

In a narrow window the screen SHALL flip by itself where what was pressed is
answered on the other side, and SHALL NOT flip otherwise.

#### Scenario: Reading an enemy

- **WHEN** a player presses an opposing unit on the board
- **THEN** the workshop's side is shown with what may be read of it

#### Scenario: Moving a unit

- **WHEN** a player picks up one of their own units
- **THEN** the board stays, so that a square can be chosen

#### Scenario: Starting a fight

- **WHEN** a player on the workshop's side starts the fight
- **THEN** the board is shown and the fight plays on it

#### Scenario: Trying again

- **WHEN** a fight that was started from the workshop's side has been shown and the player tries again
- **THEN** the workshop's side is shown, with the type and page it was left at

#### Scenario: Studying a unit

- **WHEN** a player studying a fight presses one of their units
- **THEN** its cards and what the turn did with them are shown, and the turn can be stepped from there

### Requirement: What Does Not Fit Is On Another Page

Where the workshop holds more than its space shows, the rest SHALL be on
further pages, and a button at its bottom SHALL turn to the next and from the
last to the first, saying which page of how many is shown. There SHALL be no
such button where there is one page. A page SHALL hold as much as fits, and
nothing SHALL be divided between two.

#### Scenario: More cards than fit

- **WHEN** a type with sixteen cards is shown on a phone
- **THEN** its statistics and first cards are on the first page, and the rest follow in order on the next

#### Scenario: One page

- **WHEN** everything of a type fits
- **THEN** no button for turning a page is shown

#### Scenario: The page follows what was done

- **WHEN** a player adds a card and it is on a further page
- **THEN** that page is the one shown once the card has been made

#### Scenario: The window changes

- **WHEN** the window is made higher or lower
- **THEN** the pages are divided again and the thing that was being worked on is still in sight

### Requirement: What Is Opened Takes The Workshop's Place

The hint, a level's new icons, a card being changed, a type's looks, the
choice of a sprite, the stock doctrines, the C and the machine code SHALL each
fill the workshop while open, one at a time, with a button that closes it.
Closing it SHALL show the workshop as it was.

#### Scenario: Changing a card

- **WHEN** a player presses a card
- **THEN** the workshop shows that card, its sentence, the icons to choose from and what can be done with it, and no other card

#### Scenario: Going back

- **WHEN** the player closes it
- **THEN** the page that card is on is shown again

#### Scenario: The hint on a phone

- **WHEN** a player on the board's side asks for the hint and then puts it away
- **THEN** the hint fills the workshop's side, and the board's side is shown again afterwards

### Requirement: The Board's Side Can Be Played From

In a narrow window the board's side SHALL show the army's types to choose
which is placed, and SHALL offer the hint, a kept fight to study, and the
formation to be reset. All of it SHALL fit beneath the board.

#### Scenario: Placing another type

- **WHEN** a player chooses a type beneath the board and presses an empty square of their half
- **THEN** a unit of that type is placed there without leaving the board

## MODIFIED Requirements

### Requirement: A Level Is Played On One Screen

An open level SHALL be one screen holding the board, a workshop for the
player's types, and the button that starts the fight. In a window at least 900
wide all three SHALL be in view together. In a narrower one the button SHALL
always be in view, with the board or the workshop. The board SHALL keep its
place and size while the level is prepared, fought and studied.

#### Scenario: On a desktop

- **WHEN** a level with five types is opened in a window of 1280 by 800
- **THEN** the whole board, the chosen type's statistics and the fight button are visible without scrolling

#### Scenario: On a phone

- **WHEN** the last of a type's rules is reached in a window of 360 by 740
- **THEN** the fight button is still visible, and one press shows the whole board

#### Scenario: The board does not move

- **WHEN** a fight is started, ends and is studied
- **THEN** the board is where it was, and as large, throughout

### Requirement: The Campaign Is A Map Of Levels

The interface SHALL call a step of the campaign a level, and SHALL show the
levels in order on one map, each with its number, its name and the stars it
has, or a lock where it is not open. A locked level SHALL say which level opens
it and offer nothing to do. Once the last is won the doctrines SHALL be shown
after them, with no stars. Where the map does not fit the window a button at
the bottom SHALL turn to the rest of it.

#### Scenario: Reading the map

- **WHEN** a player who has won two levels opens the map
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

### Requirement: A Rule Is A Card Of Icons

A rule SHALL be drawn as a card holding the icon of its condition and the icon
of its action, with the number or signal either has. Cards SHALL be added,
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

### Requirement: The Campaign Can Be Played From The Keyboard

Everything the campaign offers by pointing SHALL be reachable from the
keyboard alone: choosing a level, adding a type and setting its statistics,
building and reordering its cards, arranging a formation, reading an enemy,
fighting, skipping, and studying a fight. The keyboard SHALL stay where it was
when a change redraws the screen, and SHALL be on the first thing offered when
a fight has been shown. It SHALL NOT come to anything on a side or a page that
is not shown.

#### Scenario: A step from the keyboard

- **WHEN** a player uses only the keyboard
- **THEN** they can add a type, set its statistics, build its cards, change their order, place its units, choose the flag carrier, fight the level and step through the fight afterwards

#### Scenario: Going round again

- **WHEN** a fight ends while the player uses only the keyboard
- **THEN** one press tries again or goes on, without moving to it first

#### Scenario: Flipping and turning from the keyboard

- **WHEN** a player in a narrow window flips the screen or turns a page from the keyboard
- **THEN** the keyboard stays on the button that was pressed, and a reader is told what is now shown

#### Scenario: A card moved past the end of its page

- **WHEN** a player moves the last card of a page down from the keyboard
- **THEN** the next page is shown with the card on it, and the keyboard is still on that card
