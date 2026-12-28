# Proposal

## Why

The first level of Basics shows a fight and never says what the numbers in it are. A
new player sees blocks go from two units and is not told that a step costs energy,
that thinking does, or why a strike took one health and not two. Energy is the worst
of the three: the Pawn begins the first attack with 2 and ends it with 2, wherever it
was put, so all that it spent is hidden by what it got back.

## What Changes

- On level 1 of Basics the fight stops at the first attack, once the units have met
  and the blow is marked. Speech bubbles on the board, one at a time, say what each
  value was, what was taken from it, how that was worked out and what it is now. Then
  the fight goes on.
- There are five, in the order the turn is resolved, each pointing at its unit:
  1. **Compute**: the ticks the Pawn thought for, its meter, and when that costs energy.
  2. **Energy spent**: on thinking, on the step and on the strike.
  3. **Energy back**: the rest at the end of the turn, and the most it can hold.
  4. **Health, yours**: what the enemy's strike took from the Pawn.
  5. **Health, theirs**: what the Pawn's strike took from the enemy.
- The numbers are those of the fight being watched, not of an example. The Pawn may be
  put on any square of its half, and the sums are right for each.
- NEXT and BACK go through them, and closing them goes on with the fight at once. SKIP
  still goes to the end of the fight.
- They are shown whenever the level is fought, and on no other level.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-basics`: the first level gives an account of its first attack
- `web-interface`: the bubbles, and a fight that waits while they are read

## Impact

- `campaign/basics/1.yaml` says that its first attack is explained; the level is
  otherwise as it was, and is won by the same formations in the same turns and ticks.
- `service/campaign.py` works out the account and puts it with that turn of the kept
  fight. `GET /campaign/steps/<key>/fights/<which>/turns/<turn>` gains one field.
- `turns.js` can wait on a turn; `level.js` shows the bubbles, from a new module;
  `style.css` for the look, on that of the replay's bubble.
- No rule, price or program changes, and nothing new is kept in a save.
