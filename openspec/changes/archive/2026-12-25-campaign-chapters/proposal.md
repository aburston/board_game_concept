# Proposal

## Why

The campaign's first level already asks a new player to design a unit and
program it, before they have seen a fight or learned what the board does. The
other end is no clearer: the open fights after the last level are a list with
no name. The campaign should teach the board first, then designing, and then
let a player loose.

## What Changes

The campaign becomes **three chapters of eight levels**:

| | Basics | Workshop | Freeplay |
|---|---|---|---|
| Levels | eight new | the eight there are | eight of the nine doctrines |
| Army | one unit, growing to a full army | one unit, growing to a full army | a full army |
| Types and points | 1 type to 8, up to 320 points | 1 type to 8, 20 to 320 points | any number, 320 points |
| Units | given, cards read-only | designed by the player | designed by the player |
| The player decides | where units stand, who has the flag | everything | everything |
| Opened | one by one | one by one, after Basics | all at once, after Workshop |

- **Basics and Workshop climb the same way**, each from a single unit to a full
  army by level 8. Basics adds one of the game's eight stock types on each
  level; Workshop makes room for one more type of the player's own, as now.
- **Basics is fought with units the game gives.** Their statistics and cards
  can be read and not changed, so a player learns to read cards before writing
  any. Levels 1 to 4 give an exact set of units to stand on the board; levels 5
  to 8 give a roster to choose from within a budget.
- **Basics is for beginners, and gets harder as it goes.** The first level is won
  by pressing Fight. Each of the others shows one idea, asks a little more than
  the level before, and is not won until the player changes something.
- **No level is skipped.** In Basics and Workshop each level opens only when the
  one before it is won.
- **Workshop is today's campaign**, unchanged in its levels, budgets, icons and
  stars. It begins with an empty army, as now.
- **Freeplay is the doctrines, named and put in order**, easiest first, all open
  at once. Screen is no longer offered: it plays as Advance does with two units
  moved. It stays in the game for the match series that uses it.
- **Everybody begins at Basics.** Workshop opens when Basics is finished, for a
  campaign begun before this change as for a new one. Nothing is done to carry
  earlier progress over.
- **The map is a page for each chapter**, and each chapter's eight levels have
  the eight composers' themes in the same order.
- Stars: Basics levels 5 to 8 have three. Levels 1 to 4 have two, for turns and
  thinking, as every formation there costs the same. Freeplay has none, as now.

**BREAKING**: every account's first level is a Basics level and its army cannot
be begun until Workshop opens. Campaigns begun before are not carried over: they
are shut out of Workshop until Basics is won. Clients that fight step 1 before
then are refused, and told which level opens it.

Not in this change:

- Skipping Basics.
- Stars, targets or proofs of winning for Freeplay.
- Carrying the units of Basics into the player's army.
- New rules, sprites, icons or music, or any change to a Workshop level.

## Capabilities

### New Capabilities

- `campaign-basics`: the first chapter - the units it gives, what may be done
  with them, what its eight levels teach, and the proof of each.

### Modified Capabilities

- `campaign-ladder`: the campaign is three chapters; the eight steps are the
  second; eight doctrines in a fixed order are the third.
- `campaign-progress`: what opens each chapter, and stars where a level has two targets.
- `web-interface`: the map by chapters, where a player arrives, a level whose
  units are given, and what follows a chapter's last win.
- `soundtrack`: a theme belongs to a level's place in its chapter.

## Impact

- **Content**: eight new level files with their opponents and winning
  formations, each a little harder than the last.
- **Service layer**: `service/campaign.py` knows a step by its number in many
  places, and has to know its chapter as well.
- **HTTP API**: Basics levels are served by the routes steps have, under keys of
  their own. Answers gain fields and lose none.
- **Storage**: no new field. Nothing is converted.
- **Web interface**: `campaign.js`, `level.js`, `workshop.js`, `lobby.js`,
  `app.js`.
- **Order**: built on `campaign-type-versions`, which must be finished first.
