## 1. The fight

- [x] 1.1 Port the unit machine: reading machine code and running a unit. Verified by: every program of the game and made-up ones, run in made-up places, give the same result in both.
- [x] 1.2 Port the board: moves, contests, sight, each army's map and the events. Verified by: made-up armies fought to the end give the same events and state every turn.
- [x] 1.3 Port placement, budget, sprites, the stock army and the wording of events. Verified by: the same answers from both.

## 2. The rule language

- [x] 2.1 Port rule lists to C, prices, warnings and refusals. Verified by: every stock rule list and made-up ones give the same C and the same answers.
- [x] 2.2 Port the catalogue, the tariff and the vocabulary. Verified by: the same JSON.

## 3. Playing a game

- [x] 3.1 Port turn resolution, the record, the state hash and how a game ends. Verified by: whole games give the same records and hashes.
- [x] 3.2 Port what each seat is shown, and replays. Verified by: the same JSON for every seat of those games.

## 4. Storage

- [ ] 4.1 Port the game, account and campaign stores on SQLite. Verified by: a save written by either is read by both.

## 5. The campaign

- [ ] 5.1 Build the levels and doctrines into the program. Verified by: each level reads the same as the Python has it.
- [ ] 5.2 Port saves, armies, formations, fights, stars, unlocking and hardcore. Verified by: the same answers to a campaign played through in both.

## 6. The server

- [ ] 6.1 Port accounts, sessions, tokens and guards. Verified by: an account made by the Python game signs in, and each refusal is the same.
- [ ] 6.2 Serve the page and every route. Verified by: requests recorded from the Python server get the same answers.
- [ ] 6.3 Run the browser walks against the Blood server. Verified by: each walk passes.

## 7. The commands

- [ ] 7.1 Port `bgcapiserver`, `bgcserver`, `bgcclient` and `bgcobserver`, with completion. Verified by: recorded sessions read the same.

## 8. The app

- [ ] 8.1 Start the Blood server from the Android app, with its own ID, name, icon and port 45680. Verified by: a level is won on an emulator and on a phone.
- [ ] 8.2 Write the notices for what the app now carries, and build it in CI. Verified by: the APK downloads and installs beside the Python one.

## 9. Retiring Python

- [ ] 9.1 Keep the recorded answers as test data and port the tests they do not cover. Verified by: a list of the Python tests, each with what replaced it.
- [ ] 9.2 Remove the Python, its tests, packaging and workflow. Verified by: no Python file is left, and a fresh clone builds and passes its tests with Blood and Node alone.
- [ ] 9.3 Rewrite the README, MODULE_DESCRIPTION and openspec/config.yaml, with how to refresh the branch for a newer Blood. Verified by: following the README on a clean machine plays a game.
