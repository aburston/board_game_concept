# campaign-progress Specification

## Purpose

Fighting a step of a campaign and what follows from it: that a fight is an
ordinary game, what winning unlocks, which fights are kept to be watched
again, how a win is scored, and whose a campaign is and where it is kept.

## Requirements

### Requirement: A Fight Is An Ordinary Game

Fighting a step SHALL make a two-player game on the default board, the
player's formation in one seat and the step's opponent in the other, both
with the step's budget, and SHALL resolve it to its end at once as
`turn-commit` resolves any game. A fight SHALL be resolved by no rule a
multiplayer game is not resolved by, and the same two setups committed to a
multiplayer game SHALL give the same turns and the same outcome.

#### Scenario: Fighting a step

- **WHEN** an account fights a step with a formation the step accepts
- **THEN** the game is resolved to its end before the request is answered, and the answer says how it ended

#### Scenario: The same as a multiplayer game

- **WHEN** the two setups of a fight are committed by two players to a multiplayer game on the default board
- **THEN** every turn and the outcome are the same as the fight's

#### Scenario: The same fight twice

- **WHEN** an account fights a step twice without changing its army or its formation
- **THEN** both fights go the same way, turn for turn

### Requirement: A Step Is Unlocked By One Win

The first step SHALL be open once Workshop is. Each later step SHALL become
open when the step before it is won for the first time, a win being a game
decided in the player's favour: a draw, and a game stopped undecided, SHALL
NOT be a win. A step once open SHALL stay open whatever is fought, lost or
changed afterwards.

#### Scenario: Winning opens the next step

- **WHEN** an account wins the second step for the first time
- **THEN** the third step may be fought

#### Scenario: An undecided fight opens nothing

- **WHEN** a fight is stopped undecided, or drawn
- **THEN** no step is opened by it

#### Scenario: A later loss locks nothing

- **WHEN** an account loses a step it has already won
- **THEN** every step that was open is still open

#### Scenario: A step not yet open

- **WHEN** an account fights a step the step before which it has not won
- **THEN** it is refused, saying which step must be won first

### Requirement: An Open Step May Be Fought Again

An account SHALL be able to fight any open step, and any doctrine offered to
it, as often as it likes, with that step's formation. A formation fought
unchanged SHALL be fought with the versions of its types it holds, whatever has
been edited on other steps since.

#### Scenario: Returning to an earlier step

- **WHEN** an account that may fight the sixth step fights the second
- **THEN** the second step is fought with the versions its formation holds, under the second step's budget and types

#### Scenario: A win can be repeated

- **WHEN** an account wins the second step, edits every type it used on later steps, and fights the second again without changing it
- **THEN** the fight goes as the win did, turn for turn

### Requirement: Fights Are Kept To Be Watched Again

For each step the campaign SHALL keep the whole record of the fight that
first won it and of the latest fight of it, each to be replayed turn by turn
as a resolved game is. A kept fight SHALL replay as it was fought, with the
army, the rule programs and the formation it was fought with, whatever has
been changed since. The campaign SHALL also keep how often each step has
been fought and won.

#### Scenario: Watching the latest fight

- **WHEN** an account has just fought a step
- **THEN** it can read every turn of that fight

#### Scenario: Watching the win that opened a step

- **WHEN** an account has won a step and since lost it three times
- **THEN** it can read every turn of both the first win and the latest loss

#### Scenario: A kept fight does not follow the army

- **WHEN** an account changes a type's program after a fight
- **THEN** the kept fight replays with the program the type carried when it was fought

#### Scenario: An older fight is not kept whole

- **WHEN** a step has been fought five times
- **THEN** the count says five, and the fights that are neither the first win nor the latest cannot be replayed

### Requirement: A Win Is Scored

Each win SHALL be scored by the points the formation cost, the turns the
game took, and the ticks the player's units thought over the whole game. For
each step the campaign SHALL keep the lowest of each that any win has
reached, each on its own. Beyond the stars its bests earn, nothing SHALL be
unlocked, refused or changed by a score, and nothing SHALL be by a star.

