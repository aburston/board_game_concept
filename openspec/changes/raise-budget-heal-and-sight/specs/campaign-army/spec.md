# Spec Delta

## ADDED Requirements

### Requirement: Sight Is Brought By The Sixth Step

A campaign type's sight SHALL be 1 until the sixth step of Workshop may be fought, and SHALL then be able to be raised on any type and any level, as its other statistics are. A design that asks for more before then SHALL be refused, naming the step that brings it. Levels of Hacker SHALL NOT be held to this.

#### Scenario: Too soon

- **WHEN** an account that may fight no further than the third step gives a type sight 4
- **THEN** it is refused, naming the sixth step, and the type is as it was

#### Scenario: Once it is open

- **WHEN** the sixth step may be fought and a type is given sight 4
- **THEN** the type has it and costs 6 points more

#### Scenario: An army from before

- **WHEN** a save made before types had a sight is opened
- **THEN** each of its types has sight 1 and costs what it did

## MODIFIED Requirements

### Requirement: A Campaign Has One Army

A campaign SHALL hold one army: a set of unit types, each with a name, a
symbol, a sprite, its five statistics and a rule program. The army SHALL begin
empty, SHALL be the one every step's formation is made from, and SHALL be kept
between sessions. A type may be held in several versions, so that steps may
use different designs of it.

#### Scenario: A new campaign

- **WHEN** an account begins its campaign
- **THEN** its army holds no types

#### Scenario: One army for every step

- **WHEN** a type is added while one step is being prepared
- **THEN** a unit of it may be placed in any step's formation

#### Scenario: Coming back

- **WHEN** an account signs out and in again
- **THEN** its army is as it left it
