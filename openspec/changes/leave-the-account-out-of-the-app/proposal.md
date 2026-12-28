# Proposal

## Why

The Android app has one player, who is signed in each time it opens and is told no
password. It still shows their name, "player", and offers to sign out, which leaves
them at a sign-in screen that nobody can get past until the app is closed and opened.

## What Changes

- The app shows no user name and no way to sign out, on any screen.
- The app's server says that it has one player, and the page goes by that. In a
  browser, with `bgcapiserver`, the name and the way to sign out are as before.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `android-app`: nothing of the app names its account or offers to sign out
- `web-interface`: the account is shown only where there may be another

## Impact

- `http/app.py` and `http/embedded.py` gain and give `one_player`; `POST /sessions`
  and `GET /accounts/current` say it. Both only gain a field.
- `app.js` and `level.js` leave the name and the button out.
- Every route is as it was, and what is kept in the app is not touched.
