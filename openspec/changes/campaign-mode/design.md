# Design

## Context

See proposal.md for why. What the code gives and withholds:

- **A game is built and resolved through the service layer** (`games.set_board_size`,
  `add_player`, `define_type`, `deploy_unit`, `SetFlag`, then
  `Game.resolveWhenReady()`), as `tests/game_harness.py` does. There is no
  path that resolves a game without a repository: `resolve_game` reads and
  writes one every turn.
- **Which games exist is a directory listing.** `registry.game_numbers` lists
  `<base>/games/_*`; a game kept anywhere else is not listed. A game number
  is any non-empty string, and `make_repository` already takes a base path.
- **The default catalogue and deployment are unconditional.** `add_player`
  sets `types: army.types()` and `Game._seed_army()` deploys the array on
  load. There is no switch for either and no command that removes a type.
- **A full game is large and, on YAML, slow.** Stock against stock is 73
  turns, about 24 KB a turn, 2.2 MB on disk; it resolves in 0.25 s on SQLite
  and 6.8 s on YAML. It also ends undecided.
- **The machine charges every word at one point** in `run()`, and each code
  entry already carries the C source line it came from. A trace records the
  outcome of a run and nothing of its path.
- **A unit's run cannot be re-run from the record**: memory, inbox and meter
  are stored each turn but last turn's contact is not.
- **Nothing computes a worst-case tick count**; `Compiled.ticks` is a
  straight run.
- **The browser has no build step and no third-party code.** The armoury's
  renderers and the replay viewer read `state.game` and build seat URLs
  themselves; only `renderBoard`, `renderCostTable`, `renderMachineCode` and
  `costOf` are free of a game seat.
- **Accounts live beside the games**, behind an `AccountStore` with a YAML
  and an SQLite implementation; one backend drives a whole deployment.
- **The doctrines under `matches/bots` are data in one format** (types,
  units as type, name, column and depth, flag, program files), read only by
  `matches/arena.py`, which turns them into typed commands. Four of the ten
  describe changes to the seeded stock army rather than a whole setup.

## Goals / Non-Goals

**Goals:**

- A campaign fight goes through exactly the code a multiplayer game does, so
  that "the rules are invariant" is true by construction and not by care.
- A rule program is ordinary C by the time anything below the campaign sees
  it: the compiler, the machine, the record and the replay are not told that
  rules exist.
- What ran is recorded once, in the machine, and serves both the rule view
  and the C view.
- The work can be landed in stages, each of which leaves something usable.

**Non-Goals:**

- A storage-free resolver, or any second way to resolve a game.
- Showing the values a condition read; the record of what ran is lines only.
- Tuning the ladder to a finished difficulty curve. The steps ship with
  reference armies that prove them winnable; how hard they feel is content
  to be adjusted after people have played them.
- Resetting a campaign, or more than one campaign for an account.

## Decisions

### 1. A fight is a real game in a tree the registry does not list

A fight is built with the same service calls a person's commands make and
resolved with `resolveWhenReady()`, in a repository under
`<base>/campaigns/<account_id>/games/_<fight>`. The registry lists
`<base>/games` and so never sees it, without being told to hide anything.

*Why not resolve in memory:* there is no such path, and adding one would be a
second resolver to keep in step with the first. *Why not an ordinary game
with a hidden flag:* the listing is derived, not tracked, and a flag that
hides a game is tracked state by another name.

The player takes seat 2 and the opponent seat 1, because the lower number
deploys in the rows nearer row 0: the player's army is then at the bottom of
the board as it is drawn, advancing up the screen. Both seats are registered
with the step's budget, so an opponent that costs more than the step allows
is refused by the budget rule that refuses anybody.

Resolution prints its refusals to standard output; the campaign service
captures that rather than letting it reach the server's log as noise.

### 2. A fight is marked as one, and the mark turns the defaults off

The game's stored data carries `campaign: true`, set when the fight is
created. `add_player` gives such a game's seats no catalogue and
`_seed_army` deploys nothing. This is the one change to existing service
code, and it is why `default-army` is modified.

*Alternative:* let the defaults be given and take them back. The units can be
taken back; the types cannot, and a fight's record would list eight types
the player never made.

### 3. One document per account, behind a `CampaignStore`

A campaign is small - types with their rules, a formation per step, progress
and scores - and is read and written whole. `CampaignStore` has
`read(account_id)` and `write(account_id, document)` and two
implementations: `campaign.yaml` or `campaign.sqlite3` inside
`<base>/campaigns/<account_id>/`, beside that account's fight games. Writes
replace, as a game's do, and one account's campaign is held for writing
while it is changed or fought, so two tabs cannot interleave.

