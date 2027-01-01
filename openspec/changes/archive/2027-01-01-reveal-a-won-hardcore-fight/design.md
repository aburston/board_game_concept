# Design

## Context

See proposal.md for why. What shapes the approach:

- A level keeps two fights whole: the win that first opened it, and the latest. Each is
  read turn by turn through `kept_turn`.
- In an ordinary save a kept turn answers with the whole board, and with the army's own
  map where `known` is asked for. In a hardcore save it answers with `seat_view`, what
  the army knew, whatever is asked for. The choice is one `if` on the save's kind.
- The whole board of a fight is in its record all along. Hardcore hides it by what the
  campaign answers, and its tests read the answers as they were sent.
- A fight is resolved whole when it is fought, and the level is marked as won then. The
  page plays the fight afterwards, and the end is told when the playing reaches it.
- Whether a level is won is already kept, for every save, old and new.

## Goals / Non-Goals

**Goals:**

- A player who has beaten a level blind can watch its fights whole.
- Nothing of a level not yet won is sent, whatever a client asks.

**Non-Goals:**

- Showing the opponent before a fight, for any level.
- Anything about games between players, or ordinary saves.

## Decisions

### A level's fights open when the level is won

| What opens a fight | Why or why not |
|---|---|
| Its level being won (chosen) | One rule, read off what is already kept. The opponent is the same in every fight of a level, so once it has been seen there is nothing left to hide |
| The fight being over | A loss becomes a look at the answer, and the mode protects nothing but the first try |
| The fight itself being won | A later loss on a won level stays hidden, and hides an opponent the player has already watched |
| The level having all its stars | Every star is earned blind, and most wins are never seen |

### The whole board is asked for, and never the default

`kept_turn` takes `whole`. In a hardcore save it answers as an ordinary save does - the
whole board and what both sides did - only where `whole` is asked and the fight's level
is won. Otherwise it answers with what the army knew, as now. The route reads `?whole=1`.

An ordinary save's default is the whole board. A hardcore save's stays what the army
knew, so a page loaded before the update, or any client that does not know of the
switch, shows what it showed.

A kept fight says whether it may be read whole, so the page asks nothing of the rule.
An ordinary save's always may.

### Asking too soon is answered, not refused

A client that asks for the whole board of a level not yet won gets what the army knew.
That is what `campaign-hardcore` already says of such a request, and a refusal would
tell a client nothing it may act on.

### The switch is for studying

The page offers the switch when a kept fight is studied, and begins on what the army
knew. It does not offer it while a fight is first played. The service would answer by
then, since the level is already won, but all a player could learn early is how their
own fight ends.

The whole board is drawn, chosen from and sounded by the code an ordinary save's fight
uses. The list of enemies met belongs to what the army knew, and is shown there.

### Before a fight nothing changes

The briefing is untouched: a won level is prepared with the opponent's half unknown.
A player sets up blind in this mode, and the kept fight is one press away.

### Nothing is stored

What may be shown is worked out from the level being won. A save from before this
change needs nothing done to it, and nothing can fall out of step.

## Risks / Trade-offs

- [A slip in the page shows too much] → The service decides. The test that reads every
  answer of a level as it was sent asks for the whole board too, and must find nothing.
- [Stars after the first win are not earned blind] → Accepted, and said in the proposal.
  The first win of every level always is.
- [The board before a fight hides what the replay has shown] → It is the mode's rule,
  and showing it would change how every won level is prepared.
