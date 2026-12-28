# Spec Delta

## ADDED Requirements

### Requirement: There Are Sixty-Four Themes

The system SHALL have at least sixty-four themes, each from a different work or
movement and each naming its composer and its work. They SHALL come with the game, and SHALL
need no file of sound and nothing from another server.

#### Scenario: Counting them

- **WHEN** the themes of a new installation are listed
- **THEN** there are at least sixty-four, and no work or movement is there twice

#### Scenario: Two themes compared

- **WHEN** the tunes of any two themes are compared
- **THEN** no four bars in a row of one are four bars in a row of the other

#### Scenario: No network but the game's own server

- **WHEN** a player with no way to the internet plays a level
- **THEN** its theme is heard

## MODIFIED Requirements

### Requirement: Every Level Has A Composer's Theme

Every level SHALL have the theme of one well-known work, always the same for
that level, and no two levels SHALL have the same theme, in one chapter or in
two. No two levels of a chapter SHALL share a composer. The levels of Workshop
SHALL be, in order, by Vivaldi, Bach, Tchaikovsky, Brahms, Mozart, Grieg, Rossini
and Beethoven.

#### Scenario: Opening a level

- **WHEN** a player opens level 6 of Workshop
- **THEN** within one bar the music is *In the Hall of the Mountain King*, however often the level is opened

#### Scenario: Another army

- **WHEN** a player moves a unit and fights the same level again
- **THEN** the theme is the same

#### Scenario: On to the next level

- **WHEN** a player goes from level 4 of Workshop to level 5
- **THEN** the theme changes from Brahms to Mozart within one bar, with no gap in the beat

#### Scenario: The same place in another chapter

- **WHEN** a player opens the sixth level of Basics, then of Workshop, of Command, of Freeplay and of Hacker
- **THEN** five different themes are heard

#### Scenario: The harder half of Freeplay

- **WHEN** a player fights level 14 of Freeplay
- **THEN** the music is a theme no other level has, and the fight is shown to it

### Requirement: Other Screens Shuffle The Themes

Where music plays and no level is open, the themes SHALL come in an
order left to chance. All of them SHALL be heard before any is heard again, and no
theme SHALL follow itself. One SHALL give way to the next as it ends, after no
less than thirty seconds unless a replay is played or a level is opened.

#### Scenario: Staying on the map

- **WHEN** a player stays on the map until sixty-four themes have been heard
- **THEN** they were sixty-four different themes

#### Scenario: Round again

- **WHEN** the last theme of a shuffle ends
- **THEN** the shuffle begins again in a new order, and not with the theme just heard

#### Scenario: A doctrine

- **WHEN** a player who has won every step opens a doctrine
- **THEN** its music is its own level's theme, and is not taken from the shuffle

### Requirement: Every Theme Suits The Sounds Of The Game

Every theme SHALL be set in A minor or C major, as the sounds of the game are,
and SHALL leave that key only where its composer does. Every theme SHALL keep the
one tempo of the game.

#### Scenario: A strike during a fight

- **WHEN** a strike or a result is heard over any of the themes
- **THEN** it is in the key the theme is set in

#### Scenario: Another level

- **WHEN** the music goes from one theme to another
- **THEN** the beat is as fast as it was