#### Scenario: The scores of a win

- **WHEN** an account wins a step in 14 turns with a formation costing 40 points whose units thought 900 ticks
- **THEN** the win is scored 40 points, 14 turns and 900 ticks

#### Scenario: Bests are kept separately

- **WHEN** one win of a step took fewer turns and another cost fewer points
- **THEN** the step's best turns are the first win's and its best points the second's

#### Scenario: A loss has no score

- **WHEN** a fight is lost, drawn or undecided
- **THEN** no best is changed by it

#### Scenario: A win without a star

- **WHEN** a step is won for the first time and none of its targets is met
- **THEN** the next step is open as it would be with three stars

### Requirement: A Campaign Is Its Account's Alone

Every account that may hold a seat SHALL have a campaign, begun the first
time it is asked for, and up to three as `campaign-saves` describes, one of them
being played; the observer account, which is shared, SHALL have
none. Each campaign, its army, its formations and its fights SHALL be read and
changed by its own account and by no other, and a request that proves no
account SHALL be refused as any unproven request is.

#### Scenario: A first visit

- **WHEN** a registered account reads its campaign for the first time
- **THEN** it has one, with the first level of Basics open and an empty army

#### Scenario: Another account's campaign

- **WHEN** an account asks for a fight of another account's campaign
- **THEN** it is refused, and nothing of that campaign is disclosed

#### Scenario: The observer

- **WHEN** the observer account asks for a campaign
- **THEN** it is refused, saying the observer has none

### Requirement: A Campaign Is Kept With Its Account

A campaign SHALL be kept in the storage backend the deployment keeps its
accounts and games in, SHALL be restored when the server is started again,
and SHALL answer the same under either backend. A change to a campaign SHALL
be written whole or not at all, and two requests changing one campaign SHALL
be applied one after the other.

#### Scenario: Surviving a restart

- **WHEN** the server is stopped and started
- **THEN** every campaign has the army, formations, open steps, scores and kept fights it had

#### Scenario: Either backend

- **WHEN** the same campaign requests are made of a deployment on each backend
- **THEN** both give the same answers

### Requirement: A Kept Fight Shows What A Seat Is Shown

A kept fight of an ordinary save SHALL be shown to its account as a resolved game is shown to
the seat that played it: the whole board on every turn, and the controller
traces of the player's own units. Every unit of both sides SHALL be shown on
every turn it stands, with its type, attack, health, energy and square. What
each turn did SHALL be told for both sides - where every unit was placed,
moved, struck, rested and fell - since a campaign fight has one player and
the opponent's army is there to be studied. A kept fight of a hardcore save SHALL be shown as
`campaign-hardcore` describes instead. Neither SHALL show the
opponent's traces, programs, compute or what its controllers thought, said
or decided.

#### Scenario: Watching a fight

- **WHEN** an account reads a turn of a kept fight of an ordinary save
- **THEN** it reads every unit on the board, the turn's events and its own units' traces

#### Scenario: The opponent's army is followed turn by turn

- **WHEN** an account reads each turn of a kept fight of an ordinary save in turn
- **THEN** it reads where every opposing unit stands, with its statistics, and where each was placed, moved, struck and fell

#### Scenario: The opponent's program is not offered

- **WHEN** an account asks for the listing of an opposing type in a kept fight
- **THEN** it is refused, and a type of its own of the same name reads only its own program

#### Scenario: The opponent's thinking is withheld

- **WHEN** an account reads any turn of a kept fight
- **THEN** nothing of the opponent's controllers is in it

#### Scenario: A hardcore save

- **WHEN** an account reads a turn of a kept fight of a hardcore save
- **THEN** it reads what its army knew after that turn, what its own units took part in and their traces

### Requirement: A Step's Stars Are Earned From Its Bests

For each step and each level of Basics a campaign SHALL report a star for each
target it has, each earned when the best of that measure is no more than the target. Stars SHALL
be worked out from the bests the campaign keeps, so that each may be earned by
a different win, none is lost by a later fight, and wins made before there
were stars count.

#### Scenario: Stars from different wins

