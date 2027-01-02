# Spec Delta

## Purpose

What a flag does for the army that carries it besides keeping it in the game: it mends the
units that come home to it, slowly and from a supply that runs out, until an enemy gets
close enough to stop it.

## ADDED Requirements

### Requirement: A Flag Heals The Units Around It

At the end of each turn, after units have rested, each standing flag SHALL give 1 health back to every hurt unit of its own army within 2 squares, diagonals counting as one. A unit SHALL be hurt when its health is below what its type was designed with. The unit carrying the flag SHALL NOT be healed, nor SHALL a type designed with no energy. This SHALL hold in every game and on every level of the campaign.

#### Scenario: A hurt unit beside the flag

- **WHEN** a turn ends with a unit designed with 8 health at 5, two squares from its own flag, and nothing stops the healing
- **THEN** it has 6 health

#### Scenario: Three squares away

- **WHEN** a turn ends with a hurt unit three squares from its own flag
- **THEN** its health is unchanged

#### Scenario: Never past its design

- **WHEN** a unit within reach has all the health it was designed with
- **THEN** it is not healed and takes nothing from the supply

#### Scenario: The carrier and a wall

- **WHEN** a hurt flag carrier and a hurt Wall stand within reach of their flag
- **THEN** neither is healed and neither takes anything from the supply

#### Scenario: Another player's units

- **WHEN** a hurt unit stands within reach of an enemy's flag
- **THEN** that flag does nothing for it

### Requirement: Healing Is Paid For From The Flag's Supply

Each flag SHALL have a supply, which SHALL be 9 when play begins whatever the budget. Healing SHALL take 1 from it for each unit healed. The supply SHALL belong to the flag and not to the unit that carries it: it SHALL NOT be that unit's energy, and SHALL NOT change with its type.

#### Scenario: Three units healed

- **WHEN** a flag with a supply of 9 heals three units on a turn
- **THEN** its supply is 6

#### Scenario: The carrier spends energy

- **WHEN** a flag carrier moves, strikes or rests
- **THEN** its flag's supply is unchanged

### Requirement: A Flag That Cannot Heal All Heals None

Where a flag's supply is less than the number of units it would heal on a turn, it SHALL heal none of them and SHALL keep its supply.

#### Scenario: Too many at once

- **WHEN** four hurt units stand within reach of a flag with a supply of 3
- **THEN** none of them is healed and the supply is still 3

#### Scenario: One gives up its place

- **WHEN** on the next turn one of the four has moved out of reach
- **THEN** the other three are healed and the supply is 0

### Requirement: An Enemy Near The Flag Stops Its Healing

A flag SHALL heal nobody on a turn that ends with an enemy unit within 2 squares of it, diagonals counting as one, whether or not that enemy fought or can fight. A unit of a player who is out of the game SHALL NOT stop it.

#### Scenario: A raider gets close

- **WHEN** a turn ends with an enemy two squares from a flag that has hurt units round it
- **THEN** none of them is healed and the supply is unchanged

#### Scenario: The raider is driven off

- **WHEN** the next turn ends with no enemy within two squares
- **THEN** the flag heals again

### Requirement: The Supply Refills Slowly

While a flag's supply is below 9 it SHALL rise by 1 at the end of every sixteenth turn, counted from the turn that took it below 9, and before any healing on that turn. It SHALL never rise above 9. It SHALL refill whether or not an enemy is near.

#### Scenario: Sixteen turns on

- **WHEN** a full supply heals two units on turn 20 and none after
- **THEN** it is 7 until turn 36, when it is 8
- **AND** it is 9 after turn 52

#### Scenario: A full supply

- **WHEN** a flag that has healed nobody ends turn 32
- **THEN** its supply is 9

### Requirement: Healing Is Settled By The Board Alone

Who is healed SHALL be decided for every flag from the same board, as the turn's fighting and rest left it, and SHALL NOT depend on the order units or flags are held in. Healing SHALL NOT count as something happening when a quiet game is stopped.

#### Scenario: Any order

- **WHEN** the same turn is resolved with the units held in another order
- **THEN** the same units have the same health and each flag the same supply

#### Scenario: A quiet game

- **WHEN** nothing has moved or struck for fifty turns while a flag went on healing
- **THEN** the game stops for quiet

### Requirement: A Player Is Told What Their Flag Did

The account of a turn SHALL tell a player which of their units their flag healed, what its supply is, and when it was stopped and why. A player SHALL be told an enemy flag's supply only on a turn its carrier is in contact with one of their units. Once a game is resolved the record SHALL show every flag's supply to every seat entitled to the whole board.

#### Scenario: Reading the turn

- **WHEN** a flag heals two units
- **THEN** its player's account of the turn names both and gives the supply left
- **AND** no other player's account says anything of it

#### Scenario: The enemy's supply

- **WHEN** a scout ends a turn with an enemy flag carrier in sight
- **THEN** its player is told that flag's supply as of that turn
