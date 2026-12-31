# Board Game Concept - Module Description

## Overview

A strategy game played in the setup. Players design their own unit types,
write the program each type's units run, deploy them and commit; the server
waits for every player to commit and then resolves the whole game to its
end, every unit thinking and acting for itself, once a turn, and every turn
written into a record the players and the observer replay.

`openspec/specs/` is the source of truth for what the game does.
`GAME_RULES.md` reads those specs and the code back as one set of rules, and
lists what is still unclear. `SPEC_COVERAGE.md` records where the code has
diverged from the specs and what was done about each. This file describes how
the code is arranged.

## Layout

```
src/board_game_concept/
    domain/     the rules of the game
    service/    what a caller may ask of a game, and when
    storage/    where a game is kept
    http/       the HTTP tier: `views.py` and the Flask app
    cli/        the three interactive roles
    campaign/   the campaign's content: the levels of Basics, the ladder's
                steps and the doctrines
```

Each package depends only on the ones below it. Nothing in `domain` knows that
games are stored anywhere or that anyone is watching; nothing in `service`
names a file; nothing below `cli` reads a line of input or prints.

The split exists so that the pieces can be replaced one at a time - a database
in place of the YAML files, an HTTP API alongside the terminal - without
touching the parts that do not care.

### domain - the rules

- **`square.py`** - `Empty`, what a square holds when nothing else does.
- **`player.py`** - `Player`, identified by an integer number, and holding the
  point budget they were registered with. A budget of `None` means the session
  is not entitled to know it - a player reads their own record and nobody
  else's.
- **`unit.py`** - `UnitType`, which is both a type and, once copied onto the
  board, a unit: name, symbol, attack, health, energy and compute, the
  program its units run, plus the direction and state constants. Holds
  movement, combat and contest resolution, the meter a unit pays its ticks
  through, the sleep that switches its controller off, the energy every
  standing unit gets back at the end of a turn (`REST_GAIN`), and `cost` - what deploying one unit of
  the design spends, compute included.
- **`preprocessor.py`** - the C preprocessor a program passes through
  first: comments removed, lines joined, `#define` and `#undef`, object-like
  and function-like macros with `##`, `#if` and its family with `defined`,
  `#error`, `__LINE__`, `#pragma` ignored, and `#include` of the headers the
  game itself holds (`unit.h`, read from the file beside this module, and
  `stdbool.h`) and never a file. Every token remembers the source line it
  came from and the macro that produced it, and the work it does is bounded.
- **`compiler.py`** - the compiler from a program's C - `int` and `bool`,
  structs, fixed arrays, pointers to cells, functions that never recurse,
  C's statements and operators with C's meaning - to the text of the
  machine's own language, which `program.Program` then compiles as it would
  any program. It refuses, naming the line in the language's own terms, what
  C would refuse, what the subset lacks (by name), and what the machine
  would fault on: an expression deeper than the data stack, calls nested
  deeper than the return stack, more memory than there is. `compile(source)`
  returns the source, the machine code, the line map, the `Program`, each
  line's ticks and each function's total; `cost_table()` is the table of
  what every operation and builtin costs, built by compiling an example line
  for each row, which `/_/program` serves and the documents are held to.
- **`program.py`** - the machine: `Program`, which compiles the machine's
  own text to threaded code, and the stack machine that runs it. A data stack
  and a return stack that last one run, a memory of 1024 cells that lasts
  the unit's life, definitions, constants and variables, sensors that push
  what they read of the army's map and the unit's own state, actuators that
  pop the unit's order, speak on the radio or send it to sleep, and faults
  that halt the controller where a word cannot do what it says. `TICKS` is
  the tariff - every word's cost, stated once, from which the compiler's
  cost table is derived - and `cap` the ticks a point of compute buys a
  turn. A program is given a line map, so that a listing prices the C a line
  at a time and a halt is traced to the source line; the machine's own text
  is what `show machine` shows. Nothing here reads anything but the snapshot
  it is handed, so a turn stays a pure function of the board. A run also
  keeps the source line of every word it charges, as `Result.ran`: where the
  run went, which decides nothing and which `run(..., record=False)` leaves
  out, the two being held to the same result by `tests/test_lines_run.py`.
- **`rule_program.py`** - the rule language of the campaign: a type's program
  as an ordered list of rules, each a condition and an action chosen from
  `VOCABULARY`, which is data - an entry's identifier, its words, the range
  of the number it takes, the step of the ladder that unlocks it and the C
  it becomes. `normalise` checks a list against the entries unlocked and
  refuses it in a sentence that names the rule; `generate` writes the C,
  one `if` a rule with the rule's words beside it and only the helper
  functions the rules use, and answers the lines each rule stands on;
  `price` reads the compiled program for what each rule's test and action
  can cost and the most a turn can cost, which it can state as a bound
  because no generated program holds a loop; `statuses` turns the lines a
  run went through into what the turn did with each rule - passed over,
  tried and passed on, acted on, not reached, halted here; `DOCTRINES` are
  the four stock doctrines written as rule lists. It is a pure function of
  its input and knows nothing of the campaign: a rule list is compiled by
  the compiler and run by the machine like any C, with no second
  interpreter. `RULE_LANGUAGE.md` is its guide for a player.
  `COMMAND` are the cards that give, follow and ask about orders. An order is a
  `say()` of a number that holds the squad and the order, so nothing beneath
  the rules knows of it. What such a rule becomes depends on who stands in the
  formation - which number each squad goes by, and who is to be reported to -
  and that is the `Field` a program is made for.
