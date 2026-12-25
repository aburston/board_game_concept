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

While turns are not being played the music SHALL be sparse. When they are, it
SHALL gain a kick, a bass and a melody, and SHALL lose them again within one bar
of the playing being paused or ended. It SHALL go on through both without
beginning again.

#### Scenario: From building to fighting and back

- **WHEN** a player starts a fight, sees it end, and tries again
- **THEN** the kick, bass and melody come in with the fight and leave after it, and the music never stops or restarts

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

What the music does SHALL depend only on where the armies stood at the start, on
the turns already shown, and on how long it has been playing. It SHALL NOT build
towards, or otherwise mark, a coming turn or the end of the record before it is
shown.

#### Scenario: Two fights that end differently

- **WHEN** two fights have the same start and the same first ten turns, and one ends on turn 11 and the other on turn 40
- **THEN** the parts and notes chosen for the first ten turns are the same in both

### Requirement: Every Fight Has Its Own Melody

The melody SHALL be taken from which units stand where on the first turn both
armies are on the board. The same start SHALL always give the same melody, and
nothing about it SHALL be left to chance. Every melody SHALL be in one key.

#### Scenario: The same fight again

- **WHEN** a player fights the same level twice with the same army in the same places
- **THEN** the melody is the same both times

#### Scenario: A unit moved

- **WHEN** the player moves one unit to another square and fights again
- **THEN** the melody is not the same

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
