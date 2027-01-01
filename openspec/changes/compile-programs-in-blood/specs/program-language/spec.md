## ADDED Requirements

### Requirement: A Program Compiles The Same Everywhere

A program SHALL compile to the same machine code, the same ticks on every
source line and the same function totals wherever the game runs, or SHALL be
refused with the same line and the same message.

#### Scenario: The same program on a computer and a phone

- **WHEN** the same program is set in the Android app and in a game on a computer
- **THEN** both show the same machine code and the same ticks on every line

#### Scenario: The same mistake on a computer and a phone

- **WHEN** the same program with a mistake in it is checked in both
- **THEN** both refuse it, naming the same line with the same message

#### Scenario: A machine the faster compiler was not built for

- **WHEN** the game is installed on a machine that only the Python compiler runs on
- **THEN** every program compiles as it does elsewhere, and nothing more has to be installed

### Requirement: Checking A Program Is Bounded

A program SHALL be refused, naming the line, if it nests more than 32 deep, if
an expression is more than 128 operations deep, if more than 128 `else if`s
follow one another, if its structs nest more than 32 deep or one is larger than
the machine's memory, if it comes to more than 131072 words of machine code, or
if a number in it is one no cell holds. No program SHALL make the compiler fail
in place of an answer.

#### Scenario: Brackets a thousand deep

- **WHEN** a program holds an expression in a thousand pairs of brackets
- **THEN** it is refused, naming the line and saying it nests more than 32 deep

#### Scenario: A number of five thousand digits

- **WHEN** a program assigns a number of five thousand digits
- **THEN** it is refused, naming the line and saying the number does not fit a cell

#### Scenario: Structs that double

- **WHEN** each of sixty structs holds two of the one before
- **THEN** the first that is larger than the machine's 1024 cells is refused, naming its line

#### Scenario: A constant index past what a cell holds

- **WHEN** a pointer is indexed by a constant whose distance does not fit a cell
- **THEN** it is refused, naming the line and the index

### Requirement: A Failure In The Compiler Does Not End The Game

A fault in the compiler itself SHALL NOT end the process that serves the game,
and SHALL NOT be reported to the player as a mistake in their program.

#### Scenario: The compiler fails on one program

- **WHEN** compiling a program makes the compiler itself fail
- **THEN** that request is answered as a fault of the server
- **AND** the next program sent compiles as usual
