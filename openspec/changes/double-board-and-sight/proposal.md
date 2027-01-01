# Proposal

## Why

An 8×8 board is full before anyone has moved: an army spans every column, the two
start four empty rows apart, and a unit learns of an enemy only by walking into it.
A board with room to manoeuvre, and units that see what is beside them, lets an army
react to an enemy that is coming rather than only to one it has hit.

## What Changes

- **BREAKING** The default board becomes 16×16, for multiplayer games and every
  campaign level. The largest board allowed becomes 16×16, from 10×10.
- The whole board still fits a phone screen without scrolling, in the Android app and
  in a browser. Its squares are about half as wide, so a finger on the board shows
  which square it is on and the choice is made on release.
- The default army, and every army the campaign ships, stands in the middle eight
  columns at its player's own edge: columns 4 to 11, rows as deep as now.
- Every unit sees the eight squares around it at the end of each turn, walls and
  sleeping units included. An enemy there is shown to the unit's player as an enemy
  it has fought is, and both sides see each other.
- What an army sees goes on its map, so programs and rule cards act on it from the next
  turn: an enemy in sight is a known enemy, and an empty square in sight is known empty,
  which clears an enemy remembered there.
- An order to go to a square or form a line can name any of the 16 columns and rows.

**Left alone, at the user's request:**

- No rebalancing. Level targets, budgets, opponents, reference armies, lessons and the
  places named in shipped orders stay as written, to be judged by manual play. Some levels
  may not be winnable by their reference army, and some stars may be out of reach.
- No backward compatibility. Saves, formations and games from before are not migrated.
  The app's data is to be cleared before testing.
- The recorded match results and the commentary in `matches/` are not played again.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `board-model`: a board may be up to 16 by 16
- `default-army`: the default board is 16 by 16 and the default array stands in its middle columns
- `visibility`: an enemy one square away is seen, diagonals included, as well as one that was fought
- `unit-program`: the army's map learns from sight as well as from standing and fighting
- `campaign-ladder`: armies the campaign ships stand in the middle columns
- `campaign-hardcore`: an enemy in sight is shown, and the squares around a unit are known
- `command-cards`: an order's place may be any square of the larger board
- `web-interface`: the largest board on a phone, choosing a small square with a finger, and what an army knew

## Impact

- `domain/board.py`, `unit.py`, `army_map.py`, `army.py` and `rule_program.py`: the size
  limit, sight, what the map learns, the centred array and the numbers an order carries.
- `service/turn.py` and `storage/serialise.py`: who is shown whom, and telling whether a
  game is repeating itself. No stored document or table gains a field.
- `service/campaign.py`: where a shipped army's columns fall.
- `board.js`, `level.js`, `armoury.js`, `play.js`, `rules.js` and `style.css`. The Android
  app runs the same server and pages and needs no code of its own, only a new build.
- Tests that assert how a level is won or scored will fail. They are marked as expected to
  until the levels are retuned. `GAME_RULES.md`, `PROGRAMMING_GUIDE.md` and `README.md` change.
