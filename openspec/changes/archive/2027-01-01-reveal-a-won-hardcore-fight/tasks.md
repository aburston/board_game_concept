# Tasks

Archived on 1 January 2027, and not built. None of these was begun, and none is ticked.

## 1. What a kept fight answers

- [ ] 1.1 Give `kept_turn` in `service/campaign.py` a `whole` that, in a hardcore save, answers as an ordinary save does where the fight's level is won, and as now everywhere else; verify that the same army and formation fought in an ordinary and a hardcore save read the same whole turns once the level is won
- [ ] 1.2 Verify that a level not yet won answers a request for the whole board with exactly what it answers without one, for a lost fight and on every turn
- [ ] 1.3 Verify that on a won level the latest fight, when it was lost, is read whole too, and that with nothing asked for every fight is still read as the army knew it
- [ ] 1.4 Have `kept_fight` say whether the fight may be read whole; verify an ordinary save, a hardcore level not won, and one that is
- [ ] 1.5 Read `?whole=1` on the route of a kept turn in `http/campaign_routes.py`; verify over the served interface the three cases of 1.4
- [ ] 1.6 Extend the test that reads every answer of a hardcore level as it was sent, so that it asks for the whole board as well; verify nothing that was not met is in any answer before the level is won, and that preparing a won level still tells nothing of the opponent but the flag's square
- [ ] 1.7 Verify that a turn read whole holds nothing of the opponent's programs, compute or traces, and that the listing of an opposing type is still refused

## 2. The switch

- [ ] 2.1 Offer the switch in `level.js` and `turns.js` while a kept fight is studied, where the fight says it may be read whole and the save is hardcore; begin on what the army knew; verify by a browser walk that a first win, once shown to its end, can be switched to both armies and back
- [ ] 2.2 Do not offer it while a fight is first shown, or on a level not yet won; verify by a browser walk of a fight as it plays and of a lost fight
- [ ] 2.3 Draw, choose from and sound the whole board with the code an ordinary save's fight uses, and show the list of enemies met only on what the army knew; verify an opposing unit never met can be chosen on the whole board and shows no compute and no rule
- [ ] 2.4 Make the switch reachable and worked from the keyboard, told apart by more than colour, and read to a reader with which board is shown; verify by the walk that plays the campaign from the keyboard

## 3. Documents

- [ ] 3.1 Say in `README.md`, where hardcore is described, that a level's fights can be watched whole once it is won, and add `?whole=1` and what a kept fight says to its table of what is served; verify the words match what the page and the service do
- [ ] 3.2 Add the new and changed requirements to `SPEC_COVERAGE.md` with the test each names, and verify that each exists
- [ ] 3.3 Run the whole suite on both backends and verify that it passes
