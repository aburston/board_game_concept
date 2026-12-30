# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: A Hardcore Fight Stays Hidden When It Is Over`
- TO: `### Requirement: A Hardcore Fight Stays Hidden Until Its Level Is Won`

## MODIFIED Requirements

### Requirement: A Hardcore Fight Stays Hidden Until Its Level Is Won

A kept fight of a hardcore save whose level has not been won SHALL be studied as it was
shown, with no way to see the whole board. Once the level has been won, each of its kept
fights, won or lost, SHALL be read whole where that is asked for, as a kept fight of an
ordinary save is, and as the army knew it where it is not. How a fight ended, and whether
each side's flag fell, SHALL be told as in any save.

#### Scenario: Studying a loss

- **WHEN** a player studies a lost fight of a level they have not won and goes to its last turn
- **THEN** opposing units that were not met on that turn are not shown

#### Scenario: Studying a win

- **WHEN** a player studies a won fight and asks for nothing more
- **THEN** it is shown as the army knew it, turn by turn

#### Scenario: Asking for the whole board

- **WHEN** a client asks for a turn of a fight of a level that has not been won and says that it wants the whole board
- **THEN** it is answered with what the army knew

#### Scenario: Watching a win whole

- **WHEN** a player studies the fight that won a level and asks for the whole board
- **THEN** every unit of both sides is shown on every turn, with what each side did

#### Scenario: A later loss

- **WHEN** a level has been won, its latest fight was lost, and the whole board of that fight is asked for
- **THEN** that fight is shown whole

#### Scenario: How the enemy thinks

- **WHEN** any turn of a fight is read whole
- **THEN** nothing of the opponent's programs, compute or traces is in it

### Requirement: What Is Hidden Is Not Sent

Everything a hardcore player is not to be shown SHALL be left out of every answer the
campaign gives, and not only out of what is drawn. Nothing said to a screen reader and no
sound SHALL tell of it. The whole board of a fight SHALL be in no answer until its level
has been won, and the opponent SHALL be in no answer about a level before it is fought.

#### Scenario: Reading the answers themselves

- **WHEN** the answers behind a level that has not been won and its fight are read as they were sent, the whole board asked for
- **THEN** no opposing unit's name, type, square or statistics is in them that contact has not disclosed

#### Scenario: Two enemies fight each other out of sight

- **WHEN** two opposing units meet where the player has nobody, in a fight shown as the army knew it
- **THEN** nothing is shown, told or sounded

#### Scenario: Preparing a level that has been won

- **WHEN** the answers behind the preparing of a level that has been won are read as they were sent
- **THEN** nothing of the opponent is in them but the square of their flag
