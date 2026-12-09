# unit-program Delta

## ADDED Requirements

### Requirement: The Machine Runs Compiled Forth

The machine's program SHALL be Forth text of the word set these requirements
name, produced by the language's compiler from a type's source and stored
with the type; no player SHALL be asked to write it. The same machine code,
run against the same snapshot, memory and inbox, SHALL give the same result.

#### Scenario: Machine code is what runs

- **WHEN** a type's units think
- **THEN** they run the machine code stored with the type, not a fresh compilation of its source

#### Scenario: Forth is not a program

- **WHEN** a player sets `north move` as a program
- **THEN** it is refused, naming line 1, as C that does not parse

## MODIFIED Requirements

### Requirement: A Type Carries A Program

The system SHALL let a unit type with compute above 0 carry a program, set
during setup and fixed when its owner's setup is committed, and SHALL run it
for every unit of the type on every turn the unit is on the board, awake and
not destroyed. A program SHALL be source in the language `program-language`
defines, stored with the machine code it compiled to, and MAY be empty. A
type with compute 0 SHALL carry no program, having no controller to run one.

#### Scenario: Setting a program on a type

- **WHEN** a player sets a program on one of their types during setup
- **THEN** every unit of that type runs its machine code from the first turn of play

#### Scenario: A type with a controller and no program

- **WHEN** a type with compute above 0 carries no program
- **THEN** its units are legal and do nothing of their own accord

#### Scenario: A program on a type with no controller

- **WHEN** a player sets a program on a type with compute 0
- **THEN** it is refused, saying the type has no controller

#### Scenario: A program is fixed at commit

- **WHEN** a player's setup has been committed
- **THEN** setting a program on any of their types is refused, as redefining a type is

#### Scenario: Redefining a type replaces its program

- **WHEN** a player redefines a type under its own name during setup
- **THEN** its units run the program the redefinition carries, or none if it carries none

### Requirement: Every Word Has One Published Cost

The system SHALL execute exactly the words the requirements below name, each
costing the ticks they state, and SHALL charge no word by what it returns,
by the turn, or by the board. A number, a constant's name and a variable's
name SHALL cost 1 tick each. Nothing in the set SHALL read anything but the
board as the turn began, the army's map, the flags and the unit's own
stacks, memory and inbox; nothing SHALL yield a random number or the clock.

#### Scenario: A sensor's cost does not depend on its answer

- **WHEN** `nearest-enemy` is run with twelve enemies on the map and again with none
- **THEN** it costs 4 ticks both times

#### Scenario: The same board gives the same orders

- **WHEN** the same program is run twice against the same snapshot, memory and inbox
- **THEN** it gives the same order, says the same words, and spends the same ticks

#### Scenario: A loop costs what it runs

- **WHEN** a `begin ... until` loop goes round ten times
- **THEN** the ten `until`s and everything inside them are counted in the ticks

#### Scenario: A line is priced by its words

- **WHEN** a line of machine code reads `pos dist 3 <`
- **THEN** its cost is 4 ticks: 1 for each word, and a source line is priced by the words compiled from it

### Requirement: A Controller Halts At The Cap

A controller SHALL halt for the turn when its program has spent, within that
turn, the ticks a point of compute buys times the type's compute, so that
thinking never costs more than 1 energy in one turn, and SHALL halt when the
meter would charge energy the unit does not have. A halted controller SHALL
leave the unit with no order for the turn, whatever `move` it had run, and
the halt SHALL be recorded in the unit's trace with the source line it
stopped on and the machine word.

#### Scenario: Thinking within a turn

- **WHEN** a unit with compute 5 spends five times the ticks a point buys in one turn
- **THEN** it pays 1 energy and halts at that tick

#### Scenario: Thinking when the energy is gone

- **WHEN** a unit with 0 energy runs a program whose ticks would fill the meter
- **THEN** it halts at the word that would have filled it
- **AND** it gives no order this turn

