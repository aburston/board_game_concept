## Why

A card that can never be reached is marked **never**, and opened says which card is in its way. That covers a card below one that is `always` so, or that asks the very same thing. It does not cover a card below one that asks the same thing more widely: under "when my energy is below 5, sleep", the card "when my energy is below 3, hold" can never act, and nothing says so. Nor does anything say so of a card that its own unit's figures rule out: a unit rests 2 energy every turn, so "when my energy is below 2" is never so.

The warnings are a linter for cards: each is certain from the cards and the figures, and none stops anything.

## What Changes

- A card is also marked where a card above it has the same condition with a number that takes in its own, and ends the turn or has already given the order.
- This holds for every condition with a number that can be compared: energy, health, the distance of an enemy, of the enemy flag and of an enemy from one's own flag, how many of a squad are left, the turn, and the turns without an order.
- A card is marked **unmet** where the figures of its type mean its condition is never so, and the open card says the least the unit ever has. *A step* and *a step and a strike* are worked out from the figures first.
- A condition the figures make so on every turn counts as `always` for the cards below it.
- The word on a card that one above it keeps from acting is **blocked** and no longer **never**, which said little until the card was opened.
- A report below such a card that is `do as I was told` is marked **too late** on the same terms.
- The sentence on a blocked card that is open, and what it says would mend it, are the ones there are now.
- The Pawn and the Scout given in Basics lose the one card each that could never act.
- It is a warning, as now: nothing is stopped from being kept or fought.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rule-programs`: a rule is known never to act below one with a wider condition.
- `web-interface`: the words **blocked** and **unmet**, and what an unmet card says when it is open.
- `command-cards`: a report is known to come too late on the same terms.

## Impact

- `domain/rule_program.py` (`warnings`, and what each condition says of its number) and `service/campaign.py`, which gives it the figures.
- `http/static/rules.js`, `README.md`, `RULE_LANGUAGE.md` and `tests/test_card_warnings.py`.
- Armies already made may show a warning they did not. Nothing is stored.
