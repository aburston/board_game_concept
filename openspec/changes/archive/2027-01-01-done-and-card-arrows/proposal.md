# Proposal

## Why

A card is changed as it is pressed, and each change is kept at once, yet the button that
leaves the card says **CLOSE**, which leaves it in doubt whether the change was made.
And to change the order of the cards a player must drag one by its handle, know a
keyboard shortcut, or open each card to find **UP** and **DOWN**: nothing in the list
itself says plainly that a card can be moved.

## What Changes

- The button that leaves an open card says **DONE**, with a tick, in place of **CLOSE**
  with a cross. It does what it did.
- Every card in a type's list has an up and a down arrow, which move it one place.
- The up arrow of the first card and the down arrow of the last are greyed out and do
  nothing. They are never taken away.
- Dragging, `Alt` with `↑` or `↓`, and **UP** and **DOWN** on an open card stay.

Not changed: **CLOSE** on what is only read or is not a card (the hint, the costs, the C,
the machine code, a type's looks, the stock doctrines, the sprites, settings), and the
cards of a fight being studied, which cannot be moved and get no arrows.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `web-interface`: a card in the list has arrows that move it; what leaves an open card
  says it is done; a pair of arrows that moves what it stands on may be a picture alone.

## Impact

- `src/board_game_concept/http/static/`: `rules.js` (the card), `workshop.js` (the
  button), `app.js` (which buttons may be a picture alone), `style.css`.
- `tests/browser/`: `walk.cjs`, `campaign_order.cjs`, `campaign_sides.cjs`,
  `campaign_study.cjs`.
- `README.md` and `SPEC_COVERAGE.md`.
- No change to the server, the routes, what is saved, or how a fight is resolved.
