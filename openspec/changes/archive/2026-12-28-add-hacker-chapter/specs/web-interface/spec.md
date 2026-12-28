# Spec Delta

## MODIFIED Requirements

### Requirement: Nothing In The Campaign Scrolls

In a window at least 360 wide and 640 high, or at least 900 wide and 480
high, a level and the map of levels SHALL each fit the window, and neither the
page nor any part of it SHALL scroll in either direction, whatever is open and
however many types, cards or levels there are, save that the text of a program
and its costs SHALL scroll up and down together within the editor. In a smaller window, or where
enlarged text does not fit, the page SHALL scroll as a whole and nothing SHALL
be cut off.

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

#### Scenario: A long program on a level of Hacker

- **WHEN** a program of 200 lines is edited in a window of 1280 by 720 or of 360 by 640
- **THEN** its text scrolls within the editor with each line's cost beside it, and the page, the board and the fight button do not move

### Requirement: The Replay Shows What A Program Did

Where a unit's trace is shown for a turn, the replay SHALL show the unit's
program with what ran on that turn marked. In a campaign fight it SHALL show
the rule list, each rule reading not reached, passed over, tried and passed
on, acted on or halted here. In a multiplayer game, and on a level of Hacker, it
SHALL show the program's listing with the lines that ran marked. A mark SHALL be told by
more than colour.

#### Scenario: Why a campaign unit did what it did

- **WHEN** an account chooses one of its units on a turn of a kept fight
- **THEN** it reads the unit's rules, each saying what the turn did with it, beside the ticks and the order the trace already shows

#### Scenario: Choosing an opposing unit

- **WHEN** an account chooses an opposing unit on a turn of a kept fight
- **THEN** it reads the unit's type, attack, health, energy and square, and is told its program and how it thinks are not shown

#### Scenario: A C program in a multiplayer game

- **WHEN** a seat chooses one of its units on a turn of a resolved game
- **THEN** it reads the type's listing with the lines that ran on that turn marked

#### Scenario: A halt is shown where it happened

- **WHEN** a campaign unit's controller halted on the turn
- **THEN** the rule it halted in reads halted here

#### Scenario: Another seat's program

- **WHEN** a seat chooses a unit that is not its own
- **THEN** no program is shown, as no trace is

#### Scenario: A game recorded before lines were kept

- **WHEN** a seat chooses one of its units in a game resolved before lines were recorded
- **THEN** the listing is shown unmarked, saying the game was recorded before lines were kept

#### Scenario: Code on a level of Hacker

- **WHEN** an account chooses one of its units on a turn of a kept Hacker fight
- **THEN** it reads the C the unit ran, as it was written, with the lines that ran on that turn marked
