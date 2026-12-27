# game-sound Specification

## Purpose

What the game sounds like in a browser: which moments are heard, how loud they
are and how they are turned off, and what sound may never do - tell a player
something they may not know yet, or be the only way of finding something out.

## Requirements

### Requirement: Fighting Is Heard Where It Is Seen

When a fight or a replay goes on to the next turn, each square fought over on
it SHALL be heard once as its mark appears: as an explosion where a unit fell,
and otherwise as a strike. A flag falling SHALL have a sound of its own. A turn
with no fighting SHALL have none of these.

#### Scenario: A strike

- **WHEN** a turn is played in which two units fight on a square and neither falls
- **THEN** one strike is heard as the square is marked, however many blows were exchanged there

#### Scenario: An explosion

- **WHEN** a turn is played in which a unit falls on a square
- **THEN** an explosion is heard as the square is marked, and no strike for that square

#### Scenario: The flag

- **WHEN** a turn is played in which a flag carrier is destroyed
- **THEN** the sound of a flag falling is heard, and it is neither a strike nor an explosion

### Requirement: A Turn Is Heard Once And Going Forward

Fighting SHALL be heard only when the turn after the one on the screen is
shown, by playing or by stepping. Going back, going to a turn further off, and
drawing the same turn again SHALL be silent.

#### Scenario: The scrubber

- **WHEN** the viewer drags the scrubber across twenty turns of fighting
- **THEN** no fighting is heard

#### Scenario: A redraw

- **WHEN** the viewer chooses a unit on a turn already heard
- **THEN** the fighting of that turn is not heard again

### Requirement: A Crowded Turn Is Still Clear

However many squares a turn was fought on, no more than four sounds of fighting
SHALL be begun for it, and the whole SHALL be no louder than the volume set. A
flag falling SHALL be kept before an explosion, and an explosion before a strike.

#### Scenario: Eight squares at once

- **WHEN** a turn is played with six strikes and two squares where a unit fell
- **THEN** both explosions and two strikes are heard, without distortion

### Requirement: Only What The Viewer Is Told Is Heard

A sound SHALL be made only from what the screen it belongs to is given, and
SHALL tell a viewer nothing that the screen does not.

#### Scenario: A fight the seat was not told of

- **WHEN** a seat replays a turn whose record tells it of no fighting
- **THEN** nothing is heard of any fighting between other players on that turn

### Requirement: A Result Is Heard When It Is Told

A fight that is won, lost, drawn or stopped as a stalemate SHALL each be heard
as a short tune of its own when the result is shown. Nothing heard before then
SHALL tell how the fight ends or when.

#### Scenario: A win

- **WHEN** the last turn of a won fight is shown with its result
- **THEN** the winning tune is heard

#### Scenario: Skipping

- **WHEN** the player skips to the end of a lost fight
- **THEN** the losing tune is heard, and none of the fighting that was skipped

#### Scenario: Before the end

- **WHEN** a fight that will be won is on its fourth turn
- **THEN** nothing heard so far differs from what the same turns of a lost fight would sound like

### Requirement: What Is Pressed Is Heard

Pressing a button or a link SHALL be heard, by pointer or by keyboard alike.
Choosing something - a square, a unit, a type, a card, or a value from a list -
SHALL be heard as a different sound, as SHALL picking a unit up, putting it
down, and being refused. What cannot be pressed SHALL be silent.

#### Scenario: A button from the keyboard

- **WHEN** a player presses Enter on a button
- **THEN** the sound of a button is heard, the same as for a click

#### Scenario: A unit placed

- **WHEN** a player picks up a unit and puts it on a square where it may stand
- **THEN** a sound is heard for each

#### Scenario: A refusal

- **WHEN** a player puts a unit where it may not stand
- **THEN** the sound of a refusal is heard, and the interface says why as it did before

#### Scenario: A button that is off

- **WHEN** a player presses a button that is disabled
- **THEN** nothing is heard

### Requirement: Sound Waits For The First Press

