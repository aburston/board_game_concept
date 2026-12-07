# program-preprocessor Delta

## REMOVED Requirements

### Requirement: A Program Is Expanded Before It Is Checked

**Reason**: There is no expansion step: a Forth program is checked, priced
and run as written.

**Migration**: Nothing to do; `unit-program`'s "A Program Is Forth Source"
says what a program's text is.

### Requirement: Object-Like Macros Name Registers And Numbers

**Reason**: There are no registers to name, and a number is named by a
word of the language.

**Migration**: `#define NAME n` becomes `n constant name`; a register a
program kept a value in becomes `variable name`, read with `name @` and
written with `name !`.

### Requirement: Function-Like Macros Act As Inline Functions

**Reason**: A `: name ... ;` definition is Forth's inline function, and
its arguments are the stack.

**Migration**: `#define F(a, b) body` becomes `: f ... ;` taking `a` and
`b` from the stack; token pasting has no counterpart and is not needed
without labels.

### Requirement: A Macro May Stand For Several Instructions

**Reason**: A definition's body is any number of words; no line
continuation is needed.

**Migration**: Write the words in a `: name ... ;` definition.

### Requirement: Labels In A Macro Are Private To Each Use

**Reason**: There are no labels: `if`, `begin` and their closing words
structure control, and every use of a definition is private by nature.

**Migration**: Nothing to do.

### Requirement: Conditional Lines

**Reason**: Compile-time conditionals existed to let a header's defaults be
overridden; there are no headers.

**Migration**: Remove `#ifdef`, `#ifndef`, `#else`, `#endif` and `#error`;
a program that wants a choice makes it with `if ... then` when it runs.

### Requirement: Only Built-In Headers Can Be Included

**Reason**: There are no headers to include: what `unit.h` named is built
into the word set.

**Migration**: Remove `#include <unit.h>`; `north east south west`,
`unknown empty friend enemy off-board` are words of the language.

### Requirement: The Unit Header Names The Machine

**Reason**: The header's names are built-in constants and its helpers are
sensor words: `pos`, `flag?`, `me`, `nearest-enemy` and the rest.

**Migration**: Use the built-in constants and the sensors; a helper a
program still wants is a `:` definition of its own.

### Requirement: Macros Cost Nothing

**Reason**: The defining words `:`, `constant`, `variable`, `create` and
`allot` are compile-time and cost nothing, which "The Defining Words" in
`unit-program` states.

**Migration**: Nothing to do.

### Requirement: Expansion Is Bounded

**Reason**: There is no expansion to bound. A definition cannot use itself
and must come before its use, so a program's size is the size of its text.

**Migration**: Nothing to do.

### Requirement: Everything Speaks Of The Source Line

**Reason**: Without expansion, the source line is the only line. That a
refusal, a listing and a trace name it is stated by `unit-program`'s
checking, pricing and trace requirements.

**Migration**: Nothing to do; a halt names the word and its source line.

### Requirement: The Source Is What A Type Carries

**Reason**: A type carries its program's text, as it always has; without a
preprocessor there is no expansion for the text to differ from.

**Migration**: Nothing to do; "A Type Carries A Program" in `unit-program`
covers it.
