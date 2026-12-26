# Proposal

## Why

The only way to have the game on an Android phone today is Termux: install a
terminal, `pip install`, start `bgcapiserver`, hold a wake lock, then open a
browser. That is a way to host, not a way to play, and it is not something to
hand to a friend. The campaign is a complete single-player game that needs
nobody else and no network, and the whole stack under it is pure Python and
plain files - so it can be put in one installable file that is the game.

## What Changes

- **An Android app that is the whole game.** One APK holding the Python
  interpreter, the `board_game_concept` package and its web page. Opening it
  starts the server inside the app, on the phone's loopback address only, and
  shows the page full-screen. Nothing else is installed and no network is
  needed, then or later.
- **It opens signed in.** The app is one person's phone, so it keeps one
  local player account and opens on that player's campaign. Nobody is shown a
  sign-in screen, asked to register, or asked to change a default password.
- **Games and progress are kept in the app's own storage**, survive the app
  being closed, killed or updated, and are removed when it is uninstalled.
- **The APK is built by CI.** A workflow builds it on every push and keeps it
  as a downloadable artifact, signed with one fixed key so that a newer build
  installs over an older one without losing the campaign.
- **One link that is always the current build.** Every push to `master`
  publishes the APK on a GitHub release at an address that does not change,
  so a phone downloads the bare file with one tap: no GitHub account, no
  archive to unpack, nothing that expires.
- **The APK carries the notices of what is in it.** Shipping an APK is
  redistributing the interpreter and the libraries in binary form, which
  `pip install` never did, and their licences ask that their notices travel
  with them. The APK holds one notices file naming every component in it
  with its licence text, readable on the phone and published beside the APK.
- **The APK holds only what the app runs.** `requests` (with `certifi`,
  `urllib3`, `idna` and `charset-normalizer`) is the command-line roles'
  HTTP client and `segno` draws a terminal banner; the app uses neither and
  ships neither. That also keeps the one weak-copyleft component, `certifi`
  (MPL-2.0), out of what is distributed.
- **A README section** on getting the APK onto a phone, carrying that link
  and a QR code of it.
- Not in this change: hosting a game for other phones from the app, joining
  somebody else's server from the app, the Play Store, and iOS. Termux
  remains the way to host from a phone.
- No change to the rules, the served contract, the web page's behaviour in a
  browser, the CLI roles, or `bgcapiserver`.

Assumption recorded here rather than asked: "standalone" means the app needs
no other machine - one player, the campaign, offline. The lobby is still
there, because it is the same page, but with one account on the device there
is nobody to play against.

## Capabilities

### New Capabilities

- `android-app`: the game as an installable Android app - what it contains,
  what opening it does, who the player is, where it keeps things, what it may
  reach on the network, and how the installable file is produced.

### Modified Capabilities

(none - the app is one more client of the contract `web-interface` and
`identity-and-accounts` already describe, and uses the account and session
operations that exist)

## Impact

- New `android/`: a small Gradle project - one activity, a manifest, the
  build configuration that embeds Python and installs this package into it.
- New `src/board_game_concept/http/embedded.py`: starts the app's server on a
  thread inside a host process and hands back where it is and a session for
  the local player. Plain Python, tested on a desktop without Android.
- `.github/workflows/`: a second workflow that builds the APK.
- `README.md`, `MODULE_DESCRIPTION.md`: the new section and the new module.
- The web page may need touch equivalents for anything in the campaign that
  is keyboard-only today; an audit is a task, and what it finds is fixed in
  the page for every browser, not for the app alone.
- `default_base_path` and `HOME_ENV` move from `cli/session.py` to a module
  below `cli/`. Today `storage/sqlite_account_store.py` imports them from
  `cli/`, which is a layer above it and drags `requests` into the server;
  the names stay importable from `cli/session.py`, so nothing else changes.
- New build-time dependencies, for the APK only: the Android SDK, the Android
  Gradle plugin and Chaquopy. `pip install .` and its dependencies are
  unchanged.
- Not affected: `domain/`, `service/`, `storage/`, `cli/`, saved games, and
  every existing test.
