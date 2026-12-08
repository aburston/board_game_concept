# web-interface Delta

## ADDED Requirements

### Requirement: The Armoury Prices A Line By What It Compiles To

In the armoury's program listing a source line SHALL be priced by the ticks
of the machine words compiled from it, as the server's check reports them,
and the line that opens a function SHALL also show the function's total. A
comment, a blank, a declaration without an initialiser and a directive SHALL
show no cost. A table of what each operation and builtin costs SHALL be
readable from the editor.

#### Scenario: Pricing a function

- **WHEN** a player types `void rest(void) { sleep(1); }` on one line and `rest();` on another
- **THEN** the first line shows the function's total of 3 ticks and the second shows 1

#### Scenario: A declaration costs nothing

- **WHEN** a player types `int count;`
- **THEN** the line shows no cost

#### Scenario: Reading the cost table

- **WHEN** a player asks to see what things cost from the program editor
- **THEN** every operation and builtin is listed with its ticks, and the ticks a point of compute buys is stated

### Requirement: The Machine Code Is Folded Beneath The Listing

The armoury SHALL offer the compiled machine code of the program being
edited, folded shut beneath the listing until the player opens it, with each
source line as a comment above the words it became, and SHALL show nothing of
it while it is folded.

#### Scenario: Opening the machine code

- **WHEN** a player opens the machine-code panel
- **THEN** they read the Forth the server compiled, with their own lines as comments above it

#### Scenario: Folded until asked

- **WHEN** a player writes a program and reads its listing
- **THEN** no Forth word is on the screen until the panel is opened

#### Scenario: It follows the text

- **WHEN** a player edits a line and the server's check answers
- **THEN** the open panel shows the machine code of the edited program

## MODIFIED Requirements

### Requirement: A Program Is Written In The Armoury

The system SHALL let a player write or paste the program of one of their
types in the armoury during setup, listing each line's tick cost beside it as
the server's check reports it, and what the type's compute buys. A line the
compiler refuses SHALL be marked where it stands with the compiler's message,
and the program SHALL NOT be sent until it is accepted. Compute SHALL be
chosen beside the other three statistics, and a type whose compute is 0
SHALL be offered no program.

#### Scenario: Writing a program

- **WHEN** a player types a program for one of their types
- **THEN** each line shows its tick cost once the check has answered
- **AND** the total ticks of a straight run, the ticks an energy buys and the per-turn cap are shown

#### Scenario: A bad line

- **WHEN** a line reads `hold()` with no semicolon, or uses a name that is not declared
- **THEN** that line is marked with the compiler's message
- **AND** the program is not sent until it is fixed

#### Scenario: A type with no controller

- **WHEN** a type's compute is 0
- **THEN** the armoury offers no program for it, saying it has no controller

### Requirement: A Seat Reads Its Controllers' Traces

The system SHALL show a seat, for the turn being replayed, what each of its
own units' controllers did: ticks spent, energy charged, the order given,
what was said and to whom, any message dropped, whether it slept or was
woken, and whether it halted and on which line of its source, with the
line's text. It SHALL show no other seat's traces, programs or compute. The
observer and the administrator SHALL see every seat's.

#### Scenario: Reading a trace

- **WHEN** a seat replays a turn
- **THEN** each of its units lists its ticks, energy charged, order, words and any halt for that turn

#### Scenario: A halt is shown where it happened

- **WHEN** a unit's controller halted at the cap or at a fault on that turn
- **THEN** its trace says so, names the source line and shows the statement on it
- **AND** the unit is shown holding

#### Scenario: The other seat's thinking is withheld

- **WHEN** a seat replays a turn
- **THEN** nothing of any other seat's controllers is shown

## REMOVED Requirements

### Requirement: The Armoury Prices A Line By Its Words

**Reason**: a program's lines are C, priced by what they compile to, and the
word set is no longer something a player reads.
**Migration**: "The Armoury Prices A Line By What It Compiles To" and "The
Machine Code Is Folded Beneath The Listing" above.
