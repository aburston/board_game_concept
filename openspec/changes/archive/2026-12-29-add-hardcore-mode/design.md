# Design

## Context

See proposal.md for why. What shapes the approach:

- A fight is resolved whole when FIGHT is pressed. Showing it is reading back a record
  the server holds, so hiding is a matter of what is read back, never of the rules.
- The game already works out what an army knows. `Unit.seen_by` holds this turn's
  contacts, `ArmyMap` the squares walked and the enemies remembered, and
  `replay.known_board` draws a turn from that map.
- `turn_view(known=True)` is not enough by itself. It limits the board but still answers
  every unit in `units`, and it draws no enemy flag. `Campaign.kept_turn` then replaces
  the seat's events with everybody's, through `_seen`.
- Opponents are fixed and there is no randomness, so anything shown once is known for good.

## Goals / Non-Goals

**Goals:**
- One place on the server decides what a hardcore player is told; no screen has to
  remember to hide anything.
- Ordinary saves answer exactly as they do now, apart from the new marker fields.

**Non-Goals:**
- Stopping a player who reads the level files, or who plays the same level in an
  ordinary save beside it.
- A hardcore option for games between players.

## Decisions

### The kind of a save is in the index, by the save's id

`saves.yaml` / `saves.sqlite3` gains `hardcore`, a list of ids. The kind is then set by
the same single write that begins a save, clearing the save being played can carry it
over in the one write that clears it, and a save whose document is damaged still says
what it is. A missing list means every save is ordinary, which is what every index is
today. Kept in the document instead, clearing would need two writes to agree.

`play` takes `hardcore`. It sets the kind of an empty save, including one that has an id
and no document. A save that has a campaign is played if it is of the kind asked for, and
refused with 400 if it is of the other. Without it an empty save is begun as ordinary.

### The record says who met whom

A turn's record keeps units, events and maps, but not this turn's contacts. None of
them gives it exactly: events name no unit in a contest without a blow, and the map
leaves out what met a unit that fell. So `turn_record` gains `contacts`: for each player,
the enemy units they met, by owner and name, taken from `seen_by` by the same rule as
the published view (`_visible_to`). It is not added to `state_record`, so what counts as
a repeated state, and with it every result, is unchanged.

### One view, limited to a seat, made in `replay.py`

A new `seat_view` answers the shape `turn_view` does, so the screens read either:

- `units`: the seat's own, and those in `contacts`. An enemy's `number` is null, as it
  is in `units_view`, since a unit numbered 7 says there are seven.
- `board`: `known_board`, with the contacts drawn as units and each standing flag drawn
  where no unit is.
- `map`: the seat's own, less any mark on a square where a contact is drawn.
- `events`: `turn_feed.for_seat`, which already tells a seat its own part in a fight and
  what fell there, with the fall of a flag whose carrier fell so.
- `traces` and `rejected`: the seat's own, as now.

`kept_turn` uses it whenever the save is hardcore, whatever `known` was asked for, and
does not call `_seen`. The answer has `hardcore: true`. The other way, filtering in
`level.js`, is refused by `visibility`: hiding where it is drawn is not sufficient.

The account of the first attack on level 1 is unchanged. It tells of a unit that is in
contact on that very turn.

### The briefing leaves the opponent out

In a hardcore save `opponent` holds its name and the square of its `flag`, with no `types`
and no `units`, and
`hardcore` is true. `overview` has `hardcore` of its own, and leaves out `sprite`, which pictures a level by the
opponent's first type. Lessons stay as written: some name an enemy type or a column, and
with the flag they are the only intelligence a player has. They give no positions.

### What was learned is told with the kept fight

A contact lasts a turn, and a player studying a fight should not have to find that turn
again to read what it taught. The kept fight of a hardcore save gains `met`, worked out by
`replay.enemies_met` from the same contacts, and from the falls told to the seat, since an
enemy destroyed at once is in no contact. It is worked out from the record when it is
asked for and stored nowhere. The page shows it in the workshop's place: a list of the
enemies met, and each one with its turns to go to. A mark on the board leads there too.

It is sent when the fight begins to be shown, as the result is, and the page holds it back
in the same way. It covers one fight at a time: the two that are kept, latest and first
win, each have their own.

### How a fight ended is said by the server

`verdict` in `level.js` tells "Their flag fell" from "They could not go on" by looking for
the enemy carrier among the units, which would now always say the first. The fight's
answer and the kept fight gain `their_flag_fell`, worked out as `flag_fell` is, and the
page uses that for every save.

### The board draws what it is given

`level.js` passes `known` to `renderBoard`, as the replay of a game does, so unknown
squares, remembered enemies and their words for a reader are the ones already there.
While building, the opponent's rows are drawn unknown. Their flag is drawn on its square. A
press there says what it is, and anywhere else that nothing is known. `workshop.js` reads the opponent's squares for the small board a
card's square is chosen on, and draws the flag's alone.

An enemy is slid only from a square it was drawn on the turn before, which `slideInto`
does already; one just met appears where it is. A flag whose carrier is not drawn is
placed, not slid. Where a fight and a mark share a square, only the fight is drawn.

Unknown squares have a `?`, so that they are told apart by more than their shade. The view
of what an army knew in the replay of a game between players gets it too.

## Risks / Trade-offs

- [Something still tells: a count, a name, a sound] → A test reads every campaign route
  of a hardcore save as raw text, for every level, and looks for each opposing unit,
  type and square that contact has not given.
- [Early levels teach by reading the enemy, and are harder blind] → Hardcore is never the
  first choice offered, and its button says what it does. The first level is won from
  every square.
- [A fight can look empty: units walk into the dark for turns on end] → Their marks,
  known squares and the flag are drawn, and the pace is the same. Judged by fighting the
  2nd, 5th and 8th levels of each chapter (10, 13 and 16 of Freeplay) with their shipped
  solutions and looking at three turns of each. They can be followed: the first enemy is
  met on turn 3 to 7, there is a contact or a mark on about half of the turns, and the
  known squares grow from about 10 to about 35. The quietest are the second levels of
  Workshop and Hacker, one unit walking to the flag and meeting nobody until turn 7.
- [A player regrets the choice] → There are three saves, and the question asked before
  clearing one is unchanged.
- [The same level can be looked up in an ordinary save] → Accepted. It is a mode for
  those who want it, with nothing awarded for it.

## Migration Plan

Nothing is converted. An index without `hardcore` and a record without `contacts` both
read as now, and only ordinary saves can have such records. An older version of the
game ignores the new list and would show a hardcore save as an ordinary one, with
everything in it intact; if it writes the index the list is kept, as it changes the index
it read.
