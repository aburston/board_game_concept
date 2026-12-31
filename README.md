# board_game_concept
Board game idea based on building and programming your own units

`GAME_RULES.md` states the rules the game plays by, in one place.

 * Create your own unit types, and deploy units built from them
 * Write the program a type's units run; every unit thinks for itself, once a
   turn, and pays for its thinking in energy
 * Units that meet fight it out, and the last player whose flag still stands
   wins

Nobody orders a unit by hand. A player's whole game is the setup: the types,
their programs, where the units stand and which one carries the flag. When
the last setup is committed the game is resolved to its end at once, every
turn of it is written down, and what is left is a record to watch turn by
turn - at a prompt with `show turn`, or in a browser as a replay.

# Install

From the project root:

```
python3 -m venv venv
source venv/bin/activate
pip install .
```

That's it. Every dependency comes with the install, and four console
scripts land on your `$PATH`: `bgcapiserver`, `bgcserver`, `bgcclient`,
`bgcobserver`. On Ubuntu, `sudo apt-get install python3-pip
python3.12-venv` first if you don't have them.

For working on the code, use `pip install -e '.[dev]'` — the `-e`
installs in place, `[dev]` pulls in the linter.

# Run over HTTP

The three CLI roles talk to a REST server (`bgcapiserver`); with no
`--server` and no `BOARD_GAME_SERVER` set, the roles probe for one on
`http://127.0.0.1:45678`. Naming a `--backend` or `--server` explicitly
skips the probe.

```
$ bgcapiserver &
$ export BOARD_GAME_SERVER=http://127.0.0.1:45678
$ bgcserver -g 1               # admin: sets the board, registers players
                               # commits and exits
$ bgcclient 1 1                # player 1
$ bgcclient 1 2                # player 2
$ bgcobserver 1                # observer
```

Without `BOARD_GAME_SERVER` (or `--server URL` on a role), each binary
opens the game directory itself and runs its own local flow — the CLI
behaviour that pre-dated the HTTP tier is unchanged. The storage backend
is chosen by `BOARD_GAME_BACKEND` (or `--backend`); SQLite is the
default, YAML is the readable-file alternative.

## Storage backends

Two backends behind the same `GameRepository` port:

- **SQLite** (default) — one file per game at
  `games/_<gameno>/game.sqlite3`. Real tables; `held()` is a
  transaction; `read_view` runs the visibility join. This is what a
  real deployment uses.
- **YAML** — the readable-file backend. One YAML file per thing under
  `games/_<gameno>/data/` and `games/_<gameno>/players/`. Available
  for tests (byte-diff coverage), or for an operator who wants to
  `cat` the game state. Pick with `--backend yaml` or
  `BOARD_GAME_BACKEND=yaml`.

Pick one at startup and stay with it: a game written by one backend is
not readable by the other, and there is no migration between them.

## Point budgets

Each player is registered with a point budget, which is what bounds the
army they may deploy. The administrator names it as an optional second
argument:

```
bgcserver> add player 1 150     # 150 points to spend
bgcserver> add player 2         # the default: 320
```

A budget is an integer from 1 to 1000 and is fixed for the life of the
game. A type costs the sum of its four statistics — `add type Cross X 1
10 10 2` costs 23, the 2 being its compute — and every unit deployed
from it costs that again, so a 100-point budget buys four Crosses and
refuses a fifth. Defining a type is free; deploying is what spends, and a
destroyed unit is not refunded. The stock army a seat opens with costs
308 of the default 320. `show types` prints each type's `COST` and
`show players` prints your `BUDGET`, `SPENT` and `LEFT`.

A player file handed to `load player` may carry a `budget:` key; one
that leaves it out gets the default.

**A game saved before budgets existed cannot be opened.** A stored
player record with no budget is refused rather than defaulted, because
defaulting one would play the game by rules it was not set up under.
Delete the game directory and start a new one.

# The web interface

Install it and start it. That is the whole of the setup:

```
$ pip install .
$ bgcapiserver
bgcapiserver: http://127.0.0.1:45678/
  games and accounts in /home/you/games
    /home/you/games/games/
    /home/you/games/accounts.sqlite3
  set $BOARD_GAME_HOME to keep them somewhere else
  sign in as admin / admin, or observer / observer - each must change its
  password before it can do anything
```

It says where it is serving, where it put your games and accounts, and how to
get in, because a person who has just installed something should not have to
read the source to find any of that out.

## Where it keeps things

**The directory you start it in**, unless you say otherwise — `games/` and
either `accounts.sqlite3` or `accounts/` beside each other.

That is fine when you run it in a directory you keep games in, and a trap when
you don't: an installed command is run from wherever you happen to be, so
starting it somewhere else tomorrow gives you a **different, empty server**,
handing out the default passwords again. Set `$BOARD_GAME_HOME` and it stops
mattering where you were:

```
$ export BOARD_GAME_HOME=~/board-games
$ bgcapiserver
```

One setting moves games and accounts together — a deployment with its games in
one place and its people in another would be worse than either. `--base-path`
overrides both.

One page, and it is a client of the same JSON API the command-line roles use
— there is no route that exists only for the browser. Sign in, take a seat
from the lobby, design your units, and play.

**No build step and no package manager.** Everything under
`src/board_game_concept/http/static/` is a plain file served as it was
written: the board is one `<svg>` and a unit moves by a change of `transform`,
so the animation is a CSS transition rather than a library. The repository
stays one language with one toolchain.

Every type is drawn as a **sprite**, a small picture in its own colours, on the
board and wherever it is listed. You pick one of 64 when you design a
type, or leave it to be chosen for you; it has no effect on play. Whose a unit
is is said by the frame round its square: unbroken for yours, broken for an
enemy's. Numbers are drawn as blocks you can count, one to a point — orange
for attack, red for health, yellow for energy, violet for compute — and energy
of ten or more as square tens and flat ones. On the board that is a unit's
health with its energy under it; a thin line is none left. The small figure is
the unit's number among its type's.

The armoury is where a game is played. A type is designed with four
statistics — attack, health, energy and compute — and its cost is shown as
you type them. Your budget is a row of blocks too, with what one is worth and
the exact points beneath it. A type with compute has a controller, and the armoury has an
editor for the program it runs: every line is priced in ticks as it is
written, from the same tariff the server charges, and the total is held
against the per-turn cap the type's compute buys, so a program that does not
fit its type is seen before a turn says so. The server compiles the program
when it is set and names the line it refused. Programs are C - a small,
strict subset of it, against the one header `unit.h` the game ships, with a
working preprocessor - compiled by the game into the code of the small stack
machine a unit runs. Every operation and every function of `unit.h` has one
published price in ticks, and a line is priced as the sum of its operations.
The default programs are written in it, so they read as a description of
what the unit does; the cost table and the machine code a program compiled
to fold open beneath the editor, for whoever asks.

The record tells you what every turn did. Every unit is drawn with the
health it has left against the health its type was built with, a lost point
being an empty outline, so a unit a blow from destruction does not look like a
fresh one. Under the board is an
account of the turn in the order it happened — who engaged whom, every
attack and the damage it dealt, and every unit destroyed — and, for your own
units, what their controllers thought: the order each gave, the ticks it
spent and the energy that cost it. The squares that were fought on are
marked on the board itself, with what the fighting cost you there and where
a unit fell.

