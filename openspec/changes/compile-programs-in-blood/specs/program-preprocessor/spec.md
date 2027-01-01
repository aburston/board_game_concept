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