- **`army_map.py`** - `ArmyMap`, the board as one army knows it, shared by
  its units: the squares friendly units have stood on and the enemies they
  have fought where they fought them, each stamped with the turn. Filled by
  standing and fighting and by nothing else; what a program reads with
  `map()` and `nearest_friend()`, `nearest_enemy()` and `nearest_unknown()`.
- **`army.py`** - what a new game and a newly registered player start with:
  the default board, the catalogue of eight types each with a program that
  fits its compute - the hunter, the vanguard, the explorer and the warden -
  and the sixteen-unit stock array, described by depth from the player's own
  edge: a front rank whose programs all leave it, and a back rank that
  follows, with the Walls beside the Keeps.
- **`sprites.py`** - the names of the sprites a type may be drawn with, the
  rule for a type that names none, and a unit's number among its type's.
  Decoration only: nothing that resolves a turn reads it. The pictures are in
  `http/static/sprites.js`, and a test holds the two lists to one another.
- **`placement.py`** - where a player may deploy during setup: the two
  halves of a two-player board, the neutral row of an odd one, and the whole
  board for any other count.
- **`budget.py`** - what a player has spent of their points, what they have
  left, and whether they can afford a type. Spend is summed off the board
  rather than counted, so no total can drift out of step with the army; there
  are no refunds for a destroyed unit. Both places a unit can reach the board
  - the client's `add unit` and the turn's resolution - ask this one module,
  so the refusal and the rejection cannot come to disagree.
- **`board.py`** - `Board`, the grid and the units on it. Placement, lookup,
  visibility bookkeeping, `settle`, which applies the deployments of a setup
  and nothing else, and `commit`, which resolves a turn: the radio is
  delivered, every controller thinks and gives its unit's order, every unit
  moves, combat is resolved in every contested square, the maps are brought
  up to date and the turn is recorded. It also answers who carries each
  player's flag and whose has fallen, read off the board rather than from a
  list that could disagree with it.
- **`events.py`** - what happened while a turn was resolved. `Board.commit`
  returns these in order; whoever called it decides whether to show them.
  `flag_fallen` is the one that ends somebody's game; `thought` is what a
  controller did, and is its owner's.

The engine performs no I/O. It does not print, does not write YAML, and does
not know how it is drawn.

### service - the use cases

- **`commands.py`** - one node per thing a caller can ask for. Parsing produces
  these and the service layer acts on them, so both are named for the same
  thing. They carry their children, ready for a grammar that nests.
- **`games.py`** - one function per command: sizing the board, registering
  players, loading configuration, defining types, setting a type's program,
  deploying units, designating the flag. Each carries the command out or
  refuses it by raising. The rules about *when* - only before the setup is
  committed, only your own types - are stated here, once. `perform` is the one way a caller changes
  a game: it carries the command out and writes it into the session's draft, so
  a caller cannot carry one out without recording it. A refused command is not
  recorded.
- **`game.py`** - `Game`, a game as one session sees it: the board, the
  players, what this player can see, what was refused last turn. Knows how to
  read a game through a repository, and to put back what this session had done
  and not committed - its own draft and never another's, replayed through the
  same rules that first accepted it.
- **`turn.py`** - publishing a setup, the commit barrier, and the resolution
  that follows the last commit: the game is played to its end in one sitting,
  turn after turn, until a flag falls and one player is left, the board
  repeats a state it has been in before, or the turn cap is reached. The
  barrier lives here because "every player has committed" is a rule about
  the game, not a fact about files.
