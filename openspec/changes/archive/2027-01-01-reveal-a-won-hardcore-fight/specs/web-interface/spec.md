# Spec Delta

## ADDED Requirements

### Requirement: The Fights Of A Won Level Are Watched Whole In A Hardcore Save

While a kept fight of a hardcore save is studied and its level has been won, the
interface SHALL offer a switch between the board as the army knew it and the whole
board, worked by pointer and by keyboard and told by more than colour. It SHALL begin
on what the army knew. It SHALL NOT be offered while a fight is first shown, or for a
level that has not been won. On the whole board units SHALL be drawn, chosen and
sounded as in an ordinary save.

#### Scenario: After the win

- **WHEN** a player has just won a level for the first time and the fight has been shown to its end
- **THEN** the switch is offered, and one press shows both armies on the turn being studied

#### Scenario: While it plays

- **WHEN** a fight is being shown for the first time
- **THEN** no switch is offered

#### Scenario: A level not yet won

- **WHEN** a player studies a lost fight of a level they have not won
- **THEN** no switch is offered, and nothing says what it would show

#### Scenario: Back again

- **WHEN** the player switches back to what the army knew
- **THEN** the turn is drawn as the army knew it, and the enemies met are listed as before

#### Scenario: Told to a reader

- **WHEN** a reader reaches the switch
- **THEN** it is told which board is shown and what the switch will show

#### Scenario: From the keyboard

- **WHEN** a player studying a fight of a won level uses the keyboard alone
- **THEN** the switch can be reached and worked
