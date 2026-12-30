# Proposal

## Why

Hardcore is how the game is meant to be played: the player knows what their army knows,
and no more. But the fight is also the show, and in a hardcore save it is never seen. A
kept fight stays as the army knew it for good, won or lost, because opponents never
change and one look at the whole board would end the mode for that level.

That reason holds for a level still to be won. It does not hold for one already won.
The player has beaten it blind, and what they are owed then is the whole fight: both
armies, every turn, with the music.

## What Changes

- **A won fight of a hardcore save may be watched whole.** The kept fight has a switch
  between what the army knew and the whole board, as an ordinary save has. The whole
  board shows every unit of both sides on every turn.
- **A lost fight stays hidden.** It is studied as the army knew it, as now.
- **A level is marked as won blind** where its first win came before its whole board was
  ever shown, and keeps the mark.
- **Before a fight nothing changes.** The opponent's half is drawn as unknown but for
  the flag, for a level already won as for any other.
- **How the enemy thinks is never shown**, as in every save.
- What is hidden is still not sent: the whole board of a fight is answered only for a
  fight that was won.

### Choices made

- **Only after a win.** The other way is to show every fight whole once it is over, and
  hide only the briefing and the fight as it plays. That is simpler, and it turns a
  loss into a look at the answer: fight once to see the enemy, then build against it.
  This proposal keeps a loss blind. The other way is a small change to it if wanted.
- **Later stars are earned with the board known.** Once a level's won fight has been
  watched, a better score on it is no longer blind. The mark for a blind win is what
  records that the level was beaten the hard way.

### Not included

- Games between players. A finished game already shows the whole board to both. A
  series of games, where it should not until the series is over, is `play-a-series`.
- Any change to an ordinary save.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-hardcore`: a kept fight that was won may be shown whole; a lost one stays as the army knew it; a level won before its board was shown is marked
- `campaign-progress`: a kept fight of a hardcore save shows the whole board where it was won and that is asked for
- `visibility`: the exception for a hardcore fight is for one not won
- `web-interface`: the switch on a won fight, and the mark on a level

## Impact

- `service/campaign.py`: which view a kept turn answers with, and the mark kept with a
  level's wins. `service/replay.py` is used as it is.
- `level.js`, `turns.js`, `board.js`: the switch and the mark. The Android app has it
  with no work of its own.
- A save from before this change: its won fights may be watched whole, and a level won
  in it is marked as won blind, since nothing was ever shown.
- Nothing in `domain/`: no rule, program or result.
