# web-interface Delta

## ADDED Requirements

### Requirement: A Player Arrives In The Campaign

A player who signs in, or opens the interface at no particular address, SHALL
arrive at the furthest level of the campaign open to them. The observer and
the administrator SHALL arrive in the lobby. An address that names a screen
SHALL open that screen. The campaign SHALL offer the way to the lobby and the
lobby the way to the campaign.

#### Scenario: A new player

- **WHEN** a player signs in for the first time
- **THEN** the first level is shown

#### Scenario: A returning player

- **WHEN** a player who has won three levels signs in
- **THEN** the fourth is shown

#### Scenario: A player who has won them all

- **WHEN** a player who has won the last level signs in
- **THEN** the map is shown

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
levels in order on one map, each with its number, its name and the stars it
has, or a lock where it is not open. A locked level SHALL say which level opens
it and offer nothing to do. Once the last is won the doctrines SHALL be shown
after them, with no stars.

#### Scenario: Reading the map

- **WHEN** a player who has won two levels opens the map
- **THEN** two levels show their stars, the third is offered to be played and the rest are locked

#### Scenario: A locked level by its address

- **WHEN** the address of a level that is not open is opened
- **THEN** the interface says which level must be won first and offers no fight

#### Scenario: Stars are told by more than colour

- **WHEN** a level has two of its three stars
- **THEN** the two are drawn whole and the third in outline, and a reader is told two of three

### Requirement: A Level Is Played On One Screen

An open level SHALL be one screen holding the board, a workshop for the
player's types, and the button that starts the fight. In a window 1280 wide
and 800 high all three SHALL be in view without scrolling. In one 360 wide the
board and the button SHALL stay in view while the workshop scrolls, and the
page SHALL not scroll sideways. The board SHALL keep its place and size while
the level is prepared, fought and studied.

#### Scenario: On a desktop

- **WHEN** a level with five types is opened in a window of 1280 by 800
- **THEN** the whole board, the chosen type's statistics and the fight button are visible without scrolling

#### Scenario: On a phone

- **WHEN** the last of a type's rules is reached in a window of 360 by 740
- **THEN** the whole board and the fight button are still visible

#### Scenario: The board does not move

- **WHEN** a fight is started, ends and is studied
- **THEN** the board is where it was, and as large, throughout

### Requirement: The Campaign's Old Addresses Still Lead Somewhere

An address of the campaign's earlier screens SHALL open what took their
place: a step's and a kept fight's SHALL open that level, and the army's the
level the player would arrive at.

#### Scenario: A kept fight's old address

- **WHEN** the earlier address of the latest fight of step three is opened
- **THEN** level three is shown

#### Scenario: The army's old address

- **WHEN** the earlier address of the army is opened
- **THEN** the furthest level open to the player is shown

### Requirement: A Level Says Only What It Asks

An open level SHALL show the one line saying what it asks and the points it
gives. The longer statement of what it teaches and its three targets SHALL be
shown when the player asks for a hint, and not before. The first time a level
is opened it SHALL show the icons it unlocks, each with its words, until the
player puts them away.

#### Scenario: Opening a level

- **WHEN** a player opens a level
- **THEN** its one line is shown and its longer lesson is not

#### Scenario: Asking for the hint

- **WHEN** the player asks for the hint
- **THEN** the lesson and the targets for points, turns and thinking are shown, and can be put away

#### Scenario: New icons

- **WHEN** a player opens for the first time a level that unlocks three entries
- **THEN** three icons are shown with the words of each
- **AND** they are not shown again the next time the level is opened in that browser

### Requirement: The Opponent Is Read Off The Board

An open level SHALL draw the opponent's units where they will stand, with
their flag, and no table of them. Choosing one SHALL show its type's name,
sprite, attack, health and energy in the workshop's place, as blocks with
their figures, and SHALL say that how it thinks is not shown.

#### Scenario: Choosing an enemy

- **WHEN** a player chooses an opposing unit
- **THEN** its attack, health and energy are shown as blocks and figures, and no compute and no rule

