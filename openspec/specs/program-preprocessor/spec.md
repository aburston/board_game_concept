# program-preprocessor Specification

## Purpose

The C preprocessor a unit program passes through before it is compiled: its
directives, macros and conditionals, the built-in headers it may include, the
bounds on its work, and the source lines its errors and listings speak of.

## Requirements

### Requirement: A Program Is Preprocessed Before It Is Compiled

A program SHALL pass through the preprocessor before it is compiled: comments
SHALL be removed, lines ending in `\` joined, directives on lines beginning
with `#` carried out, and macros expanded. The result SHALL keep every line's
number. A directive the preprocessor does not know SHALL be refused naming its
line; `#pragma` SHALL be ignored.

#### Scenario: A program with no directive

- **WHEN** a program holds no `#` line and no macro
- **THEN** it compiles exactly as written

#### Scenario: A directive that is not one

- **WHEN** a program's line 3 reads `#forth`
- **THEN** it is refused, naming line 3

#### Scenario: A pragma is ignored

- **WHEN** a program holds `#pragma once`
- **THEN** it compiles as if the line were blank

### Requirement: Object-Like And Function-Like Macros

`#define NAME body` SHALL replace every later `NAME` with its body, and
`#define NAME(a, b) body` every later `NAME(x, y)` with its body, each `a`
and `b` replaced by the argument given; `##` SHALL paste two tokens into one;
`#undef NAME` SHALL end a definition. A macro SHALL NOT be expanded inside
its own expansion. Redefining a macro with a different body SHALL be refused.

#### Scenario: A named number

- **WHEN** a program holds `#define NEED 3` and later `if (energy() < NEED)`
- **THEN** it compiles as `if (energy() < 3)`

#### Scenario: An inline helper

- **WHEN** a program holds `#define STEP(d) do { move(d); halt(); } while (0)` and later `STEP(SOUTH);`
- **THEN** it compiles as the body with `SOUTH` in place of `d`

#### Scenario: Token pasting

- **WHEN** a program holds `#define FIELD(s, f) s##_##f` and uses `FIELD(flag, x)`
- **THEN** it compiles as `flag_x`

#### Scenario: A macro that names itself

- **WHEN** a program holds `#define x (x + 1)` and uses `x`
- **THEN** it expands once, to `(x + 1)`, and compiles from there

#### Scenario: The wrong number of arguments

- **WHEN** a program uses a two-argument macro with one argument
- **THEN** it is refused, naming the line of the use and the macro

### Requirement: Conditional Compilation

`#if` with an integer constant expression and `defined`, `#ifdef`, `#ifndef`,
`#elif`, `#else` and `#endif` SHALL keep or drop the lines between them. An
`#if` without its `#endif`, or an `#else` without an `#if`, SHALL be refused
naming the line of the opener or the stray directive.

#### Scenario: A guarded line

- **WHEN** a program holds `#ifdef CAUTIOUS` around `if (health() < 3) rest();` and does not define `CAUTIOUS`
- **THEN** the guarded line is not compiled

#### Scenario: An expression

- **WHEN** a program holds `#define NEED 3` and `#if NEED > 2` around a line
- **THEN** the line is compiled

#### Scenario: Left open

- **WHEN** a program's `#if` on line 5 has no `#endif`
- **THEN** it is refused, naming line 5

### Requirement: Only Built-In Headers Can Be Included

`#include <unit.h>` SHALL bring in the game's header, and `<stdbool.h>` and
`<stdint.h>` SHALL be accepted and bring in nothing, so a program compiles
unchanged with a system compiler. Any other header, and any `#include "..."`,
SHALL be refused naming the line. Including a header twice SHALL be harmless.

#### Scenario: The game's header

- **WHEN** a program begins `#include <unit.h>`
- **THEN** `SOUTH`, `struct point` and `enemy_flag` are declared for it

#### Scenario: A file

- **WHEN** a program holds `#include "mine.h"`
- **THEN** it is refused, naming the line and saying only the built-in headers can be included

#### Scenario: Twice

- **WHEN** a program includes `<unit.h>` on two lines
- **THEN** it compiles as if it had included it once

### Requirement: An `#error` Refuses With Its Message

`#error text` SHALL refuse the program with the text, naming the line, so a
program can refuse its own misconfiguration.

#### Scenario: A guard that fires

- **WHEN** a program holds `#ifndef NEED` `#error define NEED first` `#endif` and does not define `NEED`
- **THEN** it is refused as `line 2: define NEED first`

### Requirement: Expansion Is Bounded

The preprocessor SHALL do bounded work: a program whose expansion passes its
limit on lines, on tokens in a line or on nesting of macros within macros SHALL
be refused naming the line that passed it, and the preprocessor SHALL read no
file and nothing outside the program and the built-in headers.

#### Scenario: Macros that balloon

- **WHEN** a program's macros expand to more than the limit of tokens on one line
- **THEN** it is refused, naming the line

#### Scenario: Nothing outside the program is read

- **WHEN** a program is preprocessed on two machines
- **THEN** the result is the same text

### Requirement: Everything Speaks Of The Source Line

A refusal SHALL name the line the player wrote and, for a token that came
from a macro, the macro's name; `__LINE__` SHALL be the source line; and a
source line SHALL be priced by what its expansion compiled to, a directive
costing nothing of its own.

#### Scenario: A bad token from a macro

- **WHEN** a macro used on line 12 expands to an undeclared name
- **THEN** the refusal names line 12 and the macro

#### Scenario: A directive costs nothing

- **WHEN** a program's listing is read
- **THEN** each `#` line shows no cost and a line using a macro shows the cost of its expansion
