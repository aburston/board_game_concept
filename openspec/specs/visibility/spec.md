# visibility Specification

## Purpose

Players do not see the whole board. A player always sees their own units, and
sees an enemy unit only while their forces are in contact with it: fighting it,
or with it in sight on one of the squares around a unit. Visibility is
recomputed every turn, so intelligence gathered by contact is current rather
than cumulative.

## Requirements

### Requirement: Players Always See Their Own Units

The system SHALL show a player every unit they own, wherever it stands.

#### Scenario: Listing own units

- **WHEN** a player lists units
- **THEN** all of that player's units are included

#### Scenario: Rendering own units

- **WHEN** a player renders the board
- **THEN** their own units are drawn with their symbols

### Requirement: Enemy Units Are Hidden Until Contact

The system SHALL hide enemy units from a player until one of that player's units
has engaged them or has them in sight, as `A Unit Sees The Squares Around It`
describes. Either is contact.

The one exception is a flag: the square a flag carrier stands on, and the
player it belongs to, SHALL be shown to every player without contact, as
`flag-carrier` describes. Nothing else about that unit SHALL be shown - not
its name, its type, its symbol or its statistics - so what is disclosed is
where to go rather than what will be met.

#### Scenario: Unseen enemy is not listed

- **WHEN** a player lists units and no unit of theirs has engaged a given enemy unit or has it in sight
- **THEN** that enemy unit is not included

#### Scenario: Unseen enemy is not drawn

- **WHEN** a player renders the board
- **THEN** squares holding enemy units they have not seen are drawn as empty

#### Scenario: An enemy flag is shown without contact

- **WHEN** a player lists the flags and has made no contact
- **THEN** each enemy flag's square and owner are given

#### Scenario: The unit carrying it is still hidden

- **WHEN** a player is shown an enemy flag's square and has made no contact with the
  unit carrying it
- **THEN** that unit is not among the units they are shown
- **AND** the square is drawn as holding a flag rather than as holding a unit

### Requirement: Contact Establishes Visibility

The system SHALL record mutual visibility between units that contest a
square, whether or not either lands a blow: a unit that walks into another,
or collides with it head on, has met it, even when neither has an attack to
strike with or the energy to pay for one. A unit SHALL be recorded as seen at
most once by any one unit, however many attacks the two exchange while
resolving the turn.

#### Scenario: Combat reveals both units

- **WHEN** two units attack each other in a contested square
- **THEN** each unit records the other as seen
- **AND** each unit's owner can subsequently list the other unit

#### Scenario: A contest without a blow reveals both units

- **WHEN** two units that cannot strike contest a square
- **THEN** each unit records the other as seen
- **AND** each army's map holds the other's square as an enemy's

#### Scenario: A drawn-out fight reveals each unit once

- **WHEN** two units exchange attacks over several rounds in one turn
- **THEN** each unit records the other as seen exactly once

### Requirement: Visibility Is Recomputed Each Turn

The system SHALL clear all recorded contacts at the start of each turn
resolution, so that visibility reflects only contact made in the current turn.

#### Scenario: Contacts cleared before resolution

- **WHEN** a turn begins resolving
- **THEN** every unit's record of units it has seen is cleared before movement and combat run

#### Scenario: Enemy lost after disengaging

- **WHEN** a player saw an enemy unit last turn and made no contact with it this turn
- **THEN** that enemy unit is no longer listed for that player

### Requirement: Per-Player Board Views Are Published

The system SHALL write each player a view of the board limited to what that
player may see, and a client SHALL render and list from that view alone, rather
than in preference to a fuller board it also holds. A view SHALL name each unit
it reveals once, however many of that player's units made contact with it, and
SHALL name the turn it describes.

#### Scenario: Publishing player views

- **WHEN** the server finishes resolving a turn
- **THEN** it writes a per-player view containing that player's own units and the enemy units they have seen
- **AND** the view names the turn number it describes

#### Scenario: Client prefers its published view

- **WHEN** a client has a published view available
- **THEN** it renders and lists units from that view
- **AND** it holds no fuller board to render from instead

#### Scenario: A client with no view yet

- **WHEN** a client loads a game for which no view has been published
- **THEN** it shows only the units that player has deployed this session

#### Scenario: An enemy engaged by several units is named once

- **WHEN** more than one of a player's units engages the same enemy unit in a turn
- **THEN** the player's view names that enemy unit once
- **AND** the client reading that view reports it as a single unit

### Requirement: Observers See Everything

The system SHALL grant the neutral observer an unrestricted view of the board
and of all units, without belonging to any player.

