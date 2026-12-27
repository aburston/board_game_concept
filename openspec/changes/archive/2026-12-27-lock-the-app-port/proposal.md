# Proposal

## Why

The question asked was whether the game, played by one person on a phone,
exposes a port. **It exposes none to the network.** It does open one port that
the phone's other apps can reach, and that port answers some requests without
asking who is calling. Nothing holds either fact in place beyond one address
and one narrow check.

### What was checked

At commit `926d2f9`, for the Android app:

| Question | Answer | How it was checked |
|---|---|---|
| What does it listen on? | One TCP socket, `127.0.0.1:45679`. No IPv6, no UDP | The app's server run on Linux and its sockets read from `/proc/net` |
| Can another device reach it? | No | On Linux, a connection to the machine's own network address was refused. On the emulator, CI's drive of this commit found the port on `127.0.0.1` alone |
| Can a setting widen it? | No. The address is a constant in `http/embedded.py`; the app does not use `bgcapiserver` or its `--host` | Read |
| Does the published APK add anything? | No. One permission, `INTERNET`; two screens, no services, receivers or providers; not debuggable | The manifest of the released APK, build `0.1.0-926d2f9` |
| Can another app on the phone reach it? | **Yes**: loopback is shared by every app | By design; accepted in `android-standalone-apk` |
| What does it answer without a credential? | The page, `/_/health`, `/_/program`, `/_/program/check`, and **registering an account and signing in to it** | Asked of the running server |
| Is the player's campaign readable that way? | No: `401`. The published `admin` password is refused too | Asked of the running server |
| Does it check the `Host` it is asked for? | No: a request naming `evil.example` was served, and registered an account | Asked of the running server |

Not checked: a physical phone, and a request from a second device over Wi-Fi.

So another app can fill the game's storage with accounts and campaigns of its
own and make the phone work on them. A web page open in the phone's browser
might do the same by DNS rebinding, since `Host` is not checked; that was not
tried against a browser. Neither can read or change what the player has won.

Two other ways to play alone on a phone, for completeness: a browser pointed
at somebody else's server opens no port on the phone, and `bgcapiserver` under
Termux binds loopback unless it is told `--host 0.0.0.0`.

## What Changes

- **The app's server answers only the app.** Every request, for whatever
  path, has to carry a key made afresh each time the server starts and given
  only to the app's own page. Anything else is refused before the game sees it.
- **The loopback address is held by tests over everything the app opens**, not
  only the one port the drive looks for today: a second socket, or a wider
  one, fails the build and is not published.
- No change to `bgcapiserver`, the served contract, the page, the rules, or
  the app's permission. Nothing a player sees changes.

Assumption recorded here: "exposing ports" is taken to mean being reachable
by anything other than the app itself. The port stays open on loopback; having
no port at all is possible, larger, and weighed in the design.

Not in this change: hosting from Termux, which is meant to be reachable, and
any security review beyond ports.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `android-app`: adds that the app's server answers only the app, and that the
  app listens nowhere but the phone's own loopback address. The capability is
  introduced by `android-standalone-apk`, which is not archived yet, so that
  capability begins here with the purpose given there, and that change adds the
  rest when it is archived.

## Impact

- `src/board_game_concept/http/embedded.py`: the key, and the check in front
  of the app.
- `android/app/src/main/java/.../MainActivity.java`: one more cookie.
- `android/reference.py`, `android/drive.cjs`, `tests/test_embedded_server.py`:
  send the key, and test for its absence.
- `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md`: say so.
- No new dependency, permission or stored data. Campaigns are untouched.
