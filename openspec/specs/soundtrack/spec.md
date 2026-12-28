# soundtrack Specification

## Purpose

The music of the game in a browser: where it plays, how the turns of a fight and
the beat keep together, what the music answers to, and what it may not give
away.

## Requirements

### Requirement: Music Plays In The Campaign And The Replay

Once sound may be heard, music SHALL play on the campaign's map, on a level, and
on the replay of a resolved game. It SHALL fade away on every other screen.

#### Scenario: From the map to a level

- **WHEN** a player opens a level from the map
- **THEN** the music goes on without a break

#### Scenario: To the lobby

- **WHEN** a player goes from a level to the lobby
- **THEN** the music fades away within two seconds

#### Scenario: Waiting for setups

- **WHEN** a seat has committed and the game is not resolved
- **THEN** no music plays until the replay opens

### Requirement: Units Move On The Beat

While music plays, every turn of a fight being shown and of a replay being
played SHALL be shown on a beat that is heard, or at four turns a second on a
beat or half beat, to within 50 milliseconds on a device that reports its
sound's delay. The units SHALL arrive, and their fighting be heard, between one
beat and the next.

#### Scenario: A fight

- **WHEN** a fight is shown at two turns a second
- **THEN** each turn is shown on a kick and its strikes are heard halfway to the next

#### Scenario: A long replay

- **WHEN** seventy turns are played with music
- **THEN** the last is as close to its beat as the first

### Requirement: The Tempo Never Changes

The music SHALL keep one tempo at every speed of replay, when a turn comes late,
and while a replay is paused or stepped through.

#### Scenario: A faster replay

- **WHEN** the viewer changes from one turn a second to four
- **THEN** the turns pass four times as fast and the beat stays as it was

#### Scenario: A slow connection

- **WHEN** a turn does not come in time
- **THEN** the music goes on without a gap, and the turn is shown on a beat when it comes

### Requirement: A Fight Begins On The Beat

A fight begun, or a replay played, while music plays SHALL show its first new
turn on the next beat that is heard once it has been read, with no wait for a
longer phrase of the music to end.

#### Scenario: Pressing fight

- **WHEN** a player starts a fight and its first turn has been read
- **THEN** that turn is shown within half a second, on a beat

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

### Requirement: The Music Answers The Fighting

While turns play the music SHALL be fuller when there has been fighting in the
last four turns shown than when there has been none.

#### Scenario: A march and then a battle

- **WHEN** a replay goes from ten turns of marching to turns with fighting
- **THEN** the music gains a part within one bar, and loses it once four turns pass without any

### Requirement: The Music Does Not Give Away The End

What the music does SHALL depend only on which level is open, on the order the
themes were shuffled into, on the turns already shown, and on how long it has
been playing. The shuffle SHALL take nothing from the game being shown. The music
SHALL NOT build towards, or otherwise mark, a coming turn or the end of the
record before it is shown.

#### Scenario: Two fights that end differently

- **WHEN** two fights of one level have the same first ten turns, and one ends on turn 11 and the other on turn 40
- **THEN** the parts and notes chosen for the first ten turns are the same in both

### Requirement: The Music Bears Repeating

The music SHALL change by degrees over a cycle of no less than thirty seconds,
so that a player who stays on a screen does not hear a short loop, and SHALL
make room for a flag falling, an explosion and the tune of a result.

#### Scenario: A minute in the workshop

- **WHEN** a player builds for a minute without starting a fight
- **THEN** no eight bars in a row are followed by the same eight sounding the same

#### Scenario: An explosion

- **WHEN** an explosion is heard while music plays
- **THEN** the music drops beneath it and comes back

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

- **WHEN** a strike or a result is heard over any of the themes
- **THEN** it is in the key the theme is set in

#### Scenario: Another level

- **WHEN** the music goes from one theme to another
- **THEN** the beat is as fast as it was

### Requirement: The Held Chords Do Not Whine

A chord held under a theme SHALL have no tone higher than sixteen times the
pitch of the note that makes it, but for what is quieter than a thousandth of
that note.

#### Scenario: Building

- **WHEN** a player builds an army on any level without starting a fight
- **THEN** the chords under its theme are heard as low notes only, with no high tone held along with them

#### Scenario: A chord changes

- **WHEN** the harmony of a theme goes from one chord to another
- **THEN** no high tone is heard to move with it

#### Scenario: A fight

- **WHEN** turns play and the theme is in full voice
- **THEN** the same smooth chords are held under it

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
