# Design

## Context

See proposal.md for why. What shapes the approach:

- The volume panel (`#sound-panel`, built by `sound-control.js`) is in the page
  and on no screen, because every screen is replaced whenever anything changes.
  Its button is drawn in two places: the page's heading, and a level's own.
- A campaign is one document per account in `campaigns/<account>/`, with its kept
  fights as games under `games/` beside it and one `.lock`. `Campaign` in
  `service/campaign.py` reads and writes only through `CampaignStore`, always by
  `account_id`.
- Stars are not stored: they are worked out from each step's bests, so a save
  that keeps a document keeps every star.
- A level queues its changes (`settled()` waits for them), and `march` in
  `turns.js` already holds a fight while the page is hidden.
- The app serves the same Flask app and page as `bgcapiserver`, started by
  `embedded.start`, and goes back with `WebView.goBack()`.

## Goals / Non-Goals

**Goals:**

- No campaign that exists today is moved or rewritten by the update.
- One place decides which save a request is about; no route or rule of the
  campaign knows there are several.
- Turning multiplayer on again in the app is one argument.

**Non-Goals:**

- Playing two saves at once in two tabs. The second tab is told, not served.
- Removing the multiplayer routes from the app's server. Only its links go, and
  the server is reachable by nothing but the app.
- Hiding "sign out" in the app, which behaves as it does now.

## Decisions

### Saves

**Three games that save themselves, not snapshots.** The campaign already keeps
every change at once and says so (`web-interface`, What Is Changed Is Kept At
Once). *Instead of* a Save button that copies the current game into a slot: that
would add a second idea of saving, a way to lose stars by loading an old copy,
and copies of every kept fight. What a player would want a snapshot for, trying
something without losing progress, is already safe: a level once won stays won.

**Each game has an id that is never used again.** An index for each account says
which id each save number holds, which number is being played, and the next id:

```
{"version": 1, "playing": 1, "next": 2, "saves": {"1": 1}}
```

Ids do three jobs. They make clearing atomic (below), they let a request say
which game it means, and they key what the browser remembers of a game.

**The existing campaign is id 1, where it already is.** Id 1 lives in
`campaigns/<account>/`; any other in `campaigns/<account>/saves/<id>/`, laid out
the same. With no index the answer is the example above, and the index is
written only when a player first plays or clears a save. So nothing is converted,
and an account that uses one save is stored exactly as today.

**The index is a file of its own**, `saves.yaml` or `saves.sqlite3`, written the
way each store writes a campaign. *Instead of* a table in `campaign.sqlite3`:
that file is save 1's, and damage to it must not take the other two with it.

**Clearing changes the index first, then deletes.** The save is dropped from the
index or, if it is being played, given a fresh id; that single write is the
clearing. The old game's document and `games/` are deleted after it. A stop in
between leaves files nothing refers to, and the next play or clear removes any
such directory. For id 1 only the document and `games/` are removed, not the
directory, which holds the index, the lock and the others.

**One lock for the account, as now.** `.lock` stays where it is and covers all
three saves and the index, so changing saves cannot fall between the read and the
write of a change. A fight holds it as it does today.

**The store hands out a save.** `CampaignStore` gains the index and gives, for an
account and an id, an object with today's `root`, `read`, `write` and
`remove_fight`. `Campaign` resolves which one inside its hold and is otherwise
unchanged. Reads that take no hold (a kept turn) resolve it once each.

### Which game a request means

**Every campaign route takes an optional `save`, the game's id, in the query.**
Where it is given and is not the id being played the answer is `409` with
`save_changed: true`, raised inside the hold. Without it the request is about the
save being played, so clients written before keep working. `api.js` adds it to
every campaign call from one variable, set when `GET /campaign` is read. On
`save_changed` the page says another save is being played, drops what it holds
and loads where the player now arrives. *Instead of* serving whichever id is
named: then "being played" would mean nothing, and a cleared id would still need
refusing.

| Route | Does |
|---|---|
| `GET /campaign/saves` | the three saves: `number`, `state` (`empty`, `kept`, `unreadable`), `playing`, and for a kept one its `id`, `reached`, `won`, `stars`, `of`, and each chapter's `won`, `stars` and `of` |
| `POST /campaign/saves/<number>/play` | play it, beginning it if empty; answers as the list does |
| `DELETE /campaign/saves/<number>?save=<id>` | clear it; here `save` is the game the caller saw in it, and a different one now is the same `409` |

