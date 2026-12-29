# Proposal

## Why

Units in this game know only what they have touched, but the player of the campaign
knows everything: a level shows every enemy unit on its square before the fight, and
the fight and its replay show the whole board. An army can be built and placed to beat
exactly what is there, so scouting, reserves and rules that react to a surprise are
hardly ever needed. A hardcore mode puts the player in their army's place: they see
what their units see, and nothing else.

## What Changes

- **A save can be hardcore.** An empty save offers NEW GAME and HARDCORE. The choice
  is for the life of the save, is marked wherever the save is shown, and is kept if the
  save is cleared from settings. Every existing save stays ordinary.
- **Before a fight the enemy is hidden.** The opponent's half is drawn as unknown, with
  their flag on its square. No unit, type, statistic or count of the enemy is shown. The level's name, one
  line and hint are still there, and are all the player is told.
- **During a fight the board is what the army knows**, turn by turn:

  | On the board | Shown as |
  |---|---|
  | The player's own units | as now |
  | An enemy one of their units met this turn | the unit, with its attack, health and energy |
  | An enemy met on an earlier turn | a faded mark where it was met, and the turn |
  | A square the army has stood on | empty |
  | The enemy flag | a flag on its square, and not what carries it |
  | Everything else | unknown |

- **After a fight it stays hidden.** Studying a fight, won or lost, shows the same
  board. Opponents never change, so one look at the whole board would end the mode for
  that level. What was learnt by fighting is the player's to use, and is kept in the
  replay: every enemy met is listed, with what it was built with and how it was on each
  turn it was met.
- **What is hidden is not sent.** The server leaves it out of every answer, so it is not
  in the page, in what a screen reader is told, in the sounds or in the browser's tools.
- Rules, cards, prices, opponents, targets and stars are the same. Every level is still
  proven winnable by the same solutions.

### Choices made

- **The enemy flag always shows, while the army is being placed too.** Every unit is told where the enemy flag
  is, and many cards walk to it, so "what the units can see" includes it. Without
  it some levels would be found out by tedious trial. What carries it is not shown.
- **Hardcore belongs to a save, not to a level.** A switch on each level would let the
  player look, switch, and fight. The cost is that hardcore starts from the first level
  of Basics.

### Not included

- **Multiplayer.** Setup there already hides the enemy. Only the replay of a finished
  game shows the whole board, and that is left alone.
- A separate ladder, harder opponents, or extra stars for hardcore.
- Vision at a distance. Units see by contact, as they do now.

## Capabilities

### New Capabilities

- `campaign-hardcore`: what a hardcore save is, and what its player is shown of the enemy before, during and after a fight

### Modified Capabilities

- `campaign-ladder`: a briefing in a hardcore save tells nothing of the opponent's army but where its flag is
- `campaign-progress`: a kept fight of a hardcore save shows what the army knew, not the whole board
- `campaign-saves`: an empty save may be begun as hardcore, and the list says which are
- `visibility`: the whole board of a resolved game is not shown for a hardcore fight
- `web-interface`: the opponent is read off the board only where the save shows it

## Impact

- `service/campaign.py`: the kind of a save, the briefing, the map's level pictures, and
  a kept fight's turns. `service/replay.py`: a view limited to one seat.
- `service/turn.py`: each turn's record gains who met whom. It is added to, so older
  records still read.
- `storage/campaign_store.py`: the index of saves gains which are hardcore.
- `POST /campaign/saves/<number>/play` takes an optional `hardcore`; the save list, the
  overview, the briefing and a fight's answer gain a field each. A client that knows
  nothing of this is answered as before.
- `saves.js`, `settings.js`, `level.js`, `workshop.js`, `turns.js`, `board.js`. The
  Android app has it with no work of its own, being the same server and pages.
- Nothing in `domain/` changes: no rule, program or result.
