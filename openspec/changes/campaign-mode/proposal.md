# Proposal

## Why

The game is won by designing unit types and the programs they think with, but
the only way to learn that is to face a whole sixteen-unit army, a C compiler
and another person at once. Somebody who has never programmed has no place to
start, and nobody has a place to try an army before committing it to a game.
A campaign gives both: a single-player ladder in which a player builds an
army one type at a time and programs each type in rules they can read,
fighting an opponent the game supplies at each step and then watching which
rule each unit acted on, turn by turn, so that reworking the army and its
programs is the play and not the preparation for it.

## What Changes

**The campaign**

- A new mode, the **campaign**, beside the existing multiplayer game. Each
  account has one campaign of its own, played alone.
- The campaign is a **ladder of steps**. Every step is fought on the default
  board. A step sets a budget and how many types the army may hold, names an
  opponent the campaign has already set up, and unlocks part of the rule
  vocabulary. The first step is one type and a budget for a single unit; the
  last is the default budget against the whole stock army. After the ladder,
  the scripted doctrines are offered as open fights for a full army.
- The player keeps **one army for the whole campaign**: its types, each with
  its four statistics and its program. Each step lets the army hold one more
  type, so the army grows as the ladder is climbed. Any type, and any
  program, may be changed at any time.
- The campaign **fills in the formation** from the types the player has,
  within the step's budget, and the player may change which units stand
  where before fighting.
- A **fight** is an ordinary two-player game: the player's army in one seat,
  the step's opponent in the other, resolved to its end at once by the rules
  as they stand. The player then watches it in the existing replay.
- A step is **unlocked by winning its fight once**, and stays unlocked.
  Changing the army afterwards never locks a step again. Any unlocked step
  may be fought again whenever the player likes.
- **Fights are kept to be watched again.** For each step the campaign keeps
  the fight that unlocked it and the latest one, each replaying as it was
  fought whatever has been changed since. Each win records the points spent,
  the turns taken and the ticks thought, and the campaign shows the player's
  best of each. Nothing depends on them.
- A step **shows its opponent before the fight**: the formation and the
  types the player will face.

**The rule language**

- A campaign type's program is a **list of rules**, each a condition and an
  action: *when* something is so, *do* this. Each turn the rules are tried in
  order and the first that settles the turn decides it; a rule whose action
  cannot be carried out, such as a step with nowhere to go, passes to the
  next. Nothing is typed as code: a rule is put together from a fixed
  vocabulary of conditions and actions.
- The vocabulary **grows with the ladder**. The first step offers only what
  its fight needs - a step forward - and each later step adds
  the conditions and actions its lesson is about: energy and rest, a friend
  in the way, the unknown, the radio, sleep.
- The **stock doctrines are offered as rule lists** - hunter, explorer,
  vanguard, warden - so a player's first program is one they changed rather
  than one they began on an empty page.
- A rule list is **turned into C** and compiled by the game's own compiler,
  so what a campaign unit runs is an ordinary program under the ordinary
  tariff. A rule list the editor lets a player build always compiles.
- Each rule **shows what it costs** in ticks, with the program's total
  against what the type's compute buys, as a C listing does now. A halt is
  shown at the rule it happened in.
- The **C a rule list became, and its machine code, can be read on
  request**. A player cannot edit them in the campaign.
- Each step ships with a **reference army**, built only from what that step
  has unlocked, that a test proves wins it, so the ladder cannot become
  unwinnable as the game changes.

**Seeing why**

- The machine **records which lines of a program ran** on each run, with the
  trace it already keeps. Recording changes nothing about what a run does,
  what it costs or what it orders.
- The replay shows, for a unit on the turn being shown, **its program with
  what ran marked**. In a campaign fight that is each rule as not reached,
  passed over, tried and passed on, or acted on; in a multiplayer game it is
  the C listing with the lines that ran.
- It is shown to **whoever may read the unit's trace now** - its owner, the
  observer and the administrator - and to nobody else.

The rules of the game do not change. A campaign limits what a player may
field at a step - the budget and the number of types - and which rules they
have unlocked so far, and never how a turn is resolved, what a unit may
know, or what decides a game.
The engine never sees a rule: it runs the C. What is recorded about a turn
grows; how the turn is resolved does not. Multiplayer games take C programs
as they do now, and gain only the marked listing in their replay.

