# Design

## Context

The game is a Flask app (`http/app.py`) serving a JSON contract and a static
page with no build step. Its dependencies are Flask, PyYAML, requests and
segno; nothing in `src/` needs a compiler. Storage is SQLite files under
`$BOARD_GAME_HOME`, or the working directory. Package data - `schema.sql`,
`accounts.sql`, `unit.h`, the campaign YAML, `static/` - is opened by path
beside the module that uses it. The campaign requires a usable account
(`campaign_routes.py`), and the page signs in with a `bgc_session` cookie.

## Goals / Non-Goals

**Goals:**

- One APK, sideloaded, that plays the campaign offline.
- No fork: the app runs the same package and the same page, unmodified.
- Everything Python is testable on a desktop without an Android toolchain.

**Non-Goals:**

- Hosting for or joining other devices, the Play Store, iOS.
- A native interface. The page is the interface.
- Speed. Resolving a fight in CPython on a phone is expected to be slower
  than on a laptop; it is measured (task 1) and only acted on if it is bad.

## Decisions

**Embed Python with Chaquopy, in an ordinary Gradle project under
`android/`.** It is a Gradle plugin on Maven Central, builds in minutes with
a stock Android SDK, and installs this repository with pip at build time.
*Instead of* python-for-android/Buildozer, which compiles CPython with the
NDK on every clean build and is hard to keep green in CI, and *instead of*
Pyodide, which has no server for the page to be a client of.

**A real server on loopback, and a WebView pointed at it.** The activity
starts Python, calls `embedded.start(home)`, and loads the address it
returns. The activity is Java: Kotlin would add its standard library, and
that library's notice, for eighty lines. *Instead of* answering the WebView's requests in-process through
`shouldInterceptRequest`, which would need no socket but is not given the
body of a POST, so the contract cannot be served through it.

**A fixed port, 45679.** The page's `localStorage` (volume, what has been
seen) is keyed by origin, and an origin includes the port: a port picked
fresh each launch would forget both each launch. One above `bgcapiserver`'s
so that a Termux server on the same phone does not collide. If it is taken
the app says so (see the spec) rather than moving.

**`http/embedded.py` owns everything that is not Android.** One function:
given a home directory, set `BOARD_GAME_HOME`, build the app with
`create_app`, serve it with Werkzeug's `make_server(..., threaded=True)` on a
daemon thread bound to `127.0.0.1`, make the local player if there is none,
mint a session token, and return `(url, token)`. It uses
`service.accounts.register` and the store's own sessions as they are - no new
route, no special account kind - and ends the token of the launch before, so
they do not pile up. The socket is bound here and handed to `make_server`,
which given an address in use would exit the whole process.

**The accounts every store is made with are closed.** `admin` and `observer`
are made with passwords the README prints. Any app on the phone can reach a
loopback port, and nobody is there to change them, so `start` gives both
random ones. The Android side is then about eighty lines: start
Python, call this, put the token in the WebView's cookie jar as
`bgc_session`, load the URL, handle back, show an error.

**The local player's password is random, kept nowhere, and never used.** The
app mints a fresh token each launch from the account itself, which only code
running inside the app can do. Signing out in the page is undone by the next
launch. *Instead of* a flag that turns authentication off, which would be a
second way for the server to behave.

**The package is a source directory of the app, and its data is read as it
is.** Chaquopy takes `src/` directly, so the repository is not installed with
pip at all. It imports modules from an archive but always extracts other
files to where `__file__` says they are, which is what the package opens.
*Instead of* rewriting every reader onto
`importlib.resources`, which is a wider change than this one needs.

**WebView settings the page depends on:** JavaScript on, DOM storage on
(`localStorage`), media playback without a gesture left off (the page already
waits for a press), and a network security config allowing cleartext to
`127.0.0.1` only. `INTERNET` is the one permission - a loopback socket needs
it - and it is not one the user is asked for.

**One ABI, `arm64-v8a`,** or `x86_64` for an emulator with `-Pabis=x86_64`. Every
phone that can run a current Android is arm64, and each ABI adds a copy of
the interpreter.

**Signing: one keystore committed under `android/`, used for every build.**
An APK signed by a different key will not install over an earlier one, and
uninstalling deletes the campaign; CI's default debug key is different on
every runner. The keystore is not a secret and is documented as not one: it
proves only that two builds came from this repository's build, which is all
that sideloading needs. *Instead of* a repository secret, which forks and a
local build would not have, and which would give them APKs that cannot
update each other. A Play Store release, if there ever is one, takes a real
key and is another change.

**CI: a separate workflow**, `android.yml`, on `ubuntu-latest` (which has the
SDK): `./gradlew assembleRelease`, upload the APK. A second job builds a
debug pair for an emulator and drives the installed app with `drive.cjs`,
touching the glass through adb; the publish waits for it. Separate so that a broken
Android build does not turn the Python suite red.

**A rolling release, `android-latest`, for the link.** On a push to `master`
the workflow, after the build succeeds, replaces the one asset of a release
tagged `android-latest`, so the address is always
`https://github.com/aburston/board_game_concept/releases/download/android-latest/board-game-concept.apk`.
The repository is public, so that needs no login. The job needs
`contents: write`, and only that job is given it. *Instead of* a release per
version tag, which needs somebody to tag and has nothing to offer until they
do; versioned releases can be added beside it later without moving the link.
*Instead of* the Actions artifact alone, which needs a GitHub login, arrives
as a zip and expires - it is kept, for builds of other branches.

