## Context

See proposal.md for why. What shapes the approach:

- `compiler.compile(source)` is the one way in. `unit.py`, `campaign.py`,
  `replay.py`, `rule_program.py` and `http/app.py` use it, and tests import it
  from `domain.compiler`.
- The compiler emits Forth text and `program.Program` compiles that. Listings
  and function totals are worked out from the `Program`.
- A unit type stores the machine code it was compiled to, so a recorded game
  does not depend on the compiler.
- CI runs Python 3.10, and the Android app 3.13.
- The Android app's ID is written in `build.gradle`, `shortcuts.xml` and
  `drive.cjs`, and its port in `http/embedded.py` and `drive.cjs`.
  `embedded.start` already takes a port.

What a trial with Blood 0.0.30's own `c-host` example showed, on x86-64 Linux:

| Question | Answer |
|---|---|
| Can Python load a Blood library? | Yes, with `ctypes`, at about 1 µs a call |
| What does a trap do? | The call returns 0, the process goes on, and the message can be read |
| Can it be built for older CPUs? | Yes, with `BLOOD_CPU=generic` |
| Does it build for `android-arm64`? | Yes, with NDK r28c; it needs only `libc` and `libdl`, and has 16 KB pages. Not yet run on a phone |
| Does it build for Android x86_64? | No, Blood has no such target |

## Goals / Non-Goals

**Goals:**

- Output identical to the Python compiler's, byte for byte.
- One small boundary, which the later steps of the port can copy.
- A change that can be undone by not shipping the library.

**Non-Goals:**

- The unit machine, the board or the campaign in Blood.
- Removing the Python compiler.
- A speed target. Nothing has been measured that calls for one.
- `cost_table`, the example programs and `rule_program`, which stay in Python.

## Decisions

**The boundary is the Forth text, not a compiled program.** Blood returns the
machine code, its line map, the symbols, each function's machine name and line,
and the cell count; or a line and a message. Python builds the `Program` and
the listing from those, as now. The machine's own compiler stays the one
authority on words and prices. Returning a finished `Program` would mean
porting part of the machine in the same step.

**The answer is JSON in a buffer the caller owns.** One exported function takes
the source as UTF-8 and a buffer, and returns the length it needs. If the
buffer was too small, Python calls again with a larger one. A refusal is an
ordinary answer and never a trap, because a trap leaks what the call had
allocated. C structs would avoid the parsing, but would have to match by hand on
both sides.

**`ctypes`, not an extension module.** It needs no Python headers and no build
for each Python version, and it is the same on Android.

**Python stays as the reference and the fallback.** Requiring the library would
end installing without a compiler, which `pyproject.toml` is careful to keep for
Termux, and the Python Android app uses it.

**The choice is visible.** `BOARD_GAME_COMPILER` is `blood`, `python` or unset.
Unset uses the library if it is there. `blood` fails if it is not, and CI and the
Blood app set it, so that a missing library cannot pass as a working one.

**Shared facts have one source.** `unit.h`, the machine's word list and its
limits stay where they are. A script writes them into a Blood file, and a test
fails if that file is out of date.

**`#if` is limited to 64 bits in both compilers.** Python's integers have no
limit, and matching that would mean big-number arithmetic in Blood for programs
nobody has reason to write. The Python compiler changes first, on its own.

**No built library is committed.** CI builds it from the source with a pinned
compiler, whose download is checked against its published SHA-256.

**Two product flavours, `python` and `blood`, in one Gradle project.** They
share the Java, the Python and the signing key, and differ in:

| | `python` | `blood` |
|---|---|---|
| App ID | `io.github.aburston.boardgameconcept` | the same with `.blood` |
| Name | Board Game Concept | Board Game Concept Blood |
| Port | 45679 | 45680 |
| Oldest Android | 7 (API 24) | 9 (API 28) |
| Compiler | Python | Blood |
| Processors | arm64, and x86_64 for the emulator | arm64 |
| File | `board-game-concept.apk` | `board-game-concept-blood.apk` |

A copy of the project would drift from the first. The Java package stays the
same in both, as only the app ID has to differ. `MainActivity` hands
`embedded.start` the flavour's port and sets `BOARD_GAME_COMPILER`.
`shortcuts.xml` cannot take its app ID from the build, so each flavour has its
own.

**The port is fixed, and is the next one up.** The page's settings are kept by
address, so a port chosen at each start would lose them. 45678 is
`bgcapiserver`'s and 45679 the Python app's.

**A different icon colour too.** A home screen cuts long names short, and the
word at the end is the part that is lost. The Blood app's icon is the same
drawing on dark red.

**Blood's app starts at Android 9**, because Blood's Android target starts at
API 28.

## Risks / Trade-offs

- [Blood is pre-alpha and breaks compatibility often] → Pin 0.0.30. Upgrade only
  as a change of its own, with the comparison passing before and after.
- [The two compilers differ on a program nobody tried] → Compare them on every
  C program in the repository, every program in the compiler's tests, and
  generated ones, both valid and broken.
- [Text is treated differently: Python's `\s` and `splitlines` know Unicode, and
  a source may hold characters UTF-8 cannot carry] → Include such text in the
  comparison. Give what cannot be encoded to the Python compiler.
- [Every change to the language is made twice] → Accepted for this step. Whether
  the Python compiler can go is decided with the next one.
- [CI's emulator is x86_64, so the library is never run there] → Task 1.2 finds
  out whether the emulator's ARM translation runs the Blood app. If not, CI
  drives the Python app only, and the Blood app is checked by hand on a phone
  before release.
- [Progress does not move between the apps] → Say so in the README, which offers
  the Python app first.
- [Flavours move where Gradle puts the APKs] → The workflow's paths change in the
  same task, and the Python app's download address does not.

## Migration Plan

1. Land the 64-bit `#if` rule in the Python compiler.
2. Land the Blood compiler, used only by the comparison.
3. Use it by default where it is present, and then publish the Blood app.

To go back, set `BOARD_GAME_COMPILER=python`, or stop shipping the library and
the Blood app. The Python app is never at risk.
Nothing that is stored changes, so there is no data to move back.
