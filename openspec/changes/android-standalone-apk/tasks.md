# Tasks

## 1. Spike: prove it runs

- [x] 1.1 Make a throwaway Chaquopy project that pip-installs this repository, starts `create_app` on `127.0.0.1` and loads it in a WebView. Verified by: the sign-in page is drawn on a phone or emulator.
- [x] 1.2 In the spike, register an account, sign in and fight the longest campaign level. Verified by: it resolves, `hashlib.scrypt` works, and the time it took is written into design.md.
- [x] 1.3 Record the Python version, minimum Android version and any dependency that needed pinning in design.md, closing its open question. Verified by: design.md has no open question.

## 2. The embedded server

- [x] 2.1 Add `src/board_game_concept/http/embedded.py` with `start(home)`: serves the app on `127.0.0.1:45679` from a daemon thread and returns its URL. Verified by: a pytest that starts it against a temporary directory and fetches `/`.
- [x] 2.2 Have `start` make the local player on first use and return a fresh session token each call. Verified by: pytest - the token reads the campaign; a second `start` on the same directory returns the same account with its progress; the account is an ordinary player.
- [x] 2.3 Make a start that cannot bind raise an error whose message says the port is in use. Verified by: pytest with the port already held.
- [x] 2.4 Move `default_base_path`, `default_backend` and `make_repository` to a module in `storage/`, and the program lookup to `http/views.py`, so that `storage/`, `service/` and the server import nothing from `cli/`; `cli/session.py` still names them. Verified by: the existing suite passes and nothing under `storage/` or `http/embedded.py` imports `cli/`.
- [x] 2.5 Add a pytest that makes `requests`, `certifi`, `urllib3`, `idna`, `charset_normalizer` and `segno` unimportable, starts the embedded server and fights a campaign step. Verified by: it passes, and fails if `import requests` is put back in the server's path.
- [x] 2.6 Describe the module in `MODULE_DESCRIPTION.md`. Verified by: the entry exists.

## 3. The Android project

- [x] 3.1 Add `android/` with the Gradle wrapper, Chaquopy, `arm64-v8a` (and `x86_64` for debug), taking `src/` as a source directory, with every Python package named in `requirements.txt` and installed with `--no-deps`. Verified by: `./gradlew assembleDebug` produces an APK, and listing its Python packages shows none of `requests`, `certifi`, `urllib3`, `idna`, `charset-normalizer` or `segno`.
- [x] 3.2 Write the activity: start Python, call `embedded.start` with the app's files directory, set the `bgc_session` cookie, load the URL in a full-screen WebView with JavaScript and DOM storage on. Verified by: the app opens on the campaign with no sign-in screen.
- [x] 3.3 Add the manifest and network security config: `INTERNET` only, cleartext to `127.0.0.1` only. Verified by: the installed app lists no runtime permissions, and the game is not reachable from another device.
- [x] 3.4 Show a start failure on screen with its reason. Verified by: with port 45679 held by another app, the screen says so.
- [x] 3.5 Map the back action to the WebView's history, leaving the app from the first screen. Verified by: back from a level shows the map; back from the map leaves.
- [ ] 3.6 Add an app name and launcher icon drawn from the page's favicon. Verified by: the icon is on the home screen.

## 4. Touch

- [ ] 4.1 Play the first chapter on a phone with no keyboard and list every action that could not be done. Verified by: the list is in this change's directory, empty or not.
- [ ] 4.2 Give each listed action a touch control in the page. Verified by: the list replayed on a phone, and the existing browser tests still pass.

## 5. Signing and CI

- [x] 5.1 Commit a keystore under `android/` and sign debug and release builds with it. Verified by: two builds from two clean checkouts install over each other.
- [x] 5.2 Add `.github/workflows/android.yml` building the APK on push and uploading it. Verified by: an APK can be downloaded from a run.
- [ ] 5.3 On a push to `master`, publish the built APK as `board-game-concept.apk` on the `android-latest` release, replacing the one before, with `contents: write` on that job only. Verified by: the fixed address downloads the new build in a browser that is not signed in to GitHub, and a push to another branch leaves it alone.
- [x] 5.4 Set `versionCode` from the run number and `versionName` from the commit. Verified by: Android's app info shows the commit of the installed build.
- [x] 5.5 Install a build, win a level, install a later build over it. Verified by: the level is still won.

## 6. Notices

- [x] 6.1 List the native libraries inside the spike's APK and add each one's licence text, with CPython's, Chaquopy's and the game's, under `android/notices/`. Verified by: every `.so` in the APK is accounted for in that directory.
- [x] 6.2 Add the Gradle task that builds `THIRD_PARTY_NOTICES.txt` from the installed distributions and `android/notices/`, packages it as an asset, and fails on a distribution with no licence file. Verified by: the file in the APK names every bundled package; removing one package's licence file from the build fails it by name.
- [x] 6.3 Add the "Licences" launcher shortcut and the screen that shows the asset. Verified by: in aeroplane mode, long-pressing the icon and choosing Licences shows the notices.
- [x] 6.4 Blank the certificate list Chaquopy brings (MPL-2.0). Verified by: `cacert.pem` in the APK holds no certificate, and the app starts.
- [ ] 6.5 Publish `THIRD_PARTY_NOTICES.txt` on the `android-latest` release beside the APK. Verified by: both files are on the release after a push to `master`.

## 7. Documentation

- [ ] 7.1 Add "Playing on an Android phone" to the README: the release link and a committed QR code of it (drawn with `segno`), how to allow its install, what it does and does not do, where its licences are, and that Termux is still how to host. Verified by: a person following only that section gets the game running on a phone that has never had it, and the QR code scans to the link.
- [x] 7.2 Record in `SPEC_COVERAGE.md` anything the app does not yet do that its spec says. Verified by: the entry exists, or the spec is met.
