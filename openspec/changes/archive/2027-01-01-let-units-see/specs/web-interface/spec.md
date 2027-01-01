# Spec Delta

## ADDED Requirements

### Requirement: Sight Is Set And Shown With The Statistics

Wherever a type's statistics are set or shown - the armoury, the workshop, a briefing and
a chosen unit - its sight SHALL be set or shown with them, as blocks with its figure, and
with the points it costs where a cost is shown. A type given sight SHALL be told in words
which of the three it gives up: that it lands no blow, that nothing orders it, or that it
never moves. Where the campaign has not yet brought sight it SHALL NOT be offered.

#### Scenario: Giving a type sight

- **WHEN** a player raises the sight of a type that has an attack and compute to 2
- **THEN** its cost is shown 12 points higher
- **AND** the player is told that it sees, strikes back and thinks, and so never moves

#### Scenario: Taking its attack away

- **WHEN** the player then sets that type's attack to 0
- **THEN** the player is told that it sees, moves and thinks, and lands no blow

#### Scenario: Before the level that brings it

- **WHEN** a player whose campaign has not reached the level that brings sight opens the workshop
- **THEN** no sight is shown to set

#### Scenario: An opposing type that sees

- **WHEN** a player chooses an opposing unit whose type is shown to them and has sight 2
- **THEN** its sight is shown with its attack, health and energy

#### Scenario: From the keyboard and to a reader

- **WHEN** sight is set from the keyboard alone, with a screen reader
- **THEN** it can be raised and lowered, and its figure, its cost and what the type gives up are read out

### Requirement: What An Army Sees Is Drawn

Where a board is drawn as an army knew it, an enemy that was seen SHALL be drawn as a mark
with the turn it was seen: with its attack and health where its design is known, and as
an unknown unit, told apart by more than colour, where it is not. On the whole board of a
replay, choosing a unit that sees SHALL mark the squares it sees.

#### Scenario: An enemy seen and never met

- **WHEN** a seat switches a turn to what its army knew, and an enemy of a type it had not met stood within its sight
- **THEN** that square is drawn with the mark of an unknown unit, and the turn

#### Scenario: An enemy seen whose type was met

- **WHEN** the enemy within sight is of a type the army had met
- **THEN** its mark is drawn with that type's attack and health

#### Scenario: A hardcore fight

- **WHEN** a turn of a hardcore fight is shown on which the player's army saw an enemy it had not met
- **THEN** the same mark is drawn, and a reader is told an unknown unit was seen there

#### Scenario: What a unit sees

- **WHEN** a player chooses, on the whole board of a replay, one of their units that sees
- **THEN** the squares within its sight are marked, and a reader is told how far it sees

## MODIFIED Requirements

### Requirement: What A Seat's Army Knew Is Shown On Request

The system SHALL let a seat switch the replay's board, at any turn, between
the whole board and the board as that seat's army knew it after that turn:
known-empty squares, friends, enemies seen or remembered with the turn they were met
or seen,
flags, and unknown squares drawn as unknown. The observer and the
administrator SHALL be able to choose any seat's knowledge.

#### Scenario: What my army knew

- **WHEN** a seat switches turn 12 to what its army knew
- **THEN** only squares its army had stood on, fought on or seen are drawn as known
- **AND** a remembered enemy is drawn with the turn it was met

#### Scenario: Back to the whole board

- **WHEN** the seat switches back
- **THEN** every unit on the board after turn 12 is drawn
