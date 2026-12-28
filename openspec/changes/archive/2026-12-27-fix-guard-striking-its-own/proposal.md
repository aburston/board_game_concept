# Proposal

## Why

On Workshop step 7, Raiders, the enemy's two Heavies walk into the Keep they
stand beside, destroy it, and so destroy their own flag. The player wins
without striking the last blow. It was reported as a strange win condition;
the rules are as written, and it is two opponent programs that are wrong.

### What was found

`guard8.c` steps towards the nearest known enemy and never asks whether one of
its own stands on the square. `fugitive.c`, which walks the flag along its own
edge, does not ask either. Every other program that moves does.

Each level was fought by 120 formations: 60 variations of a shipped solution
and 60 drawn at random. "Own flag" counts the fights in which a unit struck
its own side's flag carrier.

| Opponent | Own flag, today | Own flag, both fixed |
|---|---|---|
| Workshop 7, Raiders | 55 of 120 | 0 (this level has no fugitive) |
| Workshop 6, Out of Sight | 3 of 120 | 0 of 120 |
| Freeplay, Bulwark | 0; its Heavies strike their own Walls instead | 0 |

- **The solution shipped with step 7 wins this way.** On its last turn both
  blows on the enemy flag are the enemy's own. So the proof that the step can
  be won proves less than it says.
- **Fixing the guard alone is not enough.** On step 6 the Keep still walks into
  a Heavy.
- **Basics is not affected.** No own-flag blow was found on level 6, which uses
  the guard, in 390 fights, or on level 8, which does not, in 440.

## What Changes

- The guard and the fugitive rest a turn rather than step onto one of their
  own. Nothing else about how they choose changes.
- Every shipped opponent is held by a test to never ordering a unit onto a
  square one of its own stands on.
- Every shipped solution is held by a test to landing a blow of its own on the
  enemy flag on the turn it falls.
- **Bulwark and Advance change places in Freeplay.** Its order is from the
  easiest, by how many of seven armies win and then by the share of 200
  formations that do. Bulwark falls from 6 armies to 5 once its Heavies stop
  breaking their own Walls. Advance is at 5 too, and is beaten by 30% of the
  formations to Bulwark's 29.5%: they are all but even.

No level's targets, budget, units or shipped solution change. Step 7's solution
takes 13 turns where it took 11, which is exactly its target of 13.

Not in this change:

- **Two units of one side stepping into the same empty square** strike each
  other, as the rules say. The Heavies of Basics 6 can still destroy each other
  so. See the design.
- **Draws and stalemates on Basics 8.**
- The rules of play, and the player's own cards.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-ladder`: an opponent never orders a unit onto its own, and a
  shipped solution takes the enemy flag by its own blow.

## Impact

- `campaign/doctrines/programs/guard8.c` and `fugitive.c`; `OPEN_FIGHTS` and
  the measurements beside it in `service/campaign.py`.
- Levels fought differently: Basics 6, Workshop 6 and 7, and Bulwark and
  Fugitive in Freeplay.
- Saves: nothing is converted. Wins, stars and kept fights stay, including a
  step 7 win the enemy handed over. Freeplay levels are kept by name, so the
  swap moves no progress.
- `matches/` records of earlier games stand as played. A series fought again
  with these doctrines will differ from them.