That account is the server's, not the browser's. It is written for each seat
when the turn resolves, out of what that seat could see while it was being
fought: you are told what happened to your own units and what other people's
did only where you could see them. A fight between two players you cannot see
is not in your feed at all — being told it happened would give away that they
are near each other, which is the thing visibility withholds.

Setting a game up is a thing you are still deciding: the administrator can
size the board again and add or remove seats until the setup is committed,
which is when both stand. A resize that would leave a unit off the board is
refused, naming it. A setup with no board cannot be committed at all, and
says so before the button rather than after it.

Committing publishes the board, and that is how the lobby tells a game with a
setup still to do from one whose setup is done: both read as "setting up"
until the last seat commits, because players are still deploying, but only
the first is offered a setup screen.

Committing a setup is the last thing a player does. The page then says which
seats are still being waited for, and the moment the last of them commits
the whole game is resolved and the replay opens at its final turn, with the
result. The lobby
sends a seat that has committed to the replay rather than back to its
armoury, and the armoury says the setup is committed rather than offering
forms whose every answer would be refused.

One of your units carries your flag, designated during setup and fixed when
you commit it. Every player can see which square each flag is on and whose it
is, whoever they have met — and nothing else about the unit standing there, so
you know where to go rather than what you will meet. Lose your carrier and you
are out of the game: your units stay where they are as terrain, their
controllers stopped and striking nothing, and the last player left wins. A
setup without a carrier is refused, because a player who cannot lose a flag
is playing a different game from everybody else at the table. A game set up
before flags, or before controllers, existed cannot be opened, so finish one
by starting it again.

Beside the board the forces are listed: every player's units at that turn, with
what each has left against what it was built with. The watching observer gets
the same list. What your army remembered is kept too, as its map: a square your
units have stood on, and an enemy they fought where they fought it, each
stamped with the turn, and nothing of how an enemy thinks.

The replay draws the whole board after every turn, because a replay is
watched once the game is over and nothing on it can still be acted on. What
it does not show is anybody's program: contact discloses a type's attack,
health and energy and nothing of how it thinks, and a trace is its owner's
and the observer's. Press `K` and the board is drawn instead as your army
knew it after that turn — the squares your units had stood on, the enemies
they had fought where they fought them, and everything else unknown — which
is the board your controllers were actually reading. Hovering a unit gives
its statistics, yours or an enemy's. A sprite has two pictures and shows one on
even turns and the other on odd ones, unless your system asks for reduced
motion.

It is watched from the keyboard: `←` and `→` step a turn, `Space` plays
and pauses, `+` and `-` change the speed, `Home` and `End` go to the first
and last turn, `K` toggles the known board, `W` `A` `S` `D` move the cursor
about the board, `Enter` selects the unit under it and `Esc` clears the
selection.

### Sound

The browser makes 8-bit sounds and music as it runs: there are no sound files.
Fighting is heard as units arrive, a strike or an explosion for each square, and
a flag falling has a sound of its own. Buttons and choices are heard too.

Music plays in the campaign and with a replay, and the turns keep to its beat.
Each of the 48 levels has a theme of its own, by a great composer:

| level | Basics | Workshop | Command | Hacker |
| --- | --- | --- | --- | --- |
| 1 | Beethoven, *Ode to Joy, from Symphony No. 9* | Vivaldi, *Spring, from The Four Seasons* | Sousa, *The Stars and Stripes Forever* | Bach, *Prelude in C, from The Well-Tempered Clavier* |
| 2 | Mozart, *Eine kleine Nachtmusik* | Bach, *Toccata and Fugue in D minor* | Schumann, *Soldiers' March* | Clementi, *Sonatina in C, Op. 36 No. 1* |
| 3 | Pachelbel, *Canon in D* | Tchaikovsky, *Swan Lake* | Mozart, *Requiem, the Dies irae* | Mozart, *Piano Sonata No. 16, "Facile"* |
| 4 | Haydn, *Surprise Symphony, the Andante* | Brahms, *Hungarian Dance No. 5* | Wagner, *Lohengrin, the Bridal Chorus* | Schubert, *Moment musical No. 3* |
| 5 | Bizet, *Carmen, the prelude* | Mozart, *Rondo alla Turca* | Mendelssohn, *A Midsummer Night's Dream, the Wedding March* | Kuhlau, *Sonatina in C, Op. 20 No. 1* |
| 6 | Offenbach, *Orpheus in the Underworld, the galop* | Grieg, *In the Hall of the Mountain King* | Chopin, *Piano Sonata No. 2, the Funeral March* | Burgmüller, *Arabesque* |
| 7 | Dvořák, *New World Symphony, the Largo* | Rossini, *William Tell overture, the finale* | Schubert, *Marche militaire No. 1* | Satie, *Gnossienne No. 1* |
| 8 | Handel, *Messiah, the Hallelujah chorus* | Beethoven, *Symphony No. 5* | Dvořák, *New World Symphony, the finale* | Paganini, *Caprice No. 24* |

| level | Freeplay | level | Freeplay |
| --- | --- | --- | --- |
| 1 | Bach, *Violin Concerto in A minor* | 9 | Schumann, *The Happy Farmer* |
| 2 | Vivaldi, *Winter, from The Four Seasons, the Largo* | 10 | Mussorgsky, *Pictures at an Exhibition, The Great Gate of Kiev* |
| 3 | Rameau, *Les Sauvages* | 11 | Fauré, *Pavane* |
| 4 | Beethoven, *Pathétique Sonata, the rondo* | 12 | Dvořák, *American Quartet* |
| 5 | Mozart, *Symphony No. 40* | 13 | Chopin, *Revolutionary Étude* |
| 6 | Grieg, *March of the Trolls* | 14 | Rimsky-Korsakov, *Flight of the Bumblebee* |
| 7 | Handel, *Music for the Royal Fireworks, La Réjouissance* | 15 | Johann Strauss II, *Thunder and Lightning Polka* |
| 8 | Purcell, *King Arthur, the Cold Song* | 16 | Rachmaninoff, *Prelude in C sharp minor* |

Sixteen more are heard only where the themes are shuffled:

| only in the shuffle | |
| --- | --- |
| Mozart, *The Magic Flute, the overture* | Schubert, *The Trout* |
| Bach, *Orchestral Suite No. 3, the Air* | Schubert, *Rosamunde, as in the Impromptu in B flat* |
| Beethoven, *Symphony No. 7, the Allegretto* | Schumann, *Träumerei, from Scenes from Childhood* |
| Bach, *Concerto for Two Violins in D minor* | Grieg, *Wedding Day at Troldhaugen* |
| Mozart, *Symphony No. 25* | Beethoven, *Pathétique Sonata, the Adagio* |
| Tchaikovsky, *Violin Concerto in D* | Bach, *Little Fugue in G minor* |
| Chopin, *Prelude in E minor, Op. 28 No. 4* | Chopin, *Prelude in D flat, the Raindrop* |
| Bach, *Two-part Invention No. 13* | Rameau, *Tambourin* |

It is quiet while you build, and a fight begins it from the first note, with a
beat. The map and a replay shuffle all 64.

**Settings**, the gear at the top of every screen, sets the music and the effects
apart, and `M` turns all sound off and on. Your browser remembers both. A fight
or a replay waits while settings is open. The browser
allows no sound until you have pressed something on the page.

To hear every theme and every sound on its own, run `python -m http.server` in this directory
and open <http://localhost:8000/tests/browser/listen.html>.