A campaign is created the first time its account asks for it. The observer
account is shared between people and has none.

*Alternative:* tables in the accounts database. It would tie campaign data to
the account schema for no query the campaign needs.

### 4. Only two whole records are kept for a step

At 2.2 MB for a full game, keeping every attempt would cost a tinkering
player hundreds of megabytes. For each step the campaign keeps the whole
record of **the win that unlocked it** and of **the latest fight**, and
prunes any other fight's game once a newer one replaces it. Of everything
else it keeps numbers: how often the step was fought and won, and the best
points, turns and ticks.

A kept record must show rules as they were fought, and the game holds only
the C. So each kept record also carries a snapshot of the player's types as
rule lists with their rule-to-line maps.

### 5. One army, a formation per step, vocabulary unlocked for good

The army is the types. A formation - which units of which types stand where,
and who carries the flag - belongs to a step, because the budget and the
number of types differ by step. Vocabulary is unlocked for the campaign, not
per step: a player who returns to step 2 fields the army they have now, with
every rule it uses. Restricting vocabulary per step would force a second
copy of every program.

The army may hold as many types as the furthest step the player may fight
allows; a formation may use as many types as its own step allows.

**Proposing a formation.** For a step the player has not arranged: copy the
formation of the step before, then place units of the most recently added
type on free squares of the stock array - the front rank first, each rank
from the middle columns outward - while the budget pays for another. The
first step's is one unit on the stock flag square, carrying the flag. The
proposal never exceeds the step's budget or types. Units are named from
their type and a number.

### 6. The rule language

A program is an ordered list of rules; a rule is one condition and one
action. Each turn the rules are tried in order:

- a condition that does not hold: the rule is **passed over**;
- an action that **settles the turn** - a step, a hold, a sleep - ends the
  thinking;
- an action that does not settle it passes on to the next rule: a step with
  no square it may take, and telling, which never settles a turn.

If nothing settles the turn the unit gives no order.

Passing on is what lets one rule say "step towards the flag" without a rule
for each way of being blocked, and it is why the stock hunter is two rules.

The vocabulary, with the step that unlocks each entry:

| Kind | Entry | Step |
|---|---|---|
| condition | always | 1 |
| action | step forward, not onto my own | 1 |
| condition | my energy is below *a number / a step / a step and a strike* | 1 |
| action | sleep *N* turns | 1 |
| action | hold | 2 |
| action | step forward, even onto my own | 2 |
| action | step towards the enemy flag, not onto my own | 3 |
| action | step towards the enemy flag, even onto my own | 3 |
| action | step left, not onto my own | 3 |
| action | step left, even onto my own | 3 |
| action | step right, not onto my own | 3 |
| action | step right, even onto my own | 3 |
| condition | no enemy flag is left | 3 |
| condition | I carry the flag | 4 |
| condition | I fought last turn | 4 |
| action | sleep as long as I may | 4 |
| action | step towards my flag, not onto my own | 4 |
| action | step towards my flag, even onto my own | 4 |
| condition | one of my own is ahead of me | 5 |
| condition | I am number *N* of my type | 5 |
| condition | my health is below *N* | 5 |
| action | step back, not onto my own | 5 |
| action | step back, even onto my own | 5 |
| action | explore, not onto my own | 6 |
| action | explore, even onto my own | 6 |
| condition | nothing unknown is left | 6 |
| condition | an enemy is known within *N* squares | 6 |
| condition | the enemy flag is within *N* squares | 6 |
| action | step towards the nearest known enemy, not onto my own | 6 |
| action | step towards the nearest known enemy, even onto my own | 6 |
| action | step away from the nearest known enemy, not onto my own | 6 |
| action | step away from the nearest known enemy, even onto my own | 6 |
| action | tell everyone *signal* | 7 |
| condition | I heard *signal* | 7 |

Forward is towards the enemy's edge, which a unit works out once, from the
square it was deployed on - always in its own half - and remembers; a unit
that has crossed the middle of the board must not turn round. Left and right are as the unit faces
the enemy's edge. No step goes off the board. Every move comes twice: as
itself, which never goes onto a square one of the unit's own stands on and
whose words end "not onto my own" so that the player reads it in the rule,
and as its forced twin, "even onto my own", which takes a friend's square
as well - a friend that moves off it the same turn makes way, so a column
keeps close, and one that does not is fought, as any two units on a square
are. The twin's C is its move's, with `_forced` after every move helper it
names and the step it ends in allowed a friend's square (never its own,
which the map also calls a friend's), so the two are mirrors by
construction; a test runs each pair where no friend is in the way and
finds the same order and the same statuses. A twin is unlocked with its
move, and not before step 2, where a column first walks in. *Explore* and *step away* are
careful: they take only squares the army's map calls unknown or empty. A
step towards a square tries the axis with the longer gap first and then the
other, as the stock hunter does.

