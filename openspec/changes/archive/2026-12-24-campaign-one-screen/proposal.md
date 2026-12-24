# Proposal

## Why

A campaign level is meant to be one screen, but its workshop scrolls. On a
phone 740 pixels high only 248 of the workshop's 615 are in sight, so a unit's
cards, which are the game, are out of view until they are scrolled to; the
hint and an open card overflow it even on a desktop, and the map of levels
runs past the window too.

## What Changes

- **Nothing in the campaign scrolls.** The level and the map each fill the
  window and stay still, in any window at least 360 wide and 640 high, or 900
  wide and 480 high.
- **On a narrow window the level has two sides**: the board, and the workshop.
  A button at the bottom flips the whole screen from one to the other. FIGHT
  stays beside it on both sides, in the same place.
- **What does not fit is on a further page.** A button at the bottom of the
  workshop, saying which page of how many, turns to it. It is there only when
  there is more than one page. A type's first page holds its statistics and
  as many cards as fit; its other cards follow.
- **One thing at a time.** The hint, a level's new icons, a card being changed,
  a type's looks, the stock doctrines, the C and the machine code each take the
  workshop's place while they are open, with a button to go back, in place of
  being added above or beneath it.
- **The screen flips itself where a press asks for the other side**: choosing
  an enemy, or a unit of a fight being studied, shows what is read of it;
  starting a fight shows the board; trying again returns to the side the
  player was on.
- **The board's side of a narrow window** also carries the types to place from,
  and the hint, study and reset buttons.
- **The map is paged** the same way, and opens at the page of the furthest
  level.
- **A window smaller than that**, or one whose text has been enlarged until it
  does not fit, scrolls as a whole and hides nothing.

Non-goals:

- The multiplayer screens: the lobby, the armoury and a game being played. They
  may follow in a change of their own.
- Any change to the rules, the levels, or what is kept or served.
- A layout of its own for a phone held sideways, which is less than 640 high
  and so scrolls.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `web-interface`: a level and the map fit the window without scrolling; a
  narrow window has two sides and a button that flips them; what does not fit
  is paged; what is opened in the workshop takes its place; a card can be moved
  to another page; the sides and pages are reached from the keyboard.

## Impact

- `http/static/`: `level.js`, `workshop.js`, `rules.js`, `campaign.js` and
  `style.css`, and a new module for paging.
- The browser walks of the campaign and the helpers they share, some of which
  scroll the workshop today; `test_static_serving.py`.
- `README.md` and `SPEC_COVERAGE.md`.
- No change to the server, the storage or the HTTP contract, and no new
  dependency.
