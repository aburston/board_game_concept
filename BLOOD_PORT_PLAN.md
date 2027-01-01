# Porting the whole game to Blood

The plan for a game with no Python in it, on a branch of its own. `master` stays
the Python game. The work itself is tracked in
`openspec/changes/port-game-to-blood`.

## In short

- **Everything that runs is rewritten in Blood**, except the web page, which
  stays in JavaScript, and the phone's one screen, which stays in Java.
- **It never goes onto `master`.** The branch is there to judge Blood by, and to
  come back to when Blood is ready for real use.
- **Python goes at the end.** Until then it answers what each piece of Blood is
  checked against. Its answers are kept as test data.
- **The rules come first, then storage, the campaign and the server, then the
  commands and the app.**

## What there is to port

| Part | Lines | Where it goes |
|---|---:|---|
| Compiler and preprocessor | 4,150 | **Done** |
| The fight: board, units, machine, map, events | 3,440 | Done |
| The rule language | 1,600 | Stage 2 |
| Service: campaign, games, turns, replay | 6,400 | Stages 3 and 5 |
| Storage: SQLite and YAML | 3,210 | Stage 4; YAML is not ported |
| HTTP server | 2,100 | Stage 6 |
| Command line | 3,460 | Stage 7 |
| Android host, in Java | 240 | Stays Java |
| The web page, in JavaScript | 14,830 | Stays JavaScript |
| Tests, in Python | 41,700 | Replaced as each stage is checked |

The compiler came to about as many lines in Blood as in Python, so these are
fair guesses at what has to be written. What is left, without the page and the
YAML storage, is about four times the size of the compiler.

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

| Stage | What | Checked by |
|---|---|---|
| 1 | The fight | The same fights give the same record, byte for byte |
| 2 | The rule language | The same C, prices and refusals |
| 3 | Playing a game: turns, endings, what each seat sees | The same records for whole games |
| 4 | Storage, in SQLite | A save written by either opens in both |
| 5 | The campaign | The same answers to a campaign played in both |
| 6 | The server | Recorded requests, and the walks that drive the page in a browser |
| 7 | The commands | Recorded sessions |
| 8 | The Android app | A level won on an emulator and on a phone |
| 9 | Python removed | A fresh clone builds and passes with Blood and Node alone |

Tests are in Blood, beside the code. `blood test` runs again only what a change
can reach, so a check takes about a second where the Python suite takes half an
hour.

## Risks

- **Blood changes quickly.** It is pre-alpha and promises no compatibility. Since
  0.0.30 its HTTP server has already moved to another package.
  Pin the version, and upgrade once the port is finished, as the
  first act of a refresh.
- **Its cryptography is unaudited**, by its own account. The game needs password
  hashing and random tokens, not TLS. Use its AWS-LC package for these if it
  builds for Android; otherwise keep the server on the machine it
  runs on.
- **Fewer systems.** No Android 7 or 8, no 32-bit phones, no building on Intel
  Macs, and Windows is experimental.
- **The two games drift apart.** Once this one is finished, a change on `master`
  does not reach it. Refreshing it means porting what changed since.
- **Few people know Blood.** Anyone who wants to change the game has to learn it.
