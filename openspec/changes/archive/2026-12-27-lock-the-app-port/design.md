# Design

## Context

See proposal.md for what was found. `embedded.start(home)` binds
`127.0.0.1:45679`, serves the ordinary Flask app on a thread, and returns
`(url, token)`. `MainActivity` puts the token in the WebView's cookie jar as
`bgc_session` and loads the URL. The Flask app is the one `bgcapiserver`
serves, and it must answer registering, signing in and the page without a
credential, because over a network that is how a person gets one.

## Goals / Non-Goals

**Goals:**

- One check, in front of everything, that a new route cannot forget.
- Nothing in `create_app`, the routes or the page knows about it.
- The listening address tested on the desktop and on a device.

**Non-Goals:**

- Defending against a rooted phone, or a debugger on a debug build.
- Defending against another app wasting the port: see Risks.

## Decisions

**A key per server, checked by a WSGI wrapper in `embedded.py`.** `start`
makes `secrets.token_urlsafe(32)` when it makes a server, wraps the Flask app
in a function that compares the request's `bgc_app` cookie with it
(`secrets.compare_digest`), and hands the wrapped app to `make_server`. A
mismatch is an empty `403`, before Flask is called. Being outside Flask it
covers static files, errors and routes not yet written. *Instead of* a
`before_request` in `create_app`, which would be a switch in the shared server
that a deployment could meet.

**A key of its own, not the session token.** Signing out deletes the session,
and the page has to go on working after it. *Instead of* requiring
`bgc_session` everywhere, which would leave a signed-out player with a page
that is refused.

**A cookie.** The WebView sends it with everything the page asks for,
including scripts and sounds, which a header set in `api.js` would not cover.
It is `HttpOnly`, and set as `bgc_session` is. Cookies ignore ports, but this
jar belongs to the app and the app loads one address, so no other server is
sent it.

**`Host` is not checked separately.** A rebound page runs in another browser,
under another name, and has no way to the key. A second check would guard
nothing the first does not.

**`start` returns `(url, token, key)`.** Its callers are `MainActivity`,
`reference.py` and the tests, all in this repository. Asked again in one
process it returns the running server's key, so a screen made again works.

**The key is held in memory only.** It lives beside the server in `_running`.
The WebView may keep its cookie on disk, in the app's private storage; by the
next start that value opens nothing.

**The address is tested twice.** On the desktop, a pytest starts the server in
a process of its own and reads that process's sockets from `/proc`, skipping
where there is no `/proc`. On the device, `drive.cjs` lists sockets by the
app's uid rather than by port number, with the network on, and also tries the
phone's own network address. Requests from "another app" are made through
`adb forward`, which arrives on loopback from outside the app.

### Considered: no port at all

The WebView's requests can be answered inside the app with
`shouldInterceptRequest`, keeping the same address so that `localStorage`
survives. The `INTERNET` permission could then go, and Android itself would
refuse the app any network socket: the strongest guarantee there is.

It is not chosen because that hook is not given the body of a POST or PUT.
Bodies would have to go round it through a script bridge, so the app would run
a different transport from every browser, with its own way of failing, and
whether a WebView without `INTERNET` behaves on every Android from 7 up would
need proving first. The key closes what was found in a few dozen lines. If no
port at all is what is wanted, it is a change of its own and replaces this one.

## Risks / Trade-offs

- [Another app can still see that the port is open, and can hold connections
  to it or take it before the game starts] → it can make the game slow or stop
  it opening, which the app says in words; it can read and change nothing.
  Accepted. Only having no port removes it.
- [The cookie is not set before the page loads] → the page is loaded from the
  callback of the last cookie set, as today; the drive would show a refusal.
- [WebView opens a socket of its own and the by-uid check trips on it] → the
  check is for sockets that accept: TCP listening, and UDP with no peer. If one
  appears it is worth knowing about before it is excused.
- [`android-standalone-apk` is archived after this change] → the requirements
  here are all additions under new names, so either order works. This delta
  carries the capability's purpose, for when it is the first.
