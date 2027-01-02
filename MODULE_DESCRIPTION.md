# Board Game Concept - Module Description

## Overview

A strategy game played in the setup. Players design their own unit types,
write the program each type's units run, deploy them and commit; the server
waits for every player to commit and then resolves the whole game to its
end, every unit thinking and acting for itself, once a turn, and every turn
written into a record the players and the observer replay.

`openspec/specs/` is the source of truth for what the game does.
`GAME_RULES.md` reads those specs and the code back as one set of rules, and
lists what is still unclear. `SPEC_COVERAGE.md` says how each is tested. This
file describes how the code is arranged.

## Layout

| Where | What |
|---|---|
| `blood/` | the game, in four Blood packages: `bgc`, `game`, `commands` and `checks` |
| `pages/` | the page, in JavaScript, served as it is |
| `android/` | the app: a screen in Java round the program and the page |
| `tests/` | what tests the program from outside, in Node |
| `completions/` | completing the commands in Bash and Zsh |
| `build.sh` | fetches Blood and builds `build/bgc` |
| `openspec/` | what the game is meant to do, and the changes that made it so |
| `matches/` | the record of the matches the rules were settled by |

Each package depends only on those above it here, and Blood holds it to what it
says it needs of the machine it runs on.

### bgc - the rules

It may use no clock, no file, no network and no random number: its
`package.blood` says `caps: []`, and the compiler refuses anything in it that
reaches for one. That is how a turn is kept a pure function of the board and the
orders.

 * The C that units are programmed in: `tokens`, `condition` and `preprocessor`;
   `tree` and `parser`; `compiler`, for what a program is made of, and `lower`,
   for its functions as words of the machine. `tables` has the words, the
   messages and `unit.h` itself.
 * `rules/` - the fight. `board` plays a turn; `unit` is a type and the units
   made of it; `machine` runs a unit's program; `army_map` is what an army knows;
   `placement` is where a player may deploy; `event` and `record` are what
   happened, and how it is written down; `sprites` is how a type is drawn.
 * `cards/` - the rule language: `vocabulary` is the cards, `rules` a list of
   them, `source` and `helpers` the C they become, `price` what they cost,
   `warnings` which cannot work and `listing` how the page reads them.
 * `play/` - one game: `match` is the game as a seat has it in front of it,
   `army` what it begins with, `draft` what it has not committed, `resolve` the
   turns to the game's end, `replay` the turns read back, and `costs` the prices
   a player reads.
 * `campaign/` - the levels, in `basics`, `workshop`, `command`, `freeplay` and
   `hacker`, with `book` to find them by; the opponents, in `doctrines` and
   `programs`; and a save: `document`, `progress`, `army`, `formation`, `fight`
   and `orders`.

### game - where it is kept and served

 * `store/` - SQLite. `db` opens a file and holds it while it is written;
   `tables` is what is in each kind of file; `games` is a game, `campaigns` the
   three saves of an account, and `accounts` who may play; `load` reads a board or
   a player written by hand in YAML.
 * `web/` - what is answered. `answer` takes a request and gives JSON and a
   status, and knows nothing of HTTP; `games`, `views` and `campaign` are the
   requests it knows.
 * `serve/` - the HTTP server round that, and the page's files.
 * `qr/` - a QR code of an address.

### commands - the program

`main` chooses by the first word, or by the name it was called by. `server` and
`app` serve; `seat` is a game at a prompt, for all three roles. `grammar` is
what may be typed, `prompt` how it is, `caller` asks the game in its files or at
a server with the same words, `tables` prints what it answers and `accounts`
signs in.

### checks - the tests that read files

They play again what was recorded of the Python game, from `blood/testdata/`,
and compare. They are apart because `bgc` may not read a file.

## The three roles

| | Who | Does |
|---|---|---|
| `bgcserver` | 0, the administrator | sets the board size, registers players, commits, and reads the record back with `--replay` |
| `bgcclient` | one player, 1 to 999 | defines types, writes their programs, deploys units, designates the flag, commits, and replays the record |
| `bgcobserver` | 1000, the observer | watches the whole board and replays the record |

The administrator and the observer are both entitled to the whole game and only
one of them may change it.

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
   events. They are what a replay marks a listing with. A game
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

Everything is under the directory a server or a command is started in, or
`BOARD_GAME_HOME`: each game in `games/_<gameno>/game.sqlite3`, the accounts in
`accounts.sqlite3`, and each account's campaign in `campaigns/<account>/`. The
tables are those of the Python game, and either opens the other's files.

A game is held while it is used: a turn being resolved and a commit being
published hold it for writing, and reading it holds it for reading. Waiting
never holds it - a wait lasts as long as a player takes to decide.

What a session has done and not committed is kept too, as the commands that did
it. A draft is private to the session that made it and is discarded when that
session commits, its work having become the published setup.

A fight of the campaign is kept as a game that is marked as one: its seats are
given neither the catalogue nor the default army.

## Accounts

An account is who somebody is, and a seat is which number they hold in which
game. `game/store/accounts.blood` keeps both, and `game/web/answer.blood` asks it
who a token is before anything that names a number is answered.