#### Scenario: Observer listing

- **WHEN** the observer lists units or renders the board
- **THEN** all units are shown regardless of ownership or contact

### Requirement: A Session Is Given Only What It May See

The system SHALL give a player's session only the state that player is entitled
to see. A player's session SHALL NOT hold, read, or be able to derive the
position, statistics or existence of any unit that player has not seen, and
SHALL NOT read the authoritative record of the whole board. Hiding a unit at the
point it is displayed is not sufficient.

#### Scenario: A client does not read the shared board

- **WHEN** a client loads a game
- **THEN** it builds its board from that player's own published view
- **AND** it does not read the authoritative record of all units

#### Scenario: An unseen enemy is not in the session at all

- **WHEN** a player's session is loaded and an enemy unit has not been seen by any of their units
- **THEN** the session holds no record of that unit, its square, or its statistics

#### Scenario: The observer is unaffected

- **WHEN** the observer loads a game
- **THEN** it reads the authoritative record and sees every unit

### Requirement: An Account Of A Turn Is Bounded By Whose Units Were In It

The system SHALL tell a seat what a turn did to and by its own units, and
SHALL NOT tell it what other players' units did to each other. An entry SHALL
reach a seat only where one of that seat's own units was in it.

Every entry that names a unit SHALL say which players' units it names, and
whether an entry reaches a seat SHALL be decided from that. It SHALL NOT be
decided by matching the names a seat owns against the names an entry mentions:
a name has only to be unique within one player's own units, so two players who
chose the same name would each read the other's entries about it.

An account of a turn is a way of learning where somebody is, and what two
other players did to each other is theirs. Being able to see both of them is
not being in the fight: a seat standing beside a contest it took no part in
used to read every blow struck in it.

An entry that names no unit — a square being contested, emptied or shared —
SHALL reach a seat only where that seat was already told about something else
at the same square, so it reads as context for a fight the seat was in.

What a square **came to** SHALL be told the same way rather than by who it
names: a unit being destroyed or taken off the board reaches everyone who was
in that fight. A unit falling in front of you is not something that can be
kept from you, and `destroyed` names only the unit that fell — so the rule
above would otherwise withhold from a player the kill they had just made.

#### Scenario: My own unit

- **WHEN** a seat's unit strikes, is struck, moves or is destroyed
- **THEN** that seat is told, and told which unit did it

#### Scenario: Two players who chose the same unit name

- **WHEN** two players each hold a unit called `scout` and one of them is
  placed, moved or struck
- **THEN** only that unit's own player is told of it
- **AND** the other is told nothing, though the name is one they hold too

#### Scenario: A fight between units of the same name

- **WHEN** two players' units, both called `scout`, fight each other
- **THEN** each player is told what its own unit struck and what struck it
- **AND** neither is told anything the other's unit did to a third player

#### Scenario: Two enemies fighting in sight

- **WHEN** two other players' units fight and this seat can see both
- **THEN** this seat is told nothing of what they did to each other

#### Scenario: Two enemies fighting out of sight

- **WHEN** two other players' units fight and this seat can see neither
- **THEN** this seat is told nothing of it, including that a square was
  contested

#### Scenario: Half a fight

- **WHEN** two other players' units fight and this seat can see only one of them
- **THEN** this seat is told nothing of it

#### Scenario: A fight this seat is in with two others

- **WHEN** three players contest one square and this seat is one of them
- **THEN** this seat is told what its own unit struck and what struck it
- **AND** is not told what the other two did to each other
- **AND** is told the square was contested, because it was in it

#### Scenario: A kill the seat made

- **WHEN** a seat's unit destroys another player's unit
- **THEN** that seat is told the unit was destroyed, though the entry names
  only the unit that fell

#### Scenario: A kill in a fight the seat was not in

- **WHEN** a unit is destroyed in a fight this seat had no unit in
- **THEN** this seat is told nothing of it

#### Scenario: The observer

- **WHEN** the observer reads what a turn did
- **THEN** it is told all of it

### Requirement: Enemy Unit Types Are Disclosed By Contact

The system SHALL disclose an enemy unit type to a player only through contact
with a unit of that type, on the same terms as the unit itself. A player SHALL
NOT be shown the types another player has defined merely because that player is
registered in the game.

#### Scenario: Types of an enemy never met

- **WHEN** a player lists unit types and none of their units has made contact with an enemy
- **THEN** only their own types are listed

#### Scenario: The type of an enemy just fought

