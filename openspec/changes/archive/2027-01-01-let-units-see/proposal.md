# Proposal

**Closed on 1 January 2027, and not adopted.** The rule was built so that the depth meter
could read it, and the readings its judging asks for were taken. By the table under How
it is judged, sight shows no more of a ladder than no sight: from three sets of seeds it
reads a tier deeper than today's game once, the same once and a tier shallower once, and
seeing was worth nothing or less to the armies that bought it. The rule was then taken
out of the game again, so the game and its specifications are as they were. What follows
is the proposal as it stood. What the readings found is in `matches/RESULTS-SIGHT.md`,
and they are kept under `readings/`, with what was built as
`readings/sight-as-built.patch`.

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

## Why

Nothing in this game is sensed at a distance. A unit learns of an enemy only by fighting
it, so until the first blow a program has nothing to react to but the flags. Defence
suffers most: a guard cannot answer an attacker it has not touched, which is how an army
that walks round the walls takes a flag unopposed.

Skill in this game lives in the programs, and a program can only be clever about what it
knows. In two rough leagues the game was fair and wide, and its ladder was short: at
best, armies bred for longer beat earlier ones they had never met two times in three
(see `add-depth-meter`). Knowing more is the one change aimed at that slope.

Sight for every unit would be the simple way, and the wrong one. It costs nothing, so it
asks nothing of whoever builds the army, and it thins the fog a hardcore player fights
in. Seeing should be something an army is built for and pays for: a unit that sees gives
up moving, fighting or thinking. The game already has units that give something up - a
scout cannot fight, a turret cannot think, a wall can only stand - and the best armies
found so far are a crowd of one soldier. Eyes give an army a second kind of unit to
need, and the other side something to put out.

## What Changes

- **A new statistic: sight, from 0 to 3.** A unit sees every square within that many
  steps of it. A type with no sight is what it was: every army, level and kept fight of
  today resolves as it did.
- **Sight is a swap.** A type that sees gives up one of three things, by how it is
  built:

  | It gives up | By having | It is | It still |
  |---|---|---|---|
  | Fighting | no attack | a scout that sees | moves and thinks |
  | Thinking | no compute | a watch post: a turret or a wall that sees | strikes back where it has an attack. With nothing to order it, it does not move |
  | Moving | both an attack and compute | a sentry | thinks and strikes back, and is never moved |

  A unit that can move, fight and think sees nothing but what it touches, as now.
- **What is seen is the army's.** An enemy standing within a unit's sight is on its
  army's map from the next turn, and a square seen empty is known to be empty. An enemy
  seen is remembered where it stood, with the turn, until that square is seen without
  it.
- **Seeing tells where; fighting tells what.** An enemy of a type the army has fought is
  seen for what it is. One of a type never fought is seen as an unknown unit, so a decoy
  and a heavy look alike until one is met.
- **Nothing new to write.** `nearest_enemy`, `enemy_at` and `map` answer with what is
  seen as well as what was met, and so do the cards about known enemies: an enemy within
  so many squares, the enemy near my flag, step towards or away from the nearest, meet
  the nearest. An alarm can ring before the first blow.
- **More sight costs much more.** Sight costs a point for every square it reaches on an
  open board: 4 points for one step, 12 for two and 24 for three. Three steps cost most
  of what a soldier does.
- **Seeing costs no energy.** A unit sees while it stands, asleep or awake, and what it
  sees wakes nobody. A guard that is to answer has to be awake.
- **Flags are known to all**, as now. Sight is by distance alone: nothing blocks it.
- **Sight is known as health is.** It is disclosed with a type's other statistics when
  the type is met, and shown wherever they are shown.
- **A player is shown what their army sees**, wherever they are shown what it knows: the
  known board of a replay, and a hardcore fight.
- **In a game between players it is there from the start. In the campaign a level brings
  it**, as a level brings a card: Command 7, Alarm, whose cards are the ones sight feeds.
  The level itself stays as it is. `harden-the-top-levels` builds the level where seeing
  is needed, and may move where it is brought.

### How it is judged

Sight is adopted only if the depth meter says so. Four readings are set side by side, on
the same seeds and then on others:

| Reading | What it is for |
|---|---|
| No sight | Today's game |
| Sight as proposed | The one that is adopted or not |
| Sight any type may buy, with nothing given up | It says what the swap costs or buys |
| Two steps for every unit, free | It says what making sight a capability costs or buys |

| The reading as proposed shows | Then |
|---|---|
| More tiers than no sight, or a steeper climb between the same bands; counters still at the top; armies that see and armies that do not both in the mix | It is adopted |
| Every army of the mix sees, or none does | The price is wrong, and is read again at half and at double |
| No more of a ladder than no sight, at every price | It is not adopted, and this proposal is closed with the readings kept |

If one of the two plainer kinds of sight reads deeper than the swap, that is said beside
the result, and the choice is made then.

### What is already known

- **Sight alone does not harden a level.** Both sides were given one and two steps of
  sight on today's levels. Against Freeplay 12 as shipped, sixteen plain armies won 54
  of 128 fights without sight, 50 seeing one step and 42 seeing two, and Lances sent
  round the last row won all eight each time. No opponent's program was written to use
  what it saw.
