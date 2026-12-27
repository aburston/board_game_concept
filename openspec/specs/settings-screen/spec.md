# settings-screen Specification

## Purpose

The one place a player changes how the game behaves for them and manages what
it has kept: how it is reached from any screen, what is on it, and what becomes
of the screen beneath it.

## Requirements

### Requirement: Settings Is Within Reach On Every Screen

Every screen of a signed-in account SHALL show a settings button, in the same
corner, that opens the settings screen. It SHALL be named as settings to a reader
and SHALL show, by more than colour, whether sound is on.

#### Scenario: From the map, a level and the lobby

- **WHEN** a player is on the map, on a level or in the lobby
- **THEN** the settings button is on the screen, and one press opens settings

#### Scenario: Sound is off

- **WHEN** sound is off and settings is closed
- **THEN** the button is marked as silent, and a reader is told that sound is off

#### Scenario: Nobody is signed in

- **WHEN** the sign-in screen is shown
- **THEN** there is no settings button

### Requirement: Settings Is A Screen Over The One Beneath

Settings SHALL cover the screen it was opened from, which SHALL NOT answer to
the pointer or the keyboard while it is open. Closing it SHALL show that screen
as it was, with the keyboard on the settings button.

#### Scenario: A level half arranged

- **WHEN** a player opens settings on a level with a card open, and closes it
- **THEN** the same level is shown with the same card open and nothing changed

#### Scenario: Keys meant for the screen beneath

- **WHEN** a player presses `Space` or an arrow key with settings open over a replay
- **THEN** the replay does not move

### Requirement: Settings Closes The Way A Player Expects

Settings SHALL be closed by a button on it, by `Escape`, and by going back, on a
phone or in a browser. Going back SHALL close settings and leave the screen
beneath where it was.

#### Scenario: The phone's back

- **WHEN** settings is open over a level and the player goes back
- **THEN** settings closes and the level is still shown

#### Scenario: Going back once more

- **WHEN** settings has been opened and closed by its button, on a level opened from the map, and the player goes back
- **THEN** the map is shown

### Requirement: Settings Holds The Sound And The Save Being Played

Settings SHALL hold the volume controls that `game-sound` describes and, for an
account that has a campaign, which save is being played, how far it has got, a way
to choose another and a way to clear it. Each part SHALL work whether or not the
other can. Over the screen where a save is chosen it SHALL hold the sound alone.

#### Scenario: A player

- **WHEN** a player opens settings
- **THEN** it shows the volume of the music and of the effects, the switch for all sound, and the save being played with its level and stars

#### Scenario: The observer

- **WHEN** the observer opens settings
- **THEN** it shows the sound and no save

#### Scenario: The server does not answer

- **WHEN** settings is opened while the server cannot be reached
- **THEN** the volume can be changed, and where the save would be it says it cannot be read

### Requirement: Settings Fits The Window

In every window in which a level fits without scrolling, settings SHALL be shown
whole and SHALL NOT scroll. In a smaller window it SHALL scroll and nothing SHALL
be cut off.

#### Scenario: On a phone

- **WHEN** settings is opened in a window of 360 by 640
- **THEN** the volume, the save and the way to close are in view

#### Scenario: Asking before clearing

- **WHEN** a player asks to clear a save in a window of 360 by 640
- **THEN** the question and both its answers are in view

### Requirement: Settings Can Be Worked By Touch And By Keyboard

Everything on the settings screen SHALL be reachable by touch alone and by the
keyboard alone, and a reader SHALL be told what each control is and what
pressing it did.

#### Scenario: From the keyboard

- **WHEN** a player uses only the keyboard
- **THEN** they can open settings, change both volumes, go to choose another save, clear the one being played, and close it
