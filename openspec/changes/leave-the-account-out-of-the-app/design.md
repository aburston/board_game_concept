# Design

## Context

The app's server already says there is no multiplayer, as `multiplayer: false`, and
the page draws no way to it. The name and the way to sign out stand in two headings:
the page's own and a level's.

## Goals / Non-Goals

**Goals:** nothing on the app's screens that is of no use to its one player.

**Non-Goals:** taking the account or signing in out of the server. The app's player is
an ordinary account, and the served contract is the same everywhere.

## Decisions

**A word of its own, `one_player`, and not `multiplayer: false`.** Games between
accounts may be offered in the app one day by turning that on, and it would still have
one player.

**Said by the server, not guessed from the browser.** The same page is served to a
phone's browser by `bgcapiserver`, where there are accounts to change between.

## Risks / Trade-offs

- [A session that ends while the app is open leaves the sign-in screen] → As before:
  it lasts far longer than the app stays open, and opening the app makes another.
