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

### Requirement: A Failure In The Compiler Does Not End The Game

A fault in the compiler itself SHALL NOT end the process that serves the game,
and SHALL NOT be reported to the player as a mistake in their program.

#### Scenario: The compiler fails on one program

- **WHEN** compiling a program makes the compiler itself fail
- **THEN** that request is answered as a fault of the server
- **AND** the next program sent compiles as usual
