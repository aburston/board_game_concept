# Proposal

**Archived on 1 January 2027, and not built.** It came out of an exploration of how to
make the game deeper, which was closed with no rule adopted. None of its tasks was begun,
so it changed nothing in the game, and what it asks of the specifications was not folded
into them. It was written for the 8 by 8 board, before the game moved to a board of 16 by
16 on which every unit sees the squares around it (`double-board-and-sight`). What follows
is the proposal as it stood. To take it up again, move this folder back to
`openspec/changes/reveal-a-won-hardcore-fight`.

## Why

Hardcore is how the game is meant to be played: the player knows what their army knows,
and no more. But the fight is also the show, and in a hardcore save it is never seen. A
kept fight stays as the army knew it for good, won or lost, because opponents never
change and one look at the whole board would end the mode for that level.

That reason holds for a level still to be won. It does not hold for one already won.
The player has beaten it blind, and what they are owed then is the whole fight: both
armies, every turn, with the music.

## What Changes

- **Once a level of a hardcore save is won, its fights may be watched whole.** Its kept
  fights - the win that opened it and the latest - have a switch between what the army
  knew and the whole board, as an ordinary save has. The whole board shows every unit of
  both sides on every turn, and tells what both sides did.
- **Until then they stay hidden.** A fight of a level not yet won is studied as the
  army knew it, as now, and a client that asks for more is answered with that.
- **A fight is always shown first as the army knew it.** The switch is offered when a
  fight is studied, and not while it is first played, so nothing gives away how it ends.
- **Before a fight nothing changes.** The opponent's half is drawn as unknown but for
  the flag, for a level already won as for any other.
- **How the enemy thinks is never shown**, as in every save.
- What is hidden is still not sent: the whole board of a fight is in no answer until
  its level is won.

### Choices made

- **Only once the level is won.** The other way is to show every fight whole once it
  is over, and hide only the briefing and the fight as it plays. That is simpler, and
  it turns a loss into a look at the answer: fight once to see the enemy, then build
  against it. This proposal keeps a level blind until it is beaten. The other way is a
  small change to it if wanted.
- **The level, and not the fight.** Once a level is won, a later loss on it may be
  watched whole too. The opponent has been seen by then, and hiding it again would
  protect nothing.
- **Later stars are earned with the board known.** A better score on a level whose win
  has been watched is no longer blind. The first win always is.

### Not included

- Games between players. A finished game already shows the whole board to both. A
  series of games, where it should not until the series is over, is `play-a-series`.
- Any change to an ordinary save.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-hardcore`: the kept fights of a level that has been won may be shown whole; those of a level not yet won stay as the army knew them
- `campaign-progress`: a kept fight says whether it may be read whole, and in a hardcore save is read whole only where its level is won and that is asked for
- `visibility`: a hardcore fight stops being an exception to the whole board once its level is won
- `web-interface`: the switch on the fights of a won level

## Impact

- `service/campaign.py`: which view a kept turn answers with, and whether a kept fight
  says it may be watched whole. `service/replay.py` is used as it is.
- `http/campaign_routes.py`: a kept turn may be asked for whole.
- `level.js`, `turns.js`: the switch. The Android app has it with no work of its own.
- A save from before this change: the fights of its won levels may be watched whole.
  Nothing is stored that was not.
- Nothing in `domain/`: no rule, program or result.
