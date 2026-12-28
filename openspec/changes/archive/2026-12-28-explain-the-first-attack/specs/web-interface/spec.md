# Spec Delta

## ADDED Requirements

### Requirement: The First Attack Is Explained Where It Is Fought

Where a turn being shown for the first time carries an account of its attack, the
fight SHALL wait on that turn once its units have met and its blows are marked, and
speech bubbles over the board SHALL explain the account, one at a time: compute,
energy spent, energy got back, the health of the player's unit and the health of the
opponent's. Each SHALL point at the unit it is about, which SHALL be marked as chosen.

#### Scenario: Reaching the first attack

- **WHEN** a player fights the first level of Basics unchanged and its fifth turn is shown
- **THEN** the units are seen to meet, the fight waits, and a bubble pointing at the Pawn explains its compute as the first of five

#### Scenario: Going through them

- **WHEN** the player presses NEXT on each of the five
- **THEN** each is shown in its turn, the last pointing at the opponent's unit, and after it the fight goes on

#### Scenario: Another level

- **WHEN** the first attack of the second level is shown
- **THEN** nothing is explained and the fight does not wait

### Requirement: A Bubble Shows The Sum

Each bubble SHALL show its value before the turn, a line for each thing that was added
or taken with its amount and how that amount is worked out, and the value after. The
numbers SHALL be those of the fight being shown.

#### Scenario: Energy spent

- **WHEN** the bubble of energy spent is shown for the first level as it opens
- **THEN** it says that the Pawn held 2, that thinking took 0, that its step took 1 as a quarter of its health of 4, that its strike took 1 as its attack is 1, and that 0 is left

#### Scenario: Energy got back

- **WHEN** the next bubble is shown
- **THEN** it says that 0 was left, that up to 2 comes back at the end of every turn, and that the Pawn holds 2, the most it can

#### Scenario: Compute that costs nothing yet

- **WHEN** the bubble of compute is shown for a turn on which the meter did not fill
- **THEN** it says how many ticks the Pawn thought for, that its compute of 3 makes a meter of 300, how full that is, and that thinking costs 1 energy each time it fills

#### Scenario: A strike it could not pay for

- **WHEN** the Pawn had no energy left to strike with
- **THEN** the bubble of energy spent says so, and that of the opponent's health says that nothing was taken from it and why

### Requirement: An Explanation Is Gone Through By The Player

A bubble SHALL stay until the player goes on. It SHALL say which it is of how many, and
offer the next, the one before and to close them all, which goes on with the fight.
Skipping SHALL still go to the end of the fight. It SHALL be able to be worked by
mouse, by finger and from the keyboard alone, where Escape closes it, and a reader
SHALL be told what each says.

#### Scenario: From the keyboard

- **WHEN** the first bubble is shown
- **THEN** the keyboard is on what shows the next, and a reader is told the bubble's heading and its lines

#### Scenario: Closing them

- **WHEN** the player closes the second bubble
- **THEN** no more are shown and the fight goes on

#### Scenario: Skipping

- **WHEN** the player skips while a bubble is shown
- **THEN** the bubble goes and the last turn is shown with the result

#### Scenario: Leaving

- **WHEN** the player goes to the map while a bubble is shown and opens the level again
- **THEN** the level is ready to be fought, with no bubble

#### Scenario: Fighting again

- **WHEN** the player fights the first level a second time
- **THEN** the first attack is explained again

### Requirement: A Bubble Fits And Tells Nothing Of The End

A bubble SHALL be whole on the screen, and nothing SHALL scroll, at 360 by 640 and at
1280 by 720, wherever on the board the attack is. It SHALL leave the unit it points at
in sight. It SHALL say nothing of how the fight ends or when.

#### Scenario: On a phone

- **WHEN** the five are gone through at 360 by 640, with the attack in the middle of the board, at its top edge and at each side
- **THEN** each is whole, its unit is in sight and nothing scrolls

#### Scenario: While the end is not told

- **WHEN** any bubble is shown
- **THEN** nothing on the page or said to a reader tells that the fight will be won or on which turn

## MODIFIED Requirements

### Requirement: A Fight Plays At Once At One Pace

Starting a fight SHALL show it on the level's own board from its first turn,
with nothing more to press, at one pace of two turns a second but while an
attack is explained. While it is
shown for the first time nothing else SHALL be offered but to skip to its end and,
in the level's heading, to open settings, and
nothing of the army SHALL be able to be changed. A reader who asks for reduced
motion SHALL be shown the same turns at the same pace with units placed and
not slid.

#### Scenario: Starting a fight

- **WHEN** a player starts a fight
- **THEN** its first turn is shown on the same board and each next turn follows half a second later

#### Scenario: Skipping

- **WHEN** the player skips
- **THEN** the last turn worth showing is shown at once, with the result

#### Scenario: A slow connection

- **WHEN** the next turn has not arrived when it is due
- **THEN** the turn being shown stays until it does, and no turn is left out

#### Scenario: A formation that cannot be fought

- **WHEN** a formation breaks one of its level's limits or has no flag carrier
- **THEN** the interface says which and how to mend it, and starts no fight

#### Scenario: The sound during a fight

- **WHEN** a player presses `M` while a fight is shown for the first time
- **THEN** the sound stops and the fight goes on at its pace

#### Scenario: Settings during a fight

- **WHEN** a player opens settings on turn 5 of a fight and closes it again
- **THEN** turn 6 is the next shown, on the beat, and every turn after it at the same pace

#### Scenario: Explaining the first attack

- **WHEN** the explanation of the first attack is done with
- **THEN** the turn after it is the next shown, on the beat, and every turn after that at the same pace
