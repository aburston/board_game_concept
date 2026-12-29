# Spec Delta

## MODIFIED Requirements

### Requirement: The Opponent Is Read Off The Board

An open level of an ordinary save SHALL draw the opponent's units where they will stand, with
their flag, and no table of them. Choosing one SHALL show its type's name,
sprite, attack, health and energy in the workshop's place, as blocks with
their figures, and SHALL say that how it thinks is not shown. In a hardcore save the opponent's half SHALL be drawn as
unknown, told apart from an empty square by more than colour, with their flag on its square. An opposing unit shown
while a hardcore fight is studied SHALL be able to be chosen in the same way.

#### Scenario: Choosing an enemy

- **WHEN** a player chooses an opposing unit
- **THEN** its attack, health and energy are shown as blocks and figures, and no compute and no rule

#### Scenario: Going back to work

- **WHEN** the player then chooses one of their own units
- **THEN** the workshop shows that unit's type

#### Scenario: A hardcore save

- **WHEN** a player opens a level of a hardcore save
- **THEN** every square of the opponent's half is drawn as unknown but the one with their flag, and a reader is told so