#### Scenario: A halted program's order is dropped

- **WHEN** a program runs `move(NORTH)` and then halts at the cap
- **THEN** the unit holds this turn
- **AND** its trace says it halted and on which source line

### Requirement: Thinking Is Paid For Through The Meter

The system SHALL keep, for each unit with a controller, a tick meter whose
capacity is the ticks a point of compute buys times the type's compute. Ticks
a program spends SHALL be added to it; each time it reaches capacity the unit
SHALL pay 1 energy and the meter SHALL be reduced by its capacity, carrying
the remainder across turns, so that no tick is free. The energy SHALL be
charged in the think phase, before movement. A type SHALL still cost the sum
of its four statistics, and the ticks a point buys SHALL be one published
number for the whole game.

#### Scenario: A small program over several turns

- **WHEN** a point buys a hundred ticks and a unit with compute 2 spends 60 ticks on each of four turns
- **THEN** it pays 1 energy on the fourth turn, when the meter reaches 200
- **AND** 40 ticks carry into the fifth turn

#### Scenario: Thinking leaves less for the fare

- **WHEN** a unit with 1 energy pays 1 energy to the meter and has ordered a move whose fare is 1
- **THEN** the move is refused for want of energy, as a move the unit cannot pay for is

#### Scenario: Compute buys ticks

- **WHEN** a point buys a hundred ticks and two units run the same 300-tick program every turn, one with compute 3 and one with compute 6
- **THEN** the first pays 1 energy a turn and the second 1 energy every two turns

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
- **THEN** nothing of any other seat's controllers is in it: not their ticks, their orders, their words or their programs

### Requirement: A Program May Call A Subroutine

`: name ... ;` SHALL define `name` as a subroutine: `name` (1 tick) runs its
body; `;` and `exit` (1 tick each) return to the word after the use. Calls
SHALL nest sixteen deep on the return stack, which `>r` shares; a seventeenth
call, or a `>r` that would overfill it, SHALL halt the controller as a fault.
`exit` outside a definition SHALL end the run. A definition SHALL NOT hold
another or use its own name; the compiler SHALL emit a function as one
definition and refuse what breaks these rules.

#### Scenario: A call and a return

- **WHEN** machine code defines `: step north move ;` and runs `step`
- **THEN** the body runs and the program continues at the word after `step`
- **AND** the use and the `;` cost 1 tick each, and what runs between them costs what it costs

#### Scenario: Calls nest

- **WHEN** a definition uses another defined word
- **THEN** each return comes back to the word after the use that reached it

#### Scenario: An early return

- **WHEN** a definition runs `exit` inside an `if ... then`
- **THEN** the rest of the definition is skipped and the program continues after the use

#### Scenario: A stray return

- **WHEN** machine code runs `exit` outside any definition
- **THEN** the run ends, as at `halt`, keeping whatever order it had set

#### Scenario: Calls too deep

- **WHEN** machine code's seventeenth nested call is reached
- **THEN** the controller halts at that use, the unit has no order this turn, and the trace records the halt

#### Scenario: The stack does not outlive the run

- **WHEN** a program ends a run inside a definition, by `halt` or `sleep`
- **THEN** the next run begins with nothing to return to

#### Scenario: A definition inside a definition

- **WHEN** machine code opens a `:` before the last one's `;`
- **THEN** the machine refuses it, naming the line

## REMOVED Requirements

### Requirement: A Program Is Forth Source

**Reason**: a program is C; the Forth the machine runs is produced by the
compiler and stored with the type.
**Migration**: `program-language`'s "A Program Is A Subset Of C" states the
source; "The Machine Runs Compiled Forth" above states the machine's side.

### Requirement: A Program's Form Is Checked When It Is Set

**Reason**: what is checked when a program is set is the language's, and the
machine's faults on its stacks are refused statically by the compiler.
**Migration**: `program-language`'s "A Program Is Checked When It Is Set".