Nothing SHALL be heard before the viewer has first pressed something on the
page. From then on sound SHALL be on, at a modest volume, unless the viewer has
said otherwise. What went unheard before the first press SHALL NOT be heard
after it.

#### Scenario: A replay opened by its address

- **WHEN** a signed-in viewer loads the address of a resolved game and has pressed nothing
- **THEN** the replay is shown in silence and works in every way

#### Scenario: The first press

- **WHEN** the viewer then presses play
- **THEN** that press is heard, and so is the fighting that follows

### Requirement: The Volume Is Within Reach On Every Screen

Every screen of a signed-in account SHALL lead in one press of its settings
button to the volume controls and a way to turn sound off and on. Opening them
SHALL NOT move the board or scroll the screen beneath, and SHALL NOT stop the
music. The sound SHALL be heard at the new volume when it is changed.

#### Scenario: During a fight

- **WHEN** a player opens settings while a fight is being shown and turns the volume down
- **THEN** the music goes on, quieter as the volume is moved, and the fight goes on from the same turn when settings is closed

#### Scenario: On a phone

- **WHEN** a level is open in a window of 360 by 640
- **THEN** the settings button is on the screen, and nothing scrolls with settings open

#### Scenario: A redraw while the volume is moved

- **WHEN** the screen beneath is drawn again while the viewer is dragging the volume
- **THEN** the drag goes on

### Requirement: Sound Is Turned Off With One Key

Pressing `M` SHALL turn all sound off, or on again at the volume it had, on
every screen that has the settings button and on settings itself. It SHALL do nothing of the kind while
something is being typed. The control SHALL be worked from the keyboard, and
its state SHALL be said to a reader and shown by more than colour. The control
SHALL say that `M` does this, except where the game is played with a finger.

#### Scenario: A phone has no M

- **WHEN** a player opens settings on a phone
- **THEN** it shows both volumes and the switch, and says nothing of a key

#### Scenario: Off and on

- **WHEN** a player presses `M` twice
- **THEN** the sound goes off at once, and comes back at the same volume

#### Scenario: Typing

- **WHEN** a player types the letter m into the name of a type
- **THEN** the letter is typed and the sound is left as it was

### Requirement: The Browser Remembers The Volume

The volume, and whether sound is off, SHALL be kept by the browser and used the
next time the game is opened in it, whoever signs in. Where the browser keeps
nothing they SHALL hold for as long as the page is open.

#### Scenario: Opened again

- **WHEN** a player turns the sound off, closes the page and opens it again
- **THEN** the sound is off

### Requirement: Nothing Depends On Sound

Everything a sound tells SHALL also be shown. Where a browser can make no sound,
or fails to, the game SHALL work as it does in silence, and the settings
button and the volume controls SHALL say that there is none. A page hidden from the viewer SHALL be silent.

#### Scenario: A browser without sound

- **WHEN** the game is played in a browser that offers no way to make sound
- **THEN** every screen works, no error is shown, and the settings button and settings both say sound is not available

#### Scenario: Another tab

- **WHEN** the viewer goes to another tab
- **THEN** nothing is heard until they come back

### Requirement: Music And Effects Have Their Own Volumes

The volume control SHALL set the music and the effects apart from one another,
each down to nothing, and SHALL begin with the music the quieter of the two.
Turning sound off SHALL silence both. Both volumes SHALL be remembered by the
browser as the volume of the effects is.

#### Scenario: Effects alone

- **WHEN** a player turns the music down to nothing and starts a fight
- **THEN** strikes and explosions are heard without music, and the turns keep their pace

#### Scenario: Off and on again

- **WHEN** a player who has set the two apart presses `M` twice
- **THEN** both go silent, and both come back as they were set

#### Scenario: Music brought back during a fight

- **WHEN** a player turns the music up from nothing while a fight is being shown
- **THEN** it is heard on the beat the turns are being shown on

#### Scenario: A browser that remembers only the effects

- **WHEN** a player who set the volume before there was music opens the game
- **THEN** the effects are as they were set, sound that was off is still off, and the music is at its first volume
