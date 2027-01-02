# Spec Delta

## ADDED Requirements

### Requirement: Flags Are Hidden From The Sixth Step On

Every level of Basics, the first five steps of Workshop and the first five levels of Hacker SHALL show flags. The sixth step of Workshop and those after it, every level of Command and of Freeplay, and the levels of Hacker from the sixth SHALL hide them, for the opponent as for the player. The sixth step's lesson SHALL teach that a flag has to be found.

#### Scenario: The fifth step and the sixth

- **WHEN** the fifth step is fought and then the sixth
- **THEN** on the fifth each army knows where the other's flag is from the first turn
- **AND** on the sixth neither does until one of its units has seen or fought the carrier

#### Scenario: An opponent looks for the flag

- **WHEN** a level that hides flags has an opponent whose units hunt the flag, and it is fought
- **THEN** those units look for the player's flag, and are told nothing of it the player's own army would not be

### Requirement: A Doctrine Fields A Full Army

Every opponent offered at the default budget SHALL cost at least nine tenths of it and no more than all of it, so that a player who spends the whole budget meets an army of their own size.

#### Scenario: Pricing the doctrines

- **WHEN** each opponent of Freeplay, the last step of Workshop and the last level of Basics is priced
- **THEN** each costs from 432 to 480 points

## MODIFIED Requirements

### Requirement: A Step Names Its Opponent

Each step SHALL name one opponent: a whole setup of types with their
programs, units on their squares and a flag carrier, fixed and the same for
every account and every fight. An opponent SHALL cost no more than its
step's budget. The last step's opponent SHALL be the stock army with the
programs the catalogue gives it.

#### Scenario: The same opponent every time

- **WHEN** a step is fought twice
- **THEN** the opponent's types, programs, units and flag are the same both times

#### Scenario: A fight is never outspent

- **WHEN** any step's opponent is priced
- **THEN** it costs no more than the budget the step gives the player

#### Scenario: The last opponent

- **WHEN** the last step is fought
- **THEN** the player faces the twenty-two units of the default deployment running their default programs

### Requirement: A Step Is Briefed Before It Is Fought

For a step it may fight an account SHALL be able to read, before fighting:
the step's budget, the types it allows, what it unlocks, where each of the
opponent's units stands, and each opposing type's symbol, attack, health, energy
and sight. On a level that shows flags it SHALL also be told which unit carries
the flag, and on one that hides them that the flag has to be found. It SHALL NOT be shown an opposing type's
compute or program. A step it may not yet fight SHALL be shown by number and
name alone. In a hardcore save the opponent's units and types SHALL be left out,
and the square of their flag told only on a level that shows flags, without what
carries it, as `campaign-hardcore` describes.

#### Scenario: Reading a briefing

- **WHEN** an account reads the briefing of a step it may fight
- **THEN** it reads the budget, the types allowed, the vocabulary unlocked, the opponent's formation and each opposing type's attack, health, energy and sight

#### Scenario: How the opponent thinks is withheld

- **WHEN** an account reads a briefing
- **THEN** no opposing type's compute or program is in it

#### Scenario: A step not yet reached

- **WHEN** an account reads a step it may not yet fight
- **THEN** it reads the step's number and name and nothing of its opponent

#### Scenario: A hardcore save

- **WHEN** an account reads the briefing of a step in a hardcore save
- **THEN** it reads the budget, the types allowed and the vocabulary unlocked, and of the opponent its name, and the square of its flag on a level that shows flags

#### Scenario: A level that hides flags

- **WHEN** an account reads the briefing of the sixth step
- **THEN** it reads where the opponent's units stand and that the flag has to be found
- **AND** nothing in the answer tells which unit carries it