- **WHEN** a player's unit exchanges attacks with an enemy unit in a turn
- **THEN** that enemy unit's type is listed for that player
- **AND** it is listed with the statistics its owner designed it with, rather than with the state the unit happened to be in when it was met

#### Scenario: The type of an enemy no longer in contact

- **WHEN** a player made no contact with any unit of an enemy type this turn
- **THEN** that type is no longer listed among the types they are in contact
  with
- **AND** it remains among the types they have met, as `A Design Once Met Is
  Remembered` describes

#### Scenario: A flag discloses no type

- **WHEN** a player is shown the square an enemy flag is on
- **THEN** the type of the unit carrying it is not listed for them

### Requirement: A Design Once Met Is Remembered

The system SHALL keep, for each player, every enemy type that player has met,
with the statistics its owner designed it with and the turn it was first met
on, and SHALL keep it after contact with that type is lost.

What is kept here SHALL be the design and nothing else. The published list of
designs met SHALL NOT record where any unit was, which units were met, or how
many there were. Where an enemy was met, and when, is kept on the army's map
for the army's controllers to read, as `An Army Remembers Where It Has Been
And What It Met` states; it is the army's memory of its own contacts rather
than a disclosure.

A player who has fought a design and cannot afterwards say what it was built
with is being asked to keep notes on paper, which is not a rule of the game.

#### Scenario: A type met stays known

- **WHEN** a player has met an enemy type and later makes no contact with it
- **THEN** that type is still among the types they have met
- **AND** it reads with the statistics its owner designed it with

#### Scenario: A type never met is not known

- **WHEN** a player has made no contact with any unit of an enemy type
- **THEN** that type is not among the types they have met

#### Scenario: What is remembered says nothing about position

- **WHEN** a player reads the types they have met
- **THEN** no square, no unit name and no number of units is given

#### Scenario: A session entitled to the whole game

- **WHEN** the observer reads the types it has met
- **THEN** every type in the game is given, having been seen by definition

### Requirement: Destroyed Units Are A Marked Casualty Record

The system SHALL continue to show a player their own destroyed units, marked as
destroyed and off the board, so that they can see what they have lost. An enemy
unit destroyed in a turn in which the player made contact with it SHALL appear
in that player's view for that turn only, marked the same way. A destroyed unit
SHALL NOT be drawn on any square.

#### Scenario: A player's own casualties

- **WHEN** a player lists units after one of theirs has been destroyed
- **THEN** that unit is listed, marked destroyed and off the board

#### Scenario: Casualties are not drawn

- **WHEN** a player renders the board
- **THEN** no destroyed unit is drawn on any square

#### Scenario: An enemy destroyed in contact

- **WHEN** a player's unit destroys an enemy unit in a turn
- **THEN** that enemy unit appears in the player's view for that turn, marked destroyed

#### Scenario: An enemy casualty drops out next turn

- **WHEN** a further turn is resolved in which the player made no contact with that enemy
- **THEN** the destroyed enemy unit is no longer listed for them

### Requirement: An Army Remembers Where It Has Been And What It Met

The system SHALL keep for each player, beside the view it publishes, a map of
the board as that player's army knows it, as `unit-program` describes, and
SHALL give it to the player's controllers and to nobody else's. The map SHALL
disclose nothing a contact did not disclose at the time: what it adds is
memory, stamped with the turn.

#### Scenario: What the map holds

- **WHEN** a player's map is read
- **THEN** it holds the squares friendly units have stood on or seen and when, the enemies they have fought or seen with where and when and the design contact revealed, and every standing flag

#### Scenario: The map is the army's

- **WHEN** a player's unit fights an enemy, or ends a turn with one in sight
- **THEN** that player's map holds that enemy, its design and the turn, on the square it stands on, from the next turn
- **AND** no other player's map does

#### Scenario: The map outlives contact

- **WHEN** a player's units lose contact with an enemy
- **THEN** the published view no longer lists it
- **AND** the player's map still holds where and when it was last met

#### Scenario: The map is not shown to another seat

- **WHEN** another seat, or an enemy controller, reads anything the game offers
- **THEN** nothing of this player's map is in it

### Requirement: Programs Are Never Disclosed

The system SHALL never show a type's program, its compute or its units'
controller traces to any seat but its owner. Contact SHALL disclose a type's
attack, health and energy as it does today, and nothing of how its units
think. The observer MAY read every seat's traces and programs, as it reads
everything.

#### Scenario: The type of an enemy just fought

- **WHEN** a player's unit fights an enemy and its type is disclosed
- **THEN** the disclosure holds its attack, health and energy
- **AND** neither its compute nor its program

#### Scenario: The replay withholds the other seat's thinking

- **WHEN** a seat reads any turn of the record
- **THEN** it reads no other seat's traces, programs or compute

### Requirement: The Replay Shows The Whole Board Once The Game Is Resolved

The system SHALL show every seat, once the game has been resolved to its end,
the whole board at every turn of the record - every unit of every player as
the observer sees them - because nothing a finished game shows can be used
against anyone. A seat SHALL also be able to read, for any turn, the board as
its own army knew it at that turn, so that a player can see what their
programs saw. A campaign fight of a hardcore save is the exception: its
opponent is met again, so what it shows can be used, and it SHALL be shown only
as `campaign-hardcore` describes.

#### Scenario: A seat replays a finished game

- **WHEN** a player reads turn 12 of a finished game's record
- **THEN** every unit on the board after turn 12 is shown, whichever player it belongs to

#### Scenario: What my army knew

- **WHEN** a player asks for turn 12 as their army knew it
- **THEN** they are shown their map as it stood when turn 12 was resolved: known squares, remembered enemies with their stamps, friends and flags, and nothing else

#### Scenario: A hardcore fight

- **WHEN** the player of a hardcore save reads a turn of a finished fight
- **THEN** only what their army knew after that turn is shown

### Requirement: A Sprite Is Disclosed Where A Symbol Is

The system SHALL give a session a type's or a unit's sprite exactly where it
gives that type's or unit's symbol, and nowhere else.

#### Scenario: A design that has been met

- **WHEN** a player reads the enemy designs they have met
- **THEN** each is given with its sprite as well as its symbol

#### Scenario: An enemy flag whose carrier has not been met

- **WHEN** a player is shown an enemy flag's square and has not engaged its carrier
- **THEN** no sprite is given for it

### Requirement: A Unit's Number Is Not A Count Of The Enemy

The number that tells a unit from others of its type SHALL be given to a
session for its own units, and for every unit once the game is resolved or to
a session entitled to the whole game. Before that it SHALL NOT be given for
an enemy unit, since it would say how many of the type there are.

#### Scenario: An enemy before the game is resolved

- **WHEN** a seat's published view holds an enemy unit and the game is not resolved
- **THEN** no number is given for that unit

#### Scenario: A resolved game

- **WHEN** any seat reads a turn of a resolved game's record
- **THEN** every unit in it is given with its number

### Requirement: A Unit Sees The Squares Around It

At the end of each turn every unit standing on the board SHALL see the eight
squares around its own, diagonals included, as far as they are on the board.
An enemy unit standing on one of them SHALL be in contact with it as one it
fought that turn is, and SHALL be disclosed on the same terms. Sight SHALL NOT
depend on the unit's type, energy or orders, nor on whether it sleeps.

#### Scenario: An enemy comes alongside

- **WHEN** a turn ends with two enemy units on neighbouring squares, and they have not fought
- **THEN** each player's view holds the other's unit, with its type, attack, health and energy

#### Scenario: An enemy at a corner

- **WHEN** a turn ends with an enemy unit one column and one row from a player's unit
- **THEN** that player's view holds the enemy unit

#### Scenario: Two squares away

- **WHEN** a turn ends with an enemy unit two columns from the nearest of a player's units, which fought nothing
- **THEN** that player's view does not hold the enemy unit

#### Scenario: A wall keeps watch

- **WHEN** an enemy unit ends a turn beside a Wall
- **THEN** the Wall's player is shown that unit

#### Scenario: An enemy passes on

- **WHEN** an enemy that was in sight ends the next turn two squares or more from every unit of the player, having fought none of them
- **THEN** the player's view no longer holds it

#### Scenario: Both step onto the square between them

- **WHEN** two enemy units with one free square between them both step onto it
- **THEN** they fight there on that turn, neither having been shown to the other's player before it

### Requirement: Sight Is Not A Fight

Seeing an enemy SHALL cost no energy, strike no blow and wake no sleeping unit.
It SHALL NOT be reported as an event of the turn, and SHALL NOT count as
something happening when a quiet game is stopped.

#### Scenario: A sleeping unit

- **WHEN** an enemy ends a turn beside a sleeping unit and does not fight it
- **THEN** the unit sleeps on
- **AND** its player is shown the enemy

#### Scenario: Two units that stand side by side

- **WHEN** two enemy units stand beside each other, neither moves or fights, and nothing else on the board changes
- **THEN** the game stops as one whose state repeated
