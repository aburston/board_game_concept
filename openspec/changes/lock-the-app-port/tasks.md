# Tasks

## 1. The key

- [ ] 1.1 In `http/embedded.py`, make a key with each server, wrap the app so that a request without it in the `bgc_app` cookie gets an empty 403, and return `(url, token, key)` from `start`. Update the existing tests and `android/reference.py` to match. Verified by: `pytest tests/test_embedded_server.py` passes.
- [ ] 1.2 Test the refusals: with no key, a wrong key, an earlier server's key, and the session token alone, for `/`, a static file, `/_/health`, `/_/program/check`, `POST /accounts`, `POST /sessions` and a path that does not exist, and under another `Host`. Verified by: each is an empty 403, the account store is unchanged after them, and the test fails with the wrapper taken out.
- [ ] 1.3 Test what must still work: a second `start` in one process gives a key that is answered; after signing out the page is still answered; an app from `create_app` alone gives the page and registers with no key. Verified by: the tests pass.
- [ ] 1.4 Describe the key in `MODULE_DESCRIPTION.md` where it describes `embedded.py`. Verified by: the entry says what is refused and why loopback is not enough.

## 2. The app

- [ ] 2.1 In `MainActivity`, set the `bgc_app` cookie, `HttpOnly`, before the page is loaded. Verified by: a debug build opens on the campaign, and `document.cookie` in the page shows neither cookie.
- [ ] 2.2 In `drive.cjs`, send the key to the desktop reference, and through `adb forward` ask the phone for `/` and `POST /accounts` without it. Verified by: the drive passes, and both are refused.

## 3. The address

- [ ] 3.1 Add a pytest that starts the server in its own process and lists that process's TCP and UDP sockets, IPv4 and IPv6, skipping where there is no `/proc/net`. Verified by: it finds one, listening on `127.0.0.1`, and fails with `HOST` set to `0.0.0.0`.
- [ ] 3.2 In `drive.cjs`, replace the check for one port with one for every accepting socket of the app's uid, made with aeroplane mode off, and try the port at the phone's own network address. Verified by: the drive finds one, on `127.0.0.1`, and the connection is refused.
- [ ] 3.3 Name both checks in the `android-app` row of `SPEC_COVERAGE.md`. Verified by: the row says which test holds which requirement.

## 4. The whole

- [ ] 4.1 Run the Python suite and the Android workflow on the branch. Verified by: both are green, including every level of the drive.
- [ ] 4.2 With the app open on a real phone, open `http://<the phone's Wi-Fi address>:45679/` from another device, and `http://127.0.0.1:45679/` in the phone's own browser. Verified by: the first does not connect and the second is refused.

## Workflow follow-up

- Archive `android-standalone-apk` before this change, since it creates the `android-app` spec these requirements are added to.