- **`replay.py`** - reading the record back: one turn as a seat may see it
  (the board after it, drawn whole or as one army knew it, what it did, what
  it would not do for the player, and the player's own traces) and a type's
  program listed with the ticks each line costs. `seat_view` is a turn as one
  army knew it and nothing else, and `enemies_met` all that contact disclosed
  over a whole game: they are what a hardcore save is shown. Entitlement is decided here
  and nowhere else.
- **`turn_feed.py`** - what each seat is told the turn did. The engine's
  events, turned into records and filtered per seat: a seat reads anything one
  of its own units did or had done to it, and other people's units only where
  it could see every unit involved. The filtering happens at resolution
  because a sighting lasts one turn, so there is nothing left later to decide
  it with. It also puts the square of a contest onto the attacks thrown inside
  it, which is what lets a board draw where a fight was.
- **`orders.py`** - what a kept fight says of orders: what each unit of the
  player's was told, by whom and since when, worked out from the messages the
  record holds, and what a unit ordered and reported on a turn, in words.
- **`registry.py`** - which games exist and what state each is in - setting
  up, decided, undecided - derived by reading the games tree.
- **`campaign.py`** - the campaign: one account's army of rule-programmed
  types, a formation of it for each step of the ladder, and what has been
  won. It has five chapters, each level a `Challenge` with its `chapter`
  and its `number` there: `basics()`, fought with types the level gives;
  `ladder()`, the steps, which are the levels of Workshop; and `doctrines()`,
  the first half of Freeplay in its order; `command_levels()`, those of
  Command; `harder_levels()`, the second half of Freeplay; and
  `hacker_levels()`, the steps again in C. `_types_for` is the one place that says
  whether a challenge is fought with given types, with the army or, on a level
  of Hacker, with types of its own, so that two of the same name do not meet.
  Those are kept under `hacker`, begun from the level before's by `_begun` when
  a level is first opened, with each program's text as it was typed; `trial` fights a
  formation of a level and keeps nothing, for `matches/basics.py`. `duel`
  fights two armies against each other, one in each seat at one budget, and
  keeps nothing either, for `matches/depth.py`: an army is written as a
  level's reference is, in cards or with the text of a program in C, and
  `army_setup` makes of it what a seat fields. The answer is the seat that
  won, or none, and the turn. `pairing` is two such fights, each army once in
  either seat, and `pairing_won` the rule for who won it: an army that won
  both, or one where the other had no winner. `refusal` says why an army
  could not be fielded, by fielding it alone and committing it, so that the
  words are the game's own; a program that cannot fit its type's compute is
  refused besides, which the game would run and stop half way. None of the
  three reads or writes the campaign's document. `Campaign` reads and changes the account's document through a
  `CampaignStore`, holding it for the whole of each change. The army is held
  to what any type is held to by building the type, as `define_type` does,
  and to what the campaign sets: one more type for each step won, and only
  the vocabulary unlocked. A step not yet arranged is given a proposed
  formation - the step before's, then the newest type on the free squares of
  the default array's two ranks while the budget pays. `fight` refuses a
  step not open and a formation over its step's budget or types or with no
  flag carrier; otherwise it makes a two-seat game on the default board,
  marked as a campaign fight, fields the opponent in seat 1 and the
  formation in seat 2 with the calls a player's commands make, commits both
  and resolves it with `resolveWhenReady` - there is no second resolver, and
  a test commits the same two setups to a multiplayer game and compares
  every turn. It then scores a win by points, turns and ticks, says which of
  the step's three targets it met - a step's stars are worked out from its
  bests and kept nowhere - and how far the fight is worth showing, opens the
  next step on a first win, and keeps two fights whole for a step - the
  first win and the latest - each with the rule lists it was fought with
  and the lines each rule stood on, deleting any other. `doctrine_setup`
  reads a doctrine as plain data for a seat, beginning from the catalogue
  and the default array where the doctrine is written as changes to the
  stock army, and `field` fields it; `kept_turn` serves a turn of a kept
  fight as `replay.turn_view` shows a resolved game to the seat that played
  it, with the five rule statuses on each of the player's traces.
- **`identity.py`** - who a session is: the administrator, a player, or the
  observer, and what each is entitled to. The reserved numbers live here rather
  than in the domain because the engine resolves turns for players and has
  never heard of an administrator; what a *player's* number may be is `Player`'s
  and is taken from it.
- **`errors.py`** - what goes wrong, raised rather than printed, so a caller
  that is not a terminal can decide what to do about it.

### storage - where a game is kept

- **`repository.py`** - `GameRepository`, the operations a game's storage has
  to offer. Reads and writes, no rules; takes documents rather than text. The
  bus is not on it any more - a backend that does not know how to rendezvous
  is fine, and `Game` fits it with the notifier that does.
- **`yaml_repository.py`** - one of the two implementations of the port. The
  layout `game-persistence` describes: shared data under `data`, per-player
  files under `players`, one directory per game number. The only module that
  knows any of those names, and the only one that composes today's hand-
  crafted YAML text - the emitter turning a document into those bytes lives
  here.
- **`sqlite_repository.py`** - the other implementation. One SQLite database
  per game, at `games/_<gameno>/game.sqlite3`, with the schema in
  `schema.sql`. `held()` is a transaction (`BEGIN IMMEDIATE` for a writer,
  `BEGIN DEFERRED` for a reader, WAL on); `read_view` runs a visibility
  join against `sightings` rather than reading a materialised file; every
  turn's events are recorded to `turn_events` and each seat's share of them to
  `player_events`; `known_types` holds the designs each seat has met, which
  outlive the sighting that taught them - `show events` and `show designs`
  read those, at a command line and in a browser alike. The schema is
  re-applied whenever a table it describes is missing, so a game made by an
  older build gains the tables added since. SQLite is the default backend.
- **`schema.sql`** - the DDL loaded when a SQLite backend finds a table it
  describes missing. Each table maps nearly one-to-one to what a YAML file
  held; `sightings`, `turn_events`, `player_events` and `known_types` are the
  four the schema adds. Every statement is `IF NOT EXISTS`, which is what makes
  re-applying it to an existing game safe.
- **`serialise.py`** - the plain-data documents storage takes: `units_document`
  for the units file shape, `serialise_draft` and `restore_draft` for the
  commands a session has not committed yet.
- **`campaign_store.py`** - `CampaignStore`, where campaigns are kept: up to
  three for each account, its saves. An index, `saves.yaml` or
  `saves.sqlite3`, says which id each save's number holds, which is played and
  the next id, and which are `hardcore`; an id is never used again, and clearing is the one write that
  stops the index naming it, after which `sweep` deletes what is not named.
  `at(id)` is the store of one save: id 1 is where an account's one campaign
  was before there were saves, and is all an account with no index has, and
  any other is in `saves/<id>/` beneath it, laid out alike. Each is one
  document, read and written whole, as `campaign.yaml` or
  `campaign.sqlite3` inside `<base>/campaigns/<account>/`, replaced by a
  rename or in a transaction. `held(account)` is an advisory lock on that
  directory, taken around a read and the write that follows from it. The
  fights a campaign keeps are ordinary games in an ordinary repository
  under `<base>/campaigns/<account>/games/`, which the registry, listing
  `<base>/games`, never sees.
- **`deployment.py`** - where a deployment keeps its things and on which
  backend: `default_base_path` (`BOARD_GAME_HOME`), `default_backend`
  (`BOARD_GAME_BACKEND`) and `make_repository`. The roles and the server both
  ask, so it is below both; `cli/session.py` names them too.
- **`lock.py`** - holding a game while it is read or written on the YAML
  backend. An advisory lock on a file in the game's root: a caller holding
  it for writing excludes every other holder, and readers may hold it
  together. Where the platform has no such lock this does nothing and says
  so. The SQLite backend uses a transaction for the same job.
- **`notify.py`** - the `Notifier` interface a `Game` waits through, with
  `NullNotifier` as its one implementation. Local waits poll at
  `POLL_INTERVAL` (0.2s); the outer loops in `service/turn.py` re-check
  the condition on every return. HTTP-side waiting is long-poll served
  by `http/app.py` and never goes through this interface. The ABC stays
  as the seam a future push notifier (SSE, WebSocket, Redis pub/sub)
  hangs off.

### http - the HTTP tier

- **`views.py`** - one function per `show` subject, each returning plain data.
  Also what the HTTP tier hands over the wire, so the two are the same JSON
  and cannot come to disagree. `cli/views.py` is a re-export shim for callers
  the seam has not yet stopped naming directly.
- **`app.py`** - `create_app(base_path, backend)` returns a Flask app that
  serves both halves of the seam. Reads:
  `/games/<gameno>/players/<n>/state`,
  `/games/<gameno>/players/<n>/views/<subject>`,
  `/games/<gameno>/players`; each opens a fresh `Game`, calls `load()`,
  and returns the JSON. The record: `.../players/<n>/turns` lists the
  turns, `.../turns/<t>` is one of them as `replay.turn_view` draws it for
  that seat (`?known=1` for the board as the seat's army knew it, `&seat=`
  for a session that sees everything to say whose), and
  `.../programs/<type>` lists a program, with the machine code it compiled
  to in a `machine` field for whoever asks. `GET /_/program` is the cost
  table and `POST /_/program/check` compiles a program before it is set,
  answering each line's ticks, each function's total, the straight run and
  the machine code, or the refusal with its line; the browser's editor draws
  nothing but that answer, so it cannot disagree with the server. Writes: `POST /games/<gameno>/players/<n>/commands` takes the
  record `commands.as_record` produces, decodes with `from_record`, holds
  the game for writing, and runs `games.perform`. An `add_type` record may
  carry a `sprite`, one of the names in `domain/sprites.py`, as in
  `{"kind": "add_type", "name": "Raider", "symbol": "R", "attack": 4,
  "health": 3, "energy": 12, "compute": 4, "sprite": "squid"}`; one that
  carries none is given one, and one that names another is refused. The
  `types`, `designs`, `units` and `pending` views and a turn's units give the
  `sprite` beside the `symbol`, and those that list units give each one's
  `number` among its type's, counted from 1 - null for an enemy's until the
  game is resolved. Commit: `POST
  /games/<gameno>/players/<n>/commit` publishes and, when the barrier is
  met, resolves the whole game inline - 200 with `resolved: true` when the
  request itself resolved it, 202 with `waiting_on: [n, ...]` when it left
  the barrier open. Long-poll: `GET /wait/turn` and `GET /wait/commit`
  hold the request up to `WAIT_BUDGET` seconds, either the condition is
  met and the server answers, or the budget runs out and the client's loop
  asks again.
- **`bgcapiserver.py`** - the console-script entry point that runs the
  Flask dev server. `--host`, `--port`, `--base-path`, `--backend`; local by
  default, and a real deployment binds where its operator wants. Its banner
  says where the server can be reached: bound to `0.0.0.0` it finds the
  machine's network address rather than printing the wildcard, and draws
  that address as a QR code on the terminal (via `segno`) so a phone across
  the room scans the host's screen instead of typing an IP. Loopback gets
  no code, since nothing else could reach it.

- **`embedded.py`** - the same app served from inside another program, for one
  player: `start(home)` serves on `127.0.0.1:45679` from a thread and returns
  the address, a token for the one local account, made the first time, and a
  key. Loopback keeps out the network but not a phone's other apps, and the
  contract answers some requests with no account - the page, registering,
  signing in - so every request without the key, in the `bgc_app` cookie, is
  an empty 403 before the app sees it. The key is new with each server and
  kept in memory only. The `admin` and `observer` accounts are given
  passwords nobody knows. `MULTIPLAYER` is false, which `create_app` has
  `GET /accounts/current` tell the page, and the page then has no way to the
  lobby or a game: making it true is all it takes to offer them in the app
  again. `one_player` is said the same way, and has the page show no name and no
  way to sign out. What the Android app under
  `android/` runs; it imports nothing from `cli/`, so neither `requests` nor
  `segno` has to be there.

### cli - the three roles

- **`grammar.py`** - the language all three roles share, described once.
- **`parser.py`** - a recursive descent parser over it. Answers questions about
  shape - how many arguments, which are numbers, which words are directions -
  and never about the game.
- **`roles.py`** - which part of the grammar each role may use. The observer is
  read-only because it is not given the commands that write.
- **`help.py`** - generated from the grammar and the role's table, so it lists
  what the role will actually accept.
- **`render.py`** - the board as a grid of squares between rules, a
  program's listing, and a turn of the record.
- **`show.py`** - answering `show`, and `Replay`, which keeps the turn a
  session is looking at so that `next` and `prev` know where they are.
- **`session.py`** - what all three sessions share: turning a line into a
  command, reporting a refusal, and failing when the game cannot be read.
- **`backend.py`** - the seam between a role and the game it drives. Every
  role holds a `Session` and talks to it, rather than reaching into a `Game`;
  `LocalSession` is the in-process implementation (the in-process `Game`,
  `service.games` and turn functions the roles used to call directly),
  `HttpSession` speaks HTTP against `bgcapiserver`. Every method the
  seam names is served: read, perform, commit, wait, who is being waited
  for, and the record - the turn numbers, one turn, a program.
- **`bgcserver.py`**, **`bgcclient.py`**, **`bgcobserver.py`** - the roles
  themselves, reduced to what is genuinely theirs. Each file is named for the
  command it is installed as, so a role has one name and not two. All three
  honour `--server URL` (or `BOARD_GAME_SERVER`) and construct an
  `HttpSession` against `bgcapiserver` when set; without it they open the
  game directory themselves and run the local flow. `bgcserver` sets the
  board, registers the players, commits and waits for the players' setups;
  `bgcserver --replay` opens a resolved game at the prompt to read its
  record. `bgcclient` sets a seat up, commits, waits for the rest and then
  shows the outcome and the record; `bgcobserver` opens a resolved game at
  its final turn.

## The three roles

| | Who | Does |
|---|---|---|
| `bgcserver` | 0, the administrator | sets the board size, registers players, commits, and reads the record back with `--replay` |
| `bgcclient` | one player, 1 to 999 | defines types, writes their programs, deploys units, designates the flag, commits, and replays the record |
| `bgcobserver` | 1000, the observer | watches the whole board and replays the record |

The three numbers are three identities, and `service/identity.py` is where they
are named. The administrator and the observer are both entitled to the whole
game and only one of them may change it, which is a distinction nothing below
the command line could make while they shared a number.

Installing the package puts those three on the path and nothing else. Each names
itself in its prompt and its usage from a `PROGRAM` constant rather than from
`argv[0]`, so a role is called the same thing however it was started.

`src/board_game_concept/test_suite.py` runs a standalone harness covering the
same ground as `tests/test_basic.py`. It has no command of its own - it is
developer tooling, so it is run as `python -m board_game_concept.test_suite`.

## How a game goes

1. The administrator sizes the board and registers the players, then commits.
   That commit ends the administrator's setup.
2. Each player defines their unit types, gives each type with compute the
   program its units run, deploys their units, designates the flag carrier,
   and commits once. A program is checked as it is set and refused with the
   line that is wrong; the setup is refused without a carrier.
3. The last commit resolves the game. Turn after turn, until it ends: the
   radio delivers what was said last turn; every awake controller runs its
   type's program against what its army knows, paying its ticks in energy
   through a meter sized by its compute and halting at the per-turn cap;
   every move is worked out against the board as the turn began and applied
   at once; combat is resolved in every contested square; each army's map
   learns where its units stood and what they fought; and the turn is
   written into the record - the board after it, the events, each army's
   map and each controller's trace. A trace says what the controller came
   to - its ticks, its order, what it said, where it halted - and, as `ran`,
   which lines of its program it went through: a sorted list of line
   numbers, kept once a unit in the trace and not repeated in the turn's
   events. They are what a replay marks a listing with. Two stock armies
   play 74 turns; with the lines kept that game is 2,702,536 bytes on the
   SQLite backend against 2,686,056 without them, and 2,047,032 against
   2,009,568 on the YAML backend - under two per cent either way. A game
   recorded before the lines were kept has traces with no `ran`, and is
   read as it always was.
4. Anything a turn will not do - an order a controller gave that its unit
   could not pay for or that would leave the board, a contest that decided
   nothing - is in the record against the unit that gave it, rather than
   taking the turn down.
5. The game ends when a flag falls and one player is left standing, which
   decides it; or when the board repeats a state it has been in before,
   nothing has happened for fifty turns, or the turn cap is reached, which
   leaves it undecided. The outcome is
   published and every role shows it and the record.

## Storage

Games live under `games/_<gameno>/`, split into `data` for what is shared and
`players` for what is per-player. The filesystem is also the transport between
the processes: a player publishes a setup by writing a file, and the server
publishes the record the same way, one entry per turn.

Where that root is, is given to the repository rather than read from the
process working directory.

A game is held while it is used: a turn being resolved and a commit being
published hold it for writing, and reading it holds it for reading. Waiting
never holds it - a barrier waits for as long as a player takes to decide, and a
game held across that would be stopped rather than protected. Every write
replaces its file rather than emptying and refilling it, so a reader sees the
old contents or the new ones and a crash leaves the old ones.

What a session has done and not committed is kept too, as the commands that did
it, stamped with the turn they belong to. A draft is private to the session
that made it and is discarded when that session commits, its work having become
the published setup. Committing is recorded against a player, and is spent when
the game is resolved.

A game may carry one mark, `campaign`, set when a fight of a campaign is
made: `is_campaign()` and `mark_campaign()` on the repository. A marked
game's seats are given no catalogue by `add_player` and no default array by
`Game.load()`; nothing else about it differs. The YAML backend keeps it in
`data/marks.yaml`; the SQLite backend in a `marks` table it makes when a
game is first marked and not in `schema.sql`, because a table added there is
one every older database lacks until it is next written.

### campaign - what the campaign is made of

Content and no rules: `basics/<n>.yaml`, one file a level of Basics - the
stock type it adds, its opponent, the units it opens with and those that win
it; `steps/<n>.yaml`, one file a step; and
`doctrines/*.yaml` with the programs their types run under
`doctrines/programs/`, all of it package data. A doctrine is what a seat
fields - types, units by column and depth from the seat's own edge, the flag
carrier - and a step adds its lesson, budget, number of types, the
vocabulary it unlocks, its opponent and a reference army that wins it.
`matches/arena.py` plays one doctrine against another and names a shipped
one by its file's name.

## Testing

```
pytest
```

- `tests/test_basic.py`, `test_combat_stalemate.py`,
  `test_duplicate_seen_units.py`, `test_turn_events.py` - the engine.
- `tests/test_preprocessor.py`, `test_c_compiler.py` - the language: every
  directive and macro, what the compiler accepts and what it refuses naming
  the line, how each line and function is priced, the cost table, that a C
  compiler agrees about every accepted program, and the machine code shown.
- `tests/test_campaign_saves.py` - an account's three saves on both backends:
  kept apart, listed, changed between, cleared and interrupted while clearing,
  damaged, meant by a request that names another, and an account played by the
  version before there were any.
- `tests/test_campaign_hardcore.py` - a hardcore save: begun, cleared and never
  changed, and every answer about every level read for what the player's army
  did not learn.
- `tests/test_campaign_store.py`, `test_campaign_service.py` - the campaign
  beneath HTTP: the store on both backends, the mark a fight's game carries,
  the army and every refusal it gives beside the one a multiplayer seat
  gives, formations and their proposal, a hand-written step loaded, fights
  refused and fought, a fight compared turn for turn with a multiplayer
  game of the same setups, what a win opens and scores, the two fights kept
  for a step, a kept turn as a seat is shown one, and every shipped step
  won by its reference army on each backend.
- `tests/test_campaign_basics.py` - the first chapter: its files and every
  refusal of a bad one, the given types held to the catalogue and their cards
  to its programs, what may be done with an exact set and a roster, each
  level fought as it opens and as it is won, and how hard each is, measured
  again with `matches/basics.py`.
- `tests/test_command_cards.py`, `test_command_levels.py`,
  `test_campaign_command.py` - the cards of Command, each on a board; its levels
  and the harder half of Freeplay, each won by its shipped army and not by a
  charge, by the cards of Workshop or by Workshop's own armies, over a spread of
  formations with `tests/command_check.py`; and the chapter in a campaign: what
  opens and unlocks what, the pair ready made, prices for a formation, a squad
  renamed, and the orders a kept fight shows.
- `tests/test_campaign_hacker.py` - the chapter in C: each level its step's in
  all but ticks, won by its shipped solution and by its step's cards brought in,
  what opens what, the types a level keeps, a text kept as typed, and a program
  that does not compile not fought.
- `tests/test_depth_meter.py` - the depth meter, `matches/depth.py`: two
  armies fought by the game and by nothing else, an army the game refuses
  fought by nobody, a pairing as two fights; the league and its figures
  worked by hand and then read on made-up games whose depth is known, in
  `tests/made_up_games.py`; a thousand fresh armies and a thousand changes
  of one, each accepted by the game; the bench of plain armies kept under
  `matches/bench/`, a run bred against it and begun from fresh armies
  alone, and the bench and the doctrines held back in the round robin with
  the Bench figure counted from them; the judging of the four ways of
  breeding against the bench, `matches/RESULTS-BENCH.md`, held to the
  folders of the eight readings it is of; the write-up of the two readings
  kept, `matches/RESULTS-DEPTH.md`, held to their folders, to today's
  rules and to today's bench; a small reading of the game from the command
  line, the same from the same seeds and bench on any number of workers;
  and the folder it leaves.
  `pytest -m slow tests/test_depth_meter.py` plays a pairing of bred armies
  through the real roles.
- `tests/test_rule_program.py`, `test_rule_language_guide.py` - the rule
  language: the vocabulary as the published table, every refusal, the C a
  list becomes and that both compilers take it, what each condition and
  action does on a board, the price held against measured turns of a whole
  game, the stock doctrines as rule lists against the scenarios of the
  programs they are named for, and the guide held to the module row for
  row.
- `tests/test_program_parser.py`, `test_program_executor.py` - the machine
  beneath it: what compiles and what is refused, what each word does and
  costs, the faults, the meter, the cap, sleep and the radio.
- `tests/test_army_map.py` - what an army learns by standing and fighting,
  and nothing else.
- `tests/test_default_army.py` - the catalogue's programs fit their types'
  caps on every turn; `test_full_game.py` plays the stock armies to an end.
- `tests/test_turn_reporting.py`, `test_commit_record.py` - the record:
  what each seat is told, and that every turn is written.
- `tests/test_parser.py` - the grammar, with no game behind it.
- `tests/test_repository.py` - the storage seam.
- `tests/test_turn_notification.py` - waking rather than polling.
- `tests/test_cli_server_surface.py`, `test_cli_client_surface.py`,
  `test_cli_observer_surface.py` - one test per scenario in the three CLI
  capabilities, driving each role as a subprocess. These are what any change to
  the command surface is checked against.
- `tests/test_server_client_integration.py` - two roles against one game.

## Dependencies

Python 3.10 or later and PyYAML. Nothing else.

## Accounts

Who is asking, as opposed to what they are entitled to. The player numbers and
what each may do are unchanged; these modules decide which numbers an account
may act as, over HTTP.

  * `domain/account.py` - what an account is: its three kinds, the reserved
    names, and the rules a username and a password must satisfy. Hashes
    nothing and stores nothing.
  * `service/accounts.py` - one function per use case (register, authenticate,
    change and reset a password, mint and end a token, claim and release a
    seat), and `may_act_as`, which is the one rule about which numbers an
    account may be. `service/identity.py` still answers what a *number* is
    entitled to and is untouched.
  * `storage/account_store.py` - the port, in the shape of
    `storage/repository.py`, and `make_account_store`, which is the only way
    one is built.
  * `storage/sqlite_account_store.py`, `storage/accounts.sql` - the SQLite
    implementation, one file at `accounts.sqlite3`.
  * `storage/yaml_account_store.py` - the YAML implementation, three files
    under `accounts/`, created private to the user running the server because
    they carry password hashes.
  * `http/auth.py` - the guard in front of every route that names a number,
    and where a token is read from.
  * `http/sessions.py` - registering, signing in and out, passwords, tokens.
  * `http/seats.py` - which seats a game holds, and taking or giving up one.

The store is one per server, beside the `games/` tree rather than inside any
game — the only state in this project that is not scoped to one game, because
a person outlives every game they play in. Which backend keeps it is the
backend the games use: one choice drives both, and a deployment is never a
SQLite store beside YAML games. It is opened per request, for the same reason
a game repository is: a SQLite connection belongs to the thread that opened
it.

## The web interface

  * `service/registry.py` - which games exist and what state each is in,
    derived by reading the games tree rather than kept in a record, so it
    cannot drift out of step with what is on disk. Also making a game.
  * `http/registry.py` - `GET /games` and `POST /games`, the two things a
    lobby needs that the per-game API could not answer.
  * `http/campaign_routes.py` - the campaign served under `/campaign`, for the
    account the token proves and never by a game number; nothing is decided
    there, each route asks `service/campaign.py`. The campaign:
    `GET /campaign`. The saves, one of which every other route is about:
    `GET /campaign/saves`, `POST /campaign/saves/<number>/play` and
    `DELETE /campaign/saves/<number>`; `?save=` on any route is the id of the
    one that is meant. The army: `GET /campaign/army`, `POST /campaign/army`,
    `PUT /campaign/army/<name>`, `DELETE /campaign/army/<name>`,
    `POST /campaign/army/<name>/everywhere`; a type's C
    and machine code, each only on its own route,
    `GET /campaign/army/<name>/c` and `GET /campaign/army/<name>/machine`;
    what may be chosen, `GET /campaign/vocabulary`; and a rule list priced
    before it is kept, `POST /campaign/rules/check`. A step: its briefing,
    `GET /campaign/steps/<key>`; the types it offers ready made,
    `POST /campaign/steps/<key>/ready`; the types of a level of Hacker,
    `GET /campaign/steps/<key>/types`, `POST /campaign/steps/<key>/types`,
    `POST /campaign/steps/<key>/types/from/<name>`,
    `PUT /campaign/steps/<key>/types/<name>` and
    `DELETE /campaign/steps/<key>/types/<name>`; its formation,
    `GET /campaign/steps/<key>/formation`,
    `PUT /campaign/steps/<key>/formation`,
    `DELETE /campaign/steps/<key>/formation`,
    `POST /campaign/steps/<key>/formation/units`,
    `PUT /campaign/steps/<key>/formation/units/<unit>`,
    `DELETE /campaign/steps/<key>/formation/units/<unit>` and
    `PUT /campaign/steps/<key>/formation/flag`; and fighting it,
    `POST /campaign/steps/<key>/fight`, answered when the fight is over. A
    kept fight, in the shape a game's record has so one replay viewer reads
    both: `GET /campaign/steps/<key>/fights/<which>`,
    `GET /campaign/steps/<key>/fights/<which>/turns`,
    `GET /campaign/steps/<key>/fights/<which>/turns/<turn>` and
    `GET /campaign/steps/<key>/fights/<which>/programs/<type_name>`.
    `tests/test_campaign_http.py` holds this list and the README's to the
    routes the module registers.
  * `http/static/` - the interface, as plain files with no build step:
    `index.html` (one page), `app.js` (one state object, one `render`, and
    the routing), `api.js` (every call the page makes, in one file),
    `turns.js` (reading a record's turns and showing them in the order asked
    for: a replay that is driven, and a showing that plays once),
    `beat.js` (when they are shown: a steady 120 beats to the minute, counted
    from one origin), `board.js` (the SVG board, and the slide of its units
    from one turn into the next),
    `voices.js` (the pulses, triangles and noise every sound is made of -
    `smooth` is the triangle for what is held long - and the way out with its
    limiter), `sounds.js` (each sound as rows of notes,
    and which of them a turn has), `sound.js` (whether there may be sound, how
    loud, and when it is heard), `sound-control.js` (the volume
    controls, `M`, and hearing what is pressed), `settings.js` (the gear, and
    the dialog it opens over any screen), `covered.js` (whether that is open,
    for what has to wait for it), `saves.js` (choosing a save, and the question
    before one is cleared), `music.js` (what the music plays
    on each step, a plain function; the tempo is `TEMPO` in `beat.js`, which
    moves the music and the turns together), `works.js` (the notes
    of the sixty-four works, written out a bar to a line, and nothing else),
    `themes.js` (those works as themes, which of them each level has, and the
    shuffle of them all),
    `soundtrack.js` (which theme is being played and since when, and the clock
    the turns follow), `sprites.js` (every picture, as rows of
    characters: the sprites, digits, icons, marks and heading letters),
    `blocks.js` (a number as countable blocks, for the board and the lists),
    `lobby.js`, `armoury.js` (designing types
    and writing their programs: the listing the server's check prices line
    by line, with the cost table and the machine code folded beneath it),
    `play.js`
    (the replay: stepping and playing through the record, the known board,
    the traces, and the chosen unit's program with the lines it ran that
    turn marked; it is handed a reader - an object that lists the turns,
    reads one and reads a type's listing - and knows nothing else of where
    a record is kept), `campaign.js` (where a player arrives, the campaign's
    map, and giving the keyboard back after a redraw), `level.js` (a level's
    one screen: its board, the queue that keeps every change in order, the
    fight and how it ended, and studying it), `explain.js` (an attack explained
    in bubbles over the board, from the account the server gives of it), `program-editor.js` (where C is
    written, in the armoury and on a level of Hacker), `workshop.js` (what stands
    beside the board: a type's sprite, statistics and cards, or a unit being
    studied), `rules.js` (rules as cards of icons, and the meter of what they
    cost), `style.css`.

The interface reaches the game only through the contract every other client
uses. That is the cheapest test that the contract is complete: anything the
page cannot do is a gap in the API rather than a reason for a private route,
and `tests/test_web_flow.py` drives exactly the calls `api.js` makes.

## Built, at last

The unit programming the concept is named for is built: `domain/compiler.py`
turns a program's C into the machine `domain/program.py` runs,
`domain/army_map.py` is what it reads, `service/replay.py` how what it did is
read back, and the `unit-program`, `program-language` and
`program-preprocessor` capabilities under `openspec/specs/` what all of them
are held to. Nothing documented is absent;
`SPEC_COVERAGE.md` records where each requirement is held.