#### Scenario: Going back to work

- **WHEN** the player then chooses one of their own units
- **THEN** the workshop shows that unit's type

### Requirement: The Workshop Shows One Type At A Time

The workshop SHALL show one type of the army: its sprite, name, statistics and
rules, with every type's sprite to change between them. Choosing one of the
player's units on the board SHALL show its type. A type SHALL be able to be
renamed, given another sprite or symbol, and removed, the removal only once
confirmed.

#### Scenario: Changing between types

- **WHEN** a player with two types chooses the other's sprite
- **THEN** the workshop shows the other's statistics and rules

#### Scenario: Removing a type is confirmed

- **WHEN** a player asks to remove a type that formations use
- **THEN** they are told its units will leave those formations, and it is removed only once they confirm

### Requirement: A Type Begins With A Sprite

Where the army has room the workshop SHALL offer to add a type, by choosing a
sprite and nothing else. The type SHALL then be in the army with a name, a
symbol and lawful statistics, and with no rules. Where the army is full it
SHALL say which level makes room and offer no type to add.

#### Scenario: The first type

- **WHEN** a player whose army is empty opens the first level
- **THEN** the workshop offers the sprites, and choosing one shows the new type with a unit of it on the board

#### Scenario: A full army

- **WHEN** the army holds as many types as it may
- **THEN** the interface says which level makes room for another, and offers none to add

### Requirement: A Statistic Is Set By Its Blocks

Each statistic of the type shown SHALL be drawn as its blocks and its figure,
and SHALL be raised and lowered by a press, with attack, health and compute
also set by pressing the block wanted. What cannot be raised or lowered
further SHALL say so before it is tried. The budget SHALL be drawn as blocks
beside them, and SHALL follow every change.

#### Scenario: Raising a statistic

- **WHEN** a player presses to raise health from 4
- **THEN** five blocks are lit, the figure reads 5, and the budget is less by a point for each unit of the type deployed

#### Scenario: Pressing a block

- **WHEN** a player presses the seventh block of a type's attack of 3
- **THEN** its attack is 7

#### Scenario: A change the rules refuse

- **WHEN** a change would make a design no setup accepts, such as an attack with no energy
- **THEN** the statistic stays as it was and the interface says why

#### Scenario: Compute with rules to run

- **WHEN** a player lowers the compute of a type that has rules to its last point
- **THEN** it goes no lower, and the interface says the rules must be taken out first

### Requirement: What Is Changed Is Kept At Once

Every change made on a level's screen SHALL be kept as it is made, with
nothing to press to save it. The fight SHALL be fought with what the screen
shows: a fight asked for while a change is still being kept SHALL wait for it.
Where a change cannot be kept the interface SHALL say so and SHALL show what is
kept.

#### Scenario: Fighting straight after a change

- **WHEN** a player raises a statistic and starts the fight at once
- **THEN** the fight is fought with the raised statistic

#### Scenario: Leaving without saving

- **WHEN** a player changes a rule, leaves the level and returns
- **THEN** the rule is as they changed it

#### Scenario: The server cannot be reached

- **WHEN** a change is made and the server does not answer
- **THEN** the interface says the change is not kept, and no fight is started without it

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

#### Scenario: Starting from a doctrine

- **WHEN** a player starts a type's cards from a stock doctrine that is unlocked
- **THEN** the cards are that doctrine's, and may be changed

### Requirement: Every Icon Can Be Read In Words

Every icon SHALL be told apart from every other without colour, and no icon
SHALL be the only way to know what a rule is. The card under the pointer or
the keyboard SHALL be said as a sentence, in the words `rule-programs` gives
it, and a reader SHALL be told every card as its sentence. An icon in the tray
SHALL show its words.

#### Scenario: Reading a card

- **WHEN** a player points at a card or moves the keyboard to it
- **THEN** its sentence is shown, such as "when my energy is below a step and a strike, sleep 1 turn"

#### Scenario: By a screen reader

- **WHEN** a reader reaches a card
- **THEN** it reads the rule's place in the order and its sentence

