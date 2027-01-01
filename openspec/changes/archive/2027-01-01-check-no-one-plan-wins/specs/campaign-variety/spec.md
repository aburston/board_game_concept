# Spec Delta

## Purpose

How the campaign's levels are measured against each other, so that it can be said
whether a level asks for something new: the plain plans every level is fought with, each
level's solution fought on the others, and the figures a level is given.

## ADDED Requirements

### Requirement: The Levels Are Measured Against Plain Plans

`python matches/variety.py` SHALL fight every level of Command and of Freeplay 9 to 16
with every plain plan it fits, over formations scattered by fixed seeds, and print for
each level and plan how many of them were won. It SHALL change no level, rule, save or
file of the game.

#### Scenario: Measuring every level

- **WHEN** `python matches/variety.py` is run with no arguments
- **THEN** a table is printed with a row for each of the sixteen levels and a figure for each plain plan fought on it

#### Scenario: Some levels alone

- **WHEN** it is run naming two levels
- **THEN** only those two are measured

### Requirement: The Plain Plans Are A Kept List

The plain plans SHALL be a list kept with the measure: soldiers by their statistics,
plans by the cards of a headquarters, and whole armies. It SHALL hold at least the Lance
of Command and three other soldiers, and the plans everyone charge, a line on row 4 and
go, a line on the last row and go, and both edges and go. A plan once on the list SHALL
stay on it.

#### Scenario: Reading the list

- **WHEN** the list is read
- **THEN** it holds the Lance with a line on the last row and go, and fifteen other pairs of a soldier and a plan

#### Scenario: Adding a plan that was found

- **WHEN** an army is added to the list as a file and the measure is run
- **THEN** it is fought on every level it fits, and has a column of its own

#### Scenario: A plan taken off

- **WHEN** a plan is removed from the list
- **THEN** a test of the system's own fails, naming it

### Requirement: A Plain Plan Is An Army The Level Allows

A plain plan SHALL be fought on a level as an army of that level: a headquarters that
carries the flag and as many of its soldiers as the level's budget buys, within the
number of types the level allows. It SHALL NOT be fought on a level that allows too few
types for it. Where it uses a card that a player reaching the level for the first time
has not unlocked, the table SHALL say so.

#### Scenario: Filling the budget

- **WHEN** a plan of one soldier is fought on a level with a budget of 240
- **THEN** its army costs no more than 240, and one more soldier would

#### Scenario: Too many types

- **WHEN** a plan of two squads and a headquarters meets a level that allows two types
- **THEN** it is not fought there, and the table shows that it does not fit

#### Scenario: A card from later

- **WHEN** a plan that asks whether a squad has formed up is fought on the third level of Command
- **THEN** its figure is marked as needing a card that level has not unlocked

### Requirement: Each Level's Solution Is Fought On The Others

The measure SHALL fight every level's shipped solution on every other level, fitted to
that level's budget and over the same scattered formations as the plain plans, and print
how many were won. A solution that costs too much SHALL lose units until it fits, and
one that costs less SHALL gain units of its most numerous type while one can be bought.

#### Scenario: A dearer solution on a cheaper level

- **WHEN** a solution of 302 points is fought on a level with a budget of 230
- **THEN** what is fought costs no more than 230, and is the solution with units taken away

#### Scenario: A cheaper solution on a dearer level

- **WHEN** a solution of 184 points is fought on a level with a budget of 300
- **THEN** what is fought has more of its most numerous type, and one more would cost over 300

### Requirement: Each Level Is Given Two Figures

For each level the measure SHALL give Plain, the most formations any plain plan won on
it and which plan that was, and Borrowed, the other levels whose solutions won at least
half the formations on it, naming apart those that come before it. Plain SHALL be given
both with and without the plans marked as needing a card from later.

#### Scenario: A level one plan walks through

- **WHEN** one plain plan wins all twenty formations on a level
- **THEN** that level's Plain is twenty of twenty, and names the plan

#### Scenario: A level an earlier lesson wins

- **WHEN** the solution of the third level wins fifteen of twenty formations on the fourth
- **THEN** the fourth level's Borrowed names the third, among the earlier levels

### Requirement: The Same Seeds Measure The Same

The measure SHALL be decided by the levels, the list of plain plans, the number of
formations and the seeds, and by nothing else. A seed SHALL choose where units start
and nothing within a fight.

#### Scenario: Twice

- **WHEN** two levels are measured twice over the same four formations
- **THEN** every figure is the same both times

### Requirement: The Measure Is Written Up

The tables SHALL be written up as `matches/RESULTS-VARIETY.md`, stating the commit they
were measured at, the number of formations and the seeds, and what they say of each
level. A write-up measured before a level it covers was changed SHALL say so at its head.

#### Scenario: Reading the write-up

- **WHEN** `matches/RESULTS-VARIETY.md` is opened
- **THEN** its head gives the commit, the formations and the seeds, and each of the sixteen levels has its two figures

#### Scenario: Its figures are the measure's

- **WHEN** the levels the write-up covers are measured again at its commit with its seeds
- **THEN** the figures are those written