- **The alarm rings a turn or two sooner, and that is no gift.** The shipped solution of
  Command 7 was fought over 41 starts with its headquarters seeing 0 to 3 steps. Where
  the alarm rang at all, it rang at turn 9.8 with no sight, 8.8 seeing one step and 7.8
  seeing two or three. The solution won 32, 31, 29 and 29 of the 41: a plan written for
  a late alarm did a little worse with an early one.
- **The price bites where it should.** Three rough leagues were bred, ten generations
  each. At 4, 12 and 24 points, 11 of 16 champions saw, for 6 points on average, and no
  headquarters was given three steps. At a point a step, 5 of 16 headquarters were.
- **Nothing is known yet of depth.** No champion's soldier had a rule that answers what
  its army knows. Against the league with no sight, the league that paid 4, 12 and 24
  won 98 pairings and lost 140. With more to search, it bred weaker armies in the same
  time. The meter is the tool for this, and these leagues are not.
- **For a headquarters the swap is nearly free, so there the price is the cost.** One
  that stands by its flag gives up little by never moving. One step of sight on it is 4
  points, and three are 24. That is the alarm a defence needs, bought and not given.
- **Warning is short.** What is seen is known a turn later, and an order is heard a turn
  after it is given. Three steps of sight round a flag buy a guard a step or two. Posts
  further out buy more, which is the reason to place them.

### Choices made

- **Given up for good, and not for a turn.** The swap is how a unit is built: a unit that
  sees is one that cannot do one of the three. Looking as something a unit does on a
  turn, in place of a step, a blow or its thinking, was the other way to read it. It
  would put the choice in every program on every turn. Built in, the choice is in the
  army: eyes are units of their own, they can be counted, and they can be put out.
- **What is given up is read off the statistics.** Nobody picks a kind. A type that sees
  and has no attack moves. One with an attack and compute does not.
- **Three kinds, from the three things given up.** The scout and the watch post are
  units the game already has. The sentry is new: a unit that thinks and strikes back and
  does not move. It is what a headquarters that sees is.
- **Priced by what it reaches.** Each further step costs more than the last, because it
  shows more. At a point a step, eight posts on the front row would see three of the
  other army's four rows after the first turn for 32 points, a tenth of a budget. Priced
  by the squares reached, the same costs 200. The price is a first setting, and the
  meter reads others.
- **Three steps at most.** A fourth would cost 40 points and see most of the other half.
- **Where, and not what.** That something is coming is worth acting on. What it is still
  has to be found out by meeting it.
- **Before the levels are rebuilt.** Opponents that can see are built differently, and
  the levels should be rebuilt once. So this is settled, either way, before
  `harden-the-top-levels`.

### Not included

- Lines of sight, or anything that hides a unit.
- Looking as something a unit does on a turn.
- New cards. One is added only where the meter's armies or a level turn out to need it.

## Capabilities

### New Capabilities

- `unit-sight`: seeing at a distance as a capability of a unit - the statistic, what a type that sees gives up, what is seen and how long it is remembered, and what seeing does not tell

### Modified Capabilities

- `unit-types`: a type has a statistic for sight, from 0 to 3, and one that sees has no attack, or no compute, or is never moved
- `unit-movement`: a unit that sees, fights and thinks is never moved
- `point-budget`: what a type's sight costs - 4, 12 or 24 points - is added to the sum of its other statistics
- `visibility`: the army's map holds what was seen; what a sighting discloses and what only contact does; a type's sight is disclosed with its other statistics
- `unit-program`: the army's map and the sensors that read it answer with what is seen
- `rule-programs`: an enemy that is seen counts as known; a step on a type that is never moved passes on, and is said never to act
- `campaign-hardcore`: what the army knows, and so what is shown, includes what it sees
- `campaign-ladder`: level 7 of Command brings sight, and a briefing shows each opposing type's
- `campaign-army`: a campaign type has no sight until the level that brings it may be fought
- `web-interface`: sight is set, priced and shown wherever the statistics are, an enemy seen and not yet fought is drawn as unknown, and what a chosen unit sees is marked
- `player-client`: a type's sight is given after its compute in `add type`, and listed with its statistics
- `game-persistence`: a type's sight is kept with it, and a stored type with none is read as having none
- `depth-meter`: the armies bred reach every kind of unit that sees, and a reading says what its champions spent on sight

## Impact

- `domain/unit.py`: the statistic and its price. `domain/army_map.py`: what the map
  learns each turn. Its first line, that nothing in this game is sensed at a distance,
  stops being so. `domain/board.py`: a sentry's order to move is dropped. Nothing else
  in how a turn resolves.
- `service/turn.py`: a state that repeats still repeats while something is watched.
- Every place a type is written or stored gains a field that is written only where it
  is above 0 and read as 0 where it is absent, so no save, level or record of today
  changes.
- `service/campaign.py` and the lesson of Command 7: the level that brings sight. No
  opponent, formation, target or shipped solution changes.
- `domain/rule_program.py`: a step on a sentry passes on. Every type with no sight
  becomes the C it became.
- The clients: a sight after the compute in `add type`; `sight` wherever the served
  interface takes a type; a row of blocks in the workshop and the armoury; the mark of
  an unknown unit in `board.js` and `turns.js`.
- `GAME_RULES.md` R2, R6 and R9, `PROGRAMMING_GUIDE.md`, `RULE_LANGUAGE.md`, `README.md`.
- Depends on `add-depth-meter`, which must breed scouts, watch posts and sentries to
  judge it. It is built on a branch and merged only if the readings say so.
