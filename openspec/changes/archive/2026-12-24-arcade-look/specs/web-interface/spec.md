# Spec Delta

## ADDED Requirements

### Requirement: The Interface Has One Dark Scheme

The system SHALL draw every screen in one dark arcade scheme, whatever scheme
the browser asks for. Text SHALL have a contrast of at least 4.5 to 1 with
what is behind it, and sprites, blocks and icons at least 3 to 1.

#### Scenario: A browser set to light

- **WHEN** the interface is opened in a browser that prefers a light scheme
- **THEN** it is drawn in the dark one

#### Scenario: Contrast

- **WHEN** the colours used for text, players and statistics are measured against the backgrounds they are drawn on
- **THEN** each meets the contrast stated

### Requirement: Headings Are Pixel-Drawn And Everything Else Is Plain

The system SHALL draw screen headings in a pixel style, and SHALL keep
programs, tables, forms and sentences in a plain readable face. A heading
SHALL still be read out, and found by its text, as a heading.

#### Scenario: A heading read out

- **WHEN** a screen reader reaches a heading
- **THEN** it reads the heading's words once, as a heading

#### Scenario: A heading on a narrow screen

- **WHEN** a heading is wider than the screen
- **THEN** it wraps between words rather than pushing the page sideways

### Requirement: A Unit Is Drawn As Its Sprite

The system SHALL draw every unit as its sprite, in the sprite's own colours
and the right way up, on the board, in the armoury and in the forces list. A mark that
is not a sighting of a unit - a flag whose carrier is unmet, an enemy an army
only remembers - SHALL NOT be drawn as a sprite.

#### Scenario: Two types on the board

- **WHEN** a Runner and a Keep are on the board
- **THEN** each is drawn with its own type's sprite rather than a letter

#### Scenario: A remembered enemy

- **WHEN** the replay shows what an army knew and that army remembers an enemy
- **THEN** the memory is drawn as a mark with its turn and not as a sprite

#### Scenario: A unit read out

- **WHEN** a unit is pointed at or read out
- **THEN** its name, type, owner and statistics are given in words

### Requirement: A Frame Says Whose A Unit Is

The system SHALL frame each unit's square in its player's colour, the seat's
own in an unbroken line and an enemy's in a broken one, and SHALL use a
player's colour for nothing but ownership. In a game of three or more players,
and to a watching session, each unit SHALL also carry its player's number. To
a watching session every frame SHALL be unbroken.

#### Scenario: Two players

- **WHEN** a seat's board in a two-player game is drawn
- **THEN** its own units have unbroken frames in one colour and the enemy's have broken frames in another

#### Scenario: Without colour

- **WHEN** a seat's board is seen with no colour at all
- **THEN** its own units can still be told from the enemy's

#### Scenario: Three players

- **WHEN** a board holding three players' units is drawn
- **THEN** each unit shows the number of the player it belongs to

#### Scenario: Watching

- **WHEN** the observer watches a game
- **THEN** each unit shows the number of the player it belongs to

### Requirement: Each Unit Is Drawn Apart And Numbered

The system SHALL draw everything belonging to a unit within its own square,
touching no neighbour, and SHALL show the unit's number among its type's units
where the session is given it. Units of a type SHALL be numbered from 1 in
name order, destroyed ones included, so that after the setup is committed a
unit's number never changes.

#### Scenario: Neighbouring units

- **WHEN** units stand on squares beside one another
- **THEN** there is a visible gap between what is drawn for each

#### Scenario: Two of a type

- **WHEN** a player has `runner1` and `runner2` on the board
- **THEN** one is numbered 1 and the other 2

#### Scenario: One of them destroyed

- **WHEN** `runner1` is destroyed
- **THEN** `runner2` is still numbered 2 on every later turn

### Requirement: Every Point Is Its Own Block

The system SHALL draw a statistic as separate blocks with a visible gap
between each, one block to a point, and never as a continuous bar. A value of
ten or more in energy SHALL be drawn as tens and ones, a ten's block differing
from a one's in shape. Zero SHALL be drawn as a mark that is not a block.

#### Scenario: A small value

- **WHEN** a statistic of 4 is drawn
- **THEN** four separate blocks are drawn

#### Scenario: Energy in tens and ones

- **WHEN** an energy of 34 is drawn
- **THEN** three blocks worth ten and four worth one are drawn

#### Scenario: Nothing left

- **WHEN** a unit's energy is 0
- **THEN** no block is drawn and a mark shows that it is nothing rather than unknown

#### Scenario: The widest board on a phone

- **WHEN** a board ten squares wide is drawn on a screen 360 pixels wide
- **THEN** the blocks of a health of 10 can still be counted

### Requirement: Each Statistic Has Its Own Icon, Colour And Row

Attack, health, energy and compute SHALL each have an icon and a colour, the
same on every screen, and SHALL each be drawn in a row apart from the others.
Where there is no room for icons, as on the board, health SHALL always be
above energy. Each icon SHALL have its statistic's name in words for a reader
and on a touchscreen.

