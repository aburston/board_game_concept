# Spec Delta

## MODIFIED Requirements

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
