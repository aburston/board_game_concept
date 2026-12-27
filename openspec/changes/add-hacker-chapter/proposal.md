# Proposal

## Why

Every campaign program is built from cards. The cards become C, but a player can
only read it. Someone who would rather write the code can do so only in
multiplayer, against people, with no levels to learn on.

## What Changes

- A fourth chapter, **Hacker**, of eight levels: the eight steps of Workshop
  again, with the same opponents, budgets and numbers of types, fought with C
  the player types in.
- Its first level is open in every save from the start. Each later one opens
  when the one before is won. Nothing in Hacker opens or changes anything in
  the other chapters.
- The whole of `unit.h` may be used from the first level. There are no cards to
  unlock.
- Each level keeps its own types, begun from the level before's. A type can also
  be brought in from Workshop: its cards arrive as the C they became.
- The editor shows what each line costs, and marks a line the compiler refuses.
  What is typed is kept, working or not; a fight waits until every program in it
  compiles.
- Each level has three stars of its own. Points and turns are the step's targets.
  Ticks are set from a solution written by hand, because code thinks far more
  cheaply than cards: on the first step, one line of C wins on the same turn for
  18 ticks where the cards take 579.
- Watching a fight back shows the code each unit ran, with the turn's lines
  marked.

Not in this change:

- Writing Forth. The machine code a program compiled to can be read, as it can in
  the armoury, and not edited. A Forth tab can follow as its own change.
- Turning C back into cards.
- Levels built around a central controller. They are a later chapter, which can
  use this editor.

## Capabilities

### New Capabilities

- `campaign-hacker`: the chapter played in code: its levels, what opens them,
  the types and programs each keeps, how a program is written, and how it is
  scored.

### Modified Capabilities

- `campaign-ladder`: a campaign has four chapters.
- `campaign-progress`: Hacker opens by itself, and a kept fight carries code where
  it was fought with code.
- `campaign-saves`: a new or cleared save has Hacker's first level open as well.
- `web-interface`: the text of a program may scroll within the editor, and a
  replay shows code where there are no rules.

## Impact

- `service/campaign.py`: the chapter, and what a save keeps for it.
- `http/campaign_routes.py`: routes for a Hacker level's types.
- `http/static/`: the editor and its cost table are lifted out of `armoury.js`
  and shared; the map, level and replay learn the chapter.
- Eight new level files, each with a solution written by hand.
- The language, the compiler, the machine and multiplayer are not changed.
- Saves already made need no change. No new dependency.