#### Scenario: Reading a design

- **WHEN** a type is listed in the armoury
- **THEN** each of its four statistics has its own icon and row of blocks, with its figure beside it

#### Scenario: On a touchscreen

- **WHEN** the armoury or the forces list is used with no pointer
- **THEN** what each icon stands for can be read

#### Scenario: An enemy's compute

- **WHEN** an enemy unit or design is listed for a seat
- **THEN** its attack, health and energy are drawn and nothing is said of its compute

### Requirement: Every Unit's Energy Is Shown On The Board

The system SHALL draw, on the board, the energy each unit has left as blocks,
for an enemy's unit the seat can see as well as for its own. What the unit was
designed with SHALL be given in words in its description and in the forces
list.

#### Scenario: A unit that has spent energy

- **WHEN** a unit designed with 10 energy has 7 left
- **THEN** seven blocks are drawn for its energy
- **AND** its description says 7 of 10

#### Scenario: A unit whose energy is not known

- **WHEN** a unit's energy is not known to the session
- **THEN** neither blocks nor the mark for nothing are drawn for it

### Requirement: The Budget Is Drawn In Blocks

The system SHALL draw the point budget as separate blocks, each worth a whole
number of points that is stated beside them, with the exact points spent, left
and in all given as figures. A block SHALL be lit only if all its points are
left.

#### Scenario: Part of a block left

- **WHEN** a player has 12 points left of 320 and a block is worth 10
- **THEN** one block is lit
- **AND** the figures say 12 left of 320 and that a block is worth 10

### Requirement: A Sprite Is Chosen In The Armoury

The system SHALL let a player pick a type's sprite from pictures of the whole
set while designing it, by pointer or keyboard, showing which is picked by
more than colour. Choosing none SHALL be allowed. The choice SHALL survive a
redraw like the rest of a half-made design.

#### Scenario: Picking a sprite

- **WHEN** a player picks a sprite and defines the type
- **THEN** the type is listed with that sprite and its units are drawn with it

#### Scenario: Picking from the keyboard

- **WHEN** a player reaches the sprites with the keyboard
- **THEN** they can move among them, hear each one's name and pick one

#### Scenario: A refused definition

- **WHEN** a type's definition is refused
- **THEN** the sprite that was picked is still picked

### Requirement: Sprites Shuffle As The Turns Pass

Each sprite SHALL have two frames, and the replay SHALL show one on even turns
and the other on odd ones, so that a turn always looks the same however it was
reached. Nothing SHALL animate while the turn being shown does not change. A
reader who asks for reduced motion SHALL be shown the first frame throughout.

#### Scenario: Stepping forward

- **WHEN** the replay moves from turn 4 to turn 5
- **THEN** every sprite is drawn in its other frame

#### Scenario: Paused

- **WHEN** the replay is paused
- **THEN** no sprite moves

#### Scenario: Reduced motion

- **WHEN** the reader's system asks for reduced motion
- **THEN** every turn is drawn with the first frame

### Requirement: Every Unit's Health Is Drawn Point By Point

The system SHALL draw, for every unit it draws on the board and in the forces
list, one block for each point of health the unit was built with, lit for a
point it still has and empty for one it has lost. Lit and empty SHALL differ
in shape and not only in colour. This SHALL hold for an enemy's unit as for
the seat's own. The figures SHALL be given in the unit's description and in
the forces list.

#### Scenario: A unit that has been fought

- **WHEN** a unit has lost health
- **THEN** what it has left and what it was built with are both shown
- **AND** it is drawn differently from a unit at full health

#### Scenario: On a device with no pointer

- **WHEN** the interface is used on a touchscreen
- **THEN** health is readable without hovering anything

#### Scenario: Health read by counting

- **WHEN** a unit built with 10 health has 7 left
- **THEN** seven lit blocks and three empty ones are drawn

#### Scenario: An enemy nearly finished

- **WHEN** an enemy unit this seat can see has 1 health left of 4
- **THEN** one lit block and three empty ones are drawn
- **AND** the unit is still shown to be an enemy

#### Scenario: A watched board

- **WHEN** a watching session is drawing units coloured by player number
- **THEN** health is drawn in blocks as it is for a seat
- **AND** which player a unit belongs to is still said by its frame's colour and its player's number

## REMOVED Requirements

### Requirement: A Unit's Ring Shows The Energy It Has Left

**Reason**: Units are drawn as sprites with no ring, and energy is counted in
blocks rather than judged from the length and colour of an arc.

**Migration**: `Every Unit's Energy Is Shown On The Board` states what replaces
it. No stored data is involved.

### Requirement: Every Unit's Health Is Shown Against What It Was Built With

**Reason**: It required health to be coloured green, amber and red on one
scale with energy. Health is now counted in blocks and has one colour of its
own, so that colour does not say both how much is left and whose a unit is.

**Migration**: `Every Unit's Health Is Drawn Point By Point` keeps what else it
asked for. No stored data is involved.
