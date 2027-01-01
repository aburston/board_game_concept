## Why

We want to move as much of the game as we can from Python to [Blood](https://github.com/anomalyco/blood). The compiler that turns a unit's C into machine code is the safest first piece: text goes in, and text or a refusal comes out. It is also large enough, at about 4,000 lines, to show whether Blood suits the rest.

## What Changes

- The preprocessor and the C compiler are written in Blood, and built as a shared library that the Python game calls.
- The Python compiler stays. It is what the Blood one is checked against, and what runs where there is no library for the machine.
- Both give the same machine code, prices and refusals for every program.
- There is a second Android app, **Blood – Board Game Concept**, which carries the library. It needs Android 9 or later on an arm64 phone.
- It installs beside the present app. Its name begins with "Blood" and its app ID ends in `.blood`, it has its own saves, and its server uses port 45680 where the present app uses 45679, so both can be open at once.
- The present app stays as it is: Python, Android 7 or later, with the same ID, port, saves and download address.
- **BREAKING** A `#if` whose arithmetic leaves the signed 64-bit range is refused. Today it is worked out with integers of any size.
- Nothing else in the rules, the record or the served contract changes, and recorded games keep the machine code they were recorded with.

## Capabilities

### New Capabilities

### Modified Capabilities

- `program-language`: a program compiles to the same thing wherever the game runs.
- `program-preprocessor`: `#if` arithmetic has a stated range.
- `android-app`: a Blood app that can be installed and run beside the Python one.

## Impact

- `domain/compiler.py` and `domain/preprocessor.py` keep their public names. A new module chooses between the two compilers and calls the library.
- New Blood source in `blood/`, pinned to Blood 0.0.30.
- Both CI workflows install Blood. The Android one also needs the Android NDK.
- `android/`: one project that builds both apps, `MainActivity.java`, the shortcuts, the notices and `drive.cjs`. The README gains a second download.
- Installing with `pip` still needs no compiler: without the library, the game uses the Python compiler.