Not in this change: rules that keep a state or a count between turns; routes
drawn on the board; starting a campaign over; editing the generated C; rule
programs in a multiplayer game; taking a campaign army into a multiplayer
game; a command-line role for the campaign, and showing what ran at a
command line.

## Capabilities

### New Capabilities

- `campaign-ladder`: the steps of the campaign - what a step sets (budget,
  types allowed, opponent, vocabulary unlocked), their order from one unit
  to the full army, the doctrines offered after it, what a step shows of its
  opponent beforehand, and that every step is proven winnable with what it
  has unlocked.
- `campaign-army`: the army a player keeps through the campaign - adding a
  type as each step allows, choosing its statistics, giving it a rule
  program, changing any type at any time, and the formation the campaign
  fills in from the types held.
- `campaign-progress`: fighting a step and what follows from it - a fight as
  an ordinary game resolved at once, unlocking by a single win, fighting an
  unlocked step again, the fights kept to be watched again, the scores of a
  win,
  and a campaign being its account's alone and kept with it.
- `rule-programs`: the rule language - a program as an ordered list of
  condition-and-action rules, the vocabulary of conditions and actions, the
  first rule that holds deciding the turn, the C a rule list becomes, the
  price shown for each rule, which rules a run passed over and which it
  acted on, the stock doctrines as rule lists, and the C and machine code
  readable on request.

### Modified Capabilities

- `unit-program`: a controller's trace also records which lines of its
  source ran on the turn, kept for the same readers as the rest of the
  trace, and recording them changes nothing a run does.
- `web-interface`: the lobby offers the campaign, and the campaign's ladder,
  army, rule editor, briefing and fights are played in the browser. The
  replay shows a unit's program with what ran on the turn marked - rules in
  a campaign fight, C lines in a multiplayer game - and a halt at its rule.
- `default-army`: a seat of a campaign fight is given neither the default
  catalogue nor the default deployment; it holds what the campaign set it up
  with.
- `game-registry`: a campaign fight is not listed among the games a lobby
  shows, and is reached only through the campaign it belongs to.

## Impact

- **Rules**: none in how a game is resolved. `turn-commit`,
  `combat-resolution`, `unit-movement`, `visibility`, `flag-carrier`,
  `game-outcome`, `point-budget`, `program-language` and
  `program-preprocessor` are not modified, and neither the compiler nor
  `unit.h` changes: the C a rule list becomes carries whatever helper
  functions its actions need. `unit-program` changes only in what a trace
  records.
- **Domain**: a new generator that turns a rule list into C, with a map from
  each rule to the lines it became so that prices, halts and what ran can be
  shown against the rule. The unit machine notes the source lines it runs,
  for every game, without altering a run.
- **The record**: every unit's trace grows by the lines it ran on every
  turn, in every game. How that is kept small - or worked out again from the
  record when asked for, which determinism allows - is a design decision,
  as is what a replay shows for a game recorded before this change.
- **Service layer**: a new campaign service that builds a fight from a step
  and the player's army, resolves it with the existing resolution, and keeps
  progress and records. Registering a player and seeding an army learn to
  give a campaign fight's seats nothing.
- **Storage**: campaign progress, armies with their rule programs, and fight
  records under both backends (YAML and SQLite), kept per account and apart
  from the games the registry lists.
- **HTTP API**: new routes for a campaign and for checking a rule list,
  served under the same contract as everything else so that any client may
  use them; no change to the existing game routes.
- **Web interface**: a campaign entry in the lobby and new screens for the
  ladder, the army, the rule editor and the briefing; the armoury's type
  form and formation board, its listing and the replay viewer are reused.
- **Content**: the ladder's steps, the vocabulary each unlocks, the stock
  doctrines as rule lists and the reference armies, as data shipped with the
  package. The doctrines under `matches/bots` are repository files outside
  the installed package; they move into it, and `matches/arena.py` reads
  them from there.
- **Tests and documents**: tests that every rule list the vocabulary allows
  compiles under the game's compiler and a system C compiler, that each
  stock rule list keeps its doctrine, that each step's reference army wins
  it, that a fight resolves exactly as the same two setups do in a
  multiplayer game, and that a game resolves to the same outcome, orders and
  ticks with the lines recorded as without; `README.md`,
  `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md` gain the campaign, and a
  guide to the rule language is added.