## The web interface

The page reaches the game only through the requests every other client uses.
Anything the page cannot do is a gap in those rather than a reason for a request
of its own.

The campaign: `GET /campaign`. The saves, one of which every other route is
about: `GET /campaign/saves`, `POST /campaign/saves/<number>/play` and `DELETE
/campaign/saves/<number>`; `?save=` on any route is the id of the one that is
meant. The army: `GET /campaign/army`, `POST /campaign/army`, `PUT
/campaign/army/<name>`, `DELETE /campaign/army/<name>`, `POST
/campaign/army/<name>/everywhere`; a type's C and machine code, each only on
its own route, `GET /campaign/army/<name>/c` and `GET
/campaign/army/<name>/machine`; what may be chosen, `GET /campaign/vocabulary`;
and a rule list priced before it is kept, `POST /campaign/rules/check`. A step:
its briefing, `GET /campaign/steps/<key>`; the types it offers ready made,
`POST /campaign/steps/<key>/ready`; the types of a level of Hacker, `GET
/campaign/steps/<key>/types`, `POST /campaign/steps/<key>/types`, `POST
/campaign/steps/<key>/types/from/<name>`, `PUT
/campaign/steps/<key>/types/<name>` and `DELETE
/campaign/steps/<key>/types/<name>`; its formation, `GET
/campaign/steps/<key>/formation`, `PUT /campaign/steps/<key>/formation`,
`DELETE /campaign/steps/<key>/formation`, `POST
/campaign/steps/<key>/formation/units`, `PUT
/campaign/steps/<key>/formation/units/<unit>`, `DELETE
/campaign/steps/<key>/formation/units/<unit>` and `PUT
/campaign/steps/<key>/formation/flag`; and fighting it, `POST
/campaign/steps/<key>/fight`, answered when the fight is over. A kept fight, in
the shape a game's record has so one replay viewer reads both: `GET
/campaign/steps/<key>/fights/<which>`, `GET
/campaign/steps/<key>/fights/<which>/turns`, `GET
/campaign/steps/<key>/fights/<which>/turns/<turn>` and `GET
/campaign/steps/<key>/fights/<which>/programs/<type_name>`.

The page is plain files with no build step, under `pages/`: `index.html` (one
page), `app.js` (one state object, one `render`, and the routing), `api.js`
(every call the page makes, in one file), `turns.js` (reading a record's turns
and showing them in the order asked for: a replay that is driven, and a showing
that plays once), `beat.js` (when they are shown: a steady 120 beats to the
minute, counted from one origin), `board.js` (the SVG board, and the slide of
its units from one turn into the next), `zooming.js` (which part of a board is
in view, and what two fingers and a drag make of it), `voices.js` (the pulses,
triangles and noise every sound is made of - `smooth` is the triangle for what
is held long - and the way out with its limiter), `sounds.js` (each sound as
rows of notes, and which of them a turn has), `sound.js` (whether there may be
sound, how loud, and when it is heard), `sound-control.js` (the volume
controls, `M`, and hearing what is pressed), `settings.js` (the gear, and the
dialog it opens over any screen), `covered.js` (whether that is open, for what
has to wait for it), `saves.js` (choosing a save, and the question before one
is cleared), `music.js` (what the music plays on each step, a plain function;
the tempo is `TEMPO` in `beat.js`, which moves the music and the turns
together), `works.js` (the notes of the sixty-four works, written out a bar to
a line, and nothing else), `themes.js` (those works as themes, which of them
each level has, and the shuffle of them all), `soundtrack.js` (which theme is
being played and since when, and the clock the turns follow), `sprites.js`
(every picture, as rows of characters: the sprites, digits, icons, marks and
heading letters), `blocks.js` (a number as countable blocks, for the board and
the lists), `lobby.js`, `armoury.js` (designing types and writing their
programs: the listing the server's check prices line by line, with the cost
table and the machine code folded beneath it), `play.js` (the replay: stepping
and playing through the record, the known board, the traces, and the chosen
unit's program with the lines it ran that turn marked; it is handed a reader -
an object that lists the turns, reads one and reads a type's listing - and
knows nothing else of where a record is kept), `campaign.js` (where a player
arrives, the campaign's map, and giving the keyboard back after a redraw),
`level.js` (a level's one screen: its board, the queue that keeps every change
in order, the fight and how it ended, and studying it), `explain.js` (an attack
explained in bubbles over the board, from the account the server gives of it),
`program-editor.js` (where C is written, in the armoury and on a level of
Hacker), `workshop.js` (what stands beside the board: a type's sprite,
statistics and cards, or a unit being studied), `rules.js` (rules as cards of
icons, and the meter of what they cost), `style.css`.

## The Android app

`MainActivity` is a browser on the page, and `Game` starts the program inside the
app, `bgc app`, which says where it is listening, the token of its one player and
a key that every request has to bring, so that no other app on the phone is
answered. The program ends when the app does. `android/README.md` says how it is
built.

## Testing

`SPEC_COVERAGE.md` says what tests what, and the README how to run it.
