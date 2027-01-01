## Why

We want to judge Blood by a whole game written in it, and to be able to come back to that game when Blood is ready for real use. A game that is half Python cannot answer either question.

## What Changes

- Everything that runs is written in Blood: the rules, the campaign, multiplayer, storage, the server and the commands. The web page stays in JavaScript and the phone's screen in Java.
- It lives on a branch of its own. `master` stays the Python game, and this is never merged into it.
- **BREAKING** On that branch the Python is removed: the package, its tests, `pip install` and the Chaquopy build.
- **BREAKING** Games are kept in SQLite only. The YAML backend is not ported.
- **BREAKING** The Android app needs Android 9 or later on an arm64 phone. It installs beside the Python one, as "Blood – Board Game Concept".
- **BREAKING** The commands are programs built for a system, not installed with `pip`.
- The rules, the record of a game, the served contract and the page do not change, and saves made by the Python game open.

## Capabilities

### New Capabilities

### Modified Capabilities

- `cli-installation`: the commands come from a build, with no Python needed.
- `game-persistence`: SQLite is the only place a game is kept.
- `android-app`: the app carries the Blood server.

## Impact

- New Blood source for every layer, in packages that state what each may reach. The rules may reach nothing.
- `src/`, the Python tests, `pyproject.toml` and the Python workflow are removed in the last group, once what they check is checked in Blood.
- Groups 8 and 9 of `compile-programs-in-blood` are replaced by this change.
