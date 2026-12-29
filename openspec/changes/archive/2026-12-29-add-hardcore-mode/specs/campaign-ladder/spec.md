# Spec Delta

## MODIFIED Requirements

### Requirement: A Step Is Briefed Before It Is Fought

For a step it may fight an account SHALL be able to read, before fighting:
the step's budget, the types it allows, what it unlocks, where each of the
opponent's units stands and which carries the flag, and each opposing type's
symbol, attack, health and energy. It SHALL NOT be shown an opposing type's
compute or program. A step it may not yet fight SHALL be shown by number and
name alone. In a hardcore save the opponent's units and types SHALL be left out,
and the square of their flag told without what carries it, as `campaign-hardcore` describes.

#### Scenario: Reading a briefing

- **WHEN** an account reads the briefing of a step it may fight
- **THEN** it reads the budget, the types allowed, the vocabulary unlocked, the opponent's formation and each opposing type's attack, health and energy

#### Scenario: How the opponent thinks is withheld

- **WHEN** an account reads a briefing
- **THEN** no opposing type's compute or program is in it

#### Scenario: A step not yet reached

- **WHEN** an account reads a step it may not yet fight
- **THEN** it reads the step's number and name and nothing of its opponent

#### Scenario: A hardcore save

- **WHEN** an account reads the briefing of a step in a hardcore save
- **THEN** it reads the budget, the types allowed and the vocabulary unlocked, and of the opponent its name and the square of its flag
