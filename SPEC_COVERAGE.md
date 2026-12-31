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
| `game-persistence` | On-disk game layout, YAML formats, a setup as transport, the record of every turn, and the refusal of a game set up before controllers |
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
| `cli-installation` | The console scripts an install puts on the path, and what a wheel has to carry beside the code |
| `placement-zones` | Where a player may deploy during setup: the two-player halves, the neutral row, and the area published per seat |
| `default-army` | What a new game and a newly registered player start with: the default board, the catalogue of eight types, the fifteen-unit array, and when each is given |
| `web-interface` | Playing in a browser: a client of the same contract, the armoury where a program is written and priced, the replay the game is watched as, what it must make visible, and what it must not remember |
| `match-series` | How a series of bot-played games is run so that its results are evidence about the rules: through the real roles, each bot given only its own view, on the game's own defaults, recorded turn by turn, and written up saying what it was played under |
| `unit-program` | The controller a type's units run: the program, the machine beneath it - a small stack machine with a memory of cells that lasts the unit's life - the one published cost of every operation, the meter and the per-turn cap compute buys, the faults that halt a controller, sleep and waking, the army's shared map, the radio and the inbox, and the trace kept for the owner |
| `program-language` | The language a program is written in: a subset of C against the header `unit.h`, what it accepts and refuses when a program is set, values as cells with C's meaning, globals that persist, functions that never recurse, structs, arrays and pointers in memory, the builtins as the functions of `unit.h`, the price of every source line and the cost table, the machine code on request, and a halt traced at the source line |
| `program-preprocessor` | The C preprocessor a program passes through first: `#define` and `#undef`, object-like and function-like macros with `##`, the conditionals, `#error`, `#include` of the built-in headers only, bounded expansion, and that every refusal, listing and `__LINE__` speaks of the source line |
| `android-app` | The game as an installable Android app: what is in the file and what is not, whose it is, where it keeps things, what it may reach, the notices it carries, and the one address it is published at |
| `depth-meter` | How deep the game is, measured the same way every time: armies bred against each other at equal points, the fights between them, the six figures a reading gives, the bench of plain armies and the doctrines held back that its champions are set against, and what makes a reading one that can be trusted and set beside another |

Validate them with:

```
openspec validate --specs
```

(`--strict` also fails a spec whose requirement text runs over 500
characters, which most of these do by design: the text says why the rule is
what it is, and the scenarios say what it does.)

The invariant every capability is written under is stated in `turn-commit` —
**no randomness in the resolution of the rules**. `tests/test_determinism.py`
holds the game to it: hundreds of random boards resolved against every ordering
of their units, requiring one answer each, plus a check that nothing under
`domain/` reaches for a random number generator, a clock, or an identity that
varies between runs. Any proposed rule must be decidable from the board and the
orders alone.

The scenarios in `player-client`, `game-server` and `game-observer` are covered
one for one by `tests/test_cli_client_surface.py`,
`tests/test_cli_server_surface.py` and `tests/test_cli_observer_surface.py`,
which drive each role as a subprocess and assert what it prints. Run them with:

```
pytest tests/test_cli_client_surface.py tests/test_cli_server_surface.py tests/test_cli_observer_surface.py
```

They are what any change to the command surface is checked against.

`identity-and-accounts` says a seat the administrator holds is an ordinary
seat: the kind of the account holding a seat is not consulted when the system
decides what that seat sees, spends, may command, is refused, or whether the
turn waits for it. That is a statement about two games rather than about one,
so `tests/test_admin_plays.py` holds it by comparison rather than by assertion
— the same game is set up twice, with seat 1 held by a registered player in one
and by the administrator in the other, and every view of the two compared as a
whole value. A field that started carrying the holder's kind into a seat's
answer would fail it whether or not any assertion mentioned that field.

