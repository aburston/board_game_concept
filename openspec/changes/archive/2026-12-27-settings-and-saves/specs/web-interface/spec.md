# Spec Delta

## ADDED Requirements

### Requirement: Multiplayer Is Offered Only Where The Server Offers It

A server SHALL say, to any client that asks who it is signed in as, whether
multiplayer is offered. Where it is not, the interface SHALL show no link to the
lobby or to any game on any screen, and an address of the lobby, an armoury or a
seat SHALL lead to where a player arrives.

#### Scenario: A server that offers it

- **WHEN** a player opens the map or a level on a server started with `bgcapiserver`
- **THEN** the way to multiplayer is there, as before

#### Scenario: A server that does not

- **WHEN** a player opens the map, a level, settings or the result of a fight on a server that does not offer multiplayer
- **THEN** nothing on the screen names multiplayer or leads to it

#### Scenario: By its address

- **WHEN** the lobby's address is opened on a server that does not offer multiplayer
- **THEN** the player is where a save is chosen

## MODIFIED Requirements

### Requirement: A Player Arrives In The Campaign

A player who signs in, or opens the interface at no particular address, SHALL
arrive where a save is chosen, and from there at the furthest level of Basics or
Workshop open in the save they choose, or at the map
once the last of Workshop is won in it. The observer and
the administrator SHALL arrive in the lobby. An address that names a screen
SHALL open that screen. Where multiplayer is offered the campaign SHALL offer the
way to the lobby and the lobby the way to the campaign.

#### Scenario: A new player

- **WHEN** a player signs in for the first time and chooses a save
- **THEN** the first level of Basics is shown

#### Scenario: A returning player

- **WHEN** a player who has won three levels of Workshop in a save chooses it
- **THEN** the fourth is shown, whatever they have won of Basics

#### Scenario: A player who has won them all

- **WHEN** a player who has won the last level of Workshop in a save chooses it
- **THEN** the map is shown, at Freeplay

#### Scenario: The administrator and the observer

- **WHEN** either signs in
- **THEN** the lobby is shown

#### Scenario: An address that names a game

- **WHEN** a player signs in at the address of a seat they hold
- **THEN** that seat is shown and not the campaign

#### Scenario: Going to the lobby

- **WHEN** a player chooses multiplayer from the campaign
- **THEN** the lobby is shown and stays shown when the page is reloaded

### Requirement: A Fight Plays At Once At One Pace

Starting a fight SHALL show it on the level's own board from its first turn,
with nothing more to press, at one pace of two turns a second. While it is
shown for the first time nothing SHALL be offered but to skip to its end and,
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

### Requirement: Playback Waits While The Page Is Hidden

A replay or a fight SHALL stop going forward while its page is hidden from the
viewer or settings is open over it, and SHALL go on from the same turn when it is seen again.

#### Scenario: Another tab

- **WHEN** the viewer goes to another tab on turn 8 and comes back a minute later
- **THEN** turn 8 is still up, and turn 9 follows on the beat

#### Scenario: Settings is opened

- **WHEN** the viewer opens settings on turn 8 of a replay and closes it ten seconds later
- **THEN** turn 8 is still up, and turn 9 follows on the beat
