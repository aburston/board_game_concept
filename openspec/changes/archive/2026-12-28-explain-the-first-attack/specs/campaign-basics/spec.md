# Spec Delta

## ADDED Requirements

### Requirement: The First Level Accounts For Its First Attack

A kept fight of the first level of Basics SHALL carry, with the first turn on which
a blow was struck and with no other, an account of what that turn did to the compute
and energy of the player's unit and to the health of both. Each value SHALL be given
as it was before the turn, with everything added to it and taken from it, and as it
was after. No other level's fight SHALL carry one.

#### Scenario: The level as it opens

- **WHEN** the first level is fought unchanged and its fifth turn is read
- **THEN** the account says that the Pawn held 2 energy, paid 0 for thinking, 1 for its step and 1 for its strike, got 2 back and holds 2
- **AND** that the Pawn's health went from 4 to 3 and the enemy's from 2 to 1, each by a strike of 1

#### Scenario: Any other turn or level

- **WHEN** another turn of that fight, or any turn of a fight of the second level, is read
- **THEN** it carries no account

### Requirement: The Account Is True Wherever The Unit Began

The account SHALL be what the turn did, for every square the unit can be put on: each
value before it, with what was added and taken, SHALL come to the value after it. A
step not taken and a strike that could not be paid for SHALL be said to be so.

#### Scenario: Every square

- **WHEN** the level is fought from each square of the player's half
- **THEN** every sum of the account comes to what the record holds after the turn

#### Scenario: Thinking took the energy of the strike

- **WHEN** the Pawn's meter fills on the turn of the first attack and its step takes the last of its energy
- **THEN** the account says that it paid 1 for thinking and 1 for its step, that it had nothing left to strike with, and that the enemy's health is as it was

#### Scenario: Struck where it stood

- **WHEN** the enemy steps onto a Pawn that gave no order
- **THEN** the account says that the Pawn paid nothing for a step

### Requirement: The Account Tells Nothing Of How The Enemy Thinks

Of the opponent's unit the account SHALL give its type, its attack and its health, and
SHALL NOT give its compute, its ticks, its meter or its energy.

#### Scenario: Reading the account

- **WHEN** an account of an attack is read
- **THEN** nothing in it says what the opponent's unit thought or paid
