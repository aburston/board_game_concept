# Proposal

**Archived on 1 January 2027, and not built.** It came out of an exploration of how to
make the game deeper, which was closed with no rule adopted. It got no further than this
proposal, so nothing of it was begun and it changed nothing in the game. It was written
for the 8 by 8 board, before the game moved to a board of 16 by 16 on which every unit
sees the squares around it (`double-board-and-sight`). What follows is the proposal as it
stood. To take it up again, move this folder back to `openspec/changes/add-the-gauntlet`.

## Why

The campaign teaches a lesson a level, and a player answers each with a formation made
for that level alone. All of Freeplay can be won with sixteen different armies. Nothing
asks for what the campaign is for: one army - its types, its cards and where each unit
stands - that holds every lesson at once.

That one army is what a player takes to a fight with another person, and what they come
back to and refine. The campaign should end by asking for it, and should say how far it
has come.

## What Changes

- **The Gauntlet: one army against the eight opponents of Freeplay 9 to 16**, one after
  another, at the default budget of a game. Nothing changes between the fights: the same
  types, cards, squares and flag carrier meet all eight.
- **Its score is how many of the eight it beat.** The best run is kept with its score,
  and the map shows it. A run that beat all eight also keeps its points, and its turns
  and ticks over the eight fights, so a full score can still be bettered.
- **It has a formation of its own**, as a level has, filled in from the army as it
  stands and changed as any formation is.
- **It opens with the first win in Freeplay's harder half, and grows.** A run fights the
  opponents of the levels of that half already won, so none is met here first. The
  score is always out of eight.
- **A run is watched from end to end.** The eight fights of the latest run and of the
  best are kept, and play one after another. In a hardcore save each is shown as a
  fight of that save is.
- **A full score is proven possible.** The game ships an army that beats all eight, and
  its tests prove it.
- **No single lesson is the answer.** `campaign-variety` gains a third table, each plain
  plan and each level's solution run through the Gauntlet, with two bars: no plain plan
  beats more than two of the eight, and no level's own solution more than four.
- **The army can be taken out.** The Gauntlet's army can be read as a file of the kind
  `matches/depth.py` enters, so a player's army can be placed among the bred ones.

### What is known

- Today's levels would not hold. Lances told to line up on the last row won all 60
  scattered starts on six of these eight levels, so that one army would score at least
  six. The Gauntlet waits for `harden-the-top-levels`.
- An army for everything is rare, and there are some. Random armies of two squads at
  320 points were fought against four opponents: Freeplay 12 as shipped and three rough
  ones, two of them given 400 and 441 points. Of 34 that beat one, two beat all four.

### Choices made

- **Scored, not passed.** A count out of eight shows an army growing. A gate that is
  shut until all eight fall would show nothing until the end.
- **Open early.** A player sees what one army is worth from the first hard level, and
  the last levels are met with that question already asked.
- **The layout is part of the army.** One formation for all eight, since where an army
  stands is as much its design as what it is made of.

### Not included

- A sixth chapter, new opponents or new cards. The Gauntlet is fought against levels
  the campaign already has.
- Stars. The campaign's total is as it was.
- Bringing the army to a game against a person. `play-a-series` proposes that.

## Capabilities

### New Capabilities

- `campaign-gauntlet`: one army and one formation against the opponents of Freeplay's harder half - when it opens, what a run is, how it is scored and kept, and the proof that every opponent can be beaten by one army

### Modified Capabilities

- `campaign-army`: the Gauntlet has a formation of its own
- `campaign-progress`: a run's score and its eight fights are kept with the campaign
- `campaign-variety`: plain plans and solutions are run through the Gauntlet, and held to two bars
- `web-interface`: the Gauntlet on the map, its score, and a run watched from end to end

## Impact

- `service/campaign.py`: a run of eight fights, its score, and what is kept.
- The campaign's save gains the Gauntlet's formation and runs. A save from before has
  none, and opens one when it is first read.
- The served contract: the Gauntlet read, fought, watched and written out.
- `campaign.js`, `level.js`, `turns.js`: the map, the formation and the run.
- `campaign/gauntlet.yaml`, new: the army that proves a full score.
- `matches/variety.py` and `matches/RESULTS-VARIETY.md`: the third table.
- A run is eight fights, a second or two to resolve.
- Depends on `harden-the-top-levels` and `check-no-one-plan-wins`.
