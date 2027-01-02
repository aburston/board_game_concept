## Why

A card that can never be reached is marked **never**, and opened says which card is in its way. That covers a card below one that is `always` so, or that asks the very same thing. It does not cover a card below one that asks the same thing more widely: under "when my energy is below 5, sleep", the card "when my energy is below 3, hold" can never act, and nothing says so.

## What Changes

- A card is also marked **never** where a card above it has the same condition with a number that takes in its own, and ends the turn or has already given the order.
- This holds for every condition with a number that can be compared: energy, health, the distance of an enemy, of the enemy flag and of an enemy from one's own flag, how many of a squad are left, the turn, and the turns without an order.
- A report below such a card that is `do as I was told` is marked **too late** on the same terms.
- The mark, the sentence on the open card and what it says would mend it are the ones there are now.
- It is a warning, as now: nothing is stopped from being kept or fought.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rule-programs`: a rule is known never to act below one with a wider condition.
- `command-cards`: a report is known to come too late on the same terms.

## Impact

- `domain/rule_program.py` (`_above`, and what each condition says of its number).
- `tests/test_card_warnings.py`. The page shows what the server says and does not change.
- Armies already made may show a warning they did not. Nothing is stored.
