# Design

## Context

Nothing in this game is sensed at a distance. `domain/army_map.py` says so in its first
line, and `unit-program` holds it as a requirement: a square is known only by standing or
fighting on it.

What an army knows is one map, kept by `ArmyMap`. `Board.commit` runs the controllers
against the map as the turn began, then moves and fights, and then calls `observe` once
for each army. `observe` writes the enemies that army's units met, with the turn and the
attack and health of their type, and stamps the squares its units stand on. Controllers
read all of it a turn later. Every sensor and every card about a known enemy reads the
map: `nearest_enemy`, `enemy_at`, `map`, an enemy within so many squares, the enemy near
my flag, step towards or away from the nearest, meet the nearest. No card reads an
enemy's attack or health.

A game is resolved to its end when setup completes, so nobody plays a turn by hand. What
a person is shown of what their army knew comes from the map kept in each turn's record:
the known board of a replay, and every turn of a hardcore fight. Units and types are
disclosed by contact alone, and a met design is kept by the service after each turn.

A type has four statistics. Its cost is their sum, worked out in `UnitType.cost`, in
`cost_of` in `service/campaign.py`, in the views of `http/views.py`, and by the workshop
and the armoury. A stored type with no compute is refused as a game by rules the game no
longer has.

Two things were tried before this was written. Both went through the game's own
resolution, with sight patched into `observe` and nothing else changed.

| Tried | What it showed |
|---|---|
| The shipped solution of Command 7, its headquarters given sight 0 to 3, over 41 starts | Where the alarm rang at all, it rang at turn 9.8 with no sight, 8.8 seeing one step and 7.8 seeing two or three. The solution won 32, 31, 29 and 29 of the 41 |
| Three rough leagues of 16 champions: no sight, sight at 4, 12 and 24 points, and sight at a point a step | At 4, 12 and 24, 11 of 16 champions saw, for 6 points on average, and no headquarters was given three steps. At a point a step 5 of 16 headquarters were. Against the league with no sight the dearer league won 98 pairings and lost 140, and the cheaper won 48 and lost 197 |

So seeing does what it is meant to: the alarm rings a turn or two sooner. It is no gift:
a plan written for a late alarm did a little worse with an early one. The price bites
where it should. The leagues were ten generations long, and no champion's soldier had a
rule that answers what its army knows, so they say nothing of depth. More to search is a likely reason the leagues
with sight bred weaker armies in the same time. That is the meter's to settle.

## Goals / Non-Goals

**Goals:**

- Sight as a capability a type is built with, paid for in points and in one of moving,
  fighting or thinking.
- A game in which nothing sees is, to the record, the game it was.
- Nothing new to write: a program that reads the map reads what is seen.
- A reading that says whether the game is deeper for it, before it is kept.

**Non-Goals:**

- Lines of sight, or anything that hides a unit.
- Looking as something a unit does on a turn.
- A new card, word or sensor.
- A level built so that seeing is needed. That is `harden-the-top-levels`.

## Decisions

### A fifth statistic, and none where none is written

`UnitType` takes `sight`, 0 to 3, and keeps it as `type_sight`. `AddType` defaults it as
it defaults compute. Both stores keep it with the type and with a met design.

Unlike compute, a missing sight is read as none. A stored type with no compute is a game
by old rules. A stored type with no sight is a type by today's rules, because a type with
no sight is unchanged.

It is written only where it is above 0: in a type's document, in a turn's units and in a
met design. So what a game with no sight stores is what it stored.

### What a type gives up is read off its other statistics

There is no field for it and nothing to choose.

| The type has | It is | What changes for it |
|---|---|---|
| Sight and no attack | A scout or a wall that sees | Nothing but seeing |
| Sight and no compute | A watch post | Nothing but seeing |
| Sight, an attack and compute | A sentry | It is never moved |
| No sight | What it was | Nothing |

Only the sentry is new behaviour, and it is one line of it. `Board._think` takes each
controller's order when it has run. A move from a sentry is not taken, and its trace says
the order was dropped and why. Everything after that is unchanged: a sentry that stays is
a unit that held.

The alternative was a kind the player picks. It would be a field of three values that
says nothing the statistics do not, and one more thing for a save to disagree with.

A sentry is held to the energy floor like any type with compute and energy. Exempting it
would save a sentry at most 3 energy and change `Unit Type Validation`.

Taken together, no unit that sees ever steps onto a square and lands a blow there. That
is the swap in one sentence, and it is a scenario.

### Seeing is done once a turn, where the map is updated

`observe` already runs once for each army when moving and fighting are done. Seeing is
its third step.

1. What the army's units met, as now. This comes first so that a type met on this turn is
   known when a second unit of it is seen.
2. The squares its units stand on, as now.
3. For each standing unit with sight, every square within reach. An enemy standing there
   is written with this turn. A square with none is stamped as known empty, and an enemy
   remembered there is dropped.

Reach is counted in steps and nothing blocks it. A unit that fell this turn is not
standing, so it sees nothing and is not seen. Asleep or awake makes no difference:
`observe` does not ask.

Nothing else in a turn changes. Seeing costs no energy and no ticks, and wakes nobody,
because waking is done from blows.

What is seen at the end of turn N is read by the controllers of turn N + 1. An order
given then is heard at turn N + 2. That is the short warning the proposal speaks of, and
the Command 7 trial shows it: one turn sooner for each step of sight, up to the two
squares its card asks about.

### The map says what it knows of a sighting, and no more