If the server stops answering — restarted under an open tab, a laptop closed,
a network gone — the page says so and keeps trying, backing off as it goes,
and picks up where it left off when the server comes back. Nothing committed
is lost by it.

Everything the browser can do, a command line can do: the interface is a
client of the served contract and so are the roles. `set program` gives a
type the program the armoury's editor writes, read from a file; `show
program` lists it with the ticks each line costs; `show turn <n>` is one turn
of the record as the replay draws it, `show turn <n> known` the board as your
army knew it, and `next` and `prev` step through the record. `show events` is
the account of what the turns did, `show designs` the enemy designs you have
met, `show flags` where every flag is, `show units` the statistics of every
unit you can see, `set flag` the designation the armoury makes with a button,
and `remove player` the seat the administrator's screen removes with another.
A test holds the two to each other, so a view added to one and not the other
fails the suite.

## Playing in the same room

Everyone on the same Wi-Fi can play from their own phone. Start the server so
it answers on the network rather than only on the machine it runs on:

```
$ bgcapiserver --host 0.0.0.0
bgcapiserver: http://192.168.1.23:45678/
  games and accounts in /home/you/board-games
  ...

  █████████████████████████████████
  ████ ▄▄▄▄▄ █  ▄ ▀ ██▄█ ▄▄▄▄▄ ████
  ...
```

The address it prints is the one other devices can reach — not `0.0.0.0`,
which is what was bound and is not somewhere anybody can type — and the code
beneath it is that same address, to scan. A guest points their phone's camera
at your screen, opens the link, taps **Register instead** on the sign-in
screen, signs in, and takes a seat from the lobby. Nobody installs anything.
You sign in as `admin`, make the game and add the seats, as in
[Accounts](#accounts) below.

A home network is the trusted one the [TLS note](#web-service---whats-next)
exempts: tokens and passwords cross it in clear, which is fine among people
you would hand your phone to and not fine beyond that. Do not put this on a
network you do not control without TLS in front of it.

If the machine has several addresses — a VPN, a wired connection alongside
the Wi-Fi — the banner names the one with the default route, which may not be
the one your guests are on. Name the right one and it is printed as given:

```
$ bgcapiserver --host 192.168.1.23
```

**Guest and public Wi-Fi often stop devices seeing each other** (the router
calls it client isolation), and then no phone can reach the server however it
is bound. The way round it is to make the host's phone the network: turn on
its hotspot, have everyone join that, and name the hotspot's address with
`--host` — it is under Hotspot in the phone's settings — because the address
the banner finds on its own is the one facing the mobile network, not the
one your guests are on.

### Hosting from an Android phone

The server itself runs on a phone. Every dependency is pure Python, so it
installs without a compiler. Install [Termux](https://termux.dev/) from
F-Droid — the Play Store build is abandoned and its `pip` no longer works —
then:

```
$ pkg install python git
$ git clone https://github.com/aburston/board_game_concept
$ cd board_game_concept
$ pip install .
$ export BOARD_GAME_HOME=~/board-games
$ bgcapiserver --host 0.0.0.0
```

The banner and the code appear on the phone's own screen, and that is what
the other phones scan. If the code wraps on a narrow terminal, turn the phone
sideways: a broken code does not scan.

Two things stop Android killing the server in the middle of a turn, and
without both it will:

 * **Hold a wake lock.** Run `termux-wake-lock` before starting the server,
   or tap **Acquire wakelock** in the notification Termux shows while it
   runs. Otherwise the process is suspended as soon as the screen goes off.
 * **Turn off battery optimisation for Termux**, under Apps in Android's
   settings. Otherwise Android stops it anyway after a while in the
   background.

An iPhone cannot host this way — nothing keeps a Python server running in the
background there — but it joins a laptop or an Android host like any other
phone.

### If nobody can reach it

Android does not firewall a listening app and Termux has no firewall of its
own, so "the phone is blocking it" is rarely the answer. Work through these
on the host phone, in order, with Termux in the foreground; the first one
to fail names the problem.

 1. **Check the port.** It is `45678`, five digits, and the banner's first
    line prints it. A dropped digit gives a "site can't be reached" on every
    device, which looks exactly like a network problem and is not one. The
    code exists so that guests never type it; the host, who cannot scan
    their own screen, is the one who does.
 2. **Open `http://127.0.0.1:45678/` in the phone's own browser.** This
    proves the server is up at all. If it fails, the server is not running,
    or is on another port.
 3. **Open `http://<the banner's address>:45678/` on the same phone.** This
    proves the phone can reach itself through its Wi-Fi address. If 2 works
    and this fails, something on the phone is intercepting its own traffic
    — almost always a VPN, or an ad blocker that works as one (look for a
    key icon in the status bar). Turn it off while hosting, or exclude
    Termux in its settings.
 4. **Open the same address from another device.** If 3 works and this
    fails, the problem is between devices: the router is isolating Wi-Fi
    clients from each other, as guest networks and some extenders do. A
    laptop on a cable can hide this, because isolation is usually between
    wireless clients only. The hotspot, above, is the way round it.

Also check the address itself against Settings, Wi-Fi, your network. If the
banner printed one starting `10.` or `100.`, that is the mobile network's
address, not the Wi-Fi's; name the Wi-Fi address with `--host` instead.

## Playing on an Android phone

The campaign is also an app: one file, with everything it needs inside it. It
needs no other app, no account and no network, then or later. On the phone,
open this link, or point its camera at the code from another screen:

