# default-army Delta

## MODIFIED Requirements

### Requirement: Every Registered Player Is Given The Default Catalogue

The system SHALL give every player registered in a game a catalogue of eight
unit types, a game that is a campaign fight excepted: its seats SHALL be
given no catalogue, and SHALL hold the types the campaign gives them and no
other. Each SHALL be a type as any other, and SHALL cost the sum of its
four statistics like any other. Each type with compute SHALL carry a default
program, so that a player who changes nothing fields an army that plays.

No type in the catalogue SHALL be drawn with the glyph an empty square is
drawn with, because a unit a player cannot tell from a bare square is a unit
they cannot see on their own board.

The catalogue SHALL be:

| Name   | Symbol | Attack | Health | Energy | Compute | Cost | Move fare | Default program |
|--------|--------|--------|--------|--------|---------|------|-----------|-----------------|
| Wall   | `W`    | 0      | 10     | 0      | 0       | 10   | 3         | none: no controller |
| Scout  | `o`    | 0      | 2      | 12     | 6       | 20   | 1         | explorer: walks to the nearest unknown square, stepping round its own units, the enemies its army knows of and the board's edge, a step aside when the way is blocked; sleeps when there is nothing left to find, or when twenty turns have not brought it nearer to what it is looking for |
| Pawn   | `p`    | 1      | 4      | 2      | 3       | 10   | 1         | vanguard: steps towards the enemy's edge when it can afford a step and a strike, never onto one of its own, and fights what it walks into; sleeps a turn otherwise |
| Runner | `r`    | 2      | 4      | 10     | 5       | 21   | 1         | hunter: walks to the nearest enemy flag, round its own units, fighting what it meets |
| Line   | `L`    | 3      | 6      | 12     | 4       | 25   | 2         | hunter |
| Lance  | `!`    | 8      | 2      | 10     | 4       | 24   | 1         | hunter |
| Keep   | `K`    | 1      | 10     | 5      | 8       | 24   | 3         | warden: holds its square, sleeping a hundred turns at a time, and strikes back when woken |
| Heavy  | `H`    | 5      | 10     | 15     | 4       | 34   | 3         | hunter |

The default programs SHALL be written in the instruction set `unit-program`
defines, SHALL be deterministic, and SHALL each fit the tick cap of the type
that carries them on every turn. The hunter SHALL sleep when it cannot afford
both a step and a strike, so that it arrives able to fight, and SHALL sleep a
turn rather than hold when both ways round stand its own units, so that
waiting for the way to clear costs nothing. The vanguard SHALL never step
onto a square one of its own stands on.

Defining a type spends nothing, so the catalogue SHALL cost a player nothing
until they deploy a unit of one of its types.

The catalogue SHALL be the player's own. A player SHALL be able to redefine
any of its types under the same name, with a program of their own or none,
define types of their own alongside it, and never deploy the ones they do not
want.

#### Scenario: A player is registered

- **WHEN** a player is registered in a game
- **THEN** they hold the eight catalogue types
- **AND** each has the statistics and the default program named above

#### Scenario: The catalogue is free until it is used

- **WHEN** a player has been given the catalogue and has deployed nothing
- **THEN** they have spent none of their budget

#### Scenario: A player redefines a catalogue type

- **WHEN** a player defines a type named `Heavy` with statistics and a program of their own
- **THEN** the type named `Heavy` holds the statistics and program they gave it
- **AND** the rest of the catalogue is unchanged

#### Scenario: A player adds to the catalogue

- **WHEN** a player defines a type under a name the catalogue does not use
- **THEN** they hold that type as well as the eight

#### Scenario: A seat that changes nothing plays

- **WHEN** two players commit the stock army unchanged
- **THEN** the game is resolved with every unit running its type's default program
- **AND** at least one unit of each army moves on the first turn of play

#### Scenario: The whole army gets out

- **WHEN** two players commit the stock army unchanged
- **THEN** every unit of each array with a controller, the Keeps excepted, stands on a square other than the one it was seeded on at some turn within the first twenty turns of play

#### Scenario: A blocked hunter costs nothing

- **WHEN** a unit running the hunter finds one of its own both ways round on a turn
- **THEN** it sleeps that turn and pays no energy for the thinking beyond the ticks it took to find out

#### Scenario: A campaign fight's seats hold only what they bring

- **WHEN** a step of a campaign is fought
- **THEN** each seat of the fight holds the types its side brought to it and none of the catalogue's

### Requirement: The Default Deployment Is Given Only Where It Fits

The system SHALL deploy the default array only in a game of exactly two
players whose board has room for it inside each player's placement area.
It SHALL NOT be deployed in a campaign fight.
Where it does not fit, no unit SHALL be deployed and no flag SHALL be set, and
the player SHALL still be given the catalogue.

A player who was given no deployment SHALL set up as they always did: design,
deploy and carry the flag by hand.

#### Scenario: A game of three players

- **WHEN** three players are registered in a game
- **THEN** none of them is given the default array
- **AND** each of them holds the catalogue

#### Scenario: A game of one player

- **WHEN** one player is registered in a game
- **THEN** they are given no default array
- **AND** they hold the catalogue

#### Scenario: A board too small for the array

- **WHEN** a two-player game's board is too small to hold the array inside a
  player's placement area
- **THEN** that player is given no default array
- **AND** they hold the catalogue
- **AND** they can deploy by hand as they always could

#### Scenario: Setting up by hand after no deployment

- **WHEN** a player who was given no array designs a type, deploys a unit and
  carries the flag
- **THEN** the setup is committed as any hand-made setup is

#### Scenario: A campaign fight is not seeded

- **WHEN** a step of a campaign is fought on the default board
- **THEN** neither seat is given the default array
- **AND** the units on the board at the first turn are those of the player's formation and the step's opponent and no other
