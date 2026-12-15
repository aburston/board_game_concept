# unit-program Delta

## ADDED Requirements

### Requirement: The Lines A Controller Ran Are Kept With Its Trace

The record SHALL say, with each controller trace, which lines of the
program's source the controller ran on that turn, readable by whoever may
read the trace and by no one else. Recording them SHALL change nothing a run
does: not its ticks, its energy, its order, its messages or its memory.

#### Scenario: The lines that ran are traced

- **WHEN** a seat reads the record of a turn
- **THEN** for each of its own units it reads which lines of the type's program the controller ran on that turn, and a line the run never reached is not among them

#### Scenario: A sleeping unit ran nothing

- **WHEN** a unit sleeps through a turn without being woken
- **THEN** its trace for that turn names no line as run

#### Scenario: Recording changes nothing

- **WHEN** the same game is resolved with the lines recorded and without
- **THEN** every turn's board, events, ticks, energy, orders and messages are the same

#### Scenario: A game recorded before lines were kept

- **WHEN** a seat reads a turn of a game resolved before lines were recorded
- **THEN** the trace is read as it always was, and says nothing of which lines ran

## MODIFIED Requirements

### Requirement: The Controller Trace Is Kept For Its Owner

The system SHALL record, for every unit with a controller on every turn, what
its controller did, as part of the game's record, readable by the unit's
owner and by the observer and by no other seat. Neither a type's program nor
its compute SHALL be readable by another seat: contact discloses a type's
attack, health and energy, and nothing discloses how it thinks.

#### Scenario: Reading a unit's trace

- **WHEN** a seat reads the record of a turn
- **THEN** for each of its own units it reads the ticks spent, the energy charged, the order given, the messages said and any dropped, whether it slept and for how long, whether it was woken, and whether it halted

#### Scenario: A halt is traced

- **WHEN** a controller halts, at the cap or at a fault
- **THEN** its owner reads, against that turn, that it halted and on which line of the source, and the machine word is kept for whoever asks for the machine code

#### Scenario: Another seat's trace is withheld

- **WHEN** a seat reads the record of a turn
- **THEN** nothing of any other seat's controllers is in it: not their ticks, their orders, their words, their programs or the lines they ran
