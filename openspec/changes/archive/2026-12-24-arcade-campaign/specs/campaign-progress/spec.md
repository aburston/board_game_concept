# campaign-progress Delta

## ADDED Requirements

### Requirement: A Step's Stars Are Earned From Its Bests

For each step a campaign SHALL report three stars, one for each target, each
earned when the best of that measure is no more than the target. Stars SHALL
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

### Requirement: A Fight Says Which Stars It Earned

The answer to a fight SHALL say which of the step's targets the fight met, and
which stars the step now has that it had not before. A fight that is not won
SHALL meet none.

#### Scenario: A first win

- **WHEN** a step is won for the first time within its targets for points and ticks and not for turns
- **THEN** the answer says those two were met and that both stars are new

#### Scenario: Meeting a target again

- **WHEN** a win meets a target whose star the step already has
- **THEN** the answer says the target was met and that no star is new for it

### Requirement: A Fight Says How Far It Is Worth Showing

The answer to a fight, and to a request for a kept fight, SHALL name the last
turn worth showing: the final turn of a fight that was decided, and for one
stopped undecided three turns after the last on which something happened, or
its final turn if that is sooner. What counts as something happening SHALL be
what `game-outcome` counts. The record SHALL keep every turn.

#### Scenario: A decided fight

- **WHEN** a fight is won on turn 11
- **THEN** the last turn worth showing is 11

#### Scenario: A stalemate

- **WHEN** nothing happens in a fight after turn 12 and it is stopped on turn 62
- **THEN** the last turn worth showing is 15
- **AND** every turn to 62 can still be read

#### Scenario: A fight that repeats while its units move

- **WHEN** a fight is stopped because its state repeated and something happened on its final turn
- **THEN** the last turn worth showing is its final turn

### Requirement: A Kept Fight Carries The Army It Was Fought With

A kept fight SHALL say, for each of the player's types that fought in it, its
sprite, its statistics and its rules as conditions and actions, as they were
when it was fought. It SHALL say nothing of the opponent's compute or
programs.

#### Scenario: A type changed since

- **WHEN** an account changes a type's rules after a fight and reads the kept fight
- **THEN** it reads the rules the type was fought with

#### Scenario: The opponent's programs

- **WHEN** an account reads a kept fight
- **THEN** no opposing type's compute or program is in it

## MODIFIED Requirements

### Requirement: A Win Is Scored

Each win SHALL be scored by the points the formation cost, the turns the
game took, and the ticks the player's units thought over the whole game. For
each step the campaign SHALL keep the lowest of each that any win has
reached, each on its own. Beyond the stars its bests earn, nothing SHALL be
unlocked, refused or changed by a score, and nothing SHALL be by a star.

#### Scenario: The scores of a win

- **WHEN** an account wins a step in 14 turns with a formation costing 40 points whose units thought 900 ticks
- **THEN** the win is scored 40 points, 14 turns and 900 ticks

#### Scenario: Bests are kept separately

- **WHEN** one win of a step took fewer turns and another cost fewer points
- **THEN** the step's best turns are the first win's and its best points the second's

#### Scenario: A loss has no score

- **WHEN** a fight is lost, drawn or undecided
- **THEN** no best is changed by it

#### Scenario: A win without a star

- **WHEN** a step is won for the first time and none of its targets is met
- **THEN** the next step is open as it would be with three stars
