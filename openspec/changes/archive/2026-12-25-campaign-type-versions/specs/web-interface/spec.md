# Spec Delta

## ADDED Requirements

### Requirement: A New Version Is Announced

When an edit gives a level a version of its own the interface SHALL say so
without stopping the player: what the version is called and which levels keep
the old one. It SHALL offer to change the type everywhere instead. The notice
SHALL be told to a reader, SHALL take the keyboard from nothing, and SHALL go
when it is put away or the level is left.

#### Scenario: The first edit

- **WHEN** a player presses to raise the health of Runner on level six, and levels two and three use it
- **THEN** the health is raised at once and the workshop shows Runner-II
- **AND** a notice says that levels two and three keep Runner, and offers to change it everywhere

#### Scenario: Pressing on

- **WHEN** the player raises the health three times in quick succession
- **THEN** one version is made with all three, and one notice is shown

#### Scenario: Building on without answering

- **WHEN** the player edits, places units and fights without touching the notice
- **THEN** nothing waits for an answer

### Requirement: A Type Can Be Changed Everywhere From The Notice

Choosing to change the type everywhere SHALL put the edits into the version
they were made from. Until the level is left, further edits to that type there
SHALL be made everywhere too, with no new version and no new notice.

#### Scenario: Changing it everywhere

- **WHEN** a player chooses to change Runner everywhere
- **THEN** the workshop shows Runner with the edits, on this level and on every other that uses it

#### Scenario: Editing on

- **WHEN** they then lower its attack on the same level
- **THEN** Runner is changed everywhere and no version is made

### Requirement: The Workshop Offers The Versions A Level Uses

Of a type held in several versions the workshop SHALL offer those the level
uses, or the last made where it uses none, each told apart by its numeral. The
others SHALL be listed where the type is named, with the levels that use each,
and SHALL be able to be brought in from there. A type kept only for other
levels SHALL NOT be offered.

#### Scenario: Only the version in use

- **WHEN** a player whose army holds Runner, Runner-II and Runner-III opens a level whose formation holds only Runner-II
- **THEN** the types to change between hold Runner-II and neither of the others

#### Scenario: Bringing in another version

- **WHEN** the player opens Runner-II's name and chooses Runner from the versions listed there
- **THEN** the workshop shows Runner, and a unit of it can be placed on this level


## MODIFIED Requirements

### Requirement: The Workshop Shows One Type At A Time

The workshop SHALL show one type of the army: its sprite, name, statistics and
rules, with the sprite of each to change between them. Choosing one of the
player's units on the board SHALL show its type. A type SHALL be able to be
renamed, given another sprite or symbol, and removed, the removal only once
confirmed.

#### Scenario: Changing between types

- **WHEN** a player with two types chooses the other's sprite
- **THEN** the workshop shows the other's statistics and rules

#### Scenario: Removing a type is confirmed

- **WHEN** a player asks to remove a type that this level and others use
- **THEN** they are told its units will leave this level and which levels keep it, and it is removed only once they confirm
