# Porting the whole game to Blood

A plan, not a decision. It says what order to port the game in, what each stage
delivers, how each is proved, and where to stop if Blood turns out not to suit.
The first stage is nearly done; each later one gets an OpenSpec change of its
own before any code is written.

## In short

- **Port from the rules outward, and then build the server whole.** The
  compiler is done. Next is the fight itself, then the rule language. Those
  three run inside the Python game as a library. After that, calling Blood from
  Python piece by piece stops paying, and a complete Blood server is built
  beside the Python one.
- **The campaign comes before multiplayer.** The phone app is the campaign
  alone, so that is the shortest way to an app with no Python in it.
- **Python stays until the end**, as the answer everything is checked against.
  Every stage can be undone by going back to it.
- **The web page stays in JavaScript**, unless a trial of one screen says
  otherwise. It is the one part where Blood offers the player nothing today.
- **Four things need your decision.** They are at the end.

## What there is to port

| Part | Lines | Where it goes |
|---|---:|---|
| Compiler and preprocessor | 4,150 | **Done** |
| The fight: board, units, machine, map, events | 3,440 | Stage 1 |
| The rule language | 1,600 | Stage 2 |
| Service: campaign, games, turns, replay | 6,400 | Stages 3 and 5 |
| Storage: SQLite and YAML | 3,210 | Stages 3 and 5; YAML is not ported |
| HTTP server | 2,100 | Stages 3 and 5 |
| Command line | 3,460 | Stage 5 |
| Android host, in Java | 240 | Stage 4, and it stays Java |
| The web page, in JavaScript | 14,830 | Stage 6, a decision |
| Tests, in Python | 41,700 | See "How the tests carry over" |

The compiler came to about as many lines in Blood as in Python, so these are
fair guesses at what has to be written. What is left, without the page and the
YAML storage, is between four and five times the size of the compiler.

## What has been tried

Each of these would have changed the plan if it had gone the other way.

| Question | Answer |
|---|---|
| Can Blood match the Python exactly? | Yes. About 25,000 made-up programs, and the game's own, compile alike |
| Is it quicker? | The compiler is, by about 5 to 7 times on the game's own programs |
| Can it read the saves people have? | Yes. All 20 tables of a real account, campaign and fight read the same |
| Can Python read what it writes? | Yes, for one small change to a real fight. SQLite's own integrity check passed |
| Can it check the passwords people have? | Yes. A password the game stored is accepted, and a wrong one refused |
| Does a server in Blood work? | A one-page server answers on Linux. It also builds for `android-arm64`, at 0.5 MB; that build has not been run |

Not tried yet: a Blood server running on a phone, Blood and Python using one
save at the same moment, and anything on Windows.

## The stages

### Stage 0. Finish the compiler

`openspec/changes/compile-programs-in-blood`, groups 7 to 9: the game uses it,
and the Blood app carries it. This is the first time players run Blood, on a
part that can be switched off.

### Stage 1. The fight

The unit machine, the board, movement, combat, what each army knows, and the
events of a turn.

- **Boundary:** one call plays a whole fight. It takes the setup and gives back
  the record, turn by turn. Calling in once a unit or once a turn would spend
  the time saved on passing text back and forth.
- **Proof:** the same setup gives the same record, byte for byte, from both.
  Setups come from every campaign level, the shipped doctrines against each
  other, and made-up armies.
- **Why next:** it is the heart of the game, touches no file or network, and
  Blood can enforce the rule that matters most here. With `caps: []` the
  compiler refuses any use of a clock or a random number.
- **Stop here if** a difference turns up that cannot be explained, or the
  record cannot be matched without copying quirks of Python.

### Stage 2. The rule language

`rule_program.py`, the unit catalogue, the cost table and the campaign's levels,
which are YAML files today and would be built into the program.

- **Proof:** the same C, the same prices and the same refusals for every stock
  rule list and for made-up ones.
- **After it**, everything that decides what happens in a game is in Blood.

### Stage 3. A server for the campaign

A second server, in Blood, with the accounts, the saves, the campaign and the
page's files. It is a program of its own, not a library: the service reads and
writes storage throughout, and putting Python between the two would mean
writing that join only to throw it away.

