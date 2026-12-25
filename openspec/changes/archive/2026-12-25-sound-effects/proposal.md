# Proposal

## Why

The game looks like an arcade cabinet and is silent. A blow, a unit destroyed
and a flag falling are the moments a fight is about, and each passes as a small
mark on a square; a button gives nothing back when it is pressed.

This follows `beat-clock`, which makes units arrive at a moment a sound can be
put to.

## What Changes

- **Fights are heard.** A strike and an explosion for each square fought over,
  as its mark appears, and a sound of its own for a flag falling.
- **Buttons and selections are heard**: a press, a thing chosen, a unit picked
  up and put down, and something refused.
- **A win, a loss, a draw and a stalemate** each have a short tune, played when
  the result is told and not before.
- **The sounds are 8-bit**: made by the page as it runs, from the pulse,
  triangle and noise voices of a games console of the time. No recordings.
- **A speaker button on every screen** opens a volume control, and `M` turns
  the sound off and on. Both are remembered by the browser.
- **Sound is on at a modest volume** from the first press, browsers allowing
  none before it.

Non-goals:

- Music, which is `soundtrack`.
- Any sound at the command line.
- A sound told apart by unit type, sprite or side.
- Keeping the volume with the account.

## Capabilities

### New Capabilities

- `game-sound`: what is heard and when, how loud, how it is turned off, and what
  it must never give away or get in the way of.

### Modified Capabilities

- `web-interface`: what may be pressed while a fight is shown for the first time
  now names the sound control.

## Impact

- `http/static/`: new modules for the voices and for the control; `index.html`,
  `app.js`, `play.js`, `level.js`, `workshop.js`, `rules.js`, `armoury.js` and
  `style.css`.
- The browser walks, `test_static_serving.py`, `README.md`,
  `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No change to the server, the storage or the HTTP contract, no new dependency,
  and no sound files to license or serve.
- Depends on `beat-clock` being built first.