Three things keep memory the player does not see. The way forward is one,
as above. *Explore* remembers how near it has got and sleeps as long as it
may after twenty turns no nearer, which is the stock explorer's patience;
the proposal excludes rules that count, and this is the count living inside
an action instead. Unlike the stock explorer it starts its count afresh each
time it steps onto an unknown square, so that an explorer that is finding
things goes on and only one that is shut out gives up: measured against the
stock rule, which gave up some twenty turns after first standing beside an
unknown square it could not take. *I heard* holds when the signal was among
the messages waiting when the unit began to think this turn; the inbox is
emptied at the start of each run of a program that uses it.

Listening has a limit. Generated code holds no loop (decision 7), so a
program cannot read an inbox of any length: it reads the first eight
messages that were waiting, by eight reads written out, and throws the rest
away. Eight costs 182 ticks at most, paid once a turn by a program that
asks what it heard and by no other; sixteen would cost most of a compute-4
type's cap before its first rule. A signal among the ninth and later
messages waiting is not heard. That takes many tellers in one turn or a
long sleep under a busy radio, and the guide says so.

Signals are four named words - alarm, advance, retreat, rally - sent as one
bit each in the first word of a message to `all`, so that hearing is one
`or` a message and one `and` a rule.

### 7. A rule list is generated into C

`domain/rule_program.py` turns a type's statistics and its rule list into C
source and a map from each rule to its lines. It is a pure function of its
input.

```c
#include <unit.h>
/* ...only the helper functions this program's rules use... */
int main(void) {
    if (energy() < 3) {                 /* 1: when my energy is below a step and a strike */
        sleep(1);                       /*    sleep 1 turn */
    }
    if (true) {                         /* 2: always */
        towards(enemy_flag());          /*    step towards the enemy flag */
    }
}
```

- **One rule, two lines of its own**: the line that tests and the line that
  acts. The rule-to-line map is those two numbers, which is all that pricing
  and "what ran" need.
- **Helpers are emitted only when a rule uses them**, so a program is no
  bigger than its rules, costs no cells it does not need, and passes
  `cc -Wall -Wextra -Werror`, which rejects an unused function.
- **No loop is ever emitted.** That makes the most a turn can cost
  computable: every condition tested, and every action tried and failing
  until the dearest one settles. The generator works it out from the
  compiler's own price of each fragment.
- **Amounts are worked out from the type**: "a step" is the type's move
  fare, "a step and a strike" the fare plus its attack, as `@need@` is
  filled for the stock programs now.
- **It always compiles.** Every entry is a fragment known to compile, and a
  test compiles every entry alone and the largest program the vocabulary
  allows. A rule list is refused only for what the campaign forbids: a
  locked entry, an argument out of its range, more rules than the limit.

A rule list is limited to 16 rules, which keeps the largest program inside
the machine's memory and a novice's patience.

*Alternatives:* a second front end into the compiler's tree would couple two
languages to one internal structure; generating Forth directly would repeat
the compiler's checks. Generating text keeps "show the C" honest - it is
exactly what was compiled.

### 8. The stock doctrines as rule lists

| Doctrine | Rules |
|---|---|
| hunter | when my energy is below a step and a strike, sleep 1 turn · always, step towards the enemy flag, not onto my own · always, sleep 1 turn |
| explorer | when my energy is below a step, sleep 1 turn · always, explore · always, sleep 1 turn |
| vanguard | when my energy is below a step and a strike, sleep 1 turn · when one of my own is ahead of me, sleep 1 turn · always, step forward, not onto my own · always, sleep 1 turn |
| warden | always, sleep as long as I may |

They are offered as starting points once every entry they use is unlocked,
and each is tested against the doctrine scenarios `default-army` sets for
the stock program of the same name. They need not match the stock programs
tick for tick.

### 9. What ran is recorded in the machine

`run()` adds each executed word's source line to a set at the point it
charges the word, and returns it on `Result`. `Board._trace` stores it as
`ran`, a sorted list of line numbers, beside the rest of the trace. It is
recorded in every game, because a fight is one.

