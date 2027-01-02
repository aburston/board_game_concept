# The game in Blood

This branch is the whole game in [Blood](https://github.com/anomalyco/blood), with
no Python in it. `master` is the Python game and stays so: Blood is pre-alpha, and
this is here to judge it by and to come back to when it is ready for real use.

## What is different from the Python game

- **One program.** `bgc` is the server and all three commands, about 4 MB, and
  needs nothing installed beside it but the page's files.
- **Linux, macOS and 64-bit ARM Android.** Only Linux has been tried. Blood builds
  for Android 9 and later, and not for 32-bit phones.
- **Games are kept in SQLite only.** A game the Python game kept in YAML is refused
  by name and left alone. Saves in SQLite are the same in both.
- **A game begun before units had sprites is not opened.** Open it once with the
  Python game, which adds what is missing.
- **The commands reach a server over `http://` only**, not `https://`.
- **There is no match harness.** The results it gave are in `matches/`.
- **The app is another app**, with its own name, ID, port and saves.

Otherwise it is meant to answer as the Python game does, word for word, its
mistakes among them. One is known: a macro that joins two names with `##` straight
after a name (`x a##b`) is read wrongly by both.

## What was learnt of Blood

- Compiling a program is about 5 to 7 times quicker than it was in Python.
- `blood test` runs again only the tests an edit can reach, and a whole run takes
  about a minute and a half.
- The compiler enforces that the rules use no clock, file, network or random
  number. In Python, tests could only look for it.
- It has no development server for an assistant to work through; the command line
  was used.
- At a prompt, what is typed while a command is still running is lost.
- A port is let go of a moment after the program using it has ended, so the app
  tries again for two seconds.

## Refreshing it

For a newer Blood:

1. Change the version in `build.sh` and in `blood/workspace.blood`.
2. `./build.sh`, and mend what it refuses. Most of what changed between versions
   is reported with what to write instead.
3. `./build.sh test`, then the tests from outside, as the README has them.
4. Build the app, and look over `android/THIRD_PARTY_NOTICES.txt`.

For what has changed in the Python game since:

1. Look at what changed on `master` since `git merge-base master HEAD`.
2. Bring over what the page and the specs gained as they are: `pages/` was
   `src/board_game_concept/http/static/`.
3. Port the rest, file by file. `MODULE_DESCRIPTION.md` says where each is.
4. Record the answers again. The recorders are in this branch's history, in
   `blood/record.py` at `bf6f3ec`; they run beside the Python game and write
   `blood/testdata/`. `programs.jsonl` and `runs.jsonl` were recorded as the
   Python tests of the compiler and the machine ran, by wrapping `compile`,
   `preprocess` and `run`.
