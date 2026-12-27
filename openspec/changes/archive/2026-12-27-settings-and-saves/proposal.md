# Proposal

## Why

The speaker button opens a small panel that can only hold the volume, and there
is nowhere to put anything else a player may want to set. Nor is there a way
back: an account has one campaign, and once it has been played it cannot be
begun again, or lent to somebody else, without a new account - which the
Android app does not offer at all.

## What Changes

**A settings screen**

- The speaker button at the top of every screen becomes a **settings button**. It
  opens a settings screen over whatever is showing, and closing it goes back to
  exactly that.
- **The volume moves into it**: music, effects, and sound on or off. `M` still
  silences from anywhere, and the settings button still shows when sound is off.
- A fight or replay **waits while settings is open** and then goes on from the
  same turn. Today it goes on behind the volume panel; a full screen would hide it.

**Three saves**

- An account has **three saves**, each a whole campaign of its own: levels won,
  stars and best scores for every level, army, formations and kept fights.
- **The game opens on a screen that asks which to play**, showing each save's
  level reached and stars earned. Choosing one plays on from there; choosing an
  empty one begins a new game. A player can leave it at any time and choose
  another, and the others stay exactly as they were left.
- The map and settings both lead back to that screen.
- Saves are kept as they are played. There is nothing to press to save.
- The campaign an account has today becomes its first save, with nothing lost.

**Clearing**

- Any save can be **cleared**, from the screen that lists them, or from settings for
  the one being played, after a second press that says what will be lost.
  Clearing from settings starts that save again at the first level of Basics.
  There is no undo.
- Clearing never touches the other saves, the volume, the account, or
  multiplayer games.

**No multiplayer in the Android app**

- The app shows **no link to multiplayer**, and an address of a multiplayer
  screen leads to the campaign. The browser version keeps it. Turning it on
  again in the app later is one setting; no multiplayer code is removed.

### Settled with the user

- The saves are three separate campaigns that save themselves, chosen between at
  the beginning. They are not several saves of one campaign.
- Clearing is one save at a time. There is no button that clears all three.

Not in this change: naming or copying saves, moving them between devices,
undoing a clear, new sounds or music, and any other setting.

## Capabilities

### New Capabilities

- `settings-screen`: how settings is opened and closed, what is on it, and what
  happens to the screen beneath.
- `campaign-saves`: an account's three saves - what each keeps, which is being
  played, choosing one when the game opens, leaving it for another, and clearing them.

### Modified Capabilities

- `game-sound`: the volume is reached through settings, and the settings button
  says what the speaker button said.
- `campaign-progress`: an account has up to three campaigns, one of them being
  played, where it had one.
- `web-interface`: settings during a fight, playback waiting behind it, and
  multiplayer offered only where the server offers it. A player arrives where a
  save is chosen.
- `android-app`: the app offers no multiplayer.

## Impact

- **Storage**: `storage/campaign_store.py` keeps several campaigns for an account
  and a small index of them. Existing campaigns stay where they are and are not
  converted.
- **Service**: `service/campaign.py` works on the save being played, and gains
  listing, playing and clearing.
- **HTTP API**: three new routes under `/campaign/saves`, and an optional `save`
  on every campaign request. `GET /campaign` and the account's answers each gain
  a field; nothing served today is lost.
- **Web interface**: new `settings.js` and `saves.js`; changes to `sound-control.js`, `app.js`,
  `api.js`, `campaign.js`, `level.js`, `turns.js`, `sprites.js`, `style.css` and
  `index.html`.
- **Android**: one argument in `http/embedded.py`; `android/drive.cjs` checks it.
  No new permission or dependency.
- **Docs**: `README.md`, `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md`.