- *Why stored, not worked out on request:* a single run cannot be re-run
  from the record, and re-resolving a whole game to answer one click would
  be wrong the day the engine changes.
- *Cost:* a few dozen small integers for each unit that thought, against a
  turn record of about 24 KB.
- *A game recorded before this:* its traces have no `ran`. The replay shows
  the listing unmarked and says the game was recorded before lines were
  kept. Nothing refuses to open.
- *Determinism:* collecting lines is the only change inside `run()`. A test
  runs programs with collection on and off and compares everything else.

For a campaign fight the server turns `ran`, the halt line and the kept
rule-to-line map into one of five words for each rule - not reached, passed
over, tried and passed on, acted on, halted here - and serves them with the
trace. A rule whose acting line ran is *acted on* if no later rule's testing
line ran, and *tried and passed on* otherwise. The browser only draws them.
For a multiplayer game the browser marks the lines of the C listing that are
in `ran`.

### 10. Ladder content is package data in the doctrine format

A step is a data file shipped in the package: its name and lesson, budget,
types allowed, vocabulary unlocked, its opponent, and a reference army. An
opponent is written in the format the doctrine files already use, so there
is one format for every army the game supplies. The campaign adds an
in-process loader that turns such a file into service calls.

The ten doctrine files and their programs move from `matches/bots` into the
package, and `matches/arena.py` reads them from there, so there is one copy.

The starting ladder, to be tuned against the reference-army tests:

| Step | Types | Budget | Opponent | Lesson |
|---|---|---|---|---|
| 1 | 1 | 20 | a flag post with no attack and no controller, straight ahead | four numbers, walking, and waiting for energy |
| 2 | 2 | 45 | a Keep that strikes back hard, once | a second type, and a carrier that holds its square |
| 3 | 3 | 75 | a Keep in a corner behind Walls | the flag is always known; going round |
| 4 | 4 | 110 | hunters that come for your flag | a flag carrier that stays home |
| 5 | 5 | 160 | a rank of Pawns before Lines and a Keep | several units and their roles |
| 6 | 6 | 210 | an army whose strength is out of sight | the map, and scouting |
| 7 | 7 | 265 | raiders on the flanks | the radio |
| 8 | 8 | 320 | the whole stock army | everything together |

Step 8's opponent is the Flag Hunt doctrine; the other nine are the open
fights after the ladder, at the default budget with no limit on types.

The ladder as shipped, after tuning against the reference armies. Budgets
and type limits are as planned; the opponents are as follows, with what each
costs against the budget and what the reference army that wins it spends:

| Step | Opponent as shipped | Opponent | Reference |
|---|---|---|---|
| 1 | a Post (health 6, energy 1) straight ahead | 7 | 17: one Runner, forward |
| 2 | a Keep with attack 10 and energy for one blow, asleep until struck | 38 | 37: a Bearer that holds the flag, two Pikes one behind the other |
| 3 | a Keep in the corner behind three Walls | 54 | 67: Lances that step towards the flag |
| 4 | three Runners hunting the flag; a Keep at home | 87 | 100: a Bastion that sleeps with the flag |
| 5 | four Pawns that advance, three hunting Lines, a Keep | 139 | 160: Lances given roles by their number |
| 6 | a Keep walking its edge with the flag, two Heavies on guard, three hunting Lines | 167 | 165: Lances that fight an enemy within two squares first |
| 7 | four Runners down the flanks, two Lines up the middle, a Keep between two Heavies on guard | 226 | 249: a Bastion that tells the alarm when struck, Lances that go home on it |
| 8 | Flag Hunt: the stock army and its programs | 308 | 313: as step 7, nine Lances |

The step 1 Post has energy 1 rather than none, so that it is a unit and
can be struck. The step 2 Keep has attack 10, health 10 and energy 10 rather
than the stock 1, 10 and 5: its one blow destroys any unit, and having
struck it holds no energy for another until it has rested five turns. No
unit alone can win step 2: a sweep of lone designs at the step's budget -
attack 1 to 10, health 1 to 10, compute 1 or 2, the rest in energy, each
walking with and without waiting for energy - found none that wins, where
356 of them won against the Keep of attack 2 and energy 5 it replaced; a
lone unit of attack 10 at best destroys the Keep as it is destroyed, a
draw. Two units can: the first to walk in draws the blow and the second
strikes while the Keep is spent. Two units of one type can therefore still
win step 2; the step asks for a second unit behind the first, and a second
type only as the cheapest way to carry the flag.

