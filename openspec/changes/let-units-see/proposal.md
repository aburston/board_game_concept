# Proposal

## Why

A unit learns of an enemy only by fighting it. Until the first blow a program has
nothing to react to but the flags, so an army's fate is mostly settled by guesses made
while it is set up. Defence suffers most: a guard cannot answer an attacker it has not
touched, which is how an army that walks round the walls takes a flag unopposed.

Skill in this game lives in the programs, and a program can only be clever about what it
can see. In two rough leagues the game was fair and wide, and its ladder was short: at
best, armies bred for longer beat earlier ones they had never met two times in three
(see `add-depth-meter`). Letting units see is the one change aimed at that slope.

## What Changes

- **BREAKING: a unit sees every square within two steps of it.** An enemy standing there
  is known to its army: where it stands, on the army's map, from the next turn. It is
  remembered there until one of the army's units sees the square empty or sees it
  elsewhere, as an enemy that was met is remembered now.
- **Seeing tells where; fighting tells what.** An enemy of a type the army has already
  fought is seen for what it is, with its attack, health and energy. One of a type never
  fought is seen as an unknown unit until one of them is fought.
- **Nothing new to write.** `nearest_enemy`, `enemy_at` and `map` answer with what is
  seen as well as what was met, and so do the cards that ask about known enemies: an
  enemy within so many squares, the enemy near my flag, step towards or away from the
  nearest. An alarm can ring before the first blow.
- **A sleeping unit sees for its army and is not woken by it.** A guard that wants to
  answer what comes has to stay awake, and pay for the thinking. Watching costs energy.
- **Flags are known to all**, as now. Sight is by distance alone: nothing blocks it.
- **A player is shown what their army sees**, where they are shown what it knows: the
  known board of a replay, and a hardcore fight.

### How it is judged

This change is adopted only if the depth meter says so. A reading with sight is set
beside the reading without, on the same seeds and then on others:

| The reading with sight shows | Then |
|---|---|
| More tiers, or a steeper climb between the same bands, and counters still at the top | It is adopted |
| The same or less | It is not, and this proposal is closed with the readings kept |

A sight of one step, of three, and sight bought as a fifth statistic are measured beside
two steps, and the best of them is what is proposed in full.

### What is already known

Sight was tried roughly on today's levels, with both sides seeing one or two steps.
Against Freeplay 12 as shipped, sixteen plain armies won 54 of 128 fights without sight,
50 seeing one step and 42 seeing two, and Lances sent round the last row won all eight
each time. Sight alone does not harden a level, because no opponent's program was
written to use it. Its worth is in what programs can then be written, and that is what
the meter measures.

### Choices made

- **Before the levels are rebuilt.** Opponents that can see are built differently, and
  the levels should be rebuilt once. So this is settled, either way, before
  `harden-the-top-levels`.
- **Two steps, for everyone, first.** It changes no type's cost. A statistic would make
  a scout worth building, and costs every army a decision; it is measured, and proposed
  only if it reads deeper.

### Not included

- Lines of sight, or anything that hides a unit.
- New cards. One is added only where the meter's armies or a level turn out to need it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `visibility`: an enemy within sight is known without contact; what seeing discloses and what only fighting does; what a player's view holds
- `unit-program`: the army's map and the sensors that read it answer with what is seen; a sleeper is not woken by it
- `rule-programs`: the conditions and steps about known enemies speak of enemies seen as well as met
- `campaign-hardcore`: what the army knows, and so what is shown, includes what it sees
- `web-interface`: an enemy seen and not yet fought is drawn as unknown

## Impact

- `domain/army_map.py`, `domain/board.py`: what the map learns each turn. Nothing else in
  how a turn resolves.
- Every fight may end differently. Every level of every chapter is proven again, and a
  solution or a target is changed where it no longer holds. Kept fights are records and
  replay as they were.
- `matches/RESULTS-*.md` gain the notice that they were played under superseded rules.
- `GAME_RULES.md` R6, `PROGRAMMING_GUIDE.md`, `RULE_LANGUAGE.md`.
- `service/replay.py`, `board.js`, `turns.js`: the unknown unit.
- Depends on `add-depth-meter`.