`GET /campaign` gains `save: {number, id}`. A number outside 1 to 3 is `404`.
Clearing an empty save is not an error. Stars come from the code that gives them
to the map, so the two cannot disagree.

A save with nothing kept is `empty`, whether or not it is the one being played.

**An unreadable save** is caught for the list alone. Where it is the one being
played the campaign fails as it does today, and the screen where a
save is chosen, which reads only the list, is how the player gets out of it.

### Choosing a save

**A screen of its own, `#/saves`, where a player arrives.** `#/` leads there
instead of to the furthest level. It is drawn by `saves.js` from the list alone,
so nothing of a campaign is read, or begun, before one is chosen. Choosing calls
`play` and goes on to where that save has got to. An address of a level still
opens it in the save being played: a reload is not a new beginning. The map has a
link to it that says which save this is. *Instead of* going straight into the last
save and changing from settings, as first planned: saves are separate campaigns,
and the user wants the choice to be the first thing.

It is not part of the map's music, which `soundtrack` gives to the map, a level
and a replay.

### The settings screen

**A `<dialog>` opened with `showModal()`, in the page where the panel was.** It
survives redraws beneath it as the panel does, and the browser makes the rest of
the page inert, keeps the keyboard inside, and gives the keyboard back. It fills
the window on a phone and is a centred card on a wide one. *Instead of* a route,
`#/settings`: leaving a level's address drops the fight being shown and whatever
is open, which would make changing the volume cost something.

Key handlers on `window` (`app.js`, `level.js`, `play.js`) still hear keys pressed
in a dialog, so each is given the check `inPanel` is today, renamed `inSettings`.

**Back closes it by a history entry.** Opening pushes an entry with the same
address; `popstate` closes the dialog, and the close button and `Escape` go back
through it. The address does not change, so no `hashchange` fires and nothing is
loaded. The app needs no Java for it: `goBack()` is what it already calls.
Going to choose a save, or clearing this one, replaces that
entry with where it leads and loads.

**A fight waits behind it by the wait it already has.** `seen()` in `turns.js`
waits for "not hidden and settings not open". The turn comes back on the beat as
it does from another tab. Music is not stopped, unlike in a hidden page, or there
would be nothing to set its volume by.

**A module of its own.** `settings.js` has the dialog and the button; the question about clearing is `saves.js`'s
and is asked in both places.
`sound-control.js` keeps the switch, the sliders, `M`, and hearing what is
pressed, and gives `settings.js` its controls to place. The button is a gear, with
the crossed-out speaker beside it when sound is off, both drawn in `sprites.js`.

**The question replaces what it is about**, the save's row or its part of settings,
with KEEP and CLEAR. *Instead of* `window.confirm`, which cannot be styled or put the keyboard
on the safe answer. Pending changes are waited for with `settled()` before a save
is played or cleared; if they cannot be kept, nothing is changed and it says so.

**New-card notices are kept by game.** `board-game/icons-seen` is keyed by
username today. It becomes username and id, with id 1 reading the old key where
it has none of its own, so nobody is shown old cards as new after updating.

### No multiplayer in the app

**`create_app(multiplayer=True)`, and `embedded.start` passes `False`.** The
answers of `GET /accounts/current` and `POST /sessions` gain `multiplayer`, and
the page reads that: it draws no link, and takes `#/lobby`, `#/setup/...` and
`#/play/...` as `#/`. A client that is told nothing takes it as offered. *Instead
of* the page guessing from the user agent, which could not be tested on a
desktop, or a second build of the page, which is a second page to keep.

It is in the contract because `web-interface` allows the page nothing private.
The multiplayer screens and routes stay, so nothing has to be rebuilt later.

## Risks / Trade-offs

- [A cleared save is gone for good] → a question that names what is lost, with the
  keyboard on KEEP. No undo is offered and it says so.
- [A player expects "clear" to clear all three] → each save has its own button, and
  the question says which.
- [An older version is run after a newer one has cleared or changed saves] → it
  sees only what is in id 1's place, possibly nothing, and begins a new campaign
  there. The other saves are untouched, and a newer version finds them again.
- [The page is reloaded with settings open] → settings is closed and one press of
  back does nothing. Accepted.
- [`WebView` on Android 7 without `<dialog>`] → it has been in Chromium since 37;
  the page already needs far newer. The drive opens settings on a device.
- [`android-standalone-apk` is not archived] → the requirement here is an addition
  under a new name, so either order works.
- [Three saves of kept fights take three times the room] → at most two fights a
  level are kept, and clearing deletes them.