### Requirement: A Forced Move Is Its Move With A Push

A move that goes even onto a unit's own SHALL be drawn as the icon of the move
it is the twin of, with a push mark that says so in a word. Where the twin is
unlocked the mark SHALL be turned on and off on the card, and where it is not
it SHALL not be offered.

#### Scenario: Turning the push on

- **WHEN** a player turns the push on for a card whose action is forward
- **THEN** the card shows the same icon with the mark, and its sentence says "even onto my own"

#### Scenario: Before it is unlocked

- **WHEN** a player on the first level looks at a card whose action is forward
- **THEN** no push is offered

### Requirement: A Type's Thinking Is Shown On One Meter

For a type with rules the workshop SHALL show one meter of the most its rules
can use of what its compute buys in a turn, and SHALL say in words whether it
fits. Where it does not it SHALL say what compute would carry it. What each
rule's test and action cost SHALL be shown when asked for, as the server
reports them.

#### Scenario: Rules that fit

- **WHEN** the most a type's rules can use is less than its compute buys
- **THEN** the meter is part filled and the interface says the thinking fits

#### Scenario: Too little compute

- **WHEN** a player lowers compute until the rules can use more than it buys
- **THEN** the interface says the unit can halt and what compute would carry the rules

#### Scenario: Asking for the costs

- **WHEN** a player asks for the costs
- **THEN** each card shows the ticks its test and its action cost

### Requirement: A Fight Plays At Once At One Pace

Starting a fight SHALL show it on the level's own board from its first turn,
with nothing more to press, at one pace of two turns a second. While it is
shown for the first time nothing SHALL be offered but to skip to its end, and
nothing of the army SHALL be able to be changed. A reader who asks for reduced
motion SHALL be shown the same turns at the same pace with units placed and
not slid.

#### Scenario: Starting a fight

- **WHEN** a player starts a fight
- **THEN** its first turn is shown on the same board and each next turn follows half a second later

#### Scenario: Skipping

- **WHEN** the player skips
- **THEN** the last turn worth showing is shown at once, with the result

#### Scenario: A slow connection

- **WHEN** the next turn has not arrived when it is due
- **THEN** the turn being shown stays until it does, and no turn is left out

#### Scenario: A formation that cannot be fought

- **WHEN** a formation breaks one of its level's limits or has no flag carrier
- **THEN** the interface says which and how to mend it, and starts no fight

### Requirement: A Result Is Not Told Before It Is Seen

Until the last turn worth showing has been shown, the interface SHALL tell
nothing of how the fight ends: not on the screen, in the page's title, in what
a screen reader is told, in the length left to run, or by a star, an opened
level or new room in the army. When it has, the result SHALL be shown as YOU
WIN, YOU LOSE, DRAW or STALEMATE with the reason in a few words.

#### Scenario: While the fight is shown

- **WHEN** a fight that will be won is on its fourth turn
- **THEN** nothing on the page or said to a reader tells that it will be won or when

#### Scenario: A win

- **WHEN** the last turn of a won fight is shown
- **THEN** the interface says the player wins, how, the stars the fight earned and what it scored

#### Scenario: A loss

- **WHEN** the last turn of a fight lost by the flag is shown
- **THEN** the interface says the player loses and on which turn their flag fell

### Requirement: A Stalemate Is Cut Short

The showing of a fight SHALL stop at the last turn the server says is worth
showing. A fight stopped undecided SHALL there be called a stalemate, saying
why in a few words. Its remaining turns SHALL still be able to be studied.

#### Scenario: Nothing more happens

- **WHEN** a fight in which nothing happens after turn 12 is shown
- **THEN** the showing stops at turn 15 and says STALEMATE
- **AND** turn 40 can be reached when the fight is studied

### Requirement: What Follows A Fight Is One Press

When a fight has been shown the interface SHALL offer one thing first: after a
win the next level, or the map after the last, and otherwise to try again.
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

### Requirement: A Fight Is Studied After It Is Shown

