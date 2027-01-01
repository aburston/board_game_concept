# Proposal

**Archived on 1 January 2027, and not built.** It came out of an exploration of how to
make the game deeper, which was closed with no rule adopted. It got no further than this
proposal, so nothing of it was begun and it changed nothing in the game. It was written
for the 8 by 8 board, before the game moved to a board of 16 by 16 on which every unit
sees the squares around it (`double-board-and-sight`). What follows is the proposal as it
stood. To take it up again, move this folder back to `openspec/changes/play-a-series`.

## Why

A fight between two committed armies is certain. Between two people one game is one
guess against another, and the same two armies meeting again would end the same way.
So there is nothing to play repeatedly, and nothing to refine an army against, unless
something may change between games and something is learnt from each.

A finished game also shows both players the whole board at once. That is right for one
game. It leaves nothing to find out in the next.

The game is meant to end here: a player brings the one army they built, fights another
person blind, learns from what their army saw, changes how it stands and thinks, fights
again, and when it is over both watch all of it.

## What Changes

- **A series: five games between the same two players**, at one budget. Whoever wins
  more games takes it, and equal is a drawn series. A game with no winner counts for
  neither. It ends early once one player cannot be caught.
- **Each player commits an army for the series**: its types by their statistics, and
  how many units of each. It does not change while the series lasts.
- **Each game is set up afresh.** Before every game each player commits where their
  units stand, which carries the flag, and the program of each type. All the army's
  units are placed. The game is then resolved whole, as a game is now.
- **Between games a player knows what their army knew.** A finished game of a series
  that is still running is shown to each player as their own army knew it, turn by turn,
  with its result and their own units' traces. The other army is shown only where it
  was met.
- **When the series ends it is shown whole**, to both: every game in order, both armies,
  every turn, and what each player changed between games.
- **Nobody else is shown it until then.** An observer sees a series once it has ended.
- **An army built in the campaign can be brought.** An account with a Gauntlet army may
  fill in its series army from it in one step: types, cards and layout.

### Choices made

- **The units are fixed; where they stand and how they think are free.** If everything
  could change, each game would be a new guess, and the answer to a loss would be a new
  army. If nothing could, five games would be one. This way a series is about one army,
  and what is learnt goes into its layout and its programs.
- **Five games.** Three leave one chance to answer what was learnt. Seven is a long
  sitting for a game that is thought about between fights.
- **Blind until the end.** It is the hardcore rule, for the same reason: what a finished
  game shows can be used in the next.
- **Each keeps their seat.** In two rough leagues the seat changed the winner of 1
  pairing in 696 (see `add-depth-meter`), and a board that turns round between games
  is harder to learn from.

### Not included

- Games between people in the Android app. It has none yet, and a series comes with
  them when it does.
- A clock, a ranking, or finding an opponent. Two players agree to play, as now.
- A series of more than two players.
- Any change to `match-series`, which is how bots are measured and is another thing.
- A measure of how deep a series is. The depth meter measures single fights.

## Capabilities

### New Capabilities

- `game-series`: a set of games between the same two players with one army each - how it is begun, what is fixed and what may change between games, what each player is shown while it lasts, how it is won, and what is shown when it ends

### Modified Capabilities

- `visibility`: a finished game of a series still running is shown to a seat only as its army knew it, and to no observer
- `game-registry`: a series is listed as one thing, with its games
- `game-server`: the administrator begins a series as a game is begun
- `game-observer`: a series is shown to an observer once it has ended
- `player-client`: a series army is committed, and each game set up, from the command line
- `web-interface`: a series in the lobby, the setup between games, and the whole series watched at its end

## Impact

- A series sits above games: new in `service/` and `storage/`, on both backends, and in
  the served contract. Each of its games is an ordinary game.
- `service/replay.py`: which view a finished game answers with, by whether its series
  has ended.
- The lobby, the armoury and the replay in the web interface; the player's and the
  administrator's commands.
- Nothing in `domain/`: no rule of a game changes, and a game outside a series is as it
  was.
- Bringing a campaign army depends on `add-the-gauntlet`. The rest depends on nothing
  proposed here.