| Requirement | Held by |
|---|---|
| `identity-and-accounts` — A Seat The Administrator Holds Is An Ordinary Seat | `test_admin_plays.py` for the views, the budget, the barrier and the refusal; `test_account_service.py` for claiming and giving up |
| `identity-and-accounts` — The Administrator's Privileges Do Not Reach Into Its Seat | `test_admin_plays.py` |
| `identity-and-accounts` — One Account May Hold Several Seats In One Game | `test_admin_plays.py`, which plays a whole game to an outcome with one account at every seat |
| `identity-and-accounts` — Claiming A Seat (the observer's refusal) | `test_account_service.py`, for the refusal and for a stored row |
| `web-interface` — A Person Finds And Joins A Game From A Lobby (who is offered a seat) | `test_web_flow.py` |
| The client surface, run by the administrator for a seat it holds | `test_admin_client_over_http.py` |
| `identity-and-accounts` — Every Command-Line Role Offers The Account Commands | `test_cli_account_commands.py`, which walks `login`, `whoami`, `passwd` and `logout` at each of the three prompts; `test_grammar.py` for what each role offers and allows |
| `identity-and-accounts` — A Command-Line Role Captures A Forced Password Change | `test_cli_account_commands.py` at the prompt; `test_cli_credentials.py` for the handler, including declining it and a new password that is too short; `test_cli_startup_signin.py` for the change captured before a session is opened |
| `identity-and-accounts` — A Command-Line Role Proves Itself With A Token | `test_cli_startup_signin.py`: a token used without asking, a sign-in where there is a terminal, the refusal where there is not, and a number the account may not act as |
| `identity-and-accounts` — The Account Commands Answer The Same Under Every Access Method | `test_cli_accounts.py`, which runs one set of assertions against both the local and the served implementation; `test_accounts_every_access_method.py`, which changes a password at a command line with no server running and signs in over HTTP with it, and the other way round |
| `identity-and-accounts` — A Password Typed At A Command Line Is Not Kept | `test_cli_credentials.py`: `getpass` rather than `input`, the history left alone, and no role taking a password as an argument; `test_cli_account_commands.py` for a role keeping no credential of its own between runs |
| `identity-and-accounts` — The Local File Flow Needs No Account (the account commands still work) | `test_cli_accounts.py` for the store made on demand and not before; `test_cli_account_commands.py`, which signs in with no server anywhere |

The rule is held at each tier that could break it:

```
pytest tests/test_account_service.py tests/test_admin_plays.py \
       tests/test_admin_client_over_http.py tests/test_web_flow.py
```

What a command line may do about its own account is held the same way, and
under both backends, because one backend choice drives the games and the
accounts together:

```
pytest tests/test_cli_accounts.py tests/test_cli_credentials.py \
       tests/test_cli_account_commands.py tests/test_cli_startup_signin.py \
       tests/test_accounts_every_access_method.py
BOARD_GAME_BACKEND=sqlite pytest tests/test_cli_accounts.py ...
```

`test_admin_client_over_http.py` is pinned to the SQLite backend, as the other
suites that serve a role over HTTP are; run it with
`BOARD_GAME_BACKEND=sqlite`.


## Selecting and ordering several units at once - removed

The `box-select-and-move-groups` change gave the ordering board a selection
that holds more than one unit, held by `tests/test_board_selection.py`. The
`programmable-units` change removed every requirement in this table along
with the orders themselves: a player gives no orders, so there is nothing to
select a group for, nothing to double-click, no compass and no arrow.
`test_board_selection.py` and `test_order_arrow.py` went with them, and
`tests/test_static_serving.py` now holds the opposite - that nothing in the
page orders a unit, and that an arrow key on the replay board orders nothing.
The table is kept as the record of what was held while it stood.

| Requirement | Held by |
|---|---|
| `web-interface` — A Group Of Units Is Selected By Drawing A Box | `test_board_selection.py`, for the gesture, the rectangle drawn while it is dragged, the filter to this seat's own standing units, and the guard that withholds it where ordering is withheld |
| `web-interface` — Shift And Click Builds And Trims A Selection | `test_board_selection.py`, for both branches and for the plain click that narrows to one |
| `web-interface` — A Selected Group Is Ordered In One Gesture | `test_board_selection.py`, which runs the shipped `directionForGroup` under `node` for the four headings, the diagonal tie and the centre case, and reads `orderGroup` for one command per unit, one re-read, and refusals named |
| `web-interface` — Ordering With The Mouse Takes A Deliberate Double-Click | `test_board_selection.py`, for the deferred single click and for a square click that only moves the cursor |
| `web-interface` — Double-Clicking A Unit Takes Its Orders Back | `test_board_selection.py`, for the group branch and the single-unit branch |
| `web-interface` — Every Selected Unit Is Shown As Selected | `test_board_selection.py`, for the board's mark and the compass's count |
| `web-interface` — A Unit Is Moved By Dragging It (a drag from an empty square is a box) | `test_board_selection.py` and `test_static_serving.py`, which hold the drag and the box to one shared guard |
| `web-interface` — An Order Can Be Taken Back From The Board (a group's orders) | `test_board_selection.py` |
| `web-interface` — The Controls For Ordering Are In The Board's Pane (the compass acts on a group) | `test_board_selection.py` and `test_static_serving.py` |
| `web-interface` — The Game Can Be Played From The Keyboard (a group built with a pointer) | `test_board_selection.py`, which also holds that no key builds a group |

These are source-level tests, as the interface's tests have always been: the
page is served as plain files with no build step, and there is no browser
harness in this project. What they cannot reach is the gesture itself — that a
drag really does draw a rectangle, that a double-tap really does order, that
one finger really does still scroll a phone. Those are checked by hand, and are
the coverage gap this change leaves behind. `directionForGroup` is the one
piece of it that is arithmetic rather than wiring, and it is run rather than
read, so the rule deciding which way a group goes is held by execution.

## What a unit shows of itself

The `arcade-look` change draws units as sprites in owner frames, with every
point its own block. It replaced the energy arc and the coloured health bar.

| Requirement | Held by |
|---|---|
| `unit-sprites` — all six requirements | `test_sprites.py` for the set, the sprite a type names or is given, and play being the same whatever is drawn; `test_sprite_pictures.py` for each picture's shape and colours |
| `default-army` — Each Catalogue Type Has A Sprite Of Its Own | `test_sprites.py` |
| `game-persistence` — A Type's Sprite Is Persisted; A Game Saved Before Sprites Still Opens | `test_sprites.py`, on both backends; `test_draft_serialisation.py` for a sprite chosen in an uncommitted setup |
| `visibility` — A Sprite Is Disclosed Where A Symbol Is; A Unit's Number Is Not A Count Of The Enemy | `test_sprites.py` |
| `web-interface` — The Interface Has One Dark Scheme | `test_theme.py`, which also measures the contrast of each colour |
| `web-interface` — Headings Are Pixel-Drawn And Everything Else Is Plain | `test_sprite_pictures.py` |
| `web-interface` — A Unit Is Drawn As Its Sprite; A Frame Says Whose A Unit Is; Each Unit Is Drawn Apart And Numbered; Every Unit's Energy Is Shown On The Board; Every Unit's Health Is Drawn Point By Point; Sprites Shuffle As The Turns Pass | `test_unit_drawing.py` |
| `web-interface` — Every Point Is Its Own Block; Each Statistic Has Its Own Icon, Colour And Row; The Budget Is Drawn In Blocks | `test_sprite_pictures.py` for what a value is drawn as; `test_unit_drawing.py` for the rows and the budget |

What is checked by hand, in a browser: choosing a sprite in the armoury with a
pointer and with the keyboard, the sprites holding still under reduced motion,
and the two frames being told apart under simulated colour blindness.

## The campaign as a game of levels

The `arcade-campaign` change made the campaign what a player arrives at, each
level one screen, and a rule a card of icons. It replaced the ladder, briefing,
army, formation and fight pages and the walks that held them.

| Requirement | Held by |
|---|---|
| `campaign-progress`, `campaign-ladder`, `campaign-army` — stars and targets, how far a fight is shown, a type begun as a sprite and renamed in place | `test_campaign_service.py`, on both backends; `test_campaign_http.py` for what is served |
| `web-interface` — where a player arrives, the map, the old addresses | `campaign_arrival` |
| `campaign-saves` (the `settings-and-saves` change) — An Account Has Three Saves, Each Save Is A Whole Campaign, A Save Is Kept As It Is Played, The Saves Can Be Told Apart, Another Save Can Be Played, A Save Can Be Cleared, What Is Meant For One Save Is Not Done To Another, A Campaign From Before There Were Saves Is Save One | `test_campaign_saves.py`, on both backends: two saves fought in turn and everything of each unchanged, the stars listed against the map's, clearing stopped at either side of its one write, a damaged save, requests with an old id, and an account played by the last version without saves, run from the repository's history and skipped where that is not there |
| `campaign-hardcore` (the `add-hardcore-mode` change) — every requirement; and what it changes of `campaign-saves`, `campaign-ladder`, `campaign-progress` and `visibility` | `test_campaign_hardcore.py`: a save begun as either kind, cleared, interrupted and damaged, on both backends; for every level, every answer about it and every turn of a fight held to what the record says the army met, with what is kept of each enemy held to the same; an enemy destroyed at once; and a fight the same in both kinds of save |
| `campaign-hardcore`, `web-interface` (the `add-hardcore-mode` change) — what the screens show | `campaign_hardcore`, by mouse, by finger on a phone and from the keyboard alone: the saves, a level prepared, fought and studied, the enemies met read on a turn they are not seen, the map, settings, and an ordinary save beside it; `campaign_command` (`card`) for the board of a card |
| `campaign-saves` — A Save Is Chosen When The Game Is Opened, A Save Can Be Left For Another, Clearing Is Asked Twice | `campaign_saves`, by mouse and by finger, clearing also from the keyboard alone; in two tabs, one changing and clearing; and the cards a save begun again shows as new |
| `settings-screen` — every requirement | `campaign_saves`: opened over the map, a level with something open, a replay and the lobby and closed by its button, by `Escape` and by going back; no key reaching the screen beneath; measured whole at 360 by 640, 900 by 480 and 1280 by 800, and scrolling at 640 by 360; the observer, and a server that does not answer. That a reader says what the names given to it say is not tested |
| `web-interface` — Multiplayer Is Offered Only Where The Server Offers It; `android-app` — The App Offers No Multiplayer | `campaign_saves` on a server that offers none: the saves, the map of each chapter, settings, two levels, a result and the addresses of the lobby, an armoury and a seat; `test_campaign_saves.py` and `test_embedded_server.py` for what each server says; `android/drive.cjs` on the app |
| `web-interface` — Playback Waits While The Page Is Hidden, and settings during a fight | `campaign_saves`: a fight and a replay held on a turn while settings is open, and the next shown on the beat; `movement` for a hidden page |
| `web-interface` — a level is one screen whose board does not move | `campaign_screen`, with one type and with eight, at 1280 and at 360 wide |
| `web-interface` — the workshop, its cards, the push, the meter, what is folded, new icons once | `campaign_workshop`; `test_rule_editor.py` for the words of a card |
| `campaign-army`, `campaign-progress` — an edit on one step makes a version and leaves the others, what is proposed, room, removal, a version put everywhere | `test_campaign_service.py`, with a won step fought again turn for turn on both backends; `test_campaign_http.py` for the routes |
| `web-interface` — a new version announced, meant for every level, and which versions are offered | `campaign_versions`; `campaign_workshop` for a removal; `campaign_command` (`on`) for a notice that comes as something is about to be pressed |
| `web-interface` — cards ordered by mouse, by finger and by keyboard | `campaign_order` |
| `web-interface` — what is changed is kept, and a fight waits for it | `campaign_kept` |
| `web-interface` — the formation on the level's board, and an enemy read there | `campaign_formation` |
| `web-interface` — a fight shown at one pace, its end told at its end, and each way it can end | `campaign_showing` |
| `web-interface` — turns shown in the order they are asked for | `turns_in_order` |
| `web-interface` — a fight studied, with what each card did | `campaign_study` |
| `web-interface` — a level from the keyboard alone, and every level of Workshop from the first to the last | `campaign_levels` |
| `android-app` — the one player, made once and signed in every time; one socket among all the process has, on loopback; every request without the app's key refused with nothing said or kept, and `bgcapiserver` asking for none; what is won kept from one start to the next; the known passwords closed; a port in use said in words; a level fought with the packages the app leaves out absent; the README's code and link agreeing | `test_embedded_server.py`, on the server without Android. `android/drive.cjs` for the rest, on the installed app in an emulator, which CI runs on every push and the Python suite does not: no network, one permission, one accepting socket among all the app has and none at the phone's network address, another app's requests refused, a level fought and studied by touch, back, every level of Basics and Workshop turn for turn as on a desktop, stopped and updated with nothing lost, the licences, a start that fails. The notices and what may be packaged are held by the build itself, `android/app/notices.gradle` |
| `command-cards` (the `add-command-chapter` change) — every requirement | `test_command_cards.py`, each card on a board: two squads ordered in one turn, the first order to a squad standing, a plan of two stages, an order heard the turn after and kept when the headquarters falls, each order's way there and what it does when there is none, reports sent only to whoever asks, formed up remembered, fewer left with one asleep, silence, no orders, two headquarters, and an order and a signal not taken for each other. `test_campaign_command.py` for a squad followed through a rename and gone with its type |
| `campaign-command` (the `add-command-chapter` change) — A Level Of Command Needs Command, Every Level Of Command Is Proven Winnable, Freeplay Has A Harder Half, The Chapter's Opponents Keep Off Their Own | `test_command_levels.py`, over formations drawn by a fixed seed: each solution winning at least twice as often as a charge and as Workshop's cards, Workshop's own armies losing, and the harder half won by armies that command and seldom by any other; `test_opponents_keep_off_their_own.py` |
| `campaign-command`, `campaign-progress`, `campaign-ladder`, `campaign-saves` (the `add-command-chapter` change) — Command Opens Level By Level, Each Level Brings Its Cards, The First Level Begins With A Headquarters, Command Has Stars, A Command Fight Shows Its Orders, A Chapter Opens The Next, The Campaign Has Four Chapters, how far a save has got | `test_campaign_command.py`, on both backends, with `test_campaign_basics.py` and `test_campaign_saves.py`; `test_campaign_http.py` for what is served |
| `rule-programs`, `unit-types` (the `add-command-chapter` change) — a rule list made for a formation, one that names no squad unchanged, sixteen messages for whoever asks, compute to 20 | `test_command_cards.py`, `test_rule_program.py`, and the tests of a type's statistics |
| `campaign-hacker` (the `smaller-text-in-the-hacker-editor` change) — The Text Of The Editor Can Be Made Smaller, A Change Of Size Disturbs Nothing Written, The Size Of The Editor's Text Is Remembered | `campaign_hacker` (`sizes`), by mouse at 1280 by 720 and by finger and from the keyboard alone at 360 by 640, with the server slow: every size measured, with a line that wraps and one that is refused, the caret, the text and the line at the top kept, undone afterwards, and the size there after a reload and not taken from nonsense |
| `android-app`, `web-interface` (the `leave-the-account-out-of-the-app` change) — The App Has No Account To See, An Account Is Shown Only Where There May Be Another | `campaign_saves` (`alone`) in a browser; `test_embedded_server.py` and `test_campaign_saves.py` for which server says it has one player; `android/drive.cjs` on an emulator |
| `rule-programs`, `command-cards` (the `warn-of-cards-that-never-act` change) — A Rule That Can Never Act Is Known, A Question Nobody Answers Is Known, A Report That Comes Too Late Is Known, An Order Nobody Carries Out Is Known | `test_card_warnings.py`: each case beside one like it that works; no solution, given unit or doctrine warned of; lists drawn by a fixed seed thought through with and without each card said never to act; and level six stalling in each way that is warned of, on both backends |
| `web-interface` (the `warn-of-cards-that-never-act` change) — A Card That Cannot Work Says So, A Card's Warning Follows The Army And Stops Nothing | `campaign_command`, by mouse, by finger and from the keyboard alone, measured whole at 360 by 640 and 1280 by 720: level six stalled, each warning read on the card, opened and as a reader is told it, mended as it says, and the level won; the longest card with its warning and its ticks. `test_rule_editor.py` for every sentence |
| `web-interface` (the `add-command-chapter` change) — Giving an order, a squad that is not here | `campaign_command`, by mouse, by finger and from the keyboard alone, measured whole at 360 by 640 and 1280 by 720: who, what and where chosen on a card, a square pressed on the small board or stepped to, a question about a squad, a squad that is gone said and fought with all the same, a rename; a unit's standing order in study; and from the last of Workshop through the first two of Command by finger with the pair ready made. `test_rule_editor.py` for the words of a card |
| `campaign-command` — every level played on the screen | `campaign_levels`: Command from its first level to its last with three stars, and each of Freeplay 9 to 16, every army built from nothing |
| `campaign-hacker` (the `add-hacker-chapter` change) — Hacker Is The Steps Again In Code, Hacker Stands Apart, The Whole Language May Be Used, A Level Keeps Its Own Types, A Level Begins With Something That Runs, A Type May Be Brought In, What Is Typed Is Kept, Only Programs That Compile Are Fought, Three Stars Of Its Own, Every Level Is Proven Winnable | `test_campaign_hacker.py`, on both backends; `test_campaign_http.py` for what is served; `test_opponents_keep_off_their_own.py` for its opponents and its solutions |
| `campaign-hacker` (the `add-hacker-chapter` change) — The Editor Shows What A Program Costs, Code Can Be Written By Keyboard And By Touch | `campaign_hacker`: the first two levels, a level's types and a fight studied, each by mouse, by finger and from the keyboard alone; a program of 200 lines typed into with every answer late, at 1280 by 720 and 360 by 640, for the caret, the costs beside a line that wraps, `Tab`, a phone's keyboard coming and going, and half a line kept; the last level with every type of its solution typed in |
| `web-interface` (the `add-hacker-chapter` change) — Nothing In The Campaign Scrolls (a long program), The Replay Shows What A Program Did (code on a level of Hacker) | `campaign_hacker`, measured whole at each step; the lines marked are those the server says ran |
| `web-interface` — A Program Is Written In The Armoury, in the editor Hacker has | `program_editor` for a program typed, refused, mended and sent; `test_static_serving.py` |
| `campaign-ladder`, `campaign-progress`, `campaign-saves` (the `add-hacker-chapter` change) — five chapters, a save from before Hacker as it was, clearing one clearing Hacker | `test_campaign_hacker.py`, `test_campaign_basics.py`, `test_campaign_command.py` |
| `campaign-basics`, `campaign-ladder`, `campaign-progress` — five chapters, what opens each, the units Basics gives, its eight levels won as they are shipped and each harder than the last by the share of a sample that wins it, two stars or three | `test_campaign_basics.py`, on both backends; `test_campaign_http.py` for what is served |
| `campaign-ladder` (the `fix-guard-striking-its-own` change) — an opponent does not step onto its own; a shipped solution takes the flag itself | `test_opponents_keep_off_their_own.py`, on SQLite: the guard and the fugitive each with a friend on the square they would take and with it clear; every level of the five chapters fought with a solution and four drawn formations, no order of the opponent's onto a square its own stood on; every solution of Basics and Workshop striking the enemy flag carrier on the turn it falls |
| `web-interface` — Basics from registering and on into Workshop, by mouse, by finger and from the keyboard alone: given units read and not changed, an exact set and a roster arranged, as many stars as targets | `campaign_basics` |
| `web-interface` — the map by chapter, what a reader is told of it, and what each chapter says opens it | `campaign_arrival`; `campaign_freeplay` for the way back from Freeplay |
| `soundtrack` (the `sixty-four-icons-and-themes` change) — There Are Sixty-Four Themes, Every Level Has A Composer's Theme, Every Theme Suits The Sounds Of The Game | `test_music.py`: 64 works and none twice, no four bars of one in another, every level the campaign has with a theme of its own and no composer twice in a chapter, the tables of `README.md`; `music.cjs` for a level of each chapter |
| `soundtrack` (the `sixty-four-icons-and-themes` change) — Other Screens Shuffle The Themes | `test_music.py`: two hundred rounds of all 64 and five minutes on a stand-in clock; `music.cjs` |
| `unit-sprites` (the `sixty-four-icons-and-themes` change) — the set is of 64 and no two are nearly the same shape | `test_sprites.py`, on both backends; `test_sprite_pictures.py` for the shapes, the palettes and their contrast with the page |
| `web-interface` (the `sixty-four-icons-and-themes` change) — The Whole Set Of Sprites Can Be Looked Through | `campaign_workshop`: every page at 360 by 640 from the keyboard and at 1280 by 720 by pointer, and opened again at the sprite a type has; `buttons` for the armoury |
| `web-interface` (the `sixty-four-icons-and-themes` change) — Every Button Has An Icon And Words, Some Buttons Are A Picture Alone, Button Icons Are Drawn Alike | `buttons`: every screen outside the campaign at 360 by 640 and 1280 by 720, play becoming pause, and a button with no icon refused; `campaign_fits` for every state of a level and the map at each size, and every walk where it opens a level; `test_sprite_pictures.py` for the icons' shapes and that each is used |
| `campaign-basics` (the `explain-the-first-attack` change) — the first level's first attack accounted for, true from every square, with nothing of how the enemy thinks | `test_campaign_basics.py`: `test_the_first_attack_is_accounted_for`, on both backends, `test_no_other_level_has_an_attack_accounted_for`, `test_the_account_is_true_wherever_the_unit_began` over all 32 squares; `test_campaign_http.py` for what is served |
| `web-interface` (the `explain-the-first-attack` change) — the bubbles and their sums, a fight that waits for them, gone through by mouse, by finger and from the keyboard, what ends them, and that each fits at 360 by 640 and 1280 by 720 | `campaign_explain`, by `test_the_first_attack_is_explained`: the words for a square of each way the attack can go, and the places for six |
| `rule-programs` — an icon for every entry, no two alike in one colour | `test_sprite_pictures.py`; `test_rule_language_guide.py` for the guide's |

The `campaign_*` names and `turns_in_order` are walks under `tests/browser/`,
run by `test_browser_walks.py`. No test looks at a screen the way a person
does. When the change was made, screenshots of twelve states were looked at,
each at 1280, 768 and 360 wide, and the map, the tray and a studied unit's
cards under a browser's simulated colour blindness; nobody with a colour
deficiency, and no screen reader, was part of that.

## Programmable units

The `programmable-units` change is the concept the project is named for: a
type carries a program, every unit of the type runs it once a turn against
what its army knows, and a player's whole game is the setup. It added the
`unit-program` capability and reached into eleven others. Where each
requirement is held:

| Requirement | Held by |
|---|---|
| `unit-program` — A Type Carries A Program | `test_c_compiler.py` for what compiles; `test_repository.py` for a type with a program and its machine code round-tripping on both backends; `test_cli_client_surface.py` and `test_http_api.py` for setting one and reading it back |
| `unit-program` — Units Of One Type Share Code And Nothing Else | `test_repository.py`, for a unit's own memory, inbox and sleep round-tripping; `test_resolve_game.py`, for the controllers surviving a session |
| `unit-program` — A Program's Form Is Checked When It Is Set | `test_c_compiler.py` for every refusal naming its line - a missing semicolon, a name not declared, a construct the subset lacks, recursion, calls or an expression too deep for the machine, an index out of range, memory beyond the 1024 cells; `test_cli_client_surface.py`, `test_http_api.py` and `test_web_flow.py` for the refusal at each surface, and for a program on a type with no compute |
| `unit-program` — Every Word Has One Published Cost | `test_program_parser.py` for the machine's listing pricing each line and each definition from `TICKS`; `test_c_compiler.py` for each source line priced as its words and each function's total on its opening line, and for the cost table's every row; `test_program_executor.py` for a sensor's cost not depending on its answer and a loop costing what it runs; `test_static_serving.py` for the browser drawing the server's check and nothing else |
| `unit-program` — Thinking Is Paid For Through The Meter | `test_program_executor.py`: compute buys ticks, a small program over several turns, and thinking when the energy is gone |
| `unit-program` — A Controller Halts At The Cap | `test_program_executor.py`, for the halt within a turn and the halted program's order being dropped; `test_default_army.py`, which runs every catalogue program against its type's cap on every turn of a game |
| `unit-program` — Sleep Is How A Unit Rests | `test_program_executor.py` for `sleep` ending the run, clamping its count, and `halt` ending it for nothing; `test_resolve_game.py` for two armies that only sleep |
| `unit-program` — The Army Shares One Map | `test_army_map.py`: an enemy met by one unit is known to all, and the map is not a sensor |
| `unit-program` — A Square Is Known Only By Standing Or Fighting On It | `test_army_map.py`: a square walked on is known empty next turn, stale knowledge stays stamped, a friend standing on a square clears an enemy once met there, a turret feeds the map and reads nothing, a fallen unit reports nothing more |
| `unit-program` — The Radio Carries Three Words | `test_program_executor.py`, for `say`, `recv` and `flush` |
| `unit-program` — The Inbox Persists And Is Ordered | `test_program_executor.py` and `test_repository.py` |
| `unit-program` — The Controller Trace Is Kept For Its Owner | `test_turn_reporting.py` and `test_web_flow.py`, for a seat reading its own traces and not another's; `test_cli_observer_surface.py` for the observer reading every trace |
| `unit-types` — Unit Type Definition, Validation, Statistic Semantics, Walls And Scouts | `test_type_rule_loading.py` for a stored type that names compute 0 being a wall or a turret that never thought; `test_basic.py` for the floor a type with compute is held to; `test_default_army.py` for the catalogue's scouts and walls fitting the rules; `test_parser.py` and `test_cli_client_surface.py` for the optional fourth statistic at the prompt, its range, and a program refused on a type with no controller |
| `point-budget` — A Unit Type Costs The Sum Of Its Statistics (compute among them); A Player Is Registered With A Point Budget (320) | `test_default_army.py` for the cost and the array's 304; `test_web_flow.py` and `test_seeding_the_default_army.py` for the default budget |
| `default-army` — Every Registered Player Is Given The Default Catalogue (with programs); The Default Deployment Is Paid For Like Any Other | `test_default_army.py`: every default program parses and fits its cap on every turn; `test_seeding_the_default_army.py` |
| `default-army` — The whole army gets out; A blocked hunter costs nothing; Nothing stands behind a unit that never moves (the `default-army-that-plays` change) | `test_default_army.py`: the mirror of two unchanged arrays played in process, every unit but the Keeps off its seeded square inside twenty turns; a hunter blocked both ways ending its turn asleep; the array's layout tests |
| `default-army` — the Scout's explorer | `test_default_army.py`: a Scout with a known enemy in its way goes round it rather than into it, and every default program fits its cap on every turn of a stock game |
| `unit-program` — A Program May Call A Subroutine; a call to nowhere refused (the `tenfold-ticks-and-subroutines` change) | `test_program_executor.py`: a call and return with its ticks, nested calls, a stray return keeping the order, a seventeenth call halting with no order, the stack not outliving a run; `test_program_parser.py` for the refusal and the pricing; `test_static_serving.py` and `test_http_api.py` for the listing agreeing with the server |
| `turn-commit` — Energy Regeneration (the `rest-for-everyone` change: every standing unit recovers 2 a turn, whatever it did) | `test_energy_regeneration.py`, one test per scenario of the requirement - no order, at full energy and not reported, one short, moved, ordered off the board, fought, attacked and unable to pay, thought a little, meter charged, asleep, a Wall, a destroyed unit; `test_cost_table.py` for R9 quoting `REST_GAIN`; `test_movement_cost.py` and `test_simultaneous_movement.py` for the fare read back through the gain; `test_nobody_shares_a_square.py` for a Heavy that strikes a wall on two turns running |
| `unit-program` — Sleep Is How A Unit Rests (the `rest-for-everyone` change: a sleeper recovers under the rest rule like every unit) | `test_sleep.py`, for two a turn through a sleep and through the blow that ends one; `test_energy_regeneration.py` for the sleeping scenario |
| `unit-program` — Thinking Is Paid For Through The Meter; A Controller Halts At The Cap (a hundred ticks a point) | `test_program_executor.py`, at the scenarios' new numbers; `test_default_army.py` for the catalogue's restated programs giving the same orders as the ones they replace |
| `unit-program` — Nearest is settled by position (towards the seat's own edge) | `test_program_executor.py`, for the same squares read from either end of the board; `test_default_army.py`, which plays the mirror of two unchanged arrays and requires every turn of the record to be its own reflection, unit for unit |
| `unit-program` — The Machine Is A Stack Machine; The Word Set And Its Tariff; A Fault Halts The Controller; The Trace Names The Word (the `forth-unit-machine` change, which retired the register machine and the first `program-preprocessor` capability) | `test_program_executor.py` for every word's stack effect and cost, wrapping and division, each fault halting uncharged with no order, the cap and meter at the new numbers; `test_program_parser.py` for the machine's refusals and the per-line and per-definition pricing; `test_think_phase.py` for the word and line in the trace |
| `program-language` — A Program Is A Subset Of C; Values Are Cells With C's Meaning; Globals Persist; Functions Never Recurse; Structs, Arrays And Pointers Live In Memory; The Builtins Are The Functions Of `unit.h`; A Program Is Checked When It Is Set; Priced By Its Source Lines; The Machine Code Is Available On Request; A Halt Is Traced At The Source Line, with `program-preprocessor` and the rewritten `default-army`, `player-client` and `web-interface` requirements (the `programs-in-c` change) | `test_c_compiler.py` for every rule of the language, the pricing of each line and function, the cost table, the machine code, and a system C compiler accepting every program of the corpus and every default; `test_preprocessor.py` for every directive, macro form, conditional, header and bound; `test_turn_reporting.py` and `test_web_flow.py` for a halt read back at its source line; `test_cli_client_surface.py` for `set program` with C, the listing without a machine word and `show machine`; `test_http_api.py` for the cost table, the check's listing and refusal and the `machine` field; `test_static_serving.py` for the armoury drawing the check and shipping no lister of its own; `test_default_army.py` for the defaults in C keeping their doctrine; `test_match_harness.py` for every doctrine's program compiling; `test_programming_guide.py` for every example in the guide compiling under both compilers and the guide's tables being the compiler's |
| `visibility` — Contact Establishes Visibility (a contest without a blow) | `test_army_map.py`: two Scouts that collide each record the other, and both maps hold the other's square |
| `game-outcome` — A Quiet Game Stops | `test_resolve_game.py`: two sleepers stop fifty turns after they were placed, a mover resets the count, a blow every tenth turn keeps a game alive, a repeat is found before quiet is; `describe_outcome` and the browser's wording in `test_static_serving.py` |
| `turn-commit` — The Think Phase | `test_program_executor.py` for what a controller does; `test_full_game.py` for two stock armies playing to an end on what their controllers decide |
| `turn-commit` — The Game Is Resolved To Its End When Setup Completes | `test_two_player_commit.py`, for the first commit waiting and the second resolving, and the game played to its end without another commit; `test_resolve_game.py` for nobody being waited for afterwards; `test_cli_server_surface.py` for the last setup commit resolving the game and the server exiting |
| `turn-commit` — Every Turn Is Recorded | `test_resolve_game.py`, which reads every turn of the record back; `test_turn_reporting.py` for the record holding what each player was told, and a turn's rejections being that turn's alone |
| `turn-commit` — Commit Barrier, Players Wait For Turn Completion (removed) | `test_commit_record.py` and `test_turn_publication.py` hold what remains: the one commit, spent when the game resolves, and the publication of the record before a player is released |
| `game-outcome` — An Unchanging Game Stops | `test_resolve_game.py`: two armies that never move stop where the state repeats, a game that never repeats stops at the cap, a decided game records its deciding turn |
| `game-outcome` — Eliminated Players Do Not Hold The Turn Open; A Decided Game Accepts No Further Turns | `test_game_outcome.py` |
| `game-persistence` — The Record Of Every Turn Is Persisted | `test_repository.py`, for a turn record round-tripping and being replaced rather than added to, on both backends; `test_army_map.py` for the map's record |
| `game-persistence` — A Game Set Up Before Controllers Cannot Be Opened | `test_type_rule_loading.py`: a stored type with no compute is refused naming the field, while one that names compute 0 is read as a type that never thought |
| `visibility` — An Army Remembers Where It Has Been And What It Met | `test_army_map.py`; `test_web_flow.py` for the board as an army knew it |
| `visibility` — Programs Are Never Disclosed | `test_http_api.py`, for a seat reading its own program and not the other seat's; `test_web_flow.py` for the traces |
| `visibility` — The Replay Shows The Whole Board Once The Game Is Resolved | `test_web_flow.py` and `test_cli_client_surface.py`, for a turn of the record drawn whole for a seat that met nobody |
| `player-client` — Setting A Type's Program; Watching The Replay; Committing A Turn; Reporting Rejected Orders | `test_cli_client_surface.py`, one test per scenario; `test_server_client_integration.py` for a client killed mid-setup getting its program back |
| `player-client` — Ordering Movement; An Order Given And Not Committed Can Be Taken Back (removed) | `test_parser.py`'s `TestThereAreNoOrders`, which asks the grammar for `move` and `hold` and is refused |
| `game-server` — The Administrator Reads The Record; Unattended Turn Cycle | `test_cli_server_surface.py`: the administrator reads a turn with `--replay`, the record is refused while the game is being set up, a server started against a resolved game reports and exits |
| `game-observer` — The Observer Replays The Game; Observing A Decided Game | `test_cli_observer_surface.py`, for opening at the final turn, reading a turn, a program and a trace |
| `web-interface` — A Program Is Written In The Armoury | `test_static_serving.py`: compute beside the other three statistics, the editor, each line priced as it is typed, a program not sent until every line is accepted, no program for a type with no compute; `test_web_flow.py` for a program written, listed and read back through the page's own calls |
| `web-interface` — The Game Is Watched As A Replay | `test_static_serving.py`: the play screen is a replay, the board is drawn from the record, the replay opens at the final turn with the result, every control has a key; `test_web_flow.py` for the turns listed and read |
| `web-interface` — What A Seat's Army Knew Is Shown On Request | `test_static_serving.py` for the toggle and whose; `test_web_flow.py` for the board as an army knew it |
| `web-interface` — A Seat Reads Its Controllers' Traces | `test_static_serving.py`, for the trace panel and a click on a unit showing its trace |
| `web-interface` — the removed ordering requirements | `test_static_serving.py`: nothing in the page orders a unit, an arrow key on the replay board orders nothing, waiting says whose setups are to come and moves on by itself, the eliminated player is told when the replay reaches that turn |
| `unit-program` — The Lines A Controller Ran Are Kept With Its Trace; The Controller Trace Is Kept For Its Owner (the `campaign-mode` change) | `test_lines_run.py`: a run keeps the lines it went through and not a branch it did not take or a function it did not call, a halted run keeps the lines before the halt, a sleeping unit's trace names none, and keeping them changes nothing - at the machine, for every stock program and three with branches, and over a whole stock game resolved with the lines and without; `test_http_api.py` for the owning seat and the observer reading them, another seat reading nothing of them, and a record kept before them served as it is |
| `campaign-army` (the `campaign-mode` change) — one army for the campaign; the army grows a type at a time; a campaign type is designed as any type is; a type carries a rule program; any type may be changed at any time; each step has its own formation; the campaign fills in a formation; a formation may be rearranged; a formation is held to its step when it is fought | `test_campaign_service.py`: a new campaign's empty army, a type changed for every step, a campaign as it was left under a new store; the second type refused until step one is won, naming the step that makes room, and any number after the last step; a design refused in the sentence a multiplayer seat gives for it and one a seat accepts accepted; a name already used; a program carried, a locked entry refused naming it and its step with the program as it was; a type removed from every formation and a formation left with no carrier that cannot be fought; formations kept apart and kept as left; the proposal at steps one, two and five, never over its budget or types, and fought unchanged; placing, moving, taking back and choosing the carrier, with the other half refused in the game's own sentence; over budget saying by how much, too many types, and no carrier |
| `campaign-ladder` (the `campaign-mode` change) — the campaign is a ladder of steps on the default board; a step sets a budget and a number of types; a step names its opponent; a step unlocks vocabulary; a step is briefed before it is fought; every step is proven winnable; the doctrines are offered after the ladder | `test_campaign_service.py`: the eight steps shipped numbered from one and read from the package; each step one type more than the last and no smaller a budget, the last at the default 320; each step unlocking exactly what the vocabulary says it does, so every entry is unlocked by some step; each opponent costing no more than its step's budget, on its own half, carrying its flag, the last being Flag Hunt's sixteen units; each reference army using only what its step has unlocked, within its budget and types, every rule list fitting its compute; every reference army winning its step in turn on both backends; steps two and three lost by the army that won the step before; the briefing with its budget, types, unlocks and opponent; a doctrine refused before step eight is won and, after, offered at the default budget with no limit on types, fought, kept and counted. `test_campaign_http.py` for the briefing served, an open fight's key that names no doctrine refused, and the doctrines offered as nothing before the ladder is won |
| `campaign-progress` (the `campaign-mode` change) — a fight is an ordinary game; a step is unlocked by one win; an open step may be fought again; fights are kept to be watched again; a win is scored; a campaign is its account's alone; a campaign is kept with its account; a kept fight shows what a seat is shown | `test_campaign_service.py`: a fight resolved and answered with its outcome, score and what it opened; the two setups of a fight committed to a multiplayer game giving the same turn records and outcome, on each backend; the same fight twice; a win opening the next step, an undecided fight and a draw opening nothing, a later loss locking nothing, a step not open refused naming the one to win; an earlier step fought again with the army as it now is under its own budget; five fights of a step counted with two games on disk, the first win and the latest loss both read turn by turn, and a kept fight replaying with the program its type then carried; points, turns and ticks scored and the bests kept each on its own; the observer refused and two accounts kept apart; both backends answering alike; a kept turn's whole board, events, own traces with the five statuses, and nothing of the opponent's controllers. `test_campaign_store.py` for the document on both backends: read back, surviving a new store, two accounts apart, a failed write leaving the campaign as it was, and one account's campaign held by one caller at a time |
| `default-army` (the `campaign-mode` change) — Every Registered Player Is Given The Default Catalogue and The Default Deployment Is Given Only Where It Fits, as changed: a campaign fight's seats hold only what they bring; a campaign fight is not seeded | `test_campaign_store.py`: on each backend a marked game's seat holds no type and no unit with a budget that would pay for the array, and an unmarked game's seat holds the eight and the sixteen; `test_campaign_service.py`: a fight's two seats hold the types their sides brought and the first turn holds the formation and the opponent and no other unit |
| `game-registry` (the `campaign-mode` change) — a campaign fight is not a listed game | `test_campaign_service.py`: three fights leave the registry's listing and the lobby route as they were, the fights' games stand under the campaign's own tree, and a fight asked for as a game by its name, by a number or by its account is answered exactly as a game that does not exist |
| `rule-programs` (the `campaign-mode` change) — a rule program is an ordered list of rules; the first rule that settles the turn decides it; an action that cannot be carried out passes on; conditions about the unit and about what the army knows; steps that fight and steps that avoid; waiting and sleeping; signals, and the first eight messages waiting; a rule list becomes C; each rule shows what it costs; what a turn did with each rule; the stock doctrines as rule lists | `test_rule_program.py`: the vocabulary entry for entry with the step that unlocks each, the refusals of a locked entry, a number out of range and a seventeenth rule, each naming the rule; the same list becoming the same C twice, one testing line and one acting line a rule, no loop, helpers only when used, and every entry and the largest list accepted by the game's compiler and by `cc -Wall -Wextra -Werror`; at the machine and on a board, a rule passed over, a blocked step passing on, nothing settling the turn, each condition and each step, careful steps, sleeping, a signal heard the next turn and not after, a sleeper hearing on waking, the eighth message heard and the ninth not; the price never exceeded by a measured turn of a whole stock-array game; the four doctrines against the `default-army` scenarios of their programs; the five statuses and a unit that slept. `test_rule_language_guide.py` holds `RULE_LANGUAGE.md` to the vocabulary, the prices and the doctrines |
| `web-interface` — The Replay Shows What A Program Did (a C program in a multiplayer game, another seat's program, a game recorded before lines were kept) | `test_static_serving.py`, for the replay asking its reader and no route of its own, the marked listing told by a sign and a word, and a replay starting again for another game; `test_browser_walks.py`, which serves a deployment and walks it in a browser with `tests/browser/replay_marks.cjs`: marked and unmarked lines for an own unit, no program for an opposing unit, and the unmarked listing with its sentence for an old record |
| `rule-programs` (the `campaign-mode` change) — The C And The Machine Code Are Read On Request | `test_campaign_http.py`: the C a type's rules became, each rule's words a comment beside its lines, and the machine code, each on its own route; neither answered by the campaign, the army, the rule check, the vocabulary, the briefing or the formation; neither for a type with no controller. `test_browser_walks.py` with `campaign_workshop.cjs` for no C and no machine word on the screen until asked, and neither editable |
| `campaign-progress` and `campaign-army` over HTTP (the `campaign-mode` change) | `test_campaign_http.py`: a first visit, a request with no token or a forged one, the observer, an account that must change its password, two accounts apart; a type added, read, changed and removed, with every refusal of the army in words; a rule list checked and nothing kept; the vocabulary as what is unlocked; the briefing, and nothing of an opposing compute or program anywhere in it; a formation read, changed square by square and whole, refused off the board, on the other half and on a taken square, and proposed again; step one won with its reference army opening step two, step three refused before step two is won, and a loss opening nothing; a kept fight read in a game record's shape with the five statuses on the account's own traces and nothing of the opponent's, refused to another account, and as fought after the type changed; two fights started at once on two threads counted one after the other; every route the module registers named in `README.md` and `MODULE_DESCRIPTION.md` |
| `web-interface` (the `campaign-mode` change) — The Lobby Offers The Campaign | `test_browser_walks.py` with `campaign_arrival.cjs`: a new account's lobby offering the campaign with the level reached beside its games, and the observer offered none and told it has none |
| `web-interface` (the `campaign-mode` change) — The C And The Machine Code Are Folded Beneath The Rules | `test_browser_walks.py` with `campaign_workshop.cjs`: neither on the screen until it is opened, neither to be edited, and put away again. `test_rule_editor.py` holds `rules.js`'s sentences to `rule_program.sentence` for every entry, and its moving, removing and replacing of rules |
| `web-interface` (the `campaign-mode` change) — A Step's Formation Is Filled In And Can Be Changed | `test_browser_walks.py` with `campaign_formation.cjs`: the formation filled in with its cost against the budget and the other half greyed, a unit dragged and the same unit on its new square, one dragged while a change is still being kept, a drop on the other half refused, over budget saying by how much with no fight offered, the flag given and lost, a unit placed by choosing a square and moved by picking it up, the proposal put back, and the formation as it was left. `campaign_levels.cjs` arranges one from the keyboard |
| `web-interface` (the `campaign-mode` change) — The Replay Shows What A Program Did (why a campaign unit did what it did, a halt shown where it happened) | `test_browser_walks.py` with `campaign_study.cjs`: the card a unit acted on told by a word and a sign beside its ticks and its order, no card and no trace of an opposing unit, the C with what ran on request, a unit asleep, and the card a unit halted in |
| `web-interface`, `campaign-army` and `campaign-progress` end to end (the `campaign-mode` change) | `test_browser_walks.py` with `campaign_levels.cjs`: a player registers, designs each level's reference army and wins all eight with every star, and the games listed by the registry are the games there were |
| `web-interface` (the `campaign-mode` change) — The Campaign Can Be Played From The Keyboard | `test_browser_walks.py` with `campaign_levels.cjs`, which with `keys` uses no pointer: signing in, designing a type, building its cards, taking a unit back and placing it, choosing the flag carrier, fighting and stepping through the fight; and `campaign_order.cjs` for the cards' order |
| `web-interface` (the `campaign-one-screen` change) — Nothing In The Campaign Scrolls | `test_browser_walks.py` with `campaign_fits.cjs`: at six sizes from 360 by 640 to 1366 by 600, with eight types and sixteen cards, every state of a level and the map holding no more than it has room for, nothing outside the window and no button under anything; with every level won, twenty types and the doctrines too. `campaign_enlarged.cjs`: a window too small and letters twice their size, where the page scrolls and everything can be reached |
| `web-interface` (the `campaign-one-screen` change) — What Does Not Fit Is On Another Page | `test_browser_walks.py` with `pages.cjs`, on a page made for it: uneven rows seen once and in order, no more and no fewer than fit, none side by side divided, one page with no button, and the row in use in sight when the window changes. `campaign_fits.cjs` sees every row of every state once; `campaign_sides.cjs` has a new card in sight and each type keep its page |
| `web-interface` (the `campaign-one-screen` change) — A Narrow Level Has Two Sides, A Press Flips To What It Asks For, What Is Opened Takes The Workshop's Place, and The Board's Side Can Be Played From | `test_browser_walks.py` with `campaign_sides.cjs`: the buttons in one place on both sides and none to flip in a wide window, each side as it was left, what flips and what does not, each thing opened alone and put away to where it was opened from, a type chosen and placed without leaving the board, a card taken across pages by mouse and keyboard, a press answered within 100 ms, and a lost server. `campaign_order.cjs` takes one across pages with a finger. `campaign_levels.cjs` with `phone` plays a level at 360 by 640, by finger and from the keyboard alone |
| `web-interface` (the `beat-clock` change) — Units Slide Between Neighbouring Turns, A Slide Survives A Redraw, and A Fight Is Marked When The Units Arrive | `test_browser_walks.py` with `movement.cjs`, which looks at every frame: units between two squares on a step forward or back and in a fight, none on going further or in stillness, a slide that a redraw neither begins again nor cuts short, and marks that come as the units do with their words there before |
| `web-interface` (the `beat-clock` change) — Playback Keeps A Steady Beat, A Late Turn Waits For The Next Beat, and Playback Waits While The Page Is Hidden | `test_beat.py`, which runs `beat.js` on a clock of its own: thirty turns with no drift at every speed, and a late turn on the next beat; `movement.cjs`: thirty turns with every answer slow, each within a tenth of a second of its beat, a change of speed, a change of whose knowledge is shown, and a hidden page; `campaign_showing.cjs` for a slow turn in a fight |
| `game-sound` (the `sound-effects` change) — Fighting Is Heard Where It Is Seen, A Turn Is Heard Once And Going Forward, A Crowded Turn Is Still Clear, and Only What The Viewer Is Told Is Heard | `test_sounds.py` for which sounds a turn has: one a square, the flag first, four at most, the same each time; `test_browser_walks.py` with `sounds.cjs`: each heard as its square is marked, none for a step back, a scrub, a jump or a redraw, and nothing for a seat of a fight between two others; with `limits.cjs`: sixteen fights, a flag and a win at once without distortion |
| `game-sound` (the `sound-effects` change) — A Result Is Heard When It Is Told, What Is Pressed Is Heard, and Sound Waits For The First Press | `sounds.cjs`: a win heard last and once, a skipped one heard alone, a loss, a draw and a stalemate; a button by key, a value, a square, a unit picked up, put down, dragged and refused, on a level and in the armoury; no audio made before a press, and the first press heard |
| `game-sound` (the `sound-effects` and `soundtrack` changes) — The Volume Is Within Reach On Every Screen, Sound Is Turned Off With One Key, The Browser Remembers The Volume, Music And Effects Have Their Own Volumes, and Nothing Depends On Sound | `sounds.cjs`, at two sizes of window: settings opened over a board that stays where it is, a volume held while a fight waits behind it, `M` on every screen and not in a field, no word of `M` on a phone, a reload, a hidden page, and a browser with no audio; `music.cjs` for music turned down to nothing and up again |
| `soundtrack` (the `soundtrack` change) — Units Move On The Beat, The Tempo Never Changes, and A Fight Begins On The Beat | `test_browser_walks.py` with `music.cjs`: seventy turns within 50 ms of a kick, but for the odd slow draw, with strikes halfway between, every speed, a turn held back, music brought in while turns play, the audio taken away, and an audio clock that stands still; `test_music.py` for two clocks that run apart |
| `soundtrack` (the `soundtrack` and `classical-soundtrack` changes) — Music Plays In The Campaign And The Replay, The Music Fills Out When Turns Play, The Music Answers The Fighting, The Music Does Not Give Away The End, and The Music Bears Repeating | `music.cjs`: each screen with it and without, the kick in with the first turn and out within a bar, and room made for each explosion; `test_music.py`: the parts there are with turns and with fighting, the theme thin without them, no import by which `music.js` could ask what is to come, two fights alike for ten turns sounding alike for those ten, and no eight bars of any theme followed by the same eight |
| `soundtrack` (the `classical-soundtrack` change) — Every Level Has A Composer's Theme, Other Screens Shuffle The Themes, A Fight Begins Its Theme From The First Note, and Every Theme Suits The Sounds Of The Game | `music.cjs`: each level opened has its own within a bar, the map and a replay keep the shuffle's, and a replay and two fights running begin the theme with their first turn over a beat that does not shift; `test_music.py`: Workshop's eight composers, two hundred rounds of the shuffle, five minutes of it on a stand-in clock, a fight begun on any beat of any theme with nothing held over, and no note outside the key but those a theme lists |
| `soundtrack` (the `smooth-held-chords` change) — The Held Chords Do Not Whine | `test_sounds.py`: the voice they are held on has nothing above sixteen times its note, and is as loud as the triangle; `test_music.py`: every chord of every theme is on that voice, with turns, with fighting and without, and nothing else is |

What is still checked by hand is how the sounds and the music sound, with
`tests/browser/listen.html`, and the replay as a thing watched: that the
speed keys feel right, and
that the known board reads as a map rather than as a broken one. The
arithmetic of the pricing is not among those: the browser's listing is
nothing but the server's answer to `POST /_/program/check` drawn, and
`test_static_serving.py` holds the editor to drawing that answer and no
pricing of its own.

## A series of games is evidence, and is held to it

The `default-board-series` change played twenty games on the game's own
defaults (`matches/RESULTS-DEFAULT-BOARD.md`) and stated what a series has to
keep to count as evidence, as the `match-series` capability.

| Requirement | Held by |
|---|---|
| `match-series` — A Game Is Played Through The Real Roles | `matches/arena.py` launches the roles as subprocesses of the running interpreter and types at their prompts: `bgcserver` registers the seats and commits, each `bgcclient` types its doctrine's setup and commits, and the record is read back at a `bgcobserver` prompt once the game is over; `test_match_harness.py`'s slow test plays a game that way and reads what the roles said |
| `match-series` — A Bot Is Given Its Own View And Nothing Else | `test_match_harness.py`, for the six subjects a seat's view is assembled from and the error when one is missing, for a doctrine being data and nothing under `bots/` being code, and for the same file setting up the same seat with the same commands twice; the harness reads the record only after the outcome |
| `match-series` — A Series Is Played On The Game's Defaults | `test_match_harness.py`'s slow test, which plays Garrison against Garrison and reads `8x8`, `320` and the halves back from the log; the harness sends `add player` and `commit` and nothing else |
| `match-series` — The Outcome Is Read From The Game | `test_match_harness.py`, for a seat's status read from the record's own list of the eliminated, for a wall not being counted in play, and for Garrison against Garrison stopping undecided on its first repeated state - in process, and through the roles |
| `match-series` — Every Game Leaves A Record That Can Be Checked | the log, the roles' transcripts and the history each game writes under `matches/logs/`; `matches/check_records.py` reads them back, and the slow test runs it on the game it played; the series script skips a game whose log ends in an outcome |
| `match-series` — A Series Write-Up Says What It Was Played Under | `matches/RESULTS-ARMY-THAT-PLAYS.md` at its head; the seven earlier write-ups carry the superseded notice |

The doctrines are held to the game before a game is played: every type a
doctrine fields is run through `UnitType` with its program, every program
through `Program`, the army costed against the budget, placed inside its
half of an 8 x 8 board with no square twice, and checked for exactly one
carrier; and each doctrine is then played against the Garrison in process,
through the same service calls the client makes, and every turn's traces
read for a controller stopped at its cap - the one thing a listing cannot
prove, because a program's longest path is not its straight run. A
controller stopped for want of energy is the fight's doing and is told
apart by the unit's energy as the turn began.

One thing the harness could not take from the game: `bgcserver -g <n>` on a
number nobody has created opens an *unsized* game, and the 8 x 8 default of
`default-army` is given only where a game is created through the registry,
which is what the lobby does. The harness creates its game through that same
call rather than typing `set board 8 8`, so that it restates no default. That
the two ways of starting a game differ in this is recorded under **Known
divergences** as number 31.

## How deep the game is, is measured

The `add-depth-meter` change added `matches/depth.py`, which breeds armies of
cards at equal points, fights them with the game's own rules and prints its
figures, as the `depth-meter` capability. The `give-the-meter-a-bench` change
added the bench of plain armies under `matches/bench/`, held the doctrines the
game ships back from the breeding, put both in the round robin, and added the
sixth figure, Bench. It has every new army of a run fight the bench, and a
run begin from fresh armies alone. That is the fourth of four ways of breeding
that were judged on eight readings: `matches/RESULTS-BENCH.md` is the judging,
and `test_every_figure_the_judging_gives_of_a_reading_is_in_its_folder`,
`test_the_rule_of_the_judging_is_counted_from_its_readings` and
`test_what_the_judging_says_each_way_bred_is_in_its_folder` hold it to the
folders of those readings. Every test named here is in
`tests/test_depth_meter.py`, on both backends.

| Requirement | Held by |
|---|---|
| `depth-meter` — A Reading Is Taken By One Command On The Game's Defaults | `test_a_reading_is_taken_by_one_command`, a small reading taken from the command line; `test_the_command_says_what_it_takes`, for what `--help` names and that nothing said is the usual size at the default budget; `test_a_budget_given_to_the_command_is_what_every_army_has`; `test_a_reading_leaves_the_game_as_it_was`, for every file under `src/` and for where the game keeps its games |
| `depth-meter` — An Army Of A Reading Is One The Game Accepts | `test_every_fresh_army_is_one_the_game_accepts` and `test_every_changed_army_is_one_the_game_accepts`, a thousand of each asked of the game; `test_a_change_that_costs_too_much_is_not_fought_as_it_is`; `test_an_entrant_the_game_refuses_stops_the_reading`; and for the game's own words, `test_an_army_over_budget_is_refused_in_the_games_words`, `test_a_unit_outside_its_half_is_refused_in_the_games_words`, `test_an_army_with_no_flag_is_refused_in_the_games_words`, `test_a_statistic_out_of_range_is_refused_in_the_games_words`, `test_a_program_that_does_not_fit_its_compute_is_refused` and `test_a_refused_army_is_fought_by_nobody_and_nothing_is_kept` |
| `depth-meter` — Breeding Reaches Every Kind Of Army The Cards Allow | `test_fresh_armies_are_of_every_kind_the_meter_names` and `test_fresh_armies_begin_from_the_stock_types`, over a thousand fresh armies; `test_every_card_of_the_vocabulary_has_been_held`, `test_every_kind_of_change_has_been_made` and `test_changes_reach_what_a_fresh_army_never_is`, over one army changed a thousand times |
| `depth-meter` — A Fight Is The Game's | `test_a_fight_of_two_armies_answers_who_won_and_on_which_turn`; `test_a_levels_solution_ends_against_its_opponent_as_the_level_does`, for four levels whose opponent is written out as an army; `test_a_fight_that_stops_undecided_has_no_winner` and `test_a_fight_both_flags_fall_in_is_drawn_and_has_no_winner`; `test_a_result_of_a_reading_is_what_the_game_says_of_that_fight`; `test_an_army_written_out_as_a_doctrine_fields_what_the_reading_fought`; and the slow `test_bred_armies_played_through_the_roles_end_as_the_reading_says`, which has `matches/arena.py` play a pairing of bred armies from either seat |
| `depth-meter` — Every Pairing Is Fought From Both Seats | `test_who_won_a_pairing_and_whether_its_fights_agreed`, the rule on results written by hand; `test_a_pairing_is_fought_once_from_each_seat`; `test_every_army_fights_every_other_from_both_seats`; `test_fair_and_decided_are_counted_from_the_round_robin`; `test_where_the_seat_decides_every_pairing_changes_with_it` |
| `depth-meter` — Armies Are Bred In Runs That Never Meet | `test_a_new_army_fights_the_newest_champions_and_some_of_the_old`; `test_the_champion_wins_most_and_loses_least`; `test_a_run_begins_against_one_fresh_army_that_is_no_champion`; `test_a_run_bred_alone_and_beside_another_has_the_same_champions`; `test_a_reading_is_of_two_runs_or_more_each_from_its_own_seed`; for the bench, `test_a_new_army_fights_every_army_of_the_bench_and_then_its_champions`, in generations 1, 2 and 20; `test_the_score_is_counted_over_the_bench_and_the_champions` and `test_the_newest_champion_still_decides_between_two_that_are_level`; `test_the_new_armies_of_a_first_generation_are_all_fresh` and `test_a_bench_may_be_more_armies_than_a_generation_has_new_ones`; `test_a_run_bred_against_the_bench_is_the_same_beside_another`; `test_with_no_bench_a_run_is_bred_against_its_own_champions_alone`; `test_the_breeding_kept_is_the_fourth_and_there_is_no_other`; and on the game, `test_a_small_reading_fights_the_bench_and_begins_from_fresh_armies` |
| `depth-meter` — The Champions Fight A Round Robin | `test_a_band_is_twice_as_long_as_the_one_before`; `test_champions_of_every_band_of_every_run_fight_the_round_robin`; `test_a_usual_reading_is_four_runs_of_63_generations`, for the hundred armies of six bands; `test_the_bench_and_the_armies_held_back_fight_the_round_robin_in_no_band`, on a made-up game, and `test_every_result_of_the_round_robin_is_written`, for the eighteen armies of a small reading of the game, each against every other from both seats |
| `depth-meter` — Depth Is Counted In Tiers Against Runs Never Met | `test_a_game_that_climbs_has_a_tier_at_every_band`; `test_a_gentle_slope_makes_every_second_band_a_tier`; `test_exactly_twice_as_often_is_a_tier_and_less_is_not`; `test_a_comparison_of_fewer_than_twenty_is_too_small_to_say`; `test_a_bands_own_run_does_not_count` |
| `depth-meter` — Counters Are Counted | `test_three_that_beat_each_other_in_a_circle_are_circular`; `test_a_three_with_a_pairing_nobody_won_is_not_counted_either_way`; `test_counters_are_given_for_all_champions_and_for_the_last_band` |
| `depth-meter` — The Best All-Rounder And The Mix Are Given | `test_one_army_that_beats_all_is_the_best_and_the_whole_mix`; `test_the_best_record_is_most_won_less_lost_then_fewest_lost`; `test_three_in_a_circle_share_the_mix_about_a_third_each`; `test_no_army_does_better_than_evenly_against_the_mix`; `test_every_figure_is_printed_with_the_counts_it_comes_from` |
| `depth-meter` — The Same Seeds Give The Same Reading | `test_a_reading_is_the_same_on_one_worker_and_on_four_and_twice` and `test_the_same_bench_gives_the_same_reading_and_another_gives_another`, on a made-up game; `test_the_same_seeds_give_the_same_reading_of_the_game` and `test_the_same_seeds_sizes_and_bench_give_the_same_reading_of_the_game`, on this one; `test_fights_are_read_back_in_the_order_they_were_handed_out`; `test_a_seed_draws_the_same_whatever_it_is_asked_for`, `test_the_same_seed_draws_the_same_fresh_armies` and `test_the_same_seed_makes_the_same_changes` |
| `depth-meter` — A Reading Says What It Was Taken Under | `test_a_reading_says_what_it_was_taken_under`, for the folder a reading writes, and `test_a_reading_names_the_game_as_it_was_before_its_first_fight`; `test_the_write_up_says_at_its_head_what_it_was_taken_under`, for the commit, the breeding, the bench and the armies held back by name, the sizes, the seeds and the fights; `test_the_write_up_says_at_its_head_where_the_champions_are_short`; and `test_what_the_write_up_says_is_in_the_folder_kept_beside_it`, for `matches/RESULTS-DEPTH.md` and the two readings kept under `matches/depth/`, each of 111 armies and 12,210 fights; `test_the_write_up_is_of_todays_rules_or_says_that_it_is_not`, which asks the game of every army kept and fights some of the results again; `test_the_write_up_is_of_todays_bench_or_says_that_it_is_not`, for each army of the bench and each held back being kept as it was fought and the same as today's file, with `test_an_army_of_a_bench_that_has_changed_since_is_found` |
| `depth-meter` — Armies Are Written As Files And May Be Entered | `test_every_army_of_the_round_robin_is_written_as_a_file`; `test_every_result_of_the_round_robin_is_written`; `test_an_army_is_read_back_from_its_file_as_it_was_written`; `test_a_champions_file_entered_in_another_reading_fights_as_it_did`; `test_an_army_in_c_is_placed_and_the_tiers_are_as_without_it`, with the Lancers the game ships as a doctrine; `test_an_army_that_was_entered_is_in_no_band_and_counts_toward_no_tier` |
| `depth-meter` — The Meter Is Proven On Games Whose Depth Is Known | `test_all_ladder_reads_a_tier_at_every_band_and_no_counter`, `test_all_counters_reads_no_tier_and_every_three_circular` and `test_levels_and_styles_reads_tiers_and_counters_both`, each a usual reading of a game in `tests/made_up_games.py`; `test_a_bench_on_the_ladder_begins_no_run_and_is_left_behind` and `test_an_army_held_back_is_met_by_no_run_and_may_be_out_of_reach`, where the higher number wins |
| `depth-meter` — A Bench Of Plain Armies Is Kept | `test_the_bench_is_plain_armies_of_cards_the_game_accepts`, for the five files under `matches/bench/`; `test_every_army_of_the_bench_loses_to_another_of_it`; `test_the_bench_and_the_doctrines_the_game_ships_take_part`, for a reading at the default budget; `test_a_bench_army_the_game_refuses_at_the_budget_takes_no_part`; `test_a_budget_given_to_the_command_is_what_every_army_has`, for a reading at 100 points, which no army of the bench takes part in and which says so |
| `depth-meter` — The Doctrines The Game Ships Are Held Back | `test_the_bench_and_the_doctrines_the_game_ships_take_part`, for the six doctrines that have units of their own, each written as it was fought; `test_every_result_of_the_round_robin_is_written`, for each fighting every champion, every army of the bench and every other doctrine; `test_an_army_held_back_is_met_by_no_run_and_may_be_out_of_reach`, for no fight of the breeding having one in it; `test_a_small_reading_fights_the_bench_and_begins_from_fresh_armies`, for the fights of the breeding being those with the bench and the champions and no more |
| `depth-meter` — The Bench And The Armies Held Back Stand In No Band | `test_the_bench_and_the_armies_held_back_fight_the_round_robin_in_no_band`; `test_tiers_and_counters_are_what_they_are_without_the_bench`, the same champions counted with them and without; `test_bench_is_printed_with_the_counts_it_comes_from`, for each listed with the pairings it won and lost and its place |
| `depth-meter` — A Reading Says How Its Last Band Stands Against Plain Play | `test_bench_is_the_pairings_the_last_band_won_and_lost` and `test_with_no_bench_and_nothing_held_back_there_is_nothing_to_count`, round robins written by hand; `test_a_reading_says_at_its_head_where_its_champions_are_short` and `test_a_reading_with_nothing_to_set_its_last_band_against_says_so`, for what is printed of them; `test_bench_is_printed_with_the_counts_it_comes_from`, a small reading of the game counted again from its fights |

What the tests cannot hold is the reading itself: how deep the game is, is the
question, and `matches/RESULTS-DEPTH.md` is the answer so far. Its two
readings were bred against the bench. In both the champions of the last band
are past plain play, having won 67 pairings and lost 36 against the bench in
one and won 86 and lost 16 in the other, and each found one tier of five. The
first readings, bred with no bench, found two tiers each among champions that
lost to it. A usual reading takes an hour or more and is taken by hand, once
for each change to the rules; the tests run the small size and the made-up
games. `README.md` gives the commands, and
`test_the_commands_the_readme_gives_run_as_written` runs those that take
seconds.

## Known divergences

The specs describe intended behaviour. The following are places where the
implementation diverged from them. Each was reproduced against
`src/board_game_concept/` rather than inferred from reading, and all have since
been fixed, so the specs under `openspec/specs/` describe the behaviour the code
now has.

The first three were reported as issues. Numbers 4 to 10 were found by writing
the scenarios in `player-client`, `game-server` and `game-observer` out as tests
— one per scenario, driving each role as a subprocess — before the
`split-into-layers` change began moving anything; each names the scenario that
found it, and each has a test in `tests/test_cli_*_surface.py`. Number 11 was
found by playing a game.

Numbers 12 to 21 were found by reading the specs and the source back as one set
of rules, which is `GAME_RULES.md`, and reproducing each candidate against the
code rather than inferring it. All were fixed by the `fix-rules-defects` change.
Numbers 22 and 23 were found afterwards, one by playing a game through the
console scripts and one by questioning a rule. Number 30 was found the same way,
by playing a two-player game over the HTTP tier.
The gap that let the worst of them survive 227 passing tests is that nothing
played a game on past a unit's death; `tests/test_full_game.py` does.

Every change named below is archived under `openspec/changes/archive/`.

### 1. Deploying onto an occupied square crashes (issue #1) — fixed

`UnitType.preCommit` and `UnitType.commit` raised an uncaught `AssertionError`
(`can't add <name> to board at (x,y)`) when a unit was deployed onto a square
that already held one, which propagated out of turn resolution and terminated
the session rather than being reported.

Addressed by the `fix-combat-stalemate-hang` change. Deploying a brand new unit
onto a square that is already taken — or already claimed by a unit waiting to be
placed, which is the case the issue reports — is illegal, and `Board.add` now
refuses it before any state is mutated. The client reports the refusal and stays
usable; the server logs it and resolves the turn without that order. Moving onto
an occupied square is unaffected: that is combat, and stays legal.

The refusal is reported back to the player who gave the order. The server
publishes what it refused as `players/<number>_rejected.yaml` and the client
prints it before taking the next command, naming the unit, its square and the
reason. The refused unit is dropped rather than held, so the player is free to
place it somewhere else on a later turn.

### 2. A contest neither unit can win hangs the server (issue #2) — fixed

`UnitType.commit` looped `while unit_count > 1`, and `unit_count` only decreased
when a unit was destroyed. Two units that contested a square but could not damage
each other — for example, both with energy below their attack value — never
reduced the count, and the loop never terminated. This was an unbounded spin,
not a slow turn: the server stopped making progress.

Reproduction: two units with energy below their attack value moved into the same
square.

Addressed by the `fix-combat-stalemate-hang` change: combat ends when a round
lands no attacks, and an undecided contest returns every unit that moved in to
the square it came from, so nobody wins the square. The same change fixes a
survivor-count bug that emptied a contested square out from under a unit that
was still standing, and stops units destroyed in an earlier round from attacking in
later ones.

### 3. A unit seen more than once crashed the client (issue #3) — fixed

`visibility` requires contact to reveal an enemy unit to the player who made it.
Contact was recorded once per attack rather than once per unit, so two units
that fought over several rounds recorded each other many times; the per-player
view then named the enemy once per contact, and the client died restoring a unit
it had already restored. The report the player saw was misleading twice over:
`Board.add`'s duplicate-name assertion interpolated `player.name` while `Player`
defines only `number`, so evaluating the message raised
`AttributeError: 'Player' object has no attribute 'name'` over the top of it.

Reproduction: two units with more health than one round of attacks can spend
moved into the same square, and a client for either player was then started.

Addressed by the `fix-duplicate-seen-units` change: contact is recorded once per
unit, a view names each unit it reveals once, restoring a unit the board already
holds puts the saved state back into it rather than failing, and the
duplicate-name error names the player by number.

### 4. A bare `add` or `load` kills the server — fixed

`game-server` requires the server to report that one argument is required when
`add player`, `load board` or `load player` is given the wrong number of them.
The arity guard on both verbs tested `len(tokens) == 2`, which is true of
`add player` but not of a bare `add`, so the shorter form fell past the guard to
`tokens[1]` and raised an uncaught `IndexError` that ended the session. The same
guard meant `add player` and `load player` — the case it was presumably written
for — reported a generic "invalid add command" instead of the arity message the
scenario asks for.

Reproduction: `add` or `load` alone at the server prompt.

Addressed by the `split-into-layers` change: the guard tests `len(tokens) < 2`,
so a bare verb is reported and each subcommand reaches its own arity check.

Found by: `game-server` — Registering Players / Wrong argument count, and
Loading Configuration From Files / Wrong argument count.

### 5. `show players` dies on a field nothing sets — fixed

`game-server` requires `show players` to list the registered players. It printed
an `email` field instead, which nothing anywhere sets: not `add player`, not
`load player`, not `GameData.load`. The only other trace of the idea was an empty
`add_player(name, email)` stub. With no players registered the loop body never
ran and the command appeared to work, so the `KeyError` surfaced only once the
game had a player in it — which is to say, always in a real game and never in a
smoke test.

Reproduction: `add player 1`, then `show players`.

Addressed by the `split-into-layers` change: the command prints the player
number, as the client and observer already did, and the stub is removed.

### 6. A board dimension below the minimum is reported as non-numeric — fixed

`game-server` requires a dimension below 2 to be reported as needing to be
greater than 1. `Board` asserts its own limits, and the constructor call sat
inside a `try` whose `except BaseException` reported "x and y must be a
numbers", so an out-of-range dimension was reported as though it were not a
number at all. The two checks written for the case, below that block, were
unreachable.

Reproduction: `set board 1 1`.

Addressed by the `split-into-layers` change: the dimensions are parsed, then
range checked, then used to construct the board, and the board is left to report
its own upper limit.

### 7. A unit a player has just deployed is invisible to them — fixed

`player-client` requires `show units` to list the player's own units and
`add unit` to place one. The client draws the view the server last published in
preference to its own board, so a unit deployed during setup appeared in neither
`show board` nor `show units` until a turn containing it had been resolved. Its
owner had no way to see what they had placed.

That precedence is deliberate and could not simply be reversed: the published
view is what limits a player's visibility, while the client holds the whole board
in memory, so drawing the local board instead would have shown every player every
enemy position.

Reproduction: deploy a unit in a game the server has already committed, then
`show board`.

Addressed by the `split-into-layers` change: a unit the player deploys is added
to the published view as well as to the local board. Only the player's own unit
is mirrored, so nothing the server has not already revealed becomes visible.

### 8. A game set up with `load player` cannot be reopened — fixed

`game-observer` requires the observer to open a game and display it. A player
file records its number as an integer, while `UnitType.dump` writes that number
back into `data/units.yaml` as a quoted string. A game set up through
`load player` was therefore keyed by integers but described by unit records
naming strings, and rebuilding the board looked each unit's player up under a key
that was not there, raising `KeyError`.

The observer died on startup. The server would have died the same way on its next
load, one commit barrier past the point any test had reached, so the crash lived
behind a passing suite.

Reproduction: `load player player_1.yaml`, `commit`, then start the observer
against that game.

Addressed by the `split-into-layers` change: player numbers are converted to
integers at every point they are read — the server prompt, a loaded player file,
a unit dump and the client's argument — and `Player` asserts that it holds one,
so the two ways of creating a game can no longer disagree about what a player is
called.

### 9. The packaged console scripts cannot start anything — fixed

`player-client`, `game-server` and `game-observer` each require their role to
start when invoked with its arguments. `pyproject.toml` declares
`bgcserver`, `bgcclient` and `bgcobserver` as the way to
invoke them, and every one of those raised
`TypeError: main() missing 1 required positional argument: 'argv'` and stopped.
Each role's `main` took `argv`, while the console script setuptools generates
calls it with nothing. Only launching the module files directly, as the tests
did, ever worked.

Reproduction: `pip install -e .`, then run `bgcserver`.

Addressed by the `split-into-layers` change: `main` defaults its argument to
`sys.argv`. Each role now has a test that calls `main()` with no arguments the
way the generated wrapper does.

### 10. Loading a game races the server deleting orders — fixed

`game-persistence` requires the server to remove each player's pending order
file once it has resolved a turn, and requires a client loading a game to
notice its own orders are still pending. Loading opened every file in the
players directory and then decided what it was by searching the repr of the
open file object for a substring of its name — so it opened files it only
meant to skip, including the order files the server deletes as it resolves.
A file listed a moment earlier could be gone by the time it was opened, and
the load died of `FileNotFoundError`.

The window is small, which is why this never showed while both sides waited
whole seconds for each other. Signalling closed those gaps and the race began
to fire.

Reproduction: run a client through a commit while the server resolves the turn,
repeatedly.

Addressed by the `split-into-layers` change: a file is classified by its name,
so the files that are only skipped are never opened, and the two that are read
tolerate having been removed since the directory was listed. Matching on the
name also made the match exact, where searching for a substring meant
`commit_1` matched `commit_11` and one player could be mistaken for another.

### 11. Starting a fight was the one move nobody paid for — fixed

`unit-movement` requires every resolved move to be charged `E // 100 + 1` and
refused when the unit cannot pay. `UnitType.preCommit` resolves a move down one
of three branches, chosen by what stands on the destination square. Two of them
charged for the move. The third — moving onto a square a unit is standing on,
which is how a fight starts — tested that the mover had the energy to attack
and then moved it for nothing.

A unit crossing open ground paid for every step; one that kept meeting
opponents advanced for free. Two units walking toward each other along a row
finished having paid different amounts for the same journey, decided by which
of them the turn resolved first.

Reproduction: put two units a few squares apart on one row, order them toward
each other for three turns, and compare their energy.

Addressed by the `charge-for-engaging` change: engaging is charged like any
other move, and is refused when the mover cannot pay, as well as when it has
too little energy to attack. `unit-movement` gains a scenario saying so, since
the requirement covering it was general enough to be read as not applying.

### 12. Destroyed units came back to life (`Q1`) — fixed

A unit is a shallow copy of its type, and a type's state is `INITIAL`, which
means *waiting to be deployed*. Restoring a saved game never set the state, so
every restored unit — destroyed ones included — came back in it. A client
republished all of its units as its orders each turn, so a destroyed unit went
out as a deployment order; the server refused it while the square it died on was
occupied, and the first turn that square was empty when orders were applied, it
created the unit again at full health and full energy.

`Board.add` made it worse: it appended the unit to `board.units` *before*
checking for a duplicate name, so even the refused case left a live unit behind
that the next turn deployed.

Reproduction: two units of equal statistics destroy each other; play one more
turn in which nothing moves onto that square. Both paths were confirmed — the
duplicate-name path via mutual destruction, and the free-square path via a
killer that walks away.

Addressed in three places, so no single path can resurrect a unit: restoring
sets the state explicitly and never to `INITIAL`; a player publishes orders only
for units in play; and the server refuses any order naming a unit it holds as
destroyed. `Board.add` now validates everything before it registers anything.

### 13. A player was told about a dead unit every turn, forever (`Q2`) — fixed

The same root cause. From the turn a unit died, its owner saw
`1 order(s) rejected last turn: x1 at (1,0): unit x1 already exists` at every
prompt, filling the only channel the server has for telling a player anything.

### 14. Turn resolution followed registration order (`Q3`) — fixed

`Board.commit` resolved each unit's move against a live board, so what a unit
found at its destination depended on whether the unit standing there had already
moved. `turn-commit` opens by promising that no player's orders are applied
before another's; registration order quietly broke it.

Reproduction: a brute-force search over 4000 random two- and three-unit
scenarios, comparing the final state across every permutation of registration
order, found 93 that diverged. The clearest: a unit follows another into the
square it is leaving, and whether it gets there depends on which was resolved
first.

Addressed by the `fix-rules-defects` change: movement is planned against the
board as the turn began and then applied all at once, in the board rather than
in each unit. `tests/test_rules_defects.py` asserts that the same orders on the
same board give the same result whatever order the units were registered in.

### 15. Two units ordered at each other passed straight through (`Q3`) — fixed

A consequence of the same design. The first unit "engaged" the second, and then
the second's own order was resolved and it walked out of the engagement into the
square the first had just left. They swapped squares, no damage was dealt, and —
because no attack was exchanged — neither player learned the other unit existed.

Addressed by the `fix-rules-defects` change: two units ordered into each other's
squares collide. Neither completes its move, both pay, and they fight where they
stand; the survivor completes the move.

`SPEC_COVERAGE.md` previously listed this under "Unspecified, and worth
deciding". It is specified now, in `unit-movement`.

### 16. The movement cost formula never varied (`Q4`) — fixed

`unit-movement` charged `energy // 100 + 1`. Energy is capped at 100, so the
first term is zero for every unit that has spent anything: the cost was always
1, except 2 from exactly 100. The formula read as though it scaled with
something and never did.

Addressed by the `fix-rules-defects` change: a move costs 1. The vestigial
`speed` statistic still described in a comment in `unit.py`, from a design that
no longer exists anywhere in the code, went with it.

The flat 1 has since been replaced twice. The `move-costs-max-health` change
charged a move the moving unit's maximum health, so the cost did scale with the
design — with the one statistic that was already there. Twenty games under that
rule (`matches/RESULTS-MOVE-COSTS-HEALTH.md`) showed the slope was far too
steep: at a rest rate of 1 a turn a ten-health unit bought a square every ten
turns, and armies that wanted to engage could not afford to arrive. The
`move-costs-a-quarter-of-health` change keeps the scaling and reduces the rate
to a quarter of the health, rounded up, so the fare is 1, 2 or 3 rather than 1
to 10. A type that is not a wall must be designed holding at least its movement
cost in energy, or it could never afford a square.

The formula now varies with the design, which is what `Q4` was asking for, and
it varies in steps rather than continuously: health 1 to 4 all pay 1. That is
the price of a fare that fits in three values while health fits in ten, and
`GAME_RULES.md` R4.3 prints the whole mapping rather than leaving it to be
worked out.

### 17. Hidden information was hidden only when drawn (`Q5`) — fixed

The client loaded `data/units.yaml` — the record of every unit and its position
— and filtered it at the point of display. The unfiltered board was in memory
and the file was readable on disk. `show types` did not filter at all: it listed
every registered player's types, so a player who had met nobody could read the
enemy's whole army design.

Reproduction: set up a two-player game, resolve one turn, run `show types` as
player 1.

Addressed by the `fix-rules-defects` change: a player's session reads only its
own published view and its own player file, and holds one board rather than two.
An enemy type arrives with the unit that carried it into contact, so a type is
disclosed on the same terms as the unit. `visibility` gains a requirement saying
that hiding a unit when it is drawn is not sufficient.

### 18. A shared unit name made your own order unanswerable (`Q6`) — fixed

`board-model` guarantees that two players may reuse a unit name. `order_move`
looked a unit up by name across all players, took the first match, and only then
checked ownership, so the player whose unit was registered second was refused
with "can't move units belonging to other players". The server registers players
in ascending order, so it was always the higher-numbered player.

Reproduction: two players each deploy a unit called `scout`; player 2 orders
`move scout east`.

Addressed by the `fix-rules-defects` change: the lookup is scoped to the
ordering player, which `getUnitByName` already supported.

### 19. Failed moves were dropped in silence (`Q9`, `Q11`) — fixed

`game-persistence` builds a rejection channel so that a player "learns why an
order of theirs had no effect", and then the most common reasons never reached
it: a move nobody could pay for, a move off the board edge, and a contest that
ended undecided all left the unit where it was with no word to anyone. From the
player's side, "my unit didn't move" was indistinguishable from "the server
never got my order".

Addressed by the `fix-rules-defects` change: the movement phase emits an event
for each of them, and `turn.resolve` turns the ones that name a unit into
rejection entries. The engine still knows nothing about players' files.

### 20. A deployment tie was won by the lower player number (`Q12`) — fixed

`turn-commit` said only that the server "refuses one of the two". Which one was
decided by the order the server iterated players, which is player number
ascending: a fixed advantage to player 1, in a race neither player could see
they were in, since neither can see the other's units during setup.

Addressed by the `fix-rules-defects` change: both deployments are refused and
both players are told. It is the only rule that does not depend on reading
order.

### 21. Nothing counted turns, and no game could end (`Q7`, `Q16`) — fixed

`README.md`, `design.md` and `MODULE_DESCRIPTION.md` all described a win
condition. None existed: the server's turn cycle ran forever, and a player who
had been wiped out still held the commit barrier open for everyone else. The
three documents also disagreed about what a "functional" unit was —
`design.md` treated a unit out of energy as finished, which is the opposite of
what `combat-resolution` says.

Addressed by the `fix-rules-defects` change: a new `game-outcome` capability. A
player is eliminated when every unit they own is destroyed; an inert unit still
counts as alive, which settles the disagreement in `combat-resolution`'s favour.
**Since revised twice**, by `rest-walls-and-what-counts`. First a unit at zero
energy stopped counting, which settled the same disagreement in `design.md`'s
favour for the zero case. Then energy regeneration (R3.9) made zero a state a
unit passes through rather than the end of it, and the test became whether a
unit could ever act again: every unit counts however spent it is, and a
**wall** — a type designed with no energy — never does. The final answer is
`combat-resolution`'s for units that can recover and `design.md`'s for the one
kind that cannot. See R7.1.
The last player standing wins, simultaneous elimination is a draw, eliminated
players stop being waited for, and a decided game stops. Turns are numbered, and
the number is written with every record published for a turn.

### 22. A role read from a pipe spun forever at end of input — fixed

`read_command` read a line with `sys.stdin.readline()`, which returns the empty
string at end of input and a newline for a blank line. After stripping, the two
were the same string, so a role whose input had run dry was told there was
nothing to do, prompted again, and was told the same thing — forever, at
whatever speed the terminal could print.

It never showed to a person, who types `exit`. It made the roles unusable from a
script: piping a set of commands into a client ran them and then filled the pipe
with prompts.

Reproduction: `printf 'help\n' | bgcclient <game> 1`.

Addressed by the `end-session-on-eof` change: end of input comes back as the
`exit` command, which every role already ends on, so the fix reaches all three
without touching one of them. No capability had said what should happen at end
of input, so the loop was free to do the wrong thing; all three now have a
scenario saying it ends the session.

### 23. A crowd drained a unit at a rate decided by who was standing in it — fixed

`combat-resolution` charged a unit its attack value in energy "for each attack
it makes", and a unit in a contested square attacks every other unit in it. A
three-way fight therefore cost twice the energy per round, a four-way three
times, at a rate the unit did not choose and could not see coming.

The same per-opponent charge left a rule decided by list position: a unit that
could afford some but not all of its attacks struck whichever opponents came
first in the square. Three units with attack 2 and energy 2 — one strike each —
produced six different damage distributions across the six orderings of the
square. That is the same order-dependence number 14 removed from movement, one
layer down.

Reproduction: three units of attack 2, health 10 and energy 2 contesting one
square, resolved against every ordering of the square.

Addressed by the `charge-attack-once-per-round` change: a unit pays its attack
value once per round of a contest, however many it strikes, and a round is all
or nothing — so there is no half-paid round left to hand out and no tiebreak to
arbitrate. The same change writes the no-randomness invariant into `turn-commit`
and enforces it with `tests/test_determinism.py`, which found two narration
defects on its way past: whether a move read as "moves" or "engages" was decided
by which mover was placed first, and a head-on collision named its two units in
board order. Both are now decided from the plan rather than from loop order.

### 24. A session that ended before it committed lost everything it had done — fixed

Nothing a session did reached disk until it committed. `define_type` and
`deploy_unit` mutated the loaded game and wrote nothing; `order_move` set the
order on a unit held in memory. Only `commit` wrote, publishing the board as
orders and the player's types as their file. A client that died during setup —
or was closed, or lost its terminal — cost its owner every type they had
designed and every unit they had placed, with nothing on disk to show any of it
had happened. The same was true of the administrator's board and player list.

No requirement said the work had to survive, because no requirement had been
written about work that was not yet committed: `turn-commit` described
committing and `game-persistence` described what a commit publishes, and
between the two there was nothing.

Reproduction: define a type, deploy a unit, kill the client, and start it again
for the same game.

Addressed by the `draft-orders-and-explicit-commit` change: what a session has
done since it last committed is written down as it does it, as the commands
that did it, and put back when its owner reopens the game. A draft is private
to the session that made it, so making the work durable did not make an
opponent's deliberation visible; it belongs to one turn, so work left behind by
a session that ended mid-resolution is discarded rather than replayed into a
turn it was never meant for; and a command that can no longer be carried out is
dropped and reported rather than refusing to open the game.

The same change stopped inferring a commit from `players/<n>_units.yaml`
existing. That file meant "committed for this turn" only because the server
deletes it when it resolves one, so the fact lived in the absence of a
deletion. It is now recorded against a player and a turn, and spent when that
turn is resolved. Two things the inference had been doing unnoticed came out
with it: a turn that resolves without advancing the turn number — every turn in
which no unit reaches the board — would otherwise find the barrier still
satisfied by the commits that opened it and resolve for ever; and `load player`
relied on the server writing a loaded player's units as orders being what
committed them, since nobody types `commit` for a player who arrived in a file.

Held by `tests/test_server_client_integration.py::TestWorkSurvivesASession`,
`tests/test_draft_replay.py`, `tests/test_draft_recording.py`,
`tests/test_draft_serialisation.py`, `tests/test_draft_cli.py` and
`tests/test_commit_record.py`.

### 25. The observer was the administrator, and read its uncommitted setup — fixed

`bgcobserver.py` opened its session as player 0, and so did `bgcserver.py`.
`Game` decided what a session may see with `sees_everything = player_number ==
0`, so the two roles that differ in the most important way — one may change the
game and one may not — were the same identity to everything below the CLI. The
command line got away with it because they are different binaries with
different grammars: `cli/roles.py` simply did not give the observer the commands
that write, and nothing else enforced it.

Drafting made it visible. An observer opening a game read the administrator's
draft and held it as its own:

```
    administrator sets board 6 7, adds player 1, does NOT commit
    observer opens the same game
      → observer board size: (6, 7)
      → observer holds a draft of: ['set_board', 'add_player']
```

So the observer saw setup nobody had published, and a session meant to write
nothing was one recorded command away from writing into somebody else's draft.

Reproduction: size a board and register a player at the server prompt without
committing, then start an observer on the same game.

Addressed by the `give-the-observer-its-own-number` change: the observer is
1000, the administrator stays 0, and `service/identity.py` answers what each is
entitled to. The `== 0` tests turned out to be three different questions wearing
one test — may this session see everything, does it own units, must its number
be a registered player — which is why they became questions rather than a wider
comparison. `games.perform` now refuses a command from an identity that may not
change a game, so the refusal no longer depends on a role table the caller may
not go through.

Held by `tests/test_player_numbering.py` and `tests/test_identity_cli.py`.

### 26. Any number at all could be registered as a player — fixed

`add player` had no range check. `add player 0` registered the administrator as
a player of the game they were running, and `add player 1000` was accepted too,
which became a direct collision once 1000 meant the observer. `Player` asserted
only that a number was a non-negative integer, so `add player -1` raised an
`AssertionError` — and the roles catch `GameError`, so it escaped and **killed
the server**. That is the same class as number 4 above, which was fixed for a
bare `add` and left live for a negative number.

Reproduction: `add player -1` at the server prompt.

Addressed by the same change: `Player` states the range 1 to 999, as `Board`
already states its own limits, and the service turns the refusal into one a
caller can act on exactly as `set_board_size` does. The range is the domain's
because a player number arrives by three doors — the prompt, a loaded player
file, and a game read off disk — and a check at any one of them is a check the
others do not get. A game on disk holding a number that cannot be a player's is
reported as a game that cannot be read rather than opening into an unclear
state.

Held by `tests/test_player_numbering.py` and `tests/test_identity_cli.py`.

### 27. A player could stop waiting before the turn was published — fixed

A client waits for its turn by testing whether its own order file is still
there: `turn.wait_for_turn` blocks while `has_orders` is true, and
`Game.load` reads `unprocessed_moves` from the same file. Resolution deleted
that file near the start and published each player's view near the end, so a
client arriving inside the window never waited at all — it found no orders,
concluded the turn was over, and read a view belonging to the previous turn.

The wake at the end was always correct. What was wrong is that a client which
was not asleep for it had already been let go.

Caught in the act: a client that had just committed its only unit redrew an
empty board and then timed out waiting for that unit's symbol.

```
    bgcclient> commit complete
    waiting for turn to complete...
    bgcclient> +-+-+-+-+
               |#|#|#|#|          <- no units
               +-+-+-+-+
```

It showed twice in twenty-six runs of the suite. The ordering was unchanged
since the `split-into-layers` change, so neither drafting nor the observer's
numbering caused it; both only made it easier to see. This is the same file
being deleted while the turn is still being written that produced number 10
above.

Reproduction: commit a turn and read the committing player's view at the moment
their orders are removed.

Addressed by the `wake-a-player-when-the-turn-is-published` change: resolution
publishes everything the turn produced — the turn number, each player's file and
refusals, the record of every unit, and every player's view — and only then
removes the consumed orders. Nothing in that span reads an order file, because
orders are applied from what `load` put in memory, which is what makes the
deletion free to be last. The orders a `load player` file seeds for the *next*
turn are written after the removal rather than before it; a removal placed after
them erases them, and a game set up that way never gets its units onto the
board.

Held by `tests/test_turn_publication.py`, which asserts the order of the
operations one resolution performs rather than racing it, and fails in
milliseconds if the order is changed back.

**Not addressed**: a reader that holds no orders is gated by nothing, so the
administrator and the observer can still load while a file is midway through
being written. That is a different defect — the atomicity of one write rather
than the order of several — and its fix is writing to a temporary name and
renaming, not reordering.

### 28. Nothing stopped two processes using a game at once — fixed

The repository port had no lock. Divergence 10 above is the same defect
reported from one angle — a client loading a game raced the server deleting
orders and died of `FileNotFoundError` — and it was addressed by tolerating the
file being gone rather than by stopping the race. Number 27 closed one window by
reordering and said in as many words that the rest of the class stayed.

Two exposures were left, both ordinary. A reader could catch a file part way
through being written: the administrator and the observer hold no orders, so
nothing gated them, and either could load while `write_view` or `write_units`
was midway and get `UnreadableGame` on YAML that was valid a millisecond later.
And a writer could lose to another writer: `publish` writes an order file,
`resolve` deletes every order file, and which happened first was decided by
nothing. A crash between opening a file and finishing it left the game
unopenable, because every write truncated in place.

Reproduction: read a game's units while a turn is being resolved; or commit
while the server resolves.

Addressed by the `serialise-access-to-a-game` change. A game can be held: a
turn being resolved and a commit being published hold it for writing, reading it
holds it for reading, and waiting never holds it — a barrier waits for as long
as a player takes to decide, and a game held across that would be stopped rather
than protected. Holding is on the repository port rather than in the service
layer, so storage that keeps a game some other way holds it some other way; a
database would implement the same two words as a transaction. Every write now
replaces its file rather than emptying and refilling it, which closes the crash
that the lock cannot.

Held by `tests/test_storage_safety.py`, which proves the sharing rules between
two real processes rather than two threads, because an advisory lock is per
open file description and threads would not prove it.

**What this does not cover.** An advisory lock binds only those who ask for it,
so anything editing a game directory by hand ignores it — which is the contract
every process here already ran under. And the commit barrier is still two steps
for the command line: `wait_for_all_commits` loops outside the lock and
`resolve` takes it, so the check that releases the loop and the resolution it
authorises are not one indivisible act. What the lock buys is that the
resolution cannot be interleaved. A caller that must decide and act indivisibly
takes the lock and re-checks inside it, which the port now allows and which is
what an HTTP `POST /commit` will do.

### 29. A turn could be resolved on a barrier that was met a moment ago — fixed

Number 28 above closed the race between writers and left one thing open, and
said so: the question that authorises a resolution and the resolution itself
were still two acts. `wait_for_all_commits` looped until every player still in
the game had committed — outside any hold, as it must be, because it waits for
as long as a player takes to decide. It then returned, the server loaded the
game, and `resolve` took the game and resolved it. Nothing re-asked inside the
hold, so a resolution could be *begun* on a decision that was true a moment
earlier and was not true any more.

What could change in the gap was not exotic. Another resolution — a second
server started by accident, or one run by hand — took the game first, resolved
the turn and spent every commit that opened it. The first then loaded and
resolved too, against a game with no orders in it, advancing the turn number and
publishing a board nobody ordered, and each player was told their orders had
been consumed twice.

Reproduction: open two sessions on a game whose players have all committed, and
resolve from each.

Addressed by the `check-the-barrier-where-the-turn-is-resolved` change: reading
the game, asking whether the barrier is met, and resolving the turn happen under
one hold. The read is inside for the same reason as the question — orders are
applied from what `load` put in memory, so asking about a game the resolution is
not going to resolve would be no better than asking too early. Waiting is what
`notify.py` always said a signal was, a hint to ask again rather than an answer
to act on; the commit barrier was the one caller that did not re-check.

Finding the barrier unmet is answered distinguishably from being unable to
resolve, because the server exits on the latter and the former is the system
working.

Held by `tests/test_turn_publication.py`, which asks from two callers that both
found the barrier met rather than by timing, and fails in milliseconds if the
question is taken back out.

**What is still not one act.** A player's commit does not resolve the turn: a
client publishes, and the server resolves. Making whichever commit completes the
barrier resolve the turn inline is option (b) of §5 in
`ARCHITECTURE_OPTIONS.md`, and it removes `game-server`'s unattended cycle
rather than tightening it. It needs exactly the operation this change adds.

### 30. Whoever committed last won the game — fixed

Number 29's closing note named what was still not one act, and the
`post-commit-with-inline-resolve` change did it: the commit that closes the
barrier resolves the turn during the request, so an HTTP game needs no
unattended `bgcserver`. The resolution was run from a session opened as the
committing player.

A player's session is not a view of the game with parts hidden as it is drawn —
it is built from that player's own published view, holds only the units that
player may see, and is given no other player's orders. `visibility` requires
exactly that, and it is what makes a player's session the wrong thing to
resolve a turn from. Resolving from one applied a single player's orders and
then published that half-sighted board as `units` — the record of the game —
so every other player's units were not moved, not fought, but erased. The turn
then judged elimination from what was left: everybody but the committer had
nothing standing, and the game was decided in their favour on turn 1.

A one-player game could not show it — the only player sees all of their own
units, so the board they resolve from is the whole board — and the tests that
existed for the endpoint used one player, or stopped at the commit before the
one that resolves. The first two-player game played over the API ended before
an order had been given.

Reproduction: register two players, deploy a unit for each, and commit one
after the other. The second player is declared the winner on turn 1.

Addressed by the `resolve-a-turn-from-the-whole-game` change: the commit
endpoint resolves as the administrator, and the answer it sends back is still
read as the player who asked. `service/turn.py` refuses to resolve from any
session not entitled to the whole game and allowed to change it, so which
session resolves is a rule of the game rather than something each caller is
trusted to get right; `turn-commit` now says so.

Held by `tests/test_two_player_commit.py`, which plays the game once over the
endpoint and once against the service layer and holds both to one answer, by
`tests/test_client_over_http.py`, which plays it end to end through two
`bgcclient` subprocesses, and by `tests/test_turn_publication.py` for the
refusal itself.

**What let it through CI.** Every test of the HTTP tier is pinned to the SQLite
backend with `@pytest.mark.backend('sqlite')`, and CI ran `pytest` with no
`BOARD_GAME_BACKEND` set, which is YAML — so the whole HTTP suite, some fifty
tests, was skipped on every run. Nothing was failing; nothing was running. CI
now runs the suite once per backend from a matrix, so a pinned test is executed
by the job it is pinned to rather than by neither.
`tests/test_two_player_commit.py` is deliberately unpinned and runs the API on
whichever backend the run is for.

### 31. A game started at the command line has no board — open

`default-army` says a created game is given a board of 8 by 8, so that a game
nobody sets up further is still a game that can be played. The registry's
`create` does that, and the lobby calls it. `bgcserver -g <n>` on a number
nobody has created does not go through the registry: it opens an unsized
game, and the administrator's `commit` is refused with "the board size is too
small (0, 0)" until a board is set. The same person, starting the same game,
is given a board in a browser and none at a terminal.

Reproduction: `bgcserver -g 500`, then `add player 1`, `add player 2`,
`commit`.

Found by the `default-board-series` change, whose harness needed the default
board without restating it, and creates its games through the registry for
that reason. Not fixed here: the change plays games and changes no rule. The
fix is for the local flow to create a game the registry's way when the
number is new, and belongs with `game-server`.

### 32. The rejected-orders list is matched by unit name, not by owner — fixed

`visibility` says a player is told what a turn did to their own units, and
nothing of what other players did to each other, and that whose units an
entry is about decides this, not the names in it (R6.8). The list of orders
the turn rejected does not keep to that. When a contest is undecided, every
unit that was in it is reported as rejected - the defender as well as the
movers - and the report is delivered to whoever owns a unit of that *name*.
The stock army gives both players the same sixteen names, so:

- a player whose `pawn1` walked into the other player's `pawn1` and did not
  shift it is told twice, once for each unit called `pawn1`, at their own
  unit's square both times: "8 order(s) rejected last turn" for four moves;
- a player whose Lance struck the other player's `keep1` and left it standing
  is told "keep1 at (3,0): the contest at (3, 7) was undecided" - the square
  of their own Keep, which took no part, and the square of a contest they
  were in anyway, but reported against the wrong unit.

Nothing is disclosed that R6.8 withholds, since the reporting player was in
every one of these contests. What is wrong is the account: a unit of yours
that did nothing is named as refused, and a move is refused twice.

Reproduction: games 202 and 205 of `matches/RESULTS-DEFAULT-BOARD.md`; any
stock army against any other, once a move ends in an undecided contest.

Fixed by the `programmable-units` change. The `undecided` event now names
each survivor with its owner, and the report looks each one up as that
owner's unit rather than by name alone; a refusal names the owner of the
unit it refused the same way. `tests/test_turn_reporting.py` holds two
players with a `pawn1` and a `keep1` each to one undecided contest between
the pawns, and each player is told of their own pawn once and of nothing
else.

Found by playing the `default-board-series`. Not fixed here, for the same
reason as 31. The fix is for the rejection record to carry the owner and be
filtered by it, as the turn feed already is, and belongs with `turn-commit`.

## Unspecified, and worth deciding

Nothing, at present. Two things the programmed series
(`matches/RESULTS-PROGRAMMED.md`, games 221-240) showed stood here and were
settled by the `default-army-that-plays` change: the catalogue's programs
fielded two Heavies and twelve bystanders, because the back rank was boxed
in by Walls and sentries that never moved - the array now puts the Lines in
front and the Walls beside the Keeps, and the Pawn is a vanguard that
advances; and a sleeping unit's countdown kept a static board from ever
repeating its state, so four games ran 470-odd empty turns to the cap - a
game in which nothing happens for fifty turns now stops (R7.7).

The two entries that once stood here — units passing through each other,
and the missing win condition — were settled by the `fix-rules-defects`
change and are recorded above as numbers 15 and 21. Two older questions are
still open and are design choices too: energy never regenerating beyond a
rest, and identical units always destroying each other. They are set out in
Part 2 of `GAME_RULES.md`.

## Left to a follow-up

The `format-show-command-output` change gave every `show` subject a table and a
`json` form, rendered from one view per subject in `cli/views.py`. One piece
of printing was deliberately left outside it, and is worth the same pass:

- **Prompts, refusals and status lines.** `commit complete`, the waiting
  line, the rejected-order list and the outcome line are unchanged.

The `add-cli-autocomplete` change left two things outside completion, both
deliberately:

- **Numbers and names being invented.** A coordinate, a statistic and the name
  of a type being defined complete to nothing, because only the person typing
  knows what they are. Completion offers what fits the grammar, not a guess.
- **A history file.** History lasts as long as the session. Keeping it between
  sessions would mean deciding where to write it and what one game may learn
  about another, which is a separate question from completing a line.

Completion also offers a name the game may still refuse: a type with no
compute completes for `set program`, and giving it one is then refused.
Completion answers what words fit where, and the service layer keeps
deciding what may be done.

One word in `cli-output` is not reachable through the roles today: a unit's
state reads `waiting` only while it is on a board and not yet deployed, and
`deploy unit` resolves that at once for the session that gave it. The view
still says `waiting` for such a unit, which is what the server's board holds
mid-resolution and what a caller reading a board directly would see.

## Documented but not implemented

Nothing, at present. Unit programming — the concept the project is named
for — was the last entry here, and the `programmable-units` change built
it: `unit-program` describes it and the section above says where each
requirement is held.

The web service is not among these either. The Flask/REST API, the SQLite
backend and the browser interface are built and specified: `web-interface`,
`identity-and-accounts` and `game-registry` describe them, and
`tests/test_web_flow.py` drives exactly the calls the page makes. What a
command line can read of it is held to what the browser can, by
`cli-output`'s parity requirement.

## Housekeeping

**A board position is a square.** The specs used to call it a *cell* and the
source a *square*, which meant the two documents describing one game did not
share a word for its most basic thing. The specs, the source, the tests and the
prose now all say **square**, `domain/cell.py` is `domain/square.py`, and the
grid inside `Board` holds `_squares`.

It was done as one scripted sweep rather than through a change. A delta would
have had to restate 42 of the 100 requirements verbatim but for one word, which
is more error-prone than the rename and worse to review. What makes it safe is
the check, not the ceremony: every spec file was diffed against its previous
version with `cell` and `square` both normalised away, and the two were
identical — 100 requirements and 318 scenarios, unchanged. The suite passes and
`openspec validate --specs --strict` is clean.

Two places deliberately still say *cell*, because renaming inside them would
falsify a record: `openspec/changes/archive/`, which is what those changes
actually said when they were made, and `TEST_RESULTS.md`, which is what a test
run actually printed on a particular machine on a particular day.


### 31. The observer could take a seat and play it — fixed

`identity-and-accounts` says the observer is 1000 of every game, sees every
unit of every player, and changes nothing. It also says a seat may be claimed
by a *registered* account, which the observer is not — registration only ever
makes accounts of the player kind, and the two system accounts are made by the
store.

`service.accounts.claim_seat` never asked what kind of account was claiming. It
did not need to for the administrator, which may hold a seat like anybody: a
seat is a membership row and the row does not record a kind. But the same
silence let the *observer* claim one. Having claimed it, `may_act_as` granted
the seat on the row — `1 to 999 requires that the account holds that seat` —
so the observer could design, deploy, order and commit as a player.

What makes that more than an oddity is the second session. The observer is
1000 of every game, so the same account, at the same moment, could read the
whole board: every unit of every player, including the ones its own seat was
playing blind against. The account is shared and its password is not anybody's
in particular, so this was a seat anybody who knew that password could play
with the whole board in view. The bargain the specs state — that a *person*
who holds a seat may also watch, and is trusted not to — was about a person
using two accounts, not about the observer account holding a seat itself.

Reproduction: sign in as `observer`, change its password, `POST
/games/<gameno>/seats/1`. It answered `201`. Deploying, committing and
resolving a turn as seat 1 all followed, and `GET
/games/<gameno>/players/1000/views/units` listed both players' units
throughout.

Found while covering the lobby rule for the `admin-plays-like-a-player` change:
the browser already withheld the button from the observer, so the test written
against the contract was the first thing to ask the server the same question.
The page had been the only thing enforcing it.

Addressed by the same change: `claim_seat` refuses an account of the observer
kind, and `may_act_as` answers the observer's player numbers from what the
account is rather than from a stored row — so a row written before the refusal
existed cannot become a seat. `lobby.js` now asks whether an account may hold a
seat rather than listing the kinds that may, so the button and the refusal
cannot fall out of step again.

Held by `tests/test_account_service.py` for both the refusal and the stored-row
case, and by `tests/test_web_flow.py`, which asks the server of each kind
whether it may take a seat and requires the answer to be the one the page
would have drawn.


`src/board_game_concept/test_suite.py`, run as
`python -m board_game_concept.test_suite`, is a hand-rolled harness covering the same ground as
`tests/test_basic.py`. Its combat expectations track the engine: the `single-strike-combat` change
made a fight one exchange a turn, and the harness's two attack tests were
updated to a lethal single strike alongside `tests/test_basic.py`.
Whether the harness is worth keeping alongside pytest at all is open.
