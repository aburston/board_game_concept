# campaign-hacker Specification

## Purpose

The chapter of the campaign played in code: the steps of Workshop again, fought
with C the player writes, with types, programs and stars of its own.

## Requirements

### Requirement: Hacker Is The Steps Again In Code

Each of the eight levels of Hacker SHALL have the opponent, the budget and the
number of types of the Workshop step of its number. A level SHALL be briefed as
its step is, with an ask and a hint about its code, and SHALL say nothing of
unlocked cards.

#### Scenario: The same fight

- **WHEN** a level of Hacker is fought with the types, the formation and the C that its Workshop step was fought with
- **THEN** the fight goes as the step's did, turn for turn

#### Scenario: Two levels of one number

- **WHEN** an account wins the third level of Hacker
- **THEN** the third step of Workshop is neither won nor opened by it, and its stars and bests are as they were

### Requirement: Hacker Stands Apart From The Other Chapters

Winning a level of Hacker SHALL open the next level of Hacker and nothing else,
and no level of another chapter SHALL open one of Hacker. Where a player is sent
on opening a save SHALL NOT depend on Hacker.

#### Scenario: A level not yet open

- **WHEN** an account that has won one level of Hacker asks to fight the third
- **THEN** it is refused, saying that level 2 of Hacker must be won first

#### Scenario: Winning Workshop

- **WHEN** an account that has won nothing in Hacker wins the last step of Workshop
- **THEN** only the first level of Hacker is open

#### Scenario: After the last level

- **WHEN** the eighth level of Hacker is won
- **THEN** what follows it is the map, at Hacker

### Requirement: The Whole Language May Be Used

A program on any level of Hacker SHALL be able to use everything
`program-language` accepts, whatever the campaign has unlocked, and SHALL be
refused only for what that language refuses.

#### Scenario: The radio on the first level

- **WHEN** a new account writes a program that calls `say` on the first level of Hacker
- **THEN** it is accepted

### Requirement: A Level Of Hacker Keeps Its Own Types

Each level of Hacker SHALL keep its own types, each with a name, a symbol, a
sprite, its four statistics and a C program, and its own formation. A change
made on one level SHALL change no other level, and SHALL NOT change the army of
Workshop. A type's statistics and looks SHALL be held to what `campaign-army`
holds them to.

#### Scenario: Editing a later level

- **WHEN** an account wins the second level, edits the same type on the third, and fights the second again unchanged
- **THEN** the second level's fight goes as the win did, turn for turn

#### Scenario: One type too many

- **WHEN** a level that allows two types holds two and a third is added
- **THEN** it is refused, saying how many the level allows

### Requirement: A Level Begins With Something That Runs

A level of Hacker opened for the first time SHALL be given copies of the types
the level before it holds, and the first level SHALL be given one type whose
short program runs and is explained in its comments. A formation SHALL be
proposed as Workshop proposes one.

#### Scenario: The first level

- **WHEN** a new account opens the first level of Hacker
- **THEN** it reads one type with a program that compiles, and may fight at once

#### Scenario: Carrying on

- **WHEN** an account opens the third level for the first time
- **THEN** its types are those of the second level as they then are, and later changes to either do not reach the other

### Requirement: A Type May Be Brought In From Workshop

An account SHALL be able to bring a type of its Workshop army into a level of
Hacker, if the level has room. It SHALL arrive with its statistics and looks and
with the C its cards became as its program. It SHALL be a copy: neither SHALL
follow the other afterwards.

#### Scenario: Bringing in a type

- **WHEN** an account brings in a Workshop type with three cards
- **THEN** the level holds a type of that design whose program is the C those cards became, each card a comment beside its lines

#### Scenario: The cards change later

- **WHEN** the Workshop type's cards are changed afterwards
- **THEN** the program on the Hacker level is as it was

#### Scenario: No army yet

- **WHEN** Workshop is not open
- **THEN** nothing is offered to be brought in

### Requirement: What Is Typed Is Kept Whether Or Not It Compiles

The text of a program SHALL be kept as it is typed, with nothing to press to
save it, though the compiler refuses it. A text of more than 65,536 characters
SHALL be refused and the kept text left as it was.

#### Scenario: Leaving half way through

- **WHEN** a player leaves a level with a line half written and comes back
- **THEN** the text is as they left it, with the line marked

#### Scenario: Far too long

- **WHEN** a text of 70,000 characters is sent
- **THEN** it is refused, saying how long a program may be

### Requirement: Only Programs That Compile Are Fought

A fight on a level of Hacker SHALL be refused, with nothing fought or counted,
while a type in its formation has a program the compiler refuses. The refusal
SHALL name the type, the line and what is wrong.

#### Scenario: A broken program in the formation

- **WHEN** a fight is asked for and line 4 of the Runner's program lacks a semicolon
- **THEN** it is refused, naming the Runner and line 4, and the count of fights is unchanged

#### Scenario: A broken program not in the formation

- **WHEN** a type whose program does not compile has no unit in the formation
- **THEN** the level is fought

### Requirement: The Editor Shows What A Program Costs

The editor SHALL show beside each line the ticks it costs, and the total of a
straight run against the most the type's compute can think in a turn. A refused
line SHALL be marked where it stands with the compiler's message, by more than
colour. The table of what each operation and function costs, and the machine code
the program compiled to, SHALL each be shown on request, neither editable.

#### Scenario: Writing a line

- **WHEN** a player stops typing
- **THEN** each line's cost is shown for the text as it now stands

#### Scenario: A line that is refused

- **WHEN** a line uses a name that is not declared
- **THEN** that line is marked and the compiler's message is shown with it

### Requirement: Code Can Be Written By Keyboard And By Touch

Everything on a level of Hacker SHALL be reachable by the keyboard alone and by
touch alone. The keyboard SHALL be able to leave the editor, and a key typed in
it SHALL be text and SHALL NOT work anything else on the level.

#### Scenario: Leaving the editor

- **WHEN** a player presses `Tab` in the editor
- **THEN** the keyboard moves on to the next control

#### Scenario: A phone's keyboard

- **WHEN** the editor is opened on a phone and its keyboard appears
- **THEN** the line being written stays in view, and closing the keyboard shows the fight button again

### Requirement: A Level Of Hacker Has Three Stars Of Its Own

Each level of Hacker SHALL publish targets for points, turns and ticks and earn
its stars from its own bests, as a step does. Its targets for points and turns
SHALL be its step's. Its target for ticks SHALL be less than half its step's.

#### Scenario: Cards brought in unchanged

- **WHEN** a level is won within all three of its step's targets using a program its cards became, thinking more ticks than the level's own target
- **THEN** the stars for points and turns are earned and the one for ticks is not

### Requirement: Every Level Of Hacker Is Proven Winnable

Each level of Hacker SHALL ship with a solution written in C, within the level's
budget and number of types, that wins within all three of its targets. The
system's own tests SHALL prove it. A solution SHALL NOT be shown to a player.

#### Scenario: A solution wins

- **WHEN** a level is fought with its shipped solution
- **THEN** it is won, and earns three stars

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
