# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: A Flag's Square Is Shown To Everyone`
- TO: `### Requirement: A Flag's Square Is Shown To Whoever Has Found It`

## ADDED Requirements

### Requirement: An Enemy Flag Is Found By Seeing Or Fighting Its Carrier

Where flags are hidden, a player SHALL find an enemy flag when one of their units ends a turn with its carrier in sight, or fights it. What is found SHALL be known to the whole army from the next turn. The player SHALL go on being told the square it was last found on until one of their units sees that square without it, or the flag falls.

#### Scenario: A scout finds the flag

- **WHEN** a turn ends with an enemy flag carrier within a unit's sight
- **THEN** that unit's player is shown the flag's square
- **AND** every controller of that army can read it on the next turn

#### Scenario: The scout falls

- **WHEN** the only unit that saw a flag is destroyed on a later turn
- **THEN** its player still knows the square the flag was last found on

#### Scenario: The flag has moved on

- **WHEN** a carrier leaves the square it was found on, unseen
- **THEN** the player goes on being told that square
- **AND** once one of their units sees it empty, the flag is again one that has not been found

#### Scenario: The flag falls unseen

- **WHEN** an enemy flag falls in a game of three players, out of sight of a third
- **THEN** the third player is told that it has fallen

## MODIFIED Requirements

### Requirement: A Flag's Square Is Shown To Whoever Has Found It

A game SHALL either show flags or hide them, fixed before it is set up and the
same for every player. Every game SHALL hide them but the campaign levels
`campaign-ladder` says show them.

Where flags are shown, the system SHALL show every player which square each
flag is on and which player it belongs to, whether or not they have made contact
with the unit carrying it. Where they are hidden, a player SHALL be told that
each enemy flag stands and whose it is, and its square only once they have
found it. A player SHALL always be shown the square of their own.

What is disclosed SHALL be the square and the owner and nothing else. The
carrier's name, type, symbol, and its attack, health and energy SHALL stay
hidden until contact discloses them the way it discloses any unit's.

A flag SHALL be shown for as long as its carrier is standing. Once the carrier
is destroyed the flag SHALL be reported as fallen rather than placed on a
square.

Every player in a game that has begun SHALL be reported on, including one
whose carrier never reached the board because its deployment was refused. A
flag that never arrived SHALL be reported as not standing and on no square, so
that a player who is out for want of a flag can be told so.

#### Scenario: An enemy flag out of contact

- **WHEN** a player in a game that shows flags has made no contact with an enemy army
- **THEN** they are told which square that enemy's flag is on
- **AND** which player it belongs to

#### Scenario: What the flag does not disclose

- **WHEN** a player reads an enemy flag whose carrier they are not in contact with
- **THEN** they are not told the carrier's name, type, symbol or statistics

#### Scenario: A flag that moves

- **WHEN** a flag carrier moves and the turn resolves, in a game that shows flags
- **THEN** every player is shown the square it moved to

#### Scenario: The carrier met in person

- **WHEN** a player makes contact with the unit carrying an enemy flag
- **THEN** they learn its type and statistics as contact always discloses them

#### Scenario: A flag that has fallen

- **WHEN** a flag carrier has been destroyed
- **THEN** that flag is reported as fallen and is on no square

#### Scenario: A flag that never arrived

- **WHEN** a player's flag carrier was refused as the first turn resolved
- **THEN** that player's flag is reported as not standing and on no square

#### Scenario: A hidden flag not yet found

- **WHEN** a player in a game that hides flags has never seen or fought an enemy's carrier
- **THEN** they are told that the flag stands and has not been found
- **AND** they are told no square for it

#### Scenario: The two players are told the same rule

- **WHEN** a multiplayer game is set up
- **THEN** each player is told before committing that enemy flags are hidden
