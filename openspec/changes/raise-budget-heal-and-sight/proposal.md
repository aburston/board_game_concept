# Proposal

## Why

The 16×16 board gave armies room to manoeuvre, but a budget of 320 fills little of it, a
unit that is hurt is only ever worth less, and long sight has nothing to look for because
every flag is shown from the first turn. A bigger army, a flag worth falling back to and a
flag that has to be found give a player more to decide in a single battle: when to attack,
when to go home, and what to spend on knowing.

## What Changes

- **BREAKING** The default budget rises from 320 to **480** points a side. An administrator
  may still name any budget from 1 to 1000.
- **The flag heals.** At the end of a turn each hurt unit of its army within 2 squares gets
  1 health back, and the flag pays 1 from a supply of its own for each. If it cannot pay for
  all of them it heals none. An enemy within 2 squares of the flag stops it. The supply
  starts at 9 and, once used, gets 1 back every 16 turns until it is full.
- **Sight can be bought.** Every unit still sees 1 square around it for nothing. A type may
  be given up to 6, at 2 points for each square past the first.
- **BREAKING** **An enemy flag has to be found.** Its square is shown once one of a player's
  units has seen or fought its carrier, and is remembered until that square is seen without
  it. This holds in every multiplayer game and in the campaign from level 6 of Workshop, *Out of
  Sight*, on: Workshop 6 to 8, Command, Freeplay, and Hacker 6 to 8. Basics, Workshop 1 to 5
  and Hacker 1 to 5 show the flags as now.
- **The stock army learns to search.** Hunters look for the flag until it is found. The
  Scout sees 6 squares and costs 30 points, from 20. The default array grows from sixteen
  units and 308 points to twenty-two and 468.
- **The campaign is brought up to it.** Levels at the full budget move to 480, the scripted
  opponents are built up to it and search for a hidden flag, and every level is proven
  winnable again with its targets set afresh. Levels with small budgets keep them.
- **The tutorials teach it.** The level of Basics about guarding a flag and the level that
  brings the Scout stop when the thing first happens, and speech bubbles over the board spell
  out how healing works and how far a unit sees, as they already do for the first attack.
- **Programs and cards can use it.** A program can read its flag's supply and how many enemy
  flags stand. Two cards are added: `my flag's supply is below N` and `no enemy flag has been found`.

### What is already known

These are from throwaway trials on the real engine with simple, hand-written armies. They
are a reason to try the rules and not a proof of them.

- **Budget.** With four armies and three plans a side, all four armies were worth playing at
  480. At 320 the standard and the mixed army mostly were not.
- **Healing.** With one kind of army at 320 points, a small supply made rushing, holding and
  probing beat one another in turn. A supply that refilled 2 a turn made holding best. Once
  armies differed, healing added no depth that could be measured. It is adopted because it
  should make a battle more enjoyable to play and to watch.
- **Sight.** With flags hidden, 6 squares was worth buying at 10 and at 20 points and not at
  30. With flags shown, scouts cost more than they gave. That is why the two come together.
- **Today's armies cannot find a flag.** In 256 fights between shipped armies with flags
  hidden, nobody won.

### Not included

- Anything else that heals, decoy flags, or a square in the middle worth holding.
- A setting that shows or hides flags in a multiplayer game.
- Opponents that stand somewhere new each time. A campaign opponent is the same at every
  attempt, so a player who has lost to it knows where its flag was; their army does not.
- Playing the recorded results in `matches/` again.

## Capabilities

### New Capabilities

- `flag-healing`: what a flag's supply is, whom it heals and when, what stops it, and who is told

### Modified Capabilities

- `point-budget`: the default budget is 480, and a type's cost includes its sight
- `unit-types`: a type has a fifth statistic, sight, from 1 to 6
- `visibility`: a unit sees as far as its sight, and an enemy flag is no longer shown without contact where flags are hidden
- `flag-carrier`: a flag is shown to whoever has found it, and where flags are shown to everyone
- `turn-commit`: healing has its place in the order of a turn
- `game-outcome`: a flag's supply is part of the state that may repeat
- `unit-program`: the map learns from as far as each unit sees, `enemy-flag` answers with a flag that has been found, and two words read the supply and how many flags stand
- `program-language`: `unit.h` declares the functions that read the supply and the flags left
- `rule-programs`: cards about a flag that has not been found and about the supply, and a hunter that searches
- `command-cards`: an order to take a flag not yet found passes on
- `default-army`: the Scout's sight, hunters that search, and an array of twenty-two units for 468 points
- `campaign-ladder`: which levels hide flags, what a briefing tells on them, when sight may be bought, and how much a doctrine fields
- `campaign-basics`: the last level opens with the full array, given types have the stock sight, and the fourth and sixth levels carry an account of healing and of sight
- `campaign-army`: sight may be bought once level 6 of Workshop is open
- `campaign-hacker`: a level's own types have a sight, which no step holds back
- `campaign-hardcore`: a hidden flag is not told before a fight, nor during it until it is found
- `player-client`: `add type` takes a sight, and `show flags` tells only flags that are known
- `cli-output`: how a flag that has not been found is listed
- `game-persistence`: a type's sight, a flag's supply and what each seat knows of the flags are stored
- `web-interface`: sight is set and priced with the other statistics, and the supply, the reach of healing and flags not yet found are shown, and bubbles explain healing and sight

## Impact

- `domain/`: `player.py` (budget), `unit.py` (sight and its price), `board.py` (sight and
  healing), `army_map.py` (found flags), `program.py`, `compiler.py`, `rule_program.py`,
  and `army.py` (stock types, programs and array).
- `service/`: `turn.py` (who is shown what, the state compared), `campaign.py` (hidden
  flags by level, briefings) and the commands that take a type.
- `storage/`: a field for sight, the supply and the found flags, on both backends.
- `campaign/**/*.yaml` and `campaign/doctrines/programs/*.c`: budgets, opponents, reference
  armies, targets and lessons.
- The HTTP API, the web interface, the Android app that ships it, and the command line.
- `GAME_RULES.md`, `PROGRAMMING_GUIDE.md`, `RULE_LANGUAGE.md`, `README.md`,
  `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md`, and the tests that hold 320, 308 and sixteen.
- A save, formation or game from before still opens: a type with no sight sees 1 square, and
  a fight already kept is replayed as it was recorded.
