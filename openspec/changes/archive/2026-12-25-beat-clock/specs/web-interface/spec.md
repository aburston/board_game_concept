# Spec Delta

## ADDED Requirements

### Requirement: Units Slide Between Neighbouring Turns

When the turn shown changes to the one after it or the one before it, every
unit on both SHALL be seen to move from its old square to its new one, and
SHALL arrive no later than halfway to the next turn at the speed being played.
Going to any other turn SHALL place the units at once. A reader who asks for
reduced motion SHALL always have them placed at once.

#### Scenario: A turn played

- **WHEN** a fight or a replay goes from turn 4 to turn 5 and a unit moved
- **THEN** the unit is seen between its two squares, and then on its new one

#### Scenario: Stepping back

- **WHEN** the viewer steps from turn 5 back to turn 4
- **THEN** the unit slides back to where it was on turn 4

#### Scenario: Going to a turn far off

- **WHEN** the viewer moves the scrubber from turn 5 to turn 30, or skips to the end
- **THEN** every unit is on its square of that turn at once

#### Scenario: The fastest speed

- **WHEN** a replay plays at four turns a second
- **THEN** every unit is on its new square before the next turn is shown

#### Scenario: Reduced motion

- **WHEN** the reader's system asks for reduced motion
- **THEN** no unit is seen between two squares

### Requirement: A Slide Survives A Redraw

A screen that is drawn again while units are sliding SHALL go on with the slide
from where it was, neither starting it again nor cutting it short.

#### Scenario: A unit chosen as it moves

- **WHEN** the viewer chooses a unit while the units are sliding
- **THEN** the unit is shown as chosen and the slide ends when it would have

### Requirement: A Fight Is Marked When The Units Arrive

Where units slide into a turn, the marks of what was fought on it SHALL appear
as the units arrive. Where they are placed at once, the marks SHALL be there at
once. What the marks say to a reader SHALL be there from when the turn is shown.

#### Scenario: Two units meet

- **WHEN** a turn is played in which two units meet on a square and fight
- **THEN** the units slide, and the square is marked as fought over as they arrive

#### Scenario: A turn gone to directly

- **WHEN** the viewer goes to that turn from one far off
- **THEN** its marks are drawn with it

### Requirement: Playback Keeps A Steady Beat

A fight being shown, and a replay being played, SHALL show their turns on one
steady beat of 120 to the minute: four beats a turn at half a turn a second,
two at one, one at two, and half a beat at four. How long a turn takes to be
read and drawn SHALL NOT be added to the time between turns.

#### Scenario: A long replay

- **WHEN** thirty turns are played at two turns a second with every answer in time
- **THEN** the thirtieth is shown fifteen seconds after play began, to within a tenth of a second

#### Scenario: The speed changed while playing

- **WHEN** the viewer changes the speed while a replay plays
- **THEN** the next turn is shown on the beat, at the new speed

### Requirement: A Late Turn Waits For The Next Beat

A turn that has not come when it is due SHALL be shown on the first beat after
it comes, with the one before it left up until then. The turns after it SHALL
keep time from there. None SHALL be left out, and none SHALL be shown for less
than its time to make up for it.

#### Scenario: One slow answer

- **WHEN** turn 3 comes 1.2 seconds late in a fight shown at two turns a second
- **THEN** turn 2 stays up, turn 3 is shown on the next beat, and turn 4 half a second after it

### Requirement: Playback Waits While The Page Is Hidden

A replay or a fight SHALL stop going forward while its page is hidden from the
viewer, and SHALL go on from the same turn when it is seen again.

#### Scenario: Another tab

- **WHEN** the viewer goes to another tab on turn 8 and comes back a minute later
- **THEN** turn 8 is still up, and turn 9 follows on the beat