**[Download the Android app](https://github.com/aburston/board_game_concept/releases/download/android-latest/board-game-concept.apk)**

![A QR code of the download link](art/android-app.svg)

 1. **Open the downloaded file.** Android asks before installing anything that
    did not come from its store.
 2. **Allow it.** Tap **Settings** in what it says and turn on **Allow from
    this source** - for the browser, or whatever opened the file, and not for
    the whole phone. Go back and tap **Install**. If Play Protect says it does
    not know the app, tap **More details** and then **Install anyway**.
 3. **Open it.** It asks which of your three saves to play. There is nothing to
    sign in to.

It wants Android 7 or later on a 64-bit ARM phone, which is nearly any phone
of the last several years. A phone that has gone years without updates to its
**Android System WebView** may need that updated first.

To update it, install it again from the same link: the new one goes over the
old one and your saves are kept. Uninstalling the app deletes them.
Android's settings show which build you have, under the app's version.

The app is the single-player game, and answers to nothing outside the phone:
there is no multiplayer in it for now. To host a game from a
phone, use Termux, as in
[Hosting from an Android phone](#hosting-from-an-android-phone).

Whose work is in it, and on what terms, is under **Licences**: press and hold
the app's icon. The same text is
[beside the download](https://github.com/aburston/board_game_concept/releases/download/android-latest/THIRD_PARTY_NOTICES.txt).

`android/README.md` says how it is built.

## Serving it properly

`bgcapiserver` runs Flask's development server, which is fine for a laptop or
a club and not for anything else. Each player waiting for a turn holds a
server thread for the length of the long-poll budget, so a host serving more
than a few people wants `gunicorn` or `uwsgi` in front of the same app — and
TLS, as below.

# The campaign

The campaign is the game for one person, against the game itself, and it is
where a player who signs in arrives, with a save to choose. The lobby, and with it the games played against people, is
behind the **Multiplayer** link. The administrator and the observer arrive in
the lobby; the observer, which is shared, has no campaign.

**You have three saves.** Each is a campaign of its own, with its own levels won,
stars, army and formations, and nothing done in one touches another. The game
opens by asking which to play: **PLAY** goes to the level that save has got to,
and **NEW GAME** begins one in an empty save. There is nothing to press to save.
**HARDCORE** begins one where you see only what your units see: the opponent's
half is unknown before a fight but for where their flag stands, and an enemy is shown only on a turn one of
your units meets it. **Study it** afterwards to read everything you learned of
the enemies you met. A save stays hardcore until it is cleared, and is hardcore
still if you clear it while playing it.
To change to another, go to **◀ MAP** and then **◀ SAVES**, or choose
**CHANGE SAVE** in settings.

**CLEAR** empties a save for good, once you have said so twice, so that you can
start again from the first level. **CLEAR THIS SAVE** in settings does the same
for the one you are playing. Your other saves, the volume and any games against
people are left alone.

It has five chapters, each level of them on the full 8×8 board. Freeplay has
sixteen levels and each of the others eight:

* **Basics** teaches the board and how a fight plays itself, with units you are
  given. Their blocks and cards are there to be read and cannot be changed: a
  level is won by where the units stand, which carries the flag and, from the
  fifth, which of them you take. It goes from one Pawn to a whole army of
  sixteen, each level adding one type and harder than the last.
* **Workshop** is where you design your own, from a single unit walking at a
  flag post to the whole stock army at the full 320 points.
* **Command** has one unit give the others their orders. Each level brings the
  cards for something an army cannot do without them: a squad for each job,
  forming a line and going from it together, a second wave when the first is
  spent, coming round both sides, turning back when home is attacked, and going
  on when whoever gave the orders is gone. The first offers a headquarters and a
  soldier ready made. A squad is every unit of one type.
* **Freeplay** is sixteen more armies the game ships, at the full budget with as
  many types as you like. The first eight are beaten in any order, and so are the
  last eight, which are much harder and go from the easiest: they are made for an
  army with cards from Command, though nothing else is refused.
* **Hacker** is the eight levels of Workshop again, against the same opponents
  and with the same points to spend, fought with C you type in. There are no
  cards, and the whole of the language is yours from the first level;
  `PROGRAMMING_GUIDE.md` is its guide. Its stars for thinking ask far more of a
  program than Workshop's do of its cards.

A level is opened by winning the one before it, Workshop by the last level of
Basics, and Command and the first half of Freeplay by the last of Workshop. The
last of Command opens the second half of Freeplay. There is no other way on.
Hacker stands apart: its first level is open in every save from the start, each
later one is opened by the one before it, and nothing in it opens or changes
anything elsewhere.

A level is one screen:

* **the board** shows the opponent where it will stand and your own units
  where you have put them. Press a unit and then a square to move it, or drag
  it; press an empty square to put another of the chosen type there; press a
  unit to give it the flag or take it back. Press one of the opponent's to read
  its attack, health and energy. How it thinks is never shown.
  On the first four levels of Basics every unit is fought with: they are moved
  and given the flag, and none is added or taken back.
* **the workshop**, beside the board, holds one type at a time, with a tab for
  each. In Basics it shows the types you are given; after that, a type begins as a sprite you choose. Its attack, health, energy and
  compute are blocks you press or raise and lower, and beneath them are the
  points you have left. Everything is kept as you change it.
* **its cards** are its program. Each has two icons: when, and what to do. A
  unit does the first of its cards that it can, so their order is the program:
  drag a card by its handle, or press `Alt` with `↑` or `↓`. **CARD** opens
  the tray of icons you have unlocked, and a card pointed at is read out as a
  sentence. One meter shows how much of its thinking the type is using, and
  says when it is too much. **Costs** shows what each card costs, **Stock**
  starts from one of the game's own doctrines, and **The C** and **Machine
  code** show what the cards become. `RULE_LANGUAGE.md` lists every icon, what it means and
  what it costs. A card that gives an order asks who it is for, what they are to
  do and, for some, a row or a square, which you press on a small board. If nobody
  of that squad is on the level's board the card says **gone**, and orders nobody.
  A card that cannot work where it is says so too: **never** where one above it
  always comes first, **too late**, **unheard** or **ignored**. Open it to read why,
  and what would mend it. You can fight all the same.
* **Versions** keep the levels apart. Change a type's blocks or cards on one
  level while another level uses it, and this level gets a version of its own:
  `Runner-II` beside `Runner`. A notice says so and which levels keep the old
  one, so a level you have won stays as you won it; **Change it everywhere**
  means the change for all of them, until you leave the level. A name, a symbol
  and a sprite are every version's. All the versions of a type take the room of
  one, though a level that holds two of them counts two. The workshop offers
  those the level uses; press the type's name to see the others and **Use
  here** to bring one in. Removing a type takes it from the level you are on,
  and it is kept for the levels that still use it.
* **the code** takes the cards' place on a level of Hacker. The first gives you
  a program that works, with comments to read. Each line's cost is beside it, and
  a line the compiler refuses is marked with what is wrong. What you type is kept
  as you type it, working or not, though a fight waits until every program in it
  compiles. Each level keeps types and programs of its own, begun from those of
  the level before, so nothing you change on one reaches another. **+** adds a
  type, or brings in a copy of one from Workshop with the C its cards became.
  **Costs** lists what everything in the language costs, and **Machine code**
  shows what your program compiled to. **A−** and **A+** make the text smaller and
  larger, down to a size that shows twice as much, and your browser remembers it.
  `Tab` leaves the editor.
* **Hint** says what the level teaches, and what its stars ask.

Nothing here scrolls, but for the text of a program within its editor. Where the workshop holds more than there is room for, a
button at its bottom turns the page: **1 of 3**. To take a card to another
page, hold it over that button. What you open, such as a card, the hint or the
C, fills the workshop until you press **CLOSE**. In a window less than 900 wide,
such as a phone's, the screen has two sides: the board, with your types beneath
it to choose which to place, and the workshop. **UNITS** and **BOARD**, at the
bottom beside **FIGHT**, flip it from one to the other. In a window
smaller than 360 by 640 (or, if at least 900 wide, less than 480 high), or with
letters too large to fit, the page scrolls instead.

**FIGHT** plays it out and shows it at once on the same board, two turns a
second; how it ends is told when it ends. On the first level of Basics it stops
at the first attack, and bubbles on the board go through what the attack did to
compute, energy and health and how each number is worked out: **NEXT** and
**BACK** go from one to another, and **×** or `Esc` goes on with the fight. **SKIP** goes to the end. A win opens
the next level and its new icons and, for most levels, makes room for another
type; it earns up to three stars, for points spent, turns taken and thinking
done, and a star once earned is kept. The first four levels of Basics have two,
as there is nothing to spend, and Freeplay has none. Losing costs nothing: **TRY AGAIN** puts
everything back as you left it. **Study it** goes through the fight turn by
turn: choose any of your units to see which of its cards it acted on and what
became of the others - or, on a level of Hacker, which lines of its code ran -
and, in an army that commands, the order it was under, who
gave it and when. The latest fight and the first win of every level are
kept to be studied.

**◀ MAP** shows a chapter at a time, with a button for each: its levels with
their stars, and which are still locked, a page at a time where they do not all
fit. Any level you have opened can be played again.

Each level has an address, `#/campaign/level/<key>`, in the save being played;
the map is `#/campaign`, and a save is chosen at `#/saves`. A level of Basics has the key `basics-1` to `basics-8`, a level of
Workshop its number, one of Command `command-1` to `command-8`, one of Freeplay
`doctrine-<name>` or `freeplay-9` to `freeplay-16`, and one of Hacker `hacker-1` to
`hacker-8`.

## The campaign over HTTP

The campaign is served under `/campaign`, to the account a request's token
proves. No route names a game or an account: an account reads and changes
its own campaign and cannot name another's. The observer, which is shared
between people, has none and is answered 403. A refusal is `{"error": ...}`:
401 with no token, 404 for a step or a kept fight that does not exist, 400
for anything the campaign or the game refuses.

An account has three saves, and every route but the first three below is about
the one being played. A save has an `id`, new each time it is begun. `?save=<id>`
on any route says which is meant, and where that is not the one being played the
answer is 409 with `save_changed`, and nothing is done.

| route | what it answers |
| --- | --- |
| `GET /campaign/saves` | the three `saves`: each its `number`, whether it is the one `playing`, and its `state` - `empty`, `kept`, or `unreadable` if it is damaged. A kept one has its `id`, the `chapter`, `level` and `key` it has `reached` (no level or key once Freeplay is), and how many levels are `won` out of `levels` and `stars` earned out of `of`, for each of its `chapters` and in all. `hardcore` says which kind it is, unless it is empty. Reading it begins nothing |
| `POST /campaign/saves/<number>/play` | play a save from now on, begun if it is empty, and as hardcore with `{"hardcore": true}`. Asking for the other kind than a begun save is answers 400. Answers as the list does |
| `DELETE /campaign/saves/<number>` | empty a save, for good. `?save=<id>` is the save that was seen there: if another is there now, nothing is cleared and the answer is 409. The one being played is begun again |
| `GET /campaign` | the `save` this is, its `number` and `id`; the five `chapters`, each with its name, whether it is `open`, what it is `opened_by` and its `levels`: each won, open or not yet open, with its `level` in the chapter, the `measures` it has stars for, how often it was fought and won, the best points, turns and ticks and the `stars` those earn. `arrive` is the key of the level the player has got to, or null once the last level of Command is won. `basics` and `steps` are the levels of Basics and of Workshop, and `doctrines` the first eight of Freeplay once they are open. Also what is unlocked, and how many types the army holds and may hold; and `hardcore`, and where that is true no level has the `sprite` it is pictured with |
| `GET /campaign/army` | the army's types, each with its rules, its cost, what its rule program costs with the `warnings` of rules that cannot work, and the steps that use it, `used_in`. A version of a type names its `family`, its `version` and the type it was `made_from`; one that is `removed` is kept only for the steps that use it. `?step=<key>` is the level whose formation the rules are priced for, which matters to rules that give or follow orders |
| `POST /campaign/army` | add a type: `attack`, `health`, `energy` and `compute`, with a `sprite`, a `name`, a `symbol` and `rules` if wanted. A name left out is taken from the sprite, and a symbol from the name |
| `PUT /campaign/army/<name>` | change a type's name, symbol, sprite, statistics or rules; what the body does not name is left as it was. A type that is renamed keeps its units in every formation. With `step`, a change to its statistics or rules is that step's alone: where another step uses the type the answer is a new version, with the steps that keep the old one as `kept_by`, and the step's units become units of it. A name the step has a version in place of means that version, unless `exact` is true. Without `step` it is changed for every step |
| `POST /campaign/army/<name>/everywhere` | put a version's design into the type it was made from, for every step that uses either; the version is then gone |
| `DELETE /campaign/army/<name>` | remove a type in every version, and its units from every formation; `left` names the steps they left. With `?step=<key>` its units leave that step alone, and the type is kept for the others that use it |
| `GET /campaign/army/<name>/c` | the C the type's rules became, line by line with its ticks and the lines each rule stands on. `?step=<key>` is the level whose formation it is for |
| `GET /campaign/army/<name>/machine` | the machine code that C compiled to, with `?step=<key>` as well |
| `GET /campaign/vocabulary` | the conditions and actions the campaign has unlocked, with whatever number or signal each asks for and, for a forced move, the move it is the `twin` of; whether each names a `squad` and may name `everyone`, and for an order the ones there are to give, with the `place` each asks for; and the stock doctrines it may start from |
| `POST /campaign/rules/check` | what `rules` would cost a type of this `design`: each rule's sentence and ticks, the most a turn can cost, the cap, and the compute that would carry it; and `warnings`, each the number of a `rule` that cannot work, from 0, its `kind` (`never`, `late`, `unheard` or `ignored`) and the rule `above` that is in its way, if one is. `step` is the level whose formation it is for. Nothing is kept |
| `GET /campaign/steps/<key>` | a step's briefing: the one line it `asks`, its lesson, the `targets` its stars are earned within, budget, types, what it unlocks, and the opponent's units, flag and each opposing type's attack, health and energy. Never an opposing type's compute or program. It says the `chapter` and the `level` in it; a level not yet open says no more than that, its name and what it is `opened_by`. A level of Basics has as well the types it gives, `given`, with their rules and sentences, the `vocabulary` those are read with, and whether its units are an `exact` set. The first of Command has the types it offers ready made, `ready`, until the army has a type that gives orders. It says whether the save is `hardcore`, and in one that is the opponent is its name and the square of its `flag` |
| `POST /campaign/steps/<key>/ready` | add the types a level offers `ready` made to the army, and put them in its formation in place of what was there |
| `GET /campaign/steps/<key>/types` | the types of a level of Hacker, which are its own: each its design, its cost and the text of its `program`; how many it may hold, `room`; the `most` characters a program may have; and the types of the army that can be brought in, `workshop` |
| `POST /campaign/steps/<key>/types` | add a type to a level of Hacker: a design as an army's is, with a `program` if wanted |
| `POST /campaign/steps/<key>/types/from/<name>` | add a copy of a type of the army, with the C its cards become as its program |
| `PUT /campaign/steps/<key>/types/<name>` | change such a type's name, symbol, sprite, statistics or `program`; what the body does not name is left as it was. A program is kept whether or not it compiles |
| `DELETE /campaign/steps/<key>/types/<name>` | remove such a type, and its units with it |
| `GET /campaign/steps/<key>/formation` | the step's formation, proposed until it is arranged, with its cost against the budget and why it cannot be fought, if it cannot |
| `PUT /campaign/steps/<key>/formation` | replace the formation whole: `units` (each `type`, `x`, `y`) and `flag` |
| `DELETE /campaign/steps/<key>/formation` | put the formation back to what the campaign proposes |
| `POST /campaign/steps/<key>/formation/units` | place a unit: `type`, `x`, `y` |
| `PUT /campaign/steps/<key>/formation/units/<unit>` | move a unit: `x`, `y` |
| `DELETE /campaign/steps/<key>/formation/units/<unit>` | take a unit back |
| `PUT /campaign/steps/<key>/formation/flag` | choose the flag carrier: `unit` |
| `POST /campaign/steps/<key>/fight` | fight the step. Answered when the fight is over: `result` (`won`, `lost`, `drawn` or `undecided`), the outcome, the score of a win, the targets it `met`, the `new_stars` it earned, the step it `opened`, the key of the level a win leads to as `next`, or null for the map, the last turn worth showing, `shown_until`, and whether each side's flag fell, `flag_fell` and `their_flag_fell` |
| `GET /campaign/steps/<key>/fights/<which>` | a kept fight, `first_win` or `latest`: how it ended, its score, its turns, the last worth showing, and the account's types with the rules and sprites they fought with. Of an army that commands it has the `orders`: by unit, each time what it was told changed, with the turn it was heard, the turn it was `given` and `by` whom. In a hardcore save it has the enemies `met`: each its `type`, its `sprite`, the `attack`, `health` and `energy` it was built with, and as `seen` every turn it was met on, with where it stood, what health and energy it was left with, whether it carried the `flag` and whether it `fell` |
| `GET /campaign/steps/<key>/fights/<which>/turns` | the fight's turn numbers, as a game's record lists them |
| `GET /campaign/steps/<key>/fights/<which>/turns/<turn>` | one turn as a seat reads a resolved game, each of the account's own traces carrying `rules`: every rule as a sentence with what the turn did with it. On a level of Hacker there are none, and `ran` is the lines of the program that ran. In an army that commands, `told` is the order that stood for the unit and `sent` what it ordered and reported, in words. On the first level of Basics the turn of the first blow has an `account`: the player's unit's `compute` and `energy` and the `health` of both units, each as it was before the turn, with what was added and taken, and as it was after. It says whether the save is `hardcore`: in one that is, whatever `known` asks for, the board is what the player's army knew, and the units, events and marks are its own and those of the enemies it met on that turn |
| `GET /campaign/steps/<key>/fights/<which>/programs/<type_name>` | one of the account's types as the fight was fought with it: the listing, and the lines each rule stands on where it was made from rules |

`<key>` is `basics-1` to `basics-8` for a level of Basics, a step's number for
one of Workshop, `command-1` to `command-8` for one of Command, and
`doctrine-<name>`, or `freeplay-9` to `freeplay-16`, for one of Freeplay, and
`hacker-1` to `hacker-8` for one of Hacker. A
step is a level of Workshop: the army and its types belong to those, to Command
and to Freeplay, and no type can be added before the first step is open. A fight is a real game, resolved by the
code that resolves any game, but it is not one of the server's games: it is
kept in the campaign's own tree and no `/games` route lists or reads it.

# Accounts

The three CLI roles talk to a game by naming a number. A **server** does not
take anybody's word for it: over HTTP an account signs in, and what it may do
is decided by which seats it holds.

An account is who somebody is; a seat is which player number they hold in
which game. The numbers themselves are unchanged — 0 is still the
administrator, 1 to 999 the players, 1000 the observer — and what each is
entitled to is unchanged too. What changed is that a number now has to be
proved rather than asserted.

Accounts live beside the `games/` tree rather than inside any game, because a
person outlives every game they play in. **They are kept in the same backend
the games are**, chosen by the same `--backend` or `BOARD_GAME_BACKEND`: a
SQLite deployment keeps them in `accounts.sqlite3`, a YAML one in three files
under `accounts/`. A deployment is one thing or the other; there is no mixture.

Under the YAML backend the password hashes are in a readable file. They are
scrypt and are not reversible, but a file walks off more easily than a table
does, so `accounts/` is created `0700` and its files `0600` — keep them that
way, or run the SQLite backend, which is the default.

## First run

```
$ bgcapiserver &                  # creates accounts.sqlite3 if it is absent
```

The store is created with two accounts: **`admin`** with the password
`admin`, and **`observer`** with the password `observer`. **Both must change
their password before they can do anything else** — until they do, every
request is refused except the one that changes it. That is the whole point of
shipping with a known password: it is a way in, once.

```
# sign in, and change the password the account was created with
$ curl -s -X POST localhost:45678/sessions     -H 'Content-Type: application/json'     -d '{"username":"admin","password":"admin"}'
{"kind":"admin","must_change_password":true,"token":"...","username":"admin"}

$ curl -s -X POST localhost:45678/accounts/current/password     -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json'     -d '{"current":"admin","new":"something-better"}'
```

A password is at least 8 characters and nothing else is required of it. The
administrator can set anybody's password without knowing it
(`POST /accounts/<name>/password`); an account changes its own by giving the
one it has now.

**None of this needs a browser, or even a server.** `login` at the prompt of
any role does the same thing, and against local storage it opens the account
store beside the games — so the first password can be changed on a machine
that has never run `bgcapiserver`:

```
$ bgcserver -g 1
bgcserver> login admin
password:
signed in as admin (admin)
signing in locally reads and changes an account; playing a local game needs
no account
admin must change its password before doing anything else
new password:
new password again:
password changed
```

The password is typed at a prompt that does not echo it and never as a word on
the command line, so it reaches no shell history and no process listing.

## Joining a game

The administrator sets a game up as it always did — `set board`, then
`add player <number> [budget]` for each seat. Anyone else registers an
account and takes an open seat:

```
$ curl -s -X POST localhost:45678/accounts     -d '{"username":"ada","password":"secret12"}' -H 'Content-Type: application/json'
$ curl -s localhost:45678/games/1/seats -H "Authorization: Bearer $TOKEN"
$ curl -s -X POST localhost:45678/games/1/seats/2 -H "Authorization: Bearer $TOKEN"
```

`admin` and `observer` are reserved and cannot be registered, in any case.

A seat can be taken until a turn of that game has resolved — so a game that
has been set up but not yet played is still joinable, which is when somebody
looking for a game to join would arrive. It can be given up in that same
window and not after.

**One account may hold several seats in one game.** That is deliberate: it is
how one person plays both sides to try the game out without needing a second
person. Each seat stays a separate identity — its own army, its own programs,
its own view, and its own setup to commit — so holding both is no way round
the fog of war. Because a seat is not implied by the account, it
stays in the address: `/games/1/players/2/...` is seat 2, and two browser tabs
can be two seats.

**The observer is the one account that may hold no seat.** It is 1000 of every
game and sees every unit of every player, so a seat it held would be a seat
played with the whole board in view — and the account is shared. A claim from
it is refused.

### Playing a game single-handed, to test a change

The administrator may take a seat like anybody, and a seat it holds is an
ordinary seat: it sees what that seat may see and no more, it spends that
seat's budget, and the turn waits for it. Nothing about being the
administrator reaches into it. So one person with one account can set a game
up and play every side of it, which is the quickest way to try a rule change
end to end:

```
$ curl -s -X POST localhost:45678/sessions       -d '{"username":"admin","password":"admin"}' -H 'Content-Type: application/json'
$ curl -s -X POST localhost:45678/accounts/current/password       -d '{"current":"admin","new":"admin-secret"}' -H 'Content-Type: application/json' -H "Authorization: Bearer $TOKEN"
$ curl -s -X POST localhost:45678/games          -d '{"gameno":"1"}' -H 'Content-Type: application/json' -H "Authorization: Bearer $TOKEN"
# set board, add player 1, add player 2, commit — as player 0
$ curl -s -X POST localhost:45678/games/1/seats/1 -H "Authorization: Bearer $TOKEN"
$ curl -s -X POST localhost:45678/games/1/seats/2 -H "Authorization: Bearer $TOKEN"
```

`admin` starts with the password `admin` and must change it before it may do
anything else, which is the first call above. From there, drive each seat at
its own address — in two browser tabs, or as two `bgcclient` sessions carrying
the same token — and commit them one at a time; the turn resolves when the
last of them has. Playing every side means seeing each side's blind view in
turn, which is not the game the rules describe; it is a way to exercise them,
not a way to play.

## Playing over HTTP from the command line

A role talking to a server has to say who it is. Started at a terminal with no
token, it asks:

```
$ export BOARD_GAME_SERVER=http://127.0.0.1:45678
$ bgcclient 1 2
signing in to http://127.0.0.1:45678
username: ada
password:
signed in as ada (player)
bgcclient>
```

An account that must change its password is asked for a new one there, before
the session is opened. A token skips the asking, which is what a script or a
bot uses, since it keeps a password out of a shell history:

```
$ export BOARD_GAME_TOKEN=...        # or bgcclient --token ...
$ bgcclient 1 2
```

A role started against a server with **no token and nobody at the terminal** —
a pipe, a script, `matches/` — says a token is needed and exits rather than
opening a session it cannot act through.

**Playing locally needs no account at all.** Without `BOARD_GAME_SERVER` the
roles open the game directory themselves, and there is no server to prove
anything to. The account commands still work there; they just are not needed
to play.

### The account commands

Every role offers the same four, whatever else they differ on — who you are is
not a thing one role may ask and another may not:

| command | what it does |
| --- | --- |
| `login [<username>]` | sign in; the password is asked for at a prompt, never typed as an argument |
| `logout` | end the token this session signed in for |
| `whoami` | which account this session is signed in as, and its kind |
| `passwd` | change the password of the account you are signed in as |

A token lives in the process and nowhere else: a session signs in each run, or
is given a token with `--token` or `$BOARD_GAME_TOKEN`. Nothing writes a
credential to a file.

## What the observer sees

The observer account sees **every unit of every player**, on every game —
that is what the rules grant the observer, and it is what makes watching a
game worth doing.

It is one shared account, and **nothing stops somebody who holds a seat in a
game from also signing in as the observer to see the whole board**. That is
deliberate rather than an oversight: the enforcement that would work costs
live spectating, and this is a game played among people who would rather play
it than win it. Change the observer password to whatever your group is
comfortable sharing, and tell people what it shows.

## Keeping it

The account store — `accounts.sqlite3` or `accounts/`, depending on the
backend — sits beside `games/` and is worth backing up with it. Losing it
makes every game unreachable over HTTP while leaving the games themselves
perfectly intact — a membership names a seat rather than being part of one —
so the recovery is to recreate the accounts and claim the seats again.

## Web service - what's next
 * TLS. Tokens and passwords cross the wire in clear, and `bgcapiserver`
   binds `127.0.0.1` by default. A home or club Wi-Fi is a trusted network,
   and [playing in the same room](#playing-in-the-same-room) on one needs
   nothing more than `--host 0.0.0.0`; anything reachable beyond one wants
   TLS in front of it, and a real WSGI server rather than Flask's
   development one.

# Working on the code

For an editable install (the commands run the source in `src/` rather than
a copy of it) plus the linter used in CI:

```
pip install -e '.[dev]'
```

The test suite wants `pytest`:

```
pip install pytest
pytest                          # whole suite (YAML backend by default)
BOARD_GAME_BACKEND=sqlite pytest   # same suite over SQLite
pytest tests/test_basic.py      # or one file
```

`tests/test_browser_walks.py` serves a deployment on a local port and
walks the web interface in a real browser, with the scripts under
`tests/browser/`. It needs Node with Playwright and its browser installed,
and is skipped, saying so, where they are not. The GitHub builds install both
and fail if the browser does not open.

The suite runs the installed commands when they are on your path and falls
back to the module files when they are not, so it passes either way — but
`tests/test_cli_installation.py` skips unless you have installed the package,
and that is the file that proves the commands work at all.

**Install editable, not plain, while you are working.** A `pip install .`
copies the source into `site-packages`, and the suites that drive the roles
as subprocesses — `tests/test_cli_*_surface.py` and
`tests/test_server_client_integration.py` — then run that copy rather than
what you have just edited. They go green against the code you replaced, which
looks exactly like passing. `pip install -e` points them at `src/`.

## Playing a series

`matches/` plays games between doctrines through the real roles - one
`bgcserver` that registers the seats and commits, one `bgcclient` per seat
that sets its army up and commits, and the record read back through the
same client once the game has resolved. A doctrine is a file under
`src/board_game_concept/campaign/doctrines/` (the campaign fights the same files): the types it fields with their four statistics, the
program each type's units run, where its units stand and which carries the
flag - or nothing but programs, for a doctrine that keeps the stock army
and only tells it how to think. Once both seats have committed there is
nothing left for anybody to decide: the game plays itself to its end, and
the harness writes down what the record says. A game is played on the
game's own defaults: nothing names a board size or a budget, so it is the
8 x 8 board, 320 points a seat, and the stock army each seat opens with.

```
python matches/arena.py --game 221 --p1 flag_hunt --p2 lancers   # one game; a shipped
                        # doctrine by name, or a path to a file
matches/series.sh                                        # games 221-240
PARALLEL=4 matches/series.sh 225 226                     # some, at once
```

Each game writes `matches/logs/game_<n>.log` - each seat's setup, the
board after every turn, what every turn did, every refusal, the outcome and
the final units - beside the roles' transcripts and a turn-by-turn history
in JSON. The series are written up in `matches/RESULTS-*.md`; the current
one is `matches/RESULTS-PROGRAMS-IN-C.md`, and the earlier ones say at their
head which rules they were played under. `tests/test_match_harness.py`
checks every doctrine's army and programs against the game's own rules
without playing a game; `pytest -m slow tests/test_match_harness.py` plays
a short game through the real roles as well.

`python matches/basics.py` measures how hard each level of the campaign's Basics
is: the share of two hundred formations, drawn from what the level allows, that
win it. `tests/test_campaign_basics.py` holds the shares it answers and that each
is less than the last.

## Measuring how deep the game is

`python matches/depth.py` takes a **reading** of how deep the game is:
whether a better army beats a worse one, and a better one still beats that,
for as far as breeding can climb. Armies made of cards are bred at equal
points in runs that never meet. In each generation of a run new armies -
changed copies of its newest champions, and fresh ones - fight the bench and
its champions old and new, and the one that does best over all of them
becomes the next champion. Then champions of every run fight a round robin,
every pairing once from either seat, and the figures are counted from that
alone. A fight is `Campaign.duel` in
`service/campaign.py`, which fields two armies written as a level's reference
army is and resolves the game by the calls a campaign fight makes: the meter
decides no result, and changes nothing of the game.

Two lists of armies written by hand fight the round robin beside the
champions, so that what breeding found can be set against what a person
would try. The **bench** is the five files under `matches/bench/`, each one
plain idea made of cards: seven heavy hunters, ten glass lances, the
campaign's own lances, sixteen pikes and thirteen turrets. Breeding is held
to it: every new army of every generation fights each army of the bench
once from either seat, ahead of the champions of its run. No run begins
from it: the new armies of a first generation are all fresh, so that what a
run finds is its own. The armies **held back** are the doctrines the game
ships that have units of their own. No run meets one, so what the champions
do against them is what they were not bred for. An army of either list is
in no band and counts toward no tier, and one the game refuses at the
budget of a reading takes no part in it.

Four ways of breeding against the bench were judged on eight readings of
the game, and this is the one kept. `matches/RESULTS-BENCH.md` sets the
four side by side and says what was given up for it. A reading says at its
head which breeding it was taken with, by number, and that is 4 today: one
taken with another is not to be set beside it.

```
python matches/depth.py                    # a usual reading: 4 runs of 63 generations,
                                           # an hour or more on four cores
python matches/depth.py --seeds 5 6 7 8    # the same again from other seeds
python matches/depth.py --size small --out /tmp/reading    # seconds, to see the shape of one
python matches/depth.py --size small --seeds 3 4 --out /tmp/entered --enter /tmp/reading/armies/r1g3.yaml
```

A reading prints six figures, each with the counts it comes from:

  * **Fair** - how many pairings changed their winner with the seat. Near
    none is a game where it does not matter who sits where.
  * **Decided** - how many fights had a winner. The rest were drawn, or
    stopped undecided.
  * **Tiers** - the ladder. Champions are sorted into bands by how long
    their run had been bred - generation 1, then 2 to 3, 4 to 7, each twice
    as long as the last - and a tier is a band that wins twice for every
    once it loses against the tier below, counting only armies of runs it
    never met, and only where twenty such pairings have a winner. More
    tiers is a deeper game, and a usual reading can find five. Every band
    against every earlier one is printed as well, so that a slope too gentle
    to make a tier can still be seen.
  * **Counters** - the width. Of the threes of champions in which every
    pairing has a winner, how many beat each other in a circle: among all
    the champions, and among those of the last band alone. Circles in the
    last band are styles that beat each other at the top. Circles only
    among the early bands are a game with one best way to play.
  * **The best all-rounder and the mix** - the army with the best record
    of the round robin, and a mix of armies, each with a share, that no
    army wins against more often than it loses. One army holding the whole
    mix is a cookie cutter; many armies with small shares is a game with no
    one answer.
  * **Bench** - how the champions of the last band stand against plain
    play: the pairings they won and lost with the armies of the bench, and
    with the armies held back, in all and army by army, each army with its
    own record and place. Where the last band lost more pairings than it
    won against either list, the reading says at its head that its
    champions are short of plain play: the ladder it found is one a
    person's first idea stands above.

Breeding is a weak player, so a reading is the least depth the game has and
never the most. What it is for is setting two sets of rules side by side.
The seeds choose which armies are tried and nothing within a fight, so the
same seeds and size give the same reading on any machine and any number of
cores, and a reading taken before a rule change and one taken after differ
by the rule alone. A change is judged on a second reading, from seeds it was
not tuned with.

A reading writes a folder - `matches/depth/<size>-<seeds>` unless `--out`
names another, and with an army entered `-with-` and its name after that, so
that it is not written over the reading without it - with `reading.yaml`,
which holds the commit, the board, the budget, the seeds, the size and every
figure; `armies/`, every army of the round robin as a file, written as a
level's reference army is, the bench and the armies held back among them as
they were fought; and `results.csv`, every fight of the round robin. Only
the readings a write-up is of are kept in the repository; any other folder
under `matches/depth/` is ignored. An army file can be entered in another
reading with `--enter`, as the champion `r1g3` of the small reading is
above, and so can one of your own, in cards or with programs in C named as a
doctrine names them. It fights the round robin and is listed with its record
and its place among the champions, in no band and counting toward no tier.
It goes by its file's name, or by `entered-` and that name where a champion,
an army of the bench or an army held back is called the same. To watch two
armies of a reading fight through the real roles, write them out as
doctrines and hand them to the arena:

```
python matches/depth.py --doctrine /tmp/reading/armies/r1g3.yaml /tmp/reading/armies/r2g3.yaml --out /tmp/reading/doctrines
python matches/arena.py --game 901 --p1 /tmp/reading/doctrines/r1g3.yaml --p2 /tmp/reading/doctrines/r2g3.yaml
```

The two readings of the game that a change to its rules is measured against
are written up in `matches/RESULTS-DEPTH.md`, with their folders beside it
under `matches/depth/`. Bred against the bench, the champions of the last
band are past plain play in both: from seeds 1 to 4 they won 67 pairings
and lost 36 against the bench, and from seeds 5 to 8 they won 86 and lost
16. Each found one tier of five. About one fight in seven had no winner.
And the two found different armies at the top: lances sent by posts in one,
hunters behind walls of one point in the other. They take the place of the
first readings, which were bred with no bench and whose champions lost to
it, and the write-up says what those said that these do not. The six
readings of the three ways of breeding that were not kept are under
`matches/depth/judged/`.

`tests/test_depth_meter.py` holds the league and its figures to made-up games
whose depth is known - one that is all ladder, one that is all counters and
one that is both - before they are trusted with this one, and `pytest -m slow
tests/test_depth_meter.py` plays a pairing of bred armies through the real
roles and checks that it ends as the reading said.

# Console scripts

Installing the package puts one command on your path per role:

  * `bgcclient <gameno> <player_number>` → runs the player client interface
  * `bgcserver -g <gameno>` → runs the game server/admin interface
  * `bgcobserver <gameno>` → runs the neutral game observer

The three roles are three identities: 0 is the administrator, 1 to 999
are the players, and 1000 is the observer. `bgcclient` takes a player's
number and refuses one outside that range.

Each resolves a game against the directory you run it in, as `games/_<gameno>`.

Inside a session, `show board`, `show types`, `show units`, `show players`,
`show pending`, `show program <type>` and `show turn <n>` print tables.
Ending the command in `json` — `show units json` — prints the same thing as
one JSON document instead, so a session can be driven by something other
than a person:

```
bgcclient> show types
PLAYER  NAME   SYMBOL  ATTACK  HEALTH  ENERGY  COMPUTE  PROGRAM  COST
     1  Cross  X            1      10      10        2  yes        23
```

A type's program is written in a C file and given to the type with
`set program <type> <file>`, during setup. `show program <type>` lists it
back with the ticks each line costs, the total of each function and the
per-turn cap the type's compute buys; `show machine <type>` prints the
machine code it compiled to, for whoever asks. `GAME_RULES.md` R10 is the
language and its costs, and `PROGRAMMING_GUIDE.md` is the guide to writing
programs, with `unit.h` as its reference.

# Completion

Inside a session, Tab completes what can be typed next. That is the commands
the role you are running accepts, the `show` subjects it may ask for, the
trailing `json` — and the names only the game knows: your own units for
`remove unit` and `set flag`, and the types you have defined for `add unit`,
`set program` and `show program`. A unit you deployed a moment ago completes
without a reload. `load board`, `load player` and `set program` complete
paths.

You get line editing and within-session history with it: arrow keys, Ctrl-A,
and up-arrow to recall what you typed before.

None of this happens when a session's input is not a terminal. Driven by a pipe
or a file — which is how the test suite drives every role — a session prompts
and answers exactly as it always has, with no editing and nothing but its own
output in the transcript.

For completing the commands themselves, source the script for your shell:

```
source completions/bgc.bash            # bash
source completions/bgc.zsh             # zsh, after compinit
```

Then `bgcclient <TAB>` offers the game numbers under `games/`, a second `<TAB>`
offers the players registered in that game, and `bgcserver -g <TAB>` offers
game numbers. They are files to source; installing the package still puts three
commands on your path and nothing else.

The standalone test harness has no command of its own — it is developer tooling
rather than something an installed game needs, so run it as a module:

```
python -m board_game_concept.test_suite
```

