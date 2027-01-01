# campaign-hardcore Specification

## Purpose

A hardcore save is a campaign whose player knows only what their army knows. It is the
same campaign otherwise; this says what is hidden, when, and from where.

## Requirements

### Requirement: A Save May Be Hardcore

A save SHALL be ordinary or hardcore. Which it is SHALL be chosen when it is begun and
SHALL NOT be changed while it holds a campaign. A save begun without a choice, and every
save begun before there was one, SHALL be ordinary. Clearing the save being played SHALL
begin it again as the kind it was; a save left empty SHALL be free to be begun as either.

#### Scenario: Beginning one

- **WHEN** a player begins an empty save as hardcore
- **THEN** the first level of Basics is shown, and the save is hardcore from then on

#### Scenario: Changing one's mind

- **WHEN** a save that holds an ordinary campaign is asked to be played as hardcore
- **THEN** it is refused, and nothing is changed

#### Scenario: Clearing it from settings

- **WHEN** a player clears the hardcore save they are playing
- **THEN** it is begun again and is hardcore

#### Scenario: A save from before

- **WHEN** a player updates the game
- **THEN** each of their saves is ordinary and shows what it showed before

### Requirement: A Hardcore Player Is Told Only Where The Flag Is Before A Fight

Before a level of a hardcore save is fought, its player SHALL be shown the square the
opponent's flag stands on. They SHALL NOT be told what carries it, where any other
opposing unit stands, what types there are, their statistics or pictures, or how many
units there are. The level's name, its one line, its
lesson, its budget, its targets and the opponent's name SHALL be told as in any save.

#### Scenario: Opening a level

- **WHEN** a player opens a level of a hardcore save
- **THEN** the opponent's half of the board is drawn as unknown, with no unit, and their flag is drawn on its square

#### Scenario: Pressing the flag

- **WHEN** the player chooses the square the opponent's flag stands on
- **THEN** they are told that it is their flag, and that what carries it is not known

#### Scenario: Pressing the unknown

- **WHEN** the player chooses any other square of the opponent's half
- **THEN** they are told that nothing is known there, whether or not an enemy will stand there

#### Scenario: After losing

- **WHEN** a level that has been fought is prepared again
- **THEN** the opponent's half is again drawn as unknown but for the flag

### Requirement: A Hardcore Fight Shows What The Army Knows

Each turn of a fight of a hardcore save SHALL be shown as the player's army knew the
board after it: the player's own units; each opposing unit that one of theirs met - fought
or had in sight - on that turn, as `visibility` says what contact discloses; the enemies remembered from earlier
turns, where and when they were met; the squares the army has stood on or seen; and the square of
each standing flag. Every other square SHALL be shown as unknown. An enemy destroyed in a
fight the player's units were in SHALL be told as fallen.

#### Scenario: Nothing met yet

- **WHEN** the first turn of a fight is shown and no units have met
- **THEN** the player's units and the enemy flag's square are shown, and no opposing unit

#### Scenario: Meeting an enemy

- **WHEN** a player's unit fights an opposing unit
- **THEN** that unit is shown on that turn with its type, attack, health and energy

#### Scenario: Losing sight of it

- **WHEN** on the next turn none of the player's units meets it
- **THEN** it is not shown as a unit, and a mark says where and on which turn it was met

#### Scenario: The only unit that saw it falls

- **WHEN** a player's unit is destroyed by an enemy no other unit has met
- **THEN** the enemy is shown on that turn, and from the next is neither shown nor remembered

#### Scenario: What carries the flag

- **WHEN** the enemy flag is shown and its carrier has not been met
- **THEN** the flag's square is told, and nothing of the unit that carries it

#### Scenario: An enemy comes into sight

- **WHEN** a turn ends with an opposing unit beside one of the player's and they have not fought
- **THEN** that unit is shown on that turn with its type, attack, health and energy, and is among the enemies met

#### Scenario: The ground around a unit

- **WHEN** a turn of a fight is shown
- **THEN** the squares around each of the player's units are not drawn as unknown

### Requirement: A Hardcore Fight Stays Hidden When It Is Over

A kept fight of a hardcore save SHALL be studied as it was shown, whether it was won or
lost, with no way to see the whole board. How it ended, and whether each side's flag fell,
SHALL be told as in any save.

#### Scenario: Studying a loss

- **WHEN** a player studies a lost fight and goes to its last turn
- **THEN** opposing units that were not met on that turn are not shown

#### Scenario: Studying a win

- **WHEN** a player studies a won fight
- **THEN** it is shown as the army knew it, turn by turn

#### Scenario: Asking for the whole board

- **WHEN** a client asks for a turn of the fight and says that it wants the whole board
- **THEN** it is answered with what the army knew

### Requirement: What Was Learned Of The Enemy Is Kept In The Replay

Everything that meeting an opposing unit disclosed SHALL be readable whenever that fight
is studied, whatever turn is shown: its type, its sprite, the attack, health and energy it
was built with, and for each turn it was met on where it stood, the health and energy it
was left with, whether it carried the flag and whether it was destroyed. A unit destroyed
on the turn it was first met SHALL be among them. Every unit met SHALL be listed, and one
that is chosen SHALL lead to the turns it was met on. Nothing SHALL be told of a unit that
was never met, of a turn on which a unit was not met, or of how any of them thinks.

#### Scenario: Reading of an enemy on another turn

- **WHEN** a player studying a fight chooses an enemy they met and goes to a turn it was not met on
- **THEN** what was learned of it is still shown, and that it is not seen on this turn
- **AND** the board does not show where it is

#### Scenario: Choosing a mark left on the board

- **WHEN** a player studying a fight chooses the mark of an enemy met before
- **THEN** what was learned of that enemy is shown

#### Scenario: An enemy that fell at once

- **WHEN** an opposing unit was destroyed on the only turn it was met
- **THEN** it is listed with its type and what it was built with, as destroyed on that turn

#### Scenario: A fight in which nobody was met

- **WHEN** a player lists the enemies met in a fight in which there were none
- **THEN** they are told that nothing was learned

### Requirement: What Is Hidden Is Not Sent

Everything a hardcore player is not to be shown SHALL be left out of every answer the
campaign gives, and not only out of what is drawn. Nothing said to a screen reader and no
sound SHALL tell of it.

#### Scenario: Reading the answers themselves

- **WHEN** the answers behind a level and its fight are read as they were sent
- **THEN** no opposing unit's name, type, square or statistics is in them that contact has not disclosed

#### Scenario: Two enemies fight each other out of sight

- **WHEN** two opposing units meet where the player has nobody
- **THEN** nothing is shown, told or sounded

### Requirement: Hardcore Changes Nothing Else

A level SHALL be fought in a hardcore save by the same rules, against the same opponent,
with the same budget, unlocks, targets and stars as in an ordinary one.

#### Scenario: The same fight in both

- **WHEN** the same army and formation fight a level in an ordinary save and in a hardcore one
- **THEN** the result, the turns, the score and the stars are the same