Built in slices, each usable from a browser:

1. Serve the page and sign in with an existing account.
2. Saves, briefings and the army.
3. Formations, fights and replays.
4. Hardcore saves, and the record of stars and points.

- **Proof:** the same requests are sent to both servers, and the answers and the
  database left behind are compared.
- **Storage:** the same SQLite files and schema, so a save can go back to the
  Python game at any time. One program at a time may use a directory until
  sharing one has been tested.
- **Stop here if** saves cannot be shared safely, or the HTTP package is not
  sound enough to put on a network.

### Stage 4. An app with no Python

The Blood app starts the Blood server in place of Chaquopy's Python. The Java
screen, which is a browser pointed at the page, stays.

- **What the player gains:** today's app is 22.8 MB, most of it Python. A much
  smaller download that starts sooner is expected; both are to be measured.
- **Proof:** `drive.cjs` passes as it stands, and a save made by the Blood app
  of Stage 0 opens.
- **First, a trial:** the one-page server above, run on your phone. It takes
  little work and could be done during Stage 1, so that a surprise comes early.

### Stage 5. Multiplayer and the command line

Games between players, `bgcserver`, `bgcclient`, `bgcobserver` and
`bgcapiserver`, as one program with the same commands and output.

- **Proof:** the command-line tests, which run the commands as a user does,
  pass on both.
- **After it**, nothing a player uses needs Python.

### Stage 6. The page

Recommended: leave it in JavaScript. It is already quick, works in any browser,
and has 15,000 lines of behaviour that players know. Blood draws on a canvas
instead of using the browser's own text and buttons, which puts at risk text
selection, screen readers, and the tests that drive the page.

If you do want it ported, rebuild one screen first, the rule editor, and try it
on a phone and with a screen reader. Decide from that.

### Stage 7. Retire Python

Only when the Blood game has been the one people play for a while, with no
difference found.

- Publish downloads for each system in place of `pip install`.
- Keep the recorded answers of the Python game as test data. Once it is gone
  there is nothing left to compare with.
- Leave the last Python release up for the systems Blood does not reach.

## How the tests carry over

The tests are larger than the game, so they decide how safe this is.

| Tests | Files | What happens to them |
|---|---:|---|
| HTTP | 33 | Made to talk to a server over a real connection, then run against both |
| Command line | 42 | Run against both, as they run commands already |
| Rules, service and storage | 48 | Call Python directly. Each stage turns its own into comparisons, then into tests in Blood |
| Page, art and documents | 5 | Unchanged |

Moving the HTTP tests to a real connection is useful by itself and is the first
task of Stage 3. Until the Python is retired, every change to the rules has to
be made twice, so the best time for a stage is when no large change to that part
is planned.

## Risks

- **Blood changes quickly.** It is pre-alpha and promises no compatibility. Since
  0.0.30 its HTTP server has already moved to another package.
  Pin the version, and upgrade between stages and never during one.
- **Its cryptography is unaudited**, by its own account. The game needs password
  hashing and random tokens, not TLS. Use its AWS-LC package for these if it
  builds for Android; otherwise this has to be settled before Stage 3 is put on
  a network.
- **Fewer systems.** See the first decision.
- **Two of everything for a while.** The comparisons catch a change made to only
  one, and the cost is real. Stopping after Stage 2 or Stage 4 leaves a sound
  game; stopping in the middle of one does not.
- **Few people know Blood.** Anyone who wants to change the game has to learn it.

## Decisions for you

1. **Who may be left behind?** Blood does not run on Android 7 or 8, or on
   32-bit phones. It does not build on Intel Macs, and Windows is experimental.
   Hosting from a phone with Termux has not been tried.
   *Suggested: keep the Python release for them, and decide at Stage 7.*
2. **May the YAML storage go?** SQLite is the default. *Suggested: do not port
   it, and give a command that converts a YAML game to SQLite.*
3. **Does "everything" include the page?** *Suggested: no, or a trial of one
   screen after Stage 4.*
4. **How far to commit now?** *Suggested: Stage 1, and the trial server on your
   phone. Decide on Stage 3 from what those show, as it is the largest step and
   the one that is hardest to stop halfway.*