**The README's QR code is a committed SVG**, drawn once with `segno` (already
a dependency) from that fixed address. It never needs redrawing because the
address never changes.

**The app says which build it is.** `versionName` carries the short commit
hash and `versionCode` the workflow's run number, so a newer build always
installs over an older one and "which one have I got" has an answer under
the app's entry in Android's settings.

**The app's Python packages are named one by one,** in
`app/requirements.txt`, and installed with `--no-deps`: Flask, PyYAML, and
what those bring - including `chaquopy-libyaml`, without which PyYAML quietly
uses its slow parser. The build refuses one that is not named there. *Instead of* moving `requests` and `segno` to an extra in
`pyproject.toml`, which would make `pip install .` stop installing working
command-line roles - a breaking change to everyone who is not a phone.

**The server stops importing `cli/`.** `storage/sqlite_account_store.py`
imports `default_base_path` from `cli/session.py`, which imports
`cli/backend.py`, which imports `requests` at the top: so the server needs
`requests` today, by accident. It
turned out to need more of `cli/` than that: `app.py`, `seats.py` and two
modules of `service/` chose their backend through `cli/session.py`, and
`app.py` looked a program up through `cli/backend.py`. So `default_base_path`,
`default_backend` and `make_repository`, with their names, move to
`storage/deployment.py` (where a thing is kept is storage's to say), the
lookup moves to `http/views.py`, and `cli/session.py` imports the first three
from there, so every existing import still works. `embedded.py` does not import `bgcapiserver.py`, which is the only
user of `segno`. A pytest that blocks those imports and then starts the
embedded server holds this, so it cannot quietly come back.

**Notices are generated by the build.** A Gradle task, after pip has
installed into the build, walks every installed distribution's `.dist-info`
for its licence files and name, and appends the fixed texts kept under
`android/notices/` for what is not a Python distribution: CPython (PSF) and
the libraries Chaquopy's build of it bundles (OpenSSL, SQLite, libffi and
the rest - the exact list is read off the spike's APK), Chaquopy (MIT), and
this game (MIT). A distribution with no licence file fails the build. The
result is packaged as an asset and copied next to the APK for the release.
*Instead of* a hand-kept file, which is right on the day it is written.

**Read on the phone from a launcher shortcut.** Long-pressing the app's icon
offers "Licences", which opens the asset in a plain scrolling text screen.
*Instead of* a screen in the page, which would be a route and a view that
exist for one client, and would have to be given to the command-line roles
too by the parity test.

**The embedding runtime's certificate list goes out empty.** Chaquopy puts
Mozilla's list of certificate authorities in every app - the same MPL-2.0
file `certifi` is. The app makes no secure connection, so the build blanks it
before Chaquopy hashes its assets. The file itself has to be there: the
runtime copies it as it starts.

## Risks / Trade-offs

- [`hashlib.scrypt` or another stdlib piece is missing from the embedded
  interpreter] → Task 1 is a spike that proves a sign-in and a fight inside
  an APK before anything else is written. If scrypt is absent, Werkzeug's
  pbkdf2 method is the fallback for the local account.
- [PyYAML or MarkupSafe has no Android wheel for the chosen Python] → both
  run pure-Python; the spike settles which Python version to pin.
- [A fight is slow on a phone] → measured in the spike on the longest
  campaign level. Not addressed in this change unless it is unplayable.
- [Android stops the process in the background] → nothing is held in memory
  that matters: every commit is in SQLite before it is answered, and the
  activity restarts the server when it is recreated.
- [Any app on the phone can connect to a loopback port] → it would still need
  a session token, which is in the WebView's private cookie jar. Accepted.
- [Extracted package data is stale after an update] → Chaquopy re-extracts
  when the build's asset hash changes; checked by the update task.
- [The page has keyboard-only actions] → audited on a phone; fixes go into
  the page, where a browser on a phone gains them too.
- [A rolling release moves its tag, which some tooling dislikes] → nothing
  in this repository reads tags; accepted.
- [A broken build is published to everybody with the link] → only a build that
  succeeded, and whose twin was driven through the whole campaign on an
  emulator, is published. The Python suite is not a gate on it; accepted while
  the audience is the author and friends.
- [A dependency of Flask starts needing one of the left-out packages] → the
  import-blocking test fails on the desktop before a phone sees it.
- [The list of libraries bundled inside the interpreter is incomplete] →
  taken from the native libraries actually in the spike's APK, and re-checked
  when Chaquopy is upgraded; noted beside the pinned version.
- [A launcher shortcut is not where people look for licences] → the README
  says where it is, and the notices are on the release page as well.
- [The APK is ~25-40 MB] → accepted; it is an interpreter.

## What the spike settled

- Python 3.13, with Chaquopy 17.2.0 and the Android Gradle plugin 8.13.2:
  the newest Python for which PyYAML and MarkupSafe both have Chaquopy wheels.
- Android 7 (API 24) or later, which is what that Python needs.
- Every level of Basics and Workshop resolves on an emulator (x86_64, hardware
  accelerated, on a CI runner) in at most about 260 ms, turn for turn as on a
  desktop, and the app opens in 4 to 10 seconds there. A phone will be slower;
  the times on one are still to be taken, and nothing suggests they matter.
- `hashlib.scrypt` is there: the local account's password is hashed with it.
