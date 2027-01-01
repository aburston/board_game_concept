## 1. Settle what is not yet known

- [x] 1.1 Load a Blood library inside the Android app with `ctypes` on an arm64 phone. Verified by: a call's answer, and a trap's message, shown by the phone. (Done on a phone with Android 12, and on emulators: see design.md. Android 9 is 8.9.)
- [x] 1.2 Find out whether CI's `android-35` x86_64 emulator runs an arm64 build of the app. Verified by: the result, with the emulator's `ro.product.cpu.abilist`, written into design.md.

## 2. The range of `#if`

- [x] 2.1 Refuse `#if` and `#elif` arithmetic outside signed 64 bits in `preprocessor.py`. Verified by: a test for each scenario of the requirement, and the existing preprocessor tests.
- [x] 2.2 State the range in PROGRAMMING_GUIDE.md. Verified by: `tests/test_programming_guide.py` passes.

## 3. Somewhere to build it

- [x] 3.1 Add `blood/` with a package pinned to Blood 0.0.30 and one exported function that returns a fixed answer. Verified by: `blood test` passes, and Python reads the answer.
- [x] 3.2 Add a script that downloads Blood, checks its SHA-256, and builds the library with `BLOOD_CPU=generic`. Verified by: it works in a clean checkout, and stops if the checksum is wrong.
- [x] 3.3 Write `unit.h`, the word list and the limits into a Blood file from the Python ones. Verified by: a test that fails when either side is changed alone.
- [x] 3.4 Describe `blood/` and how to build it in MODULE_DESCRIPTION.md. Verified by: the commands run as written.

## 4. The comparison

- [x] 4.1 Add a test that gives both compilers the same program and compares everything they return, or their refusals. Verified by: it fails against the fixed answer from 3.1.
- [x] 4.2 Feed it every `.c` file in the repository and every program the compiler and preprocessor tests use. Verified by: the number of programs compared is reported, and is not zero.
- [x] 4.3 Feed it generated programs from a fixed seed: valid ones, broken ones, and ones with Unicode, odd line endings and very large numbers. Verified by: the same seed gives the same programs, and the run takes under a minute.

## 5. The preprocessor in Blood

- [x] 5.1 Tokens, comments, joined lines and `__LINE__`. Verified by: Blood tests, and token-by-token comparison with the Python one.
- [x] 5.2 Macros, with pasting and the bounds on lines, tokens and depth. Verified by: the same comparison over the macro tests' programs.
- [x] 5.3 Conditionals, `#include` and `#error`. Verified by: the same comparison over every program in 4.2.
- [x] 5.4 Mend what the Python preprocessor failed on or never finished, so that there is one answer to match: macros that double, an `#if` nested too deep, and `08`. Verified by: each is refused, naming the line.

## 6. The compiler in Blood

- [x] 6.0 Agree what both compilers say of a program the Python one used to fail on, or take seconds over, instead of refusing: nesting, tall expressions, long `else if` and call chains, structs that double, numbers past 64 bits, and void compared. Verified by: each is refused or compiled by the Python compiler, naming the line, and the comparison no longer leaves any program out.
- [x] 6.1 The parser, with its refusals. Verified by: every program the Python parser refuses is refused with the same line and message.
- [x] 6.2 Types, names, memory, the order of calls and the checks on them. Verified by: matching symbols and cell counts, and matching refusals.
- [x] 6.3 Expressions, statements and functions to machine code. Verified by: the comparison over 4.2 passes in full.
- [x] 6.4 Run the generated programs of 4.3, and keep each one that differed as a test. Verified by: the comparison passes on ten seeds.

## 7. Using it

- [ ] 7.1 Add the module that calls the library and the `BOARD_GAME_COMPILER` setting, behind `compiler.compile`. Verified by: tests for each setting with and without the library, and for a buffer that was too small.
- [ ] 7.2 Turn a trap into an error of the server, not a refusal of the program. Verified by: a test that makes the library trap, then compiles another program.
- [ ] 7.3 Build the library in the Python workflow and run the whole suite with each compiler. Verified by: both pass, and the Blood run fails if the library is removed.
- [ ] 7.4 Describe the setting in the README, and that no library is needed. Verified by: a `pip install` with no Blood on the machine plays a campaign level.

## 8. The Blood app

- [ ] 8.1 Split the Android build into `python` and `blood` flavours, with the app ID, name, oldest Android and processors in design.md, and a shortcuts file for each. Update the workflow's APK paths. Verified by: both APKs report the right ID, name and oldest Android, and the Python one installs over the published app and keeps its saves.
- [ ] 8.2 Give each flavour its port and its compiler through `MainActivity`. Verified by: with both open, one listens on 45679 and the other on 45680, each on loopback only.
- [ ] 8.3 Draw the Blood app's icon. Verified by: the two are told apart on a home screen that cuts the names short.
- [ ] 8.4 Build the library for `android-arm64` and put it in the Blood APK only. Verified by: the Blood APK holds it and the Python one does not, and the log names the Blood compiler when a level is fought.
- [ ] 8.5 Add Blood's licence to `android/notices/` and the library to `native-libraries.txt`, for the Blood app, and have `notices.gradle` check the libraries in `jniLibs` as well, which it does not now. Verified by: its build passes, and fails without the entry.
- [ ] 8.6 Let `drive.cjs` be told which app to drive, and add a walk with both installed and open. Verified by: each scenario of the `android-app` requirements passes in the drive, on the `android-35` emulator.
- [ ] 8.7 Build the Blood app in the workflow, with the NDK, and publish `board-game-concept-blood.apk` with its notices on `android-latest`. Verified by: both addresses download the new builds, and the Python one's address is unchanged.
- [ ] 8.8 Describe both apps in the README and `android/README.md`: what differs, which Android each needs, and that saves are separate. Verified by: following the README installs both on one phone.
- [ ] 8.9 Open the Blood app on Android 9, the oldest it claims to run on, before the first release. Verified by: a level fought on a 64-bit ARM phone with Android 9. If none can be found, raise the oldest Android to one that has been tried.

## 9. The whole of it

- [ ] 9.1 Play the same fight with each compiler. Verified by: the two records are identical.
- [ ] 9.2 Write down what the port cost and whether Blood suits the next step, the unit machine and the board. Verified by: a section in design.md with lines written, time taken, compiler problems met and measured speed.
