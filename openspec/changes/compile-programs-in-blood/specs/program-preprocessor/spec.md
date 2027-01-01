## ADDED Requirements

### Requirement: Conditional Arithmetic Has A Range

The numbers in an `#if` or `#elif` expression, and the result of each operation
carried out in it, SHALL be signed 64-bit integers. One outside that range
SHALL be refused, naming the line.

#### Scenario: The largest number

- **WHEN** a program holds `#if 9223372036854775807 > 0`
- **THEN** the lines it guards are kept

#### Scenario: A number too large

- **WHEN** a program's line 2 reads `#if 9223372036854775808 > 0`
- **THEN** it is refused, naming line 2

#### Scenario: A sum too large

- **WHEN** a program's line 2 reads `#if 9223372036854775807 + 1 > 0`
- **THEN** it is refused, naming line 2

#### Scenario: An expression nested too deep

- **WHEN** a program's line 2 is an `#if` whose brackets, signs and `?:` nest more than 32 deep
- **THEN** it is refused, naming line 2

#### Scenario: A decimal number that begins with a nought

- **WHEN** a program's line 2 reads `#if 08`
- **THEN** it is refused, naming line 2 and saying to write 8

### Requirement: An Unexpected Character Can Be Told

A refusal of a character the language has no use for SHALL show it and, for one
outside ASCII, name its code as well, because many of them cannot be seen.

#### Scenario: A space that has no width

- **WHEN** a program's line 2 holds the character U+200B between two words
- **THEN** it is refused, naming line 2 and U+200B

## MODIFIED Requirements

### Requirement: Expansion Is Bounded

The preprocessor SHALL do bounded work: a program whose expansion passes its
limit on lines, on tokens in a line, on the tokens macros are replaced by on the
way there, for one line or for the whole program, or on nesting of macros within
macros SHALL be refused naming the line that passed it, and the preprocessor
SHALL read no file and nothing outside the program and the built-in headers.

#### Scenario: Macros that balloon

- **WHEN** a program's macros expand to more than the limit of tokens on one line
- **THEN** it is refused, naming the line

#### Scenario: Macros that would never be finished

- **WHEN** a line uses a macro that doubles sixty times over
- **THEN** it is refused, naming the line, without the expansion being carried out

#### Scenario: Nothing outside the program is read

- **WHEN** a program is preprocessed on two machines
- **THEN** the result is the same text
