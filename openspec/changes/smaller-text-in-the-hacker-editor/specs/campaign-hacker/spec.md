# Spec Delta

## ADDED Requirements

### Requirement: The Text Of The Editor Can Be Made Smaller

A type of a level of Hacker SHALL have a button that makes the text of its editor
smaller and one that makes it larger, through four sizes. The largest SHALL be the
size it has where none was chosen, and the smallest SHALL show at least twice as
many lines of it, each with room for at least twice as many characters. What stands
beside a line SHALL change size with it and stay beside it. Each button SHALL say so
where there is no size further its way.

#### Scenario: As small as it goes

- **WHEN** a player presses the smaller button until it goes no further, in a window of 360 by 640
- **THEN** at least 24 lines are in view, each with room for at least 52 characters, and nothing but the program scrolls

#### Scenario: A player who presses neither

- **WHEN** a player who has never chosen a size opens a level of Hacker
- **THEN** the text is the size it was before there was a choice

#### Scenario: Beside the lines

- **WHEN** a program with a long line that wraps and a refused line is shown at the smallest size
- **THEN** each line's number and cost stand at its first row, and the refused line is marked

#### Scenario: From the keyboard and to a reader

- **WHEN** the smaller button is pressed from the keyboard
- **THEN** the text is smaller, the keyboard is still on the button, and a reader is told which size of the four it now is

### Requirement: A Change Of Size Disturbs Nothing Written

Changing the size SHALL leave the program, the caret and what was selected as they
were, SHALL keep in view the line that was at the top, and SHALL lose nothing that
was typed and not yet kept.

#### Scenario: In the middle of a program

- **WHEN** a player has just typed in a program scrolled half way down and presses the smaller button
- **THEN** the line that was at the top is still in view, what was typed is kept, and typing goes on from where the caret was

### Requirement: The Size Of The Editor's Text Is Remembered

The size chosen SHALL be used for every program on every level of Hacker, and SHALL
be remembered by the browser. Where the browser keeps nothing it SHALL hold for as
long as the page is open.

#### Scenario: Another level, another day

- **WHEN** a player chooses the smallest size, reloads the page and opens another level of Hacker
- **THEN** its program is shown at the smallest size

#### Scenario: Something unreadable was kept

- **WHEN** what the browser has kept is not one of the sizes
- **THEN** the text is the size it has where none was chosen
