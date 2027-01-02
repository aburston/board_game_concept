# Spec Delta

## ADDED Requirements

### Requirement: The Level About Guarding Accounts For Healing

The fight of the fourth level SHALL carry an account of healing: on the first turn a unit of the player's is hurt and, if that turn healed nobody, again on the first turn one is healed. It SHALL give how the unit's health went, how far it stands from the flag, why it was or was not healed, and what the supply was and is. The level SHALL open so that both turns are seen where it is fought unchanged.

#### Scenario: The level as it opens

- **WHEN** the fourth level is fought unchanged
- **THEN** one turn's account tells of a unit hurt too far from the flag to be healed
- **AND** a later one of a unit that the flag healed, and the supply it took

#### Scenario: Nobody is ever healed

- **WHEN** the level is fought from a formation in which no unit is healed
- **THEN** the one account there is says why not, whether too far away, an enemy close by or too many hurt

### Requirement: The Level That Brings The Scout Accounts For Sight

The fight of the sixth level SHALL carry an account of sight on the first turn a unit of the player's whose sight is more than 1 sees an enemy that no other could have: which unit, how far it sees and how far off the enemy is. The level SHALL open so that this is seen where it is fought unchanged.

#### Scenario: The level as it opens

- **WHEN** the sixth level is fought unchanged and the Scout first has an enemy in sight
- **THEN** the turn's account names the Scout, its sight of 6, the enemy and the squares between them

## MODIFIED Requirements

### Requirement: Basics Grows From One Unit To A Full Army

The first level of Basics SHALL give one unit. Each later level SHALL give the
types of the level before and one more, so that the eighth gives all eight of
the game's stock types, and SHALL give no less to spend. The eighth's budget
SHALL be the default budget of a game, and it SHALL open with a full army of
twenty-two units. No level SHALL give more to spend than the Workshop step of the
same number.

#### Scenario: The first level

- **WHEN** an account opens the first level
- **THEN** it has one unit of one type, carrying the flag

#### Scenario: The last level

- **WHEN** an account opens the eighth level
- **THEN** it has eight types to place, the default budget of a game, and twenty-two units on the board

#### Scenario: A type at a time

- **WHEN** the levels are read in order
- **THEN** each gives every type the one before gave, unchanged, and one that is new

### Requirement: Given Types Are The Stock Types

Each given type SHALL have the name, sprite and five statistics of a type every
multiplayer army is handed, and a rule program that plays as that type's does.
Neither SHALL be able to be changed on any level of Basics.

#### Scenario: Meeting the same type later

- **WHEN** a player who has finished Basics opens a multiplayer armoury
- **THEN** its stock types are the eight they have played with, with the same statistics

### Requirement: The First Level Accounts For Its First Attack

A kept fight of the first level of Basics SHALL carry, with the first turn on which
a blow was struck and with no other, an account of what that turn did to the compute
and energy of the player's unit and to the health of both. Each value SHALL be given
as it was before the turn, with everything added to it and taken from it, and as it
was after. No other level's fight SHALL carry an account of an attack.

#### Scenario: The level as it opens

- **WHEN** the first level is fought unchanged and its fifth turn is read
- **THEN** the account says that the Pawn held 2 energy, paid 0 for thinking, 1 for its step and 1 for its strike, got 2 back and holds 2
- **AND** that the Pawn's health went from 4 to 3 and the enemy's from 2 to 1, each by a strike of 1

#### Scenario: Any other turn or level

- **WHEN** another turn of that fight, or any turn of a fight of the second level, is read
- **THEN** it carries no account
