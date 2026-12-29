# Tasks

## 1. A save that is hardcore

- [x] 1.1 Keep `hardcore` ids in the index of saves and read an index without them as all ordinary; verify on both backends, with an index written before this change
- [x] 1.2 Let `play` begin an empty save as either kind and refuse the choice for one that has a campaign; verify for a new account, a save never begun and one just cleared
- [x] 1.3 Carry the kind over when the save being played is cleared and drop it when another is; verify with clearing stopped at either side of its one write, and with a damaged save
- [x] 1.4 Answer `hardcore` in the save list and the overview, and take it on the play route; verify over HTTP, with a client that sends no body, and describe it in `README.md`

## 2. What the server tells

- [x] 2.1 Add `contacts` to a turn's record; verify on both backends a contest with blows, one without, one where the player's unit fell, and that the results of the shipped solutions are unchanged
- [x] 2.2 Write `seat_view` in `replay.py`; verify a contact, a remembered enemy, a flag out of contact, an enemy that has fallen and a null number, each against the view a seat is published
- [x] 2.3 Use it for every kept turn of a hardcore save; verify that `known=0` and `known=1` answer alike and that an ordinary save answers as before
- [x] 2.4 Leave the opponent out of the briefing and the overview of a hardcore save, but for the square of its flag; verify for every level
- [x] 2.5 Answer `their_flag_fell` with a fight and a kept fight; verify a win by the flag and a win over an army that could not go on, and for a fight kept before this change
- [x] 2.6 Verify, for every level fought with its shipped solution, that no answer of any campaign route holds an opposing unit's name, type, square or statistics that contact has not given
- [x] 2.7 Describe the changed answers in `README.md`, and what hardcore shows in `GAME_RULES.md`

## 3. The screens

- [x] 3.1 Offer NEW GAME and HARDCORE on an empty save, with a line saying what it does, and mark a hardcore save there, in settings and in a level's heading; verify in a browser by mouse, by finger and by keyboard, whole at 360 by 640 with three saves
- [x] 3.2 Draw a level being prepared with the opponent's half unknown and their flag on it, and answer a press there; verify placing, dragging, the keyboard's words and choosing a card's square
- [x] 3.3 Draw a fight and its study from what the army knew; verify unknown squares, a contact appearing without a slide, a mark left behind, the flag, and the same words told to a reader
- [x] 3.4 Say how a fight ended from `their_flag_fell`; verify each ending in both kinds of save
- [x] 3.5 Verify that the bubbles of level 1 are shown and point at the enemy met, and that sounds are played only for what is told
- [x] 3.6 Play three levels of each chapter in a hardcore save, and note in this change whether a fight can be followed

- [x] 3.7 Keep what was learned of every enemy met in the replay of a hardcore fight: answer `met` with a kept fight, list the enemies, show each whatever turn is shown, and open it from a mark; verify against the record for every level, for an enemy destroyed at once, and in a browser

## 4. Together

- [x] 4.1 Add the new requirements to `SPEC_COVERAGE.md`, and verify that each names a test that exists
- [x] 4.2 Run the whole suite on both backends, browser walks included, and verify that it passes
