# Spec Delta

## MODIFIED Requirements

### Requirement: A Rule Program Is An Ordered List Of Rules

A rule program SHALL be an ordered list of rules, each one condition and one
action from the vocabulary with whatever number, signal, squad, order or place they ask for. It
SHALL be put together by choosing, and nothing in it SHALL be typed as code.
It MAY be empty and SHALL hold no more than sixteen rules. A type with
compute 0 SHALL carry none, having no controller to run one.

#### Scenario: Building a rule

- **WHEN** a player chooses the condition `my energy is below` with the number 3 and the action `hold`
- **THEN** the program holds the rule "when my energy is below 3, hold"

#### Scenario: An empty program

- **WHEN** a type with compute above 0 carries a program of no rules
- **THEN** its units are legal and give no order of their own accord

#### Scenario: Too many rules

- **WHEN** a seventeenth rule is added to a program
- **THEN** it is refused, saying a program holds sixteen rules at most

#### Scenario: A type with no controller

- **WHEN** a rule program is given to a type with compute 0
- **THEN** it is refused, saying the type has no controller

### Requirement: A Rule List Becomes C

A rule list SHALL be turned into C against `unit.h` and compiled by the
game's own compiler, so that a unit runs an ordinary program under the
published tariff. The same rules for the same type, in a formation of the
same types and units, SHALL always become the same C. Every rule list the vocabulary allows SHALL compile, and what it
becomes SHALL hold no loop.

#### Scenario: Any rule list compiles

- **WHEN** a program is built from any conditions and actions of the vocabulary, up to sixteen rules
- **THEN** the game's compiler accepts what it becomes

#### Scenario: A C compiler agrees

- **WHEN** the C a rule list became is given to an ordinary C compiler with `unit.h` on its include path
- **THEN** it compiles without an error or a warning

#### Scenario: The same rules, the same C

- **WHEN** one rule list is turned into C twice for one type and one formation
- **THEN** the two texts are the same

#### Scenario: Cards that name no squad

- **WHEN** a program with no card of `command-cards` is turned into C for two different formations
- **THEN** the two texts are the same

### Requirement: A Unit Hears The First Eight Messages Waiting

A unit SHALL hear the signals among the first eight messages that were
waiting when it began to think, or the first sixteen where its program asks how a
squad is. A signal that was only among later messages
SHALL NOT be heard, that turn or after.

#### Scenario: More messages wait than a unit can read

- **WHEN** nine messages are waiting for a unit and only the ninth is `alarm`
- **THEN** `I heard alarm` does not hold, and the inbox is empty when the unit has thought

#### Scenario: Eight messages are all read

- **WHEN** eight messages are waiting for a unit and only the eighth is `alarm`
- **THEN** `I heard alarm` holds