Waiting for energy (`my energy is below` and `sleep`) is unlocked by step 1
and not step 2, as first planned. Play showed that a step 1 unit designed
with more health than the Runner - health 8, whose steps cost 2 - walks up
to the post too spent to strike and can never save up while its only rule
is to walk, so the step could end undecided for a reason the player had no
rule to answer. With the waiting rule such a unit wins step 1. Steps 5, 6
and 7 use the hunter program at the Line's own fare
(`hunter5.c`) and the guard and fugitive programs the doctrines already had.

Steps 2 and 3 are not won by the reference army that won the step before,
unchanged, so each asks for something new of it: step 1's Runners, two of
them as the formation proposes, draw step 2 with the Keep. Steps 4, 6, 7 and 8 are won by it: the stock army
fixed as step 8's opponent falls to any army good enough for step 7 with the
55 points step 8 adds, and steps 4, 6 and 7 are not yet tuned to the earlier
reference armies. Whether a later step should demand its lesson is for
play-testing, not a rule the ladder tests hold.

### 11. The served contract

A new route module under `/campaign`, authenticated by account and never by
game number:

- the campaign: progress, scores, what is unlocked;
- the army: read, add, change and remove a type; check a rule list against a
  type's statistics, answering each rule's price, the most a turn can cost,
  and the cap; a type's C and machine code, only when asked for;
- a step: its briefing; its formation, read and changed;
- fighting a step, which answers the outcome;
- a kept fight's record, **in the shape a game's record has** - the turn
  list, a turn, a type's listing - so one replay viewer reads both. A turn
  of a kept fight tells what every unit of both sides did - not only, as a
  multiplayer seat is told, what its own units took part in - but leaves
  out the opponent's `thought` events, which carry its controllers'
  decisions and signals. A type's listing is the player's own types only.

Refusals are `{'error': ...}` with the statuses the game routes use.

### 12. The browser

Two new modules, `campaign.js` (ladder, briefing, army, formation, fighting)
and `rules.js` (the rule editor and the marked program), with no dependency
and no build step.

- **The replay viewer takes its reader as an argument**, a small object that
  lists turns, reads a turn and reads a type's listing. The game screen
  passes one that calls the seat routes and the campaign passes one that
  calls the fight routes. This is the only change to `play.js` besides
  drawing the marked program.
- **The rule editor is forms.** A rule is two choosers and whatever number or
  signal they ask for, with buttons to move it up, move it down and remove
  it. That is keyboard-reachable without any further work and needs no drag.
- **The formation board** reuses `renderBoard` and its dragging.

## Risks / Trade-offs

- **The change is large** → the tasks are staged: the record of what ran
  lands first and is useful alone; then the rule generator; then the
  campaign with the first three steps; then the browser; then the rest of
  the ladder.
- **A full fight takes seconds on the YAML backend** → the browser says a
  fight is being fought while it waits, and then how it ended while its
  replay is read. Early steps are small and quick. Measured: step 8 with its
  reference army (26 units, won in 15 turns) takes 0.12-0.13 s on SQLite
  and 1.1-1.2 s on YAML, three fights each, in process on a 4-core container;
  a browser walk fights it and finds the notice on the screen at every look
  until the replay is shown.
- **Step 8 may be hard to win, since stock against stock is undecided** →
  that is the intent: the last step is won by out-designing the stock army.
  Its reference army proves it can be done with the rule vocabulary; if no
  reference can be found, the vocabulary is what is missing and is extended
  before the step ships.
- **The computed "most a turn can cost" could be wrong and mislead** → it is
  tested against measured runs: no run of any stock rule list or reference
  army may exceed it.
- **Two readers of the doctrine format** (the arena's command writer and the
  campaign's loader) could drift → a test builds each doctrine both ways and
  compares the types, units and flag that result.
- **Every game's record grows** → by lines only, stored as plain integers;
  measured during implementation and reported in the change.
- **A player's saved program names vocabulary by identifier** → entries are
  never renamed or given new meanings; a changed meaning is a new entry.

## Migration Plan

Nothing stored today changes shape. Existing games open and replay as they
do, with programs unmarked. Campaign data is created on first use under a
new directory, so removing the change removes the directory and nothing
else. The doctrine files move within the repository; `matches/arena.py` and
the documents that name their paths move with them.

## Open Questions

- The budgets and opponents in the starting ladder are first guesses. They
  are settled by finding a reference army for each step, and can change
  without changing any requirement.
