# Proposal

## Why

The game is won by designing unit types and the programs they think with, but
the only way to learn that is to face a whole sixteen-unit army, a C compiler
and another person at once. Somebody who has never programmed has no place to
start, and nobody has a place to try an army before committing it to a game.
A campaign gives both: a single-player ladder in which a player builds an
army one type at a time, fighting an opponent the game supplies at each step,
so that modifying the army is the play and not the preparation for it.

## What Changes

- A new mode, the **campaign**, beside the existing multiplayer game. Each
  account has one campaign of its own, played alone.
- The campaign is a **ladder of steps**. Every step is fought on the default
  board. A step sets a budget and how many types the army may hold, and names
  an opponent the campaign has already set up. The first step is one type and
  a budget for a single unit; the last is the default budget against the
  whole stock army. After the ladder, the scripted doctrines are offered as
  open fights for a full army.
- The player keeps **one army for the whole campaign**: its types, each with
  its four statistics and its program. Each step lets the army hold one more
  type, so the army grows as the ladder is climbed. Any type may be changed
  at any time.
- In this change a campaign type's program is **chosen, not written**: one of
  the stock doctrines (hunter, explorer, vanguard, warden) or none. The C it
  stands for and its machine code can be read on request. Writing a program
  in the campaign is left to a later change.
- The campaign **fills in the formation** from the types the player has,
  within the step's budget, and the player may change which units stand
  where before fighting.
- A **fight** is an ordinary two-player game: the player's army in one seat,
  the step's opponent in the other, resolved to its end at once by the rules
  as they stand. The player then watches it in the existing replay.
- A step is **unlocked by winning its fight once**, and stays unlocked.
  Changing the army afterwards never locks a step again. Any unlocked step
  may be fought again whenever the player likes.
- **Every fight is kept** and replays as it was fought, whatever has been
  changed since. Each win records the points spent, the turns taken and the
  ticks thought, and the campaign shows the player's best of each. Nothing
  depends on them.
- A step **shows its opponent before the fight**: the formation and the
  types the player will face.
- Each step ships with a **reference army** that a test proves wins it, so
  the ladder cannot become unwinnable as the game changes.

The rules of the game do not change. A campaign limits what a player may
field at a step - the budget and the number of types - and never how a turn
is resolved, what a unit may know, or what decides a game. Multiplayer games
are untouched and take C programs as they do now.

Not in this change: recording why a controller decided what it did; a
language easier than C for writing programs; taking a campaign army into a
multiplayer game; a command-line role for the campaign.

## Capabilities

### New Capabilities

- `campaign-ladder`: the steps of the campaign - what a step sets (budget,
  types allowed, opponent), their order from one unit to the full army, the
  doctrines offered after it, what a step shows of its opponent beforehand,
  and that every step is proven winnable.
- `campaign-army`: the army a player keeps through the campaign - adding a
  type as each step allows, choosing its statistics and its stock doctrine,
  changing any type at any time, and the formation the campaign fills in
  from the types held.
- `campaign-progress`: fighting a step and what follows from it - a fight as
  an ordinary game resolved at once, unlocking by a single win, fighting an
  unlocked step again, the record kept of every fight, the scores of a win,
  and a campaign being its account's alone and kept with it.

### Modified Capabilities

- `web-interface`: the lobby offers the campaign, and the campaign's ladder,
  army, briefing and fights are played in the browser, the fight watched in
  the existing replay.
- `default-army`: a seat of a campaign fight is given neither the default
  catalogue nor the default deployment; it holds what the campaign set it up
  with.
- `game-registry`: a campaign fight is not listed among the games a lobby
  shows, and is reached only through the campaign it belongs to.

## Impact

- **Rules**: none. `turn-commit`, `combat-resolution`, `unit-movement`,
  `visibility`, `flag-carrier`, `game-outcome`, `point-budget`,
  `unit-program` and `program-language` are not modified.
- **Service layer**: a new campaign service that builds a fight from a step
  and the player's army, resolves it with the existing resolution, and keeps
  progress and records.
- **Storage**: campaign progress, armies and fight records under both
  backends (YAML and SQLite), kept per account and apart from the games the
  registry lists.
- **HTTP API**: new routes for a campaign, served under the same contract as
  everything else so that any client may use them; no change to the existing
  game routes.
- **Web interface**: a campaign entry in the lobby and new screens for the
  ladder, the army and the briefing; the armoury's type form and formation
  board and the replay viewer are reused.
- **Content**: the ladder's steps and their reference armies as data shipped
  with the package. The doctrines under `matches/bots` are repository files
  outside the installed package, so the ones used as opponents have to ship
  with it.
- **Tests and documents**: tests that each step's reference army wins it and
  that a fight resolves exactly as the same two setups do in a multiplayer
  game; `README.md`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md` gain the
  campaign.