A sighting is held where a meeting is held, as `(turn, attack, health)`. Where the design
is not known the attack and health are -1, which is what `at` already answers for
unknown. So `enemy_at`, the word `enemy-at` and every card read it with no change.

The design is known where the army has met the type. For that the map keeps the enemy
types its army has met, by owner and type name, and adds to them in step 1. The service
keeps met designs too, but only after the turn, and for a person to read.

The map keeps them only for an army that fields a unit that sees, and writes them to its
record only when there are some. The map of an army with no sight is recorded as it was.

A mark that is no longer seen is not rewritten when its type is met later. It is memory,
and memory is of what was known then.

### Seeing is not a contact

`seen_by` is not touched. So a unit that is seen is not listed, its type is not
disclosed, it is not in a turn's contacts, and its owner is told nothing. A sighting
reaches a person only through the map: as a mark on the board as their army knew it.

A met unit is drawn as itself on the turn it is met, and the mark under it is left out,
as now. A unit that is only seen is never drawn as itself, even where its type is known.
What is known of it is where it stood and what it is built with, and that is what a mark
says.

### A state that repeats still repeats

`state_record` tells whether a game has been here before. It leaves out the stamp of a
square a friendly unit stands on, which is the turn number under another name. Sight
restamps every square it reaches, every turn. Those stamps are left out the same way:
of a seen square that is known empty, and of an enemy that is seen.

Without this a game in which nothing moves would never repeat once a watch post could
see anything.

### The price is one table

`SIGHT_PRICE = (0, 4, 12, 24)` in `domain/unit.py`, added by `UnitType.cost`. It is the
number of squares within that many steps on an open board. `cost_of` and the two views
that add up a design use the same table, and the workshop and the armoury are given it
with the ranges. The cost shown of a met design counts its sight, which is disclosed with
it.

### Readings are set side by side by commit

A reading names the commit it was taken on. The four readings of the proposal are four
commits.

| Reading | Commit |
|---|---|
| No sight | The one before this change: the readings kept under `matches/depth/`, bred against the bench |
| Sight as proposed | This change |
| Sight with nothing given up | This change, with the sentry's dropped order taken out |
| Two steps for every unit, free | This change, with every type read as seeing two steps for nothing |

The last two are a few lines each on branches that are not merged. The price is read
again at half and at double by changing the table.

The meter needs two things of its own, and they are in its spec: its fresh and changed
armies reach every kind of unit that sees, and a reading says how many champions see,
what they spent, and what share of the mix they are.

### The campaign brings it at Command 7

A level brings a card, and now one brings sight. Command 7 is Alarm: it brings the card
that asks whether the flag is threatened and the order to meet the enemy. Those are the
cards that sight feeds.

What a level brings is a list of entries with a kind. Sight is one more entry, of a kind
of its own, with an icon and words. Until an account may fight the level, a type given
sight is refused and the workshop does not offer it. Afterwards it is the account's at
any level, as a card is.

The level's opponent, formation, targets and shipped solution stay as they are. Its
lesson gains a sentence. The solution does not use sight: the trial above says it does
no better for it. A level where seeing is needed is for `harden-the-top-levels`, which
may also move where it is brought.

No opponent of a shipped level is given sight here. So every level is the level it was.

### A step on a sentry passes on

A rule list becomes C with the type in hand. For a sentry each action that steps is
written as one that cannot be carried out, so it passes on to the rule below. This is
the existing rule for a step that cannot be taken. The workshop says of each such rule
that it never acts on this type, beside what it already says of rules that never act.

A type with no sight becomes the C it became. The test that holds generated C by its
hash stays as it is.

Hand-written C on a sentry may call a move. The order is dropped by the board, and the
trace says so.

### What is drawn

| Where | What |
|---|---|
| The workshop, the armoury | A row of blocks for sight, its figure and its cost, and a sentence saying what the type gives up |
| A briefing, a chosen opposing unit | Sight with attack, health and energy |
| The board as an army knew it | A mark for an enemy seen: attack and health where known, the mark of an unknown unit where not, with the turn |
| The whole board of a replay | The squares a chosen unit sees |

The mark of an unknown unit is told apart from a known mark and from an unknown square
by shape, and is read out to a reader.

## Risks / Trade-offs

- **A headquarters gives up little by never moving.** It is the cheapest swap. Then the
  price is the whole cost there. → That is why the price rises with reach, and why it is
  read at half and at double before it is kept.
- **Watch posts are cheap bodies.** One health and one step of sight is 5 points and
  holds a square. → A wall of one health is 1 point and holds it too, so sight adds
  nothing to that. The meter's mix will show if posts crowd out soldiers.
- **Sight may make no ladder.** The rough leagues say nothing either way. → The change
  is built on a branch and read before it is merged. If it is not kept, what is lost is
  the work, and the readings are kept.
- **More to breed in the same time.** Leagues with sight bred weaker armies. → Readings
  are compared at the Long size as well as the Usual.
- **The map grows.** An army that sees stamps up to 24 squares a turn for each unit. →
  The board is 64 squares. A record is larger only for an army that sees.
- **Two changes touch `visibility` and `web-interface`.** `reveal-a-won-hardcore-fight`
  adds requirements there. → Neither modifies a requirement the other does.

## Open Questions

- Whether a sentry should be exempt from the energy floor. It is not, here.
- Whether a mark should be rewritten when its type is met later. It is not, here.
- Which level brings sight once the levels are rebuilt.
