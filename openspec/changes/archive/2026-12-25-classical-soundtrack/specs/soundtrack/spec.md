# Spec Delta

## ADDED Requirements

### Requirement: Every Level Has A Composer's Theme

Each of the campaign's eight levels SHALL have the theme of one well-known work,
always the same for that level, and no two levels SHALL share a composer. In
order they SHALL be by Vivaldi, Bach, Tchaikovsky, Brahms, Mozart, Grieg, Rossini
and Beethoven.

#### Scenario: Opening a level

- **WHEN** a player opens level 6
- **THEN** within one bar the music is *In the Hall of the Mountain King*, however often the level is opened

#### Scenario: Another army

- **WHEN** a player moves a unit and fights the same level again
- **THEN** the theme is the same

#### Scenario: On to the next level

- **WHEN** a player goes from level 4 to level 5
- **THEN** the theme changes from Brahms to Mozart within one bar, with no gap in the beat

### Requirement: Other Screens Shuffle The Themes

Where music plays and no numbered level is open, the themes SHALL come in an
order left to chance. All eight SHALL be heard before any is heard again, and no
theme SHALL follow itself. One SHALL give way to the next as it ends, after no
less than thirty seconds unless a replay is played or a level is opened.

#### Scenario: Staying on the map

- **WHEN** a player stays on the map until eight themes have been heard
- **THEN** they were eight different themes

#### Scenario: Round again

- **WHEN** the eighth theme of a shuffle ends
- **THEN** the shuffle begins again in a new order, and not with the theme just heard

#### Scenario: A doctrine

- **WHEN** a player who has won every level opens a doctrine
- **THEN** its music is taken from the shuffle

### Requirement: A Fight Begins Its Theme From The First Note

When turns begin to play, the theme SHALL begin again from its first note, heard
within one beat of the first new turn shown, with its harmony. The beat SHALL NOT
be broken by it.

#### Scenario: Pressing fight in the middle of a phrase

- **WHEN** a player on level 8 starts a fight while the theme is halfway through
- **THEN** the opening four notes of Beethoven's Fifth are heard from the first turn on, over a beat that did not pause

#### Scenario: A fight that is soon over

- **WHEN** a fight lasts eight turns
- **THEN** the opening of the level's theme has been heard in it

#### Scenario: The fight ends

- **WHEN** the last turn has been shown
- **THEN** the theme goes on thinly from where it was

### Requirement: Every Theme Suits The Sounds Of The Game

Every theme SHALL be set in A minor or C major, as the sounds of the game are,
and SHALL leave that key only where its composer does. Every theme SHALL keep the
one tempo of the game.

#### Scenario: A strike during a fight

- **WHEN** a strike or a result is heard over any of the eight themes
- **THEN** it is in the key the theme is set in

#### Scenario: Another level

- **WHEN** the music goes from one theme to another
- **THEN** the beat is as fast as it was

## MODIFIED Requirements

### Requirement: The Music Fills Out When Turns Play

While turns are not being played the music SHALL be sparse, with the theme thin
and quiet. When they are, it SHALL gain a kick and a bass, and the theme in full
voice, and SHALL lose them again within one bar of the playing being paused or
ended. The beat SHALL go on through both without a break.

#### Scenario: From building to fighting and back

- **WHEN** a player starts a fight, sees it end, and tries again
- **THEN** the kick, the bass and the full theme come in with the fight and leave after it, and the beat never stops or shifts

#### Scenario: Building

- **WHEN** a player builds an army without starting a fight
- **THEN** the level's theme can be heard, quieter than in a fight and without a kick

#### Scenario: Paused

- **WHEN** the viewer pauses a replay
- **THEN** within one bar only the sparse music is left

### Requirement: The Music Does Not Give Away The End

What the music does SHALL depend only on which level is open, on the order the
themes were shuffled into, on the turns already shown, and on how long it has
been playing. The shuffle SHALL take nothing from the game being shown. The music
SHALL NOT build towards, or otherwise mark, a coming turn or the end of the
record before it is shown.

#### Scenario: Two fights that end differently

- **WHEN** two fights of one level have the same first ten turns, and one ends on turn 11 and the other on turn 40
- **THEN** the parts and notes chosen for the first ten turns are the same in both

## REMOVED Requirements

### Requirement: Every Fight Has Its Own Melody

**Reason**: A melody made from the armies cannot also be a tune the player knows.
**Migration**: Every Level Has A Composer's Theme and Other Screens Shuffle The
Themes say what is heard instead, and Every Theme Suits The Sounds Of The Game
keeps the music in one key. Nothing is stored, so nothing is to be converted.
