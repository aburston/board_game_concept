# Spec Delta

## ADDED Requirements

### Requirement: A Chapter Opens The Next

The first level of Basics SHALL be open to every campaign, and each later one
SHALL open when the one before it is first won, and in no other way. Winning the last level of Basics
SHALL open the first step of Workshop, and winning the last step SHALL open all
of Freeplay. Until Workshop is open an account SHALL be refused a type in its
army, being told which level opens it.

#### Scenario: From Basics to Workshop

- **WHEN** an account wins the eighth level of Basics for the first time
- **THEN** the first step of Workshop may be fought and a type may be added

#### Scenario: Trying to go ahead

- **WHEN** a new account that has won two levels of Basics asks to fight the fourth, the first step or a doctrine
- **THEN** each is refused, saying what must be won first

#### Scenario: A type too soon

- **WHEN** a new account adds a type to its army
- **THEN** it is refused, saying that winning Basics opens it

### Requirement: A Campaign Begun Before Keeps Its Place

A campaign that held a type or had fought a step before there was a Basics
chapter SHALL have Workshop open, whatever it has won of Basics, and SHALL go on
having it open whatever it does afterwards. Its first level of Basics SHALL be
open as it is to any other.

#### Scenario: A player in the middle

- **WHEN** an account that had won three steps before reads its campaign
- **THEN** the fourth step may be fought, and the first level of Basics may be too

#### Scenario: An army emptied afterwards

- **WHEN** such an account, having won nothing, removes its only type
- **THEN** the first step may still be fought

## MODIFIED Requirements

### Requirement: A Step Is Unlocked By One Win

The first step SHALL be open once Workshop is. Each later step SHALL become
open when the step before it is won for the first time, a win being a game
decided in the player's favour: a draw, and a game stopped undecided, SHALL
NOT be a win. A step once open SHALL stay open whatever is fought, lost or
changed afterwards.

#### Scenario: Winning opens the next step

- **WHEN** an account wins the second step for the first time
- **THEN** the third step may be fought

#### Scenario: An undecided fight opens nothing

- **WHEN** a fight is stopped undecided, or drawn
- **THEN** no step is opened by it

#### Scenario: A later loss locks nothing

- **WHEN** an account loses a step it has already won
- **THEN** every step that was open is still open

#### Scenario: A step not yet open

- **WHEN** an account fights a step the step before which it has not won
- **THEN** it is refused, saying which step must be won first

### Requirement: A Campaign Is Its Account's Alone

Every account that may hold a seat SHALL have one campaign, begun the first
time it is asked for; the observer account, which is shared, SHALL have
none. A campaign, its army, its formations and its fights SHALL be read and
changed by its own account and by no other, and a request that proves no
account SHALL be refused as any unproven request is.

#### Scenario: A first visit

- **WHEN** a registered account reads its campaign for the first time
- **THEN** it has one, with the first level of Basics open and an empty army

#### Scenario: Another account's campaign

- **WHEN** an account asks for a fight of another account's campaign
- **THEN** it is refused, and nothing of that campaign is disclosed

#### Scenario: The observer

- **WHEN** the observer account asks for a campaign
- **THEN** it is refused, saying the observer has none

### Requirement: A Step's Stars Are Earned From Its Bests

For each step and each level of Basics a campaign SHALL report a star for each
target it has, each earned when the best of that measure is no more than the target. Stars SHALL
be worked out from the bests the campaign keeps, so that each may be earned by
a different win, none is lost by a later fight, and wins made before there
were stars count.

#### Scenario: Stars from different wins

- **WHEN** one win of a step meets only its target for turns and a later win meets only its target for points
- **THEN** the step has those two stars

#### Scenario: A star is not lost

- **WHEN** a step with three stars is then lost, or won more dearly
- **THEN** it still has three stars

#### Scenario: A step never won

- **WHEN** a step has been fought and not won
- **THEN** it has no star

#### Scenario: A campaign from before there were stars

- **WHEN** an account whose campaign was kept before targets were published reads it
- **THEN** each step it has won has the stars its bests earn

#### Scenario: A level with two targets

- **WHEN** a Basics level that has targets for turns and ticks alone is won within both
- **THEN** it has two stars of two
