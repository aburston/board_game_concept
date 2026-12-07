# web-interface Delta

## ADDED Requirements

### Requirement: The Armoury Prices A Line By Its Words

In the armoury's program listing, a line SHALL be priced by the ticks of the
words on it, a use of a defined word counting the tick of its call, and a
line that opens a `:` definition SHALL also show the total ticks of the
definition's body. A defining word SHALL cost nothing. The tariff of every
word SHALL be readable from the program editor.

#### Scenario: Pricing a definition

- **WHEN** a player types `: step north move ;` on one line and `step step` on the next
- **THEN** the first line shows the body's total of 3 ticks and the second shows 2

#### Scenario: A variable costs nothing to define

- **WHEN** a player types `variable count`
- **THEN** the line shows no cost

#### Scenario: Reading the tariff

- **WHEN** a player asks to see the word set from the program editor
- **THEN** every word is listed with its stack effect and its ticks

## MODIFIED Requirements

### Requirement: A Program Is Written In The Armoury

The system SHALL let a player write or paste the program of one of their
types in the armoury during setup, listing each line's tick cost beside it
and what the type's compute buys. A line the word set refuses SHALL be
marked where it stands, and the program SHALL NOT be sent until every line
is accepted. Compute SHALL be chosen beside the other three statistics, and
a type whose compute is 0 SHALL be offered no program.

#### Scenario: Writing a program

- **WHEN** a player types a program for one of their types
- **THEN** each line shows its tick cost as it is typed
- **AND** the total ticks of a straight run, the ticks an energy buys and the per-turn cap are shown

#### Scenario: A bad line

- **WHEN** a line holds a word the set does not accept, or leaves a definition or structure open
- **THEN** that line is marked with what is wrong
- **AND** the program is not sent until it is fixed

#### Scenario: A type with no controller

- **WHEN** a type's compute is 0
- **THEN** the armoury offers no program for it, saying it has no controller

### Requirement: A Seat Reads Its Controllers' Traces

The system SHALL show a seat, for the turn being replayed, what each of its
own units' controllers did: ticks spent, energy charged, the order given,
what was said and to whom, any message dropped, whether it slept or was
woken, and whether it halted, at which word and on which line. It SHALL show
no other seat's traces, programs or compute. The observer and the
administrator SHALL see every seat's.

#### Scenario: Reading a trace

- **WHEN** a seat replays a turn
- **THEN** each of its units lists its ticks, energy charged, order, words and any halt for that turn

#### Scenario: A halt is shown where it happened

- **WHEN** a unit's controller halted at the cap or at a fault on that turn
- **THEN** its trace says so and names the word and its line
- **AND** the unit is shown holding

#### Scenario: The other seat's thinking is withheld

- **WHEN** a seat replays a turn
- **THEN** nothing of any other seat's controllers is shown

## REMOVED Requirements

### Requirement: The Armoury Prices Macro Lines By Their Expansion

**Reason**: There are no macros, expansions or headers: the preprocessor is
retired with the register machine.

**Migration**: "The Armoury Prices A Line By Its Words" says how a listing
prices a line and a definition, and makes the word set's tariff readable
where the headers were.
