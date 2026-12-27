# Spec Delta

## MODIFIED Requirements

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
