# Proposal

## Why

Cards are tried from the top, and on level 6 of Command that catches people out. A
headquarters with "always, form a line on row 8" above "when the Lances have formed
up, take their flag" lines its squad up and never sends it on: the first order to a
squad is the only one given that turn, so the second card can never act. The same
stall comes of soldiers with no *report to headquarters* card, and of ones that have
it below *do as I was told*. All three are drawn, and read out, exactly as cards that
work are, and a lost fight says nothing of why.

## What Changes

- A card that can never act says so on its face, in a word as well as by its look,
  and says which card above it is in its way when it is opened or read out.
- A question about a squad that nothing answers - *has formed up*, or *has fewer
  than N left*, of a squad that does not report - says that the squad does not
  report, and what to give it.
- A *report to headquarters* below *always, do as I was told* says that it comes too
  late: a unit that has got to its place stops at that card, so its headquarters
  never hears that it is there.
- An order to a squad that has no *do as I was told* says that nobody carries it out,
  and what to give the squad.
- These are warnings. The cards are kept, the level can still be fought, and nothing
  is moved or added for the player.
- Only what is certain is warned of. None of the card lists the game ships - every
  solution, every unit given and every stock doctrine - has a warning.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rule-programs`: which rules of a list can never act, and why
- `command-cards`: when a question about a squad has nobody to answer it, when a
  report comes too late, and when an order has nobody to carry it out
- `web-interface`: how a warning is shown on a card, in its sentence and to a reader

## Impact

- `domain/rule_program.py` gains the check, beside the pricing it is asked for with.
- `service/campaign.py` puts the warnings with each type's `price`, in the army of a
  level and in the answer to `POST /campaign/rules/check`. Both only gain a field.
- `rules.js` and `workshop.js` draw them; `style.css` for the look.
- `RULE_LANGUAGE.md` and `README.md` say what the warnings mean.
- No rule, price, program or fight changes, and nothing new is kept in a save. Hacker
  has no cards and is not touched.