A fight that has been shown, and the kept fights of a level, SHALL be able to
be studied on the level's board: played, stopped, stepped forward and back,
and moved to any turn. Choosing one of the player's units SHALL show the cards
it was fought with, the one it acted on marked by more than colour, and what
the turn did with each of the others in words.

#### Scenario: Why a unit did what it did

- **WHEN** a player studying turn 6 chooses one of their units
- **THEN** its cards are shown, the one it acted on marked, and each other says it was passed over, tried or not reached

#### Scenario: A unit that slept

- **WHEN** the unit chosen slept through the turn
- **THEN** no card is marked as acted on and the interface says it was asleep

#### Scenario: Cards changed since

- **WHEN** a player studies the first win of a level after changing the type's rules
- **THEN** the cards shown are those it was fought with, and cannot be changed there

### Requirement: Turns Are Shown In The Order They Are Asked For

Wherever a record is replayed, a turn SHALL be shown only while it is the last
one asked for: an answer that arrives after a later turn was asked for SHALL
not replace it on the screen.

#### Scenario: An answer that comes late

- **WHEN** turn 5 is asked for, then turn 6, and the answer for turn 5 arrives last
- **THEN** turn 6 is shown

#### Scenario: Opening a replay and moving at once

- **WHEN** a replay is opened at its final turn and the viewer goes to its first before the final turn arrives
- **THEN** the first turn is shown and stays shown

## MODIFIED Requirements

### Requirement: The Campaign Can Be Played From The Keyboard

Everything the campaign offers by pointing SHALL be reachable from the
keyboard alone: choosing a level, adding a type and setting its statistics,
building and reordering its cards, arranging a formation, reading an enemy,
fighting, skipping, and studying a fight. The keyboard SHALL stay where it was
when a change redraws the screen, and SHALL be on the first thing offered when
a fight has been shown.

#### Scenario: A step from the keyboard

- **WHEN** a player uses only the keyboard
- **THEN** they can add a type, set its statistics, build its cards, change their order, place its units, choose the flag carrier, fight the level and step through the fight afterwards

#### Scenario: Going round again

- **WHEN** a fight ends while the player uses only the keyboard
- **THEN** one press tries again or goes on, without moving to it first

## REMOVED Requirements

### Requirement: The Ladder Is Shown With What Has Been Won

**Reason**: The ladder of cards is replaced by a map with stars.

**Migration**: `The Campaign Is A Map Of Levels` states what replaces it. A
level's bests are read where its targets are, and stay in the campaign's
answers.

### Requirement: A Step Is Briefed Before It Is Fought

**Reason**: The briefing was a page of its own, and most of its words were
read once if at all.

**Migration**: `A Level Says Only What It Asks` and `The Opponent Is Read Off
The Board` state what replaces it. The server's briefing is unchanged but for
what is added to it.

### Requirement: The Army Is Designed In The Campaign

**Reason**: The army's page is replaced by a workshop beside each level's
board.

**Migration**: `The Workshop Shows One Type At A Time`, `A Type Begins With A
Sprite` and `A Statistic Is Set By Its Blocks` state what replaces it.

### Requirement: A Rule Program Is Built By Choosing

**Reason**: Rules are put together from icons and not from lists of sentences.

**Migration**: `A Rule Is A Card Of Icons`, `Every Icon Can Be Read In Words`
and `A Forced Move Is Its Move With A Push` state what replaces it. What a rule
means and how a program is kept do not change.

### Requirement: A Rule Program Shows What It Costs

**Reason**: Every rule's price was on the screen at all times.

**Migration**: `A Type's Thinking Is Shown On One Meter` keeps the whole of it,
with each rule's price shown when asked for.

### Requirement: A Step Is Fought And Its Fight Watched

**Reason**: It told the result before the fight was seen, on a page of its own.

**Migration**: `A Fight Plays At Once At One Pace`, `A Result Is Not Told
Before It Is Seen`, `What Follows A Fight Is One Press` and `A Fight Is Studied
After It Is Shown` state what replaces it.
