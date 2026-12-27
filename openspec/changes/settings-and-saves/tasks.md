# Tasks

Three parts that can each be finished on its own: multiplayer out of the app (1),
the saves (2 and 3), and the screen (4 and 5, of which 5 needs 3).

## 1. No multiplayer in the app

- [x] 1.1 Add `multiplayer` to `create_app`, on by default, and to the answers of `GET /accounts/current` and `POST /sessions`; pass `False` from `embedded.start`. Verified by: tests that an ordinary server says true and the embedded one false, and that every field served before is as it was.
- [x] 1.2 Where it is false, draw no link to the lobby on the map, a level or the observer's card, and take the addresses of the lobby, an armoury and a seat as `#/`. Verified by: a browser walk on a server of each kind, over the map, a level of each chapter, a fight's result and each of those addresses; the existing walks pass unchanged.
- [ ] 1.3 In `android/drive.cjs`, look for any link to multiplayer on the map and a level, and open the lobby's address. Verified by: the drive finds none and lands on the campaign, and fails with `multiplayer` left on.
- [x] 1.4 Say in the README's Android section that the app is the single-player game, and in `MODULE_DESCRIPTION.md` where the setting is. Verified by: both name what turns it on again.

## 2. Keeping three saves

- [x] 2.1 Give `CampaignStore` the index and saves by id, in both backends, with id 1 where a campaign is kept today. Verified by: store tests on each backend of no index, three saves kept apart, a campaign kept by the version before read as save 1, and no index file made by only reading.
- [x] 2.2 Clear by changing the index and then deleting, and remove what nothing refers to. Verified by: tests that stop between the two and find the save cleared, that ids are not used again, that clearing id 1 leaves the index, the lock and the other saves, and that no file of a cleared game is left.
- [x] 2.3 Have `Campaign` work on the save being played, resolved inside its hold. Verified by: the existing campaign tests pass unchanged, and a test of two saves fought in turn finds the stars, army, formations and kept fights of each as they were left.

## 3. Asking about saves

- [x] 3.1 List, play and clear saves in `service/campaign.py`, with what each has reached and its stars by chapter. Verified by: tests on both backends of every scenario of `campaign-saves` that is not about the interface, among them a finished save and a damaged one, and that the stars equal the map's.
- [x] 3.2 Refuse a request meant for a game that is not being played. Verified by: tests of a change, a fight and a kept fight asked for with an old id after changing and after clearing, each refused with nothing changed, and of the same requests with no id answered as before.
- [x] 3.3 Serve the three routes, `save` on every campaign route, and `save` in `GET /campaign`. Verified by: route tests that include the observer, a request with no token, a save numbered 4, and a second clear with an old id.
- [x] 3.4 Document the routes and the parameter in the README's table and the store in `MODULE_DESCRIPTION.md`. Verified by: each request in the table answered as it says.

## 4. The settings screen

- [x] 4.1 Add `settings.js` with the dialog and the gear button, in the page's heading and a level's, and move the volume controls into it. Verified by: the sound and music walks pass, changed only in how the volume is reached, with a browser that has no sound among them.
- [x] 4.2 Close by button, `Escape` and back, leaving the screen beneath as it was. Verified by: a walk that opens and closes it each way from the map, a level with a card open, a replay and the lobby, and then goes back once more to the screen before.
- [x] 4.3 Keep keys from the screen beneath, and hold a fight and a replay while settings is open. Verified by: a walk that opens it on turn 5 of a fight and turn 8 of a replay, presses `Space` and the arrows, waits, and finds the next turn follows on the beat with the music never stopped.
- [x] 4.4 Fit it to the window. Verified by: a walk at 360 by 640, 640 by 360, 900 by 480 and 1280 by 800, and screenshots looked at for each.
- [x] 4.5 Rewrite the README's Sound section and the entry for `sound-control.js` in `MODULE_DESCRIPTION.md`. Verified by: neither speaks of a speaker button, and a search of the source and the docs finds no other that does.

## 5. Choosing a save

- [x] 5.1 Open on the screen where a save is chosen, play or begin one from it, and lead back to it from the map and settings, with changes not yet kept waited for. Verified by: a walk that begins save 2, wins a level, drops out, plays save 1 and finds each at its own level with its own stars, reloads a level and stays on it, and the observer shown no saves. The walks that arrived at a level now choose a save first.
- [x] 5.2 Clear a save after its question, any where a save is chosen and the one being played from settings. Verified by: a walk that keeps it, then clears another and then the one being played, by touch and from the keyboard alone, and finds the volume unchanged.
- [x] 5.3 Send the game's id with every campaign request, and when it is refused say so and load the save being played. Verified by: a walk with two tabs, one changing saves and one clearing, in which the other tab changes nothing.
- [x] 5.4 Keep what cards have been shown as new by game. Verified by: a walk in which a cleared save shows them as new again, and one that starts with the old key and does not.
- [x] 5.5 Say what a reader needs of the list, the question and what was done. Verified by: the walks read the names of the controls and what is announced.
- [ ] 5.6 Describe saves and clearing in the README's campaign section, for a player. Verified by: a person following it alone begins a second game, goes back to the first and clears the second.

## 6. The whole

- [x] 6.1 Play from an account kept by the version before, on each backend: update, find it as save 1, begin save 2, restart the server, and clear save 1. Verified by: a test that starts from files written by that version.
- [ ] 6.2 In `android/drive.cjs`, open settings, choose a save when it opens, begin a second, close and reopen the app, change back, clear one, and close settings with the phone's back. Verified by: the drive passes in the Android workflow.
- [x] 6.3 Add the new and changed requirements to `SPEC_COVERAGE.md`. Verified by: every one names the test that holds it, or says that none does.
- [x] 6.4 Run the Python suite on both backends, flake8 and `openspec validate settings-and-saves --strict`. Verified by: all pass.

## Workflow follow-up

- Show the settings screen, on a phone and on a desktop, for approval.
- Archive the change and sync its specs once approved.