- **WHEN** one win of a step meets only its target for turns and a later win meets only its target for points
- **THEN** the step has those two stars

#### Scenario: A star is not lost

- **WHEN** a step with three stars is then lost, or won more dearly
- **THEN** it still has three stars

#### Scenario: A step never won

- **WHEN** a step has been fought and not won
- **THEN** it has no star

#### Scenario: A campaign from before there were stars

- **WHEN** an account whose campaign was kept before targets were published reads it
- **THEN** each step it has won has the stars its bests earn

#### Scenario: A level with two targets

- **WHEN** a Basics level that has targets for turns and ticks alone is won within both
- **THEN** it has two stars of two

### Requirement: A Fight Says Which Stars It Earned

The answer to a fight SHALL say which of the step's targets the fight met, and
which stars the step now has that it had not before. A fight that is not won
SHALL meet none.

#### Scenario: A first win

- **WHEN** a step is won for the first time within its targets for points and ticks and not for turns
- **THEN** the answer says those two were met and that both stars are new

#### Scenario: Meeting a target again

- **WHEN** a win meets a target whose star the step already has
- **THEN** the answer says the target was met and that no star is new for it

### Requirement: A Fight Says How Far It Is Worth Showing

The answer to a fight, and to a request for a kept fight, SHALL name the last
turn worth showing: the final turn of a fight that was decided, and for one
stopped undecided three turns after the last on which something happened, or
its final turn if that is sooner. What counts as something happening SHALL be
what `game-outcome` counts. The record SHALL keep every turn.

#### Scenario: A decided fight

- **WHEN** a fight is won on turn 11
- **THEN** the last turn worth showing is 11

#### Scenario: A stalemate

- **WHEN** nothing happens in a fight after turn 12 and it is stopped on turn 62
- **THEN** the last turn worth showing is 15
- **AND** every turn to 62 can still be read

#### Scenario: A fight that repeats while its units move

- **WHEN** a fight is stopped because its state repeated and something happened on its final turn
- **THEN** the last turn worth showing is its final turn

### Requirement: A Kept Fight Carries The Army It Was Fought With

A kept fight SHALL say, for each of the player's types that fought in it, its
sprite, its statistics and its rules as conditions and actions, or for a level
of Hacker its program as it was written, as they were when it was fought. It SHALL say nothing of the opponent's compute or
programs.

#### Scenario: A type changed since

- **WHEN** an account changes a type's rules after a fight and reads the kept fight
- **THEN** it reads the rules the type was fought with

#### Scenario: The opponent's programs

- **WHEN** an account reads a kept fight
- **THEN** no opposing type's compute or program is in it

#### Scenario: Code changed since

- **WHEN** an account edits a type's program after a Hacker fight and reads the kept fight
- **THEN** it reads the program the type was fought with

### Requirement: A Chapter Opens The Next

The first levels of Basics and of Hacker SHALL be open to every campaign, and
each later one of either SHALL open when the one before it is first won, and in no other way. Winning the last level of Basics
SHALL open the first step of Workshop, and winning the last step SHALL open the
first level of Command and the first eight of Freeplay. Until Workshop is open an account SHALL be refused a type in its
army, being told which level opens it.

#### Scenario: From Basics to Workshop

- **WHEN** an account wins the eighth level of Basics for the first time
- **THEN** the first step of Workshop may be fought and a type may be added

#### Scenario: Trying to go ahead

- **WHEN** a new account that has won two levels of Basics asks to fight the fourth, the first step or a doctrine
- **THEN** each is refused, saying what must be won first

#### Scenario: A type too soon

- **WHEN** a new account adds a type to its army
- **THEN** it is refused, saying that winning Basics opens it

#### Scenario: From Workshop to Command

- **WHEN** an account wins the last step of Workshop for the first time
- **THEN** the first level of Command and the first eight levels of Freeplay may be fought, and no other level of either

#### Scenario: Straight to Hacker

- **WHEN** an account that has won nothing fights the first level of Hacker and wins
- **THEN** the second level of Hacker is open, and every other chapter is as it was
