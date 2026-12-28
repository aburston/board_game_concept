# Spec Delta

## ADDED Requirements

### Requirement: Every Button Has An Icon And Words

Every button, and every link drawn as one, SHALL show an icon and its words
together, on every screen and at every size of window, but for those that `Some
Buttons Are A Picture Alone` names. A button SHALL be named to a reader by its
words, and its icon SHALL NOT be read out.

#### Scenario: Any screen

- **WHEN** every button of the sign-in, lobby, armoury, replay, map, level, workshop, saves and settings screens is looked at
- **THEN** each has an icon and at least one word, or is one of those named as a picture alone

#### Scenario: On a phone

- **WHEN** a level is opened in a window of 360 by 640
- **THEN** its buttons still have both, none is cut off, and nothing on the screen scrolls

#### Scenario: Words that change

- **WHEN** a player presses play in a replay and the button becomes pause
- **THEN** the icon and the word have both changed

#### Scenario: By a screen reader

- **WHEN** a reader reaches the button that starts a fight
- **THEN** it is told the button's words, and nothing of its icon

### Requirement: Some Buttons Are A Picture Alone

Only these buttons MAY show no words: a sprite, type or squad to choose by its
picture; a pair that makes what stands beside it smaller or larger; a number or
signal to choose; and, in a window less than 900 wide, the settings button. Each
SHALL be named to a reader.

#### Scenario: Setting a statistic

- **WHEN** a player looks at the buttons either side of a statistic's blocks
- **THEN** each shows a minus or a plus, and a reader is told which statistic it lowers or raises

#### Scenario: Settings on a wide screen

- **WHEN** a player looks at the settings button in a window of 1280 by 720
- **THEN** it shows the gear and the word "Settings"

### Requirement: Button Icons Are Drawn Alike

A button's icon SHALL be drawn in pixels, in the colour of its button's words, and
never as a character of a typeface or an emoji. The same action SHALL have the
same icon on every screen, and no two icons SHALL have the same shape.

#### Scenario: The same action on two screens

- **WHEN** a player closes the hint on a level and then closes settings
- **THEN** both buttons have the same icon

#### Scenario: Two devices

- **WHEN** the same screen is opened on a phone and on a computer with other typefaces
- **THEN** the icons are the same pictures

#### Scenario: A button that is off

- **WHEN** a button cannot be pressed
- **THEN** its icon is dimmed as its words are

### Requirement: The Whole Set Of Sprites Can Be Looked Through

Where a sprite is chosen every sprite of the set SHALL be offered and be
reachable by pointer, by finger and by keyboard. Where the choice opens for a
type that has a sprite, that sprite SHALL be in sight and shown as the one chosen.

#### Scenario: On a phone

- **WHEN** a player opens the choice of a sprite on a level in a window of 360 by 640
- **THEN** all of them can be reached by turning pages, and nothing on the screen scrolls

#### Scenario: The sprite a type has

- **WHEN** a player opens the looks of a type whose sprite is the last of the set
- **THEN** the page that sprite is on is the one shown, with the sprite marked as chosen
