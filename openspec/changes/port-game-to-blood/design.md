## Context

See proposal.md for why. The compiler and preprocessor are already in Blood and agree with the Python on about 25,000 programs. What is left is about 19,000 lines of Python. Trials showed that Blood reads the saves and checks the passwords people have, and that a small server answers and builds for a phone.

## Goals / Non-Goals

**Goals:**
- One program in Blood that does what the Python game does.
- A record of each fight that is the same, byte for byte.

**Non-Goals:**
- Merging into `master`, or keeping the two games in step once this one is finished.
- New rules, new screens, or a port of the page.
- Use on an open network. Blood's cryptography is unaudited.

## Decisions

### Packages that say what they may reach

Blood refuses a package any power it has not declared, so the layers become packages:

| Package | May reach | Holds |
|---|---|---|
| `bgc` | nothing | the compiler, the unit machine, the board, the rule language |
| `game` | nothing | games, turns, the campaign, accounts: given a store, a clock and random bytes by its caller |
| `store` | files | SQLite |
| `web` | files, network, clock, random | the server and the page |
| `cli` | terminal, network | the commands |

The alternative, one package, is less to set up but gives up the promise that a turn consults no clock and no random number, which the compiler can hold us to.

### Units are numbers, not objects

The board holds its units in one list and everything else names a unit by its place in it. Python shares unit objects between the list, the squares and who-met-whom, which Blood does not allow, and an index cannot be mistaken for an identity the rules may not use.

### The Python game is the answer, until the end

Each piece is compared with the Python as it is written: the same input to both, and the outputs compared as text. The tools for that stay in Python and go in the last group. What they record before they go is kept as test data, because afterwards there is nothing to compare with except `master`.

### The same database

The same files, schema and JSON as the Python game writes. It makes old saves open, and it makes the two comparable. Using one directory from both at once is not supported.

### Tests

Rules are tested in Blood beside the code. The server is tested by the browser walks, which are already JavaScript, and by requests recorded from the Python server with its answers.

### The page is not ported

It works in any browser, and drawing it from Blood would put text selection, screen readers and its tests at risk.

## Risks / Trade-offs

- [Blood breaks compatibility often] → Pin 0.0.30 and note in the README how to refresh it.
- [Python's own behaviour leaks into the record: number formats, key order, sorting of text] → Compare text and not meaning, so that it shows.
- [Removing the Python tests loses cover] → Remove a test only when what it checks is checked in Blood, in a recording or in a walk, and list any that are not.
- [Blood's cryptography is unaudited] → Say so in the README, and keep the server on loopback unless it is told otherwise.

## Migration Plan

Work on the development branch, then merge into the Blood branch. Going back is using `master`; its game opens the saves, as the schema is the same.
