# Spec Coverage

This project uses [OpenSpec](https://github.com/Fission-AI/OpenSpec) for
spec-driven development. The specifications under `openspec/specs/` are the
source of truth for intended behaviour.

## Capabilities

| Capability | Covers |
|---|---|
| `unit-sprites` | The fixed set of sprites, which one a type has, and a sprite never affecting play |
| `unit-types` | Unit type definition, the four statistics and their ranges, compute as the controller's size, energy against health, walls and scouts, state and direction constants |
| `board-model` | Board creation, unit placement, name uniqueness, lookup, rendering |
| `unit-movement` | A controller's `MOVE`, simultaneous resolution, head-on collisions, edge handling, the energy a move costs |
| `combat-resolution` | Contested squares, one simultaneous strike a turn, damage, destruction is final |
| `turn-commit` | The phases of a turn, the think phase, determinism, the one commit each seat makes, the resolution to the game's end that follows the last of them, and the record of every turn |
| `visibility` | Own units always visible, enemies revealed by contact, the army's map of where it has been and what it met, programs never disclosed, per-player views as the only board a client is given, an account of a turn bounded by whose units were in it, and the whole board in the replay once the game is resolved |
| `game-persistence` | On-disk game layout, a setup as transport, the record of every turn, and the refusal of a game set up before controllers |
| `player-client` | The `bgcclient` command surface: setting a type's program, the one commit, and watching the replay |
| `game-server` | The `bgcserver` command surface, the wait for the players' setups, and reading the record with `--replay` |
| `game-observer` | The `bgcobserver` read-only command surface, and replaying a resolved game |
| `game-outcome` | Player elimination, victory, draw, how a decided game stops, the undecided stops on a repeated state and at the turn cap, turn numbering |
| `cli-completion` | What completes at each point in a session, where the candidates come from, and the shell completion for launching a role |
| `point-budget` | What a player's point budget is and when it is fixed, what a type costs, how spend is derived from the board, and when a deployment is refused |
| `settings-screen` | The one place a player changes how the game behaves for them: how it is reached and closed, and what becomes of the screen beneath |
| `campaign-command` | The chapter whose levels need one unit to direct others: what each brings, what it must demand, its stars, the harder half of Freeplay, and the orders a fight shows |
| `command-cards` | The cards that give, carry, obey and ask about orders, what each means, and what becomes of a card whose squad is not there |
| `campaign-hardcore` | A save in which only what the player's units see is shown, before a fight, during it and in its replay |
| `campaign-saves` | An account's three separate campaigns, choosing one when the game opens, leaving it for another, and clearing one |
| `flag-carrier` | Which unit carries a player's flag, when it is fixed, what a flag shows everybody, and what its destruction does to its owner and their army |
| `player-numbering` | Which numbers a player may have, and which are reserved for the administrator and the observer |
| `identity-and-accounts` | Who is calling: accounts, passwords, sessions, which seats an account may act as, and that a seat is the same seat whoever holds it |
| `game-registry` | Which games exist, what state each is in, and the seats a lobby lists |
| `cli-output` | One view behind a table and a JSON form, the columns each subject shows, and that a prompt can read everything a browser can |
| `cli-installation` | The commands, by what names they are called, and what they need beside them |
| `placement-zones` | Where a player may deploy during setup: the two-player halves, the neutral row, and the area published per seat |
| `default-army` | What a new game and a newly registered player start with: the default board, the catalogue of eight types, the fifteen-unit array, and when each is given |
| `web-interface` | Playing in a browser: a client of the same contract, the armoury where a program is written and priced, the replay the game is watched as, what it must make visible, and what it must not remember |
| `match-series` | How a series of bot-played games is run so that its results are evidence about the rules: through the real roles, each bot given only its own view, on the game's own defaults, recorded turn by turn, and written up saying what it was played under |
| `unit-program` | The controller a type's units run: the program, the machine beneath it - a small stack machine with a memory of cells that lasts the unit's life - the one published cost of every operation, the meter and the per-turn cap compute buys, the faults that halt a controller, sleep and waking, the army's shared map, the radio and the inbox, and the trace kept for the owner |
| `program-language` | The language a program is written in: a subset of C against the header `unit.h`, what it accepts and refuses when a program is set, values as cells with C's meaning, globals that persist, functions that never recurse, structs, arrays and pointers in memory, the builtins as the functions of `unit.h`, the price of every source line and the cost table, the machine code on request, and a halt traced at the source line |
| `program-preprocessor` | The C preprocessor a program passes through first: `#define` and `#undef`, object-like and function-like macros with `##`, the conditionals, `#error`, `#include` of the built-in headers only, bounded expansion, and that every refusal, listing and `__LINE__` speaks of the source line |
| `android-app` | The game as an installable Android app: what is in the file and what is not, whose it is, where it keeps things, what it may reach, the notices it carries, and the one address it is published at |

Validate them with:

```
openspec validate --specs
```

(`--strict` also fails a spec whose requirement text runs over 500
characters, which most of these do by design: the text says why the rule is
what it is, and the scenarios say what it does.)

The specs are those of the game, whatever it is written in, and were written
beside the Python one. What the move to Blood changed in them is in
`openspec/changes/archive/2027-01-02-port-game-to-blood/`.

## How it is tested

The Python game had about 2,400 tests. They went with it, and what it answered
was kept: the same questions are asked of this game, and its answers compared
word for word. What was recorded is in `blood/testdata/`.

| Recorded | What is asked again | In `blood/checks/` |
|---|---|---|
| `programs.jsonl` | Every program the Python tests of the compiler, the preprocessor and the guide compiled, and made-up ones, right and wrong: the machine code, or the refusal and its line | `programs_tests` |
| `runs.jsonl` | Every run of a unit's program in the tests of the machine: its order, what it said, its ticks, its memory, and where it halted | `programs_tests` |
| `prices.jsonl`, `listings.jsonl` | The cost table, listings with the price of each line, and the cards of each level | `views_tests`, `cards_tests` |
| `cards.jsonl` | Lists of cards: the C they become, their cost, and what is warned of or refused | `cards_tests` |
| `fights.jsonl` | Armies fought to the end: every event, unit, map and trace of every turn | `fight_tests` |
| `matches.jsonl` | Whole games, from adding the players: what is refused, every turn's record, and how it ends | `match_tests` |
| `views.jsonl` | What each seat is shown of a turn | `views_tests` |
| `stores.jsonl` | What is in a game's file as it is set up and played | `stores_tests` |
| `requests.jsonl` | Sessions at the server: accounts, seats, games between players, and the campaign with its saves, levels, fights and hardcore, and every status and word of the answers | `requests_tests` |
| `codes.txt` | QR codes another program drew | `qr_tests` |

What is not recorded is tested as it is:

| What | Where |
|---|---|
| A turn does not depend on the order units were put down in | `blood/checks/fight_tests.blood` |
| The rules can use no clock, file, network or random number | `blood/bgc/package.blood`, which the compiler enforces |
| Accounts, passwords, seats and who is refused | `blood/checks/accounts_tests.blood` |
| Every example in the programming guide | `blood/checks/programs_tests.blood` |
| What each command says, at each role's prompt | `tests/commands/sessions.txt` |
| Completion and history at a prompt, signing in, and shell completion | `tests/commands/terminal.test.cjs` |
| The page's files, what is refused, many asking at once, starting again, and that every level can be won | `tests/server/server.test.cjs` |
| The server in the app, and its key | `tests/server/app.test.cjs` |
| The page's own code, and that the guides, the page and the game agree | `tests/pages/` |
| The page in a browser, in 128 walks | `tests/walks/` |
| The app on an emulator | `android/drive.cjs`, in CI |

### What became of the Python tests

| Python tests | Now |
|---|---|
| `c_compiler`, `program_parser`, `preprocessor`, `blood_compiler`, `lines_run` | `programs.jsonl`, `runs.jsonl`, and the tests beside the compiler |
| `program_executor`, `think_phase`, `sleep`, `army_map`, `sight` | `runs.jsonl`, `fights.jsonl` |
| `basic`, `board_*`, `combat_stalemate`, `attack_*`, `movement_cost`, `simultaneous_movement`, `nobody_shares_a_square`, `setup_clash`, `walls`, `energy_regeneration`, `duplicate_seen_units`, `flag_carrier`, `rules_defects`, `cost_table`, `turn_events` | `fights.jsonl`, `matches.jsonl` |
| `determinism` | `fight_tests`, and `caps: []` |
| `default_army`, `seeding_the_default_army`, `placement_*`, `point_budget`, `player_numbering`, `taking_a_unit_back`, `setup_is_flexible`, `symbols_and_blank_squares`, `type_rule_loading`, `full_game`, `game_outcome`, `resolve_game`, `two_player_commit`, `commit_record` | `matches.jsonl`, `stores.jsonl`, `sessions.txt` |
| `rule_program`, `command_cards`, `card_warnings`, `rule_language_guide`, `rule_editor` | `cards.jsonl`, `listings.jsonl`, `tests/pages/` |
| `turn_feed`, `turn_reporting`, `turn_publication`, `turn_notification`, `types_met`, `client_visibility`, `sprites`, `cli_views` | `views.jsonl`, `requests.jsonl` |
| `campaign_*`, `command_levels`, `opponents_keep_off_their_own` | `requests.jsonl`, and the levels won in `server.test.cjs` and the walks |
| `repository`, `sqlite_*`, `storage_safety`, `campaign_store`, `account_store`, `draft_*`, `game_registry` | `stores.jsonl`, `requests.jsonl`, `server.test.cjs` |
| `http_*`, `registry_http`, `wait_over_http`, `web_flow`, `static_serving`, `embedded_server`, `seats`, `account_domain`, `account_service`, `accounts_*`, `admin_*`, `two_seats_one_account` | `requests.jsonl`, `accounts_tests`, `tests/server/` |
| `cli_*`, `grammar`, `parser`, `completion`, `identity_cli`, `token_cli`, `*_over_http`, `server_client_integration`, `local_api_guard`, `shell_completion`, `api_server_banner`, `base_path` | `tests/commands/` |
| `browser_walks`, `beat`, `music`, `sounds`, `theme`, `sprite_pictures`, `unit_drawing`, `programming_guide` | `tests/walks/`, `tests/pages/` |
| `packaging`, `compiler_choice`, `blood_library`, `harness_isolation`, `match_harness` | Nothing: what they tested is gone |

What a recording does not do is say why an answer is right. The specs do that,
and the Python tests on `master` say it case by case.

## Known divergences

**A game started at the command line has no board.** `default-army` says a
created game is given a board of 16 by 16. The lobby does that; `bgcserver -g <n>`
on a number nobody has made does not, and the administrator's `commit` is refused
until a board is set. The Python game does the same.

**Games from before sprites.** A game begun before units had sprites is not
opened here. The Python game adds what is missing when it opens one.

**The match harness is not here.** `match-series` describes how a series of games
is run as evidence about the rules. What ran them was in Python; the results are
kept in `matches/`.

**Servers over TLS.** The commands reach a server over plain `http://` only.
