# Tasks

## 1. Turns in the order asked for

- [x] 1.1 Move what asks for and shows a turn out of `play.js` into `turns.js`, each request numbered and only the latest shown; verify with a browser test that holds back turn 5's answer until turn 6 has been shown, and that a multiplayer replay's existing walks pass unchanged
- [x] 1.2 Add `turns.js` to the modules served and to `MODULE_DESCRIPTION.md`; verify `test_static_serving.py` passes
- [x] 1.3 Run `test_the_replay_marks_what_a_program_ran` thirty times; verify every run passes

## 2. Levels, stars and what a fight answers

- [x] 2.1 Add `targets` and `asks` to the eight level files as in design decisions 14 and 15, and drop the first Lance from level 5's reference; verify that loading refuses a level without them, a points target not less than the budget, and a line over sixty characters
- [x] 2.2 Extend the proof that each reference army wins to all three targets; verify it passes for all eight on both backends
- [x] 2.3 Serve targets and the line in a briefing, and stars in the overview and tally, worked out from the kept bests; verify by tests of stars from different wins, a star not lost, none without a win, none for a doctrine, and a campaign document written before this change
- [x] 2.4 Say in a fight's answer which targets were met and which stars are new; verify by tests of a first win, a repeat and a loss
- [x] 2.5 Work out and keep `shown_until`, and work it out on reading for a fight kept without it; verify by tests of a decided fight, a quiet one, a repeated one and an old one
- [x] 2.6 Give the vocabulary each forced entry's twin, and a kept fight's units the rules, statistics and sprite they were fought with; verify by a test that changes the type after the fight, and that nothing of the opponent's thinking is served

## 3. Types with sprites, names given and renaming

- [x] 3.1 Keep a type's `sprite`, refuse one outside the set, derive it where none is kept, and draw formations and fights with it; verify on both backends, with a campaign document from before
- [x] 3.2 Give a name and a symbol where none is sent; verify by tests of two types of one sprite and of an army whose letters are taken
- [x] 3.3 Rename a type as in design decision 10; verify by a test that units, squares, numbers and flag are as they were with ten units of the type, and that a kept fight has the old name
- [x] 3.4 Accept the new fields over HTTP, documented with the other routes; verify by route tests, and that a request without them behaves as before
- [x] 3.5 Open a campaign saved by this version with the version before it; verify it loads and fights, or record what it needs

## 4. The way in and the map

- [ ] 4.1 Move the lobby to `#/lobby` and every link to it, and send `#/` on by who is signed in; verify by browser tests for a new player, a returning one, one who has finished, the administrator, the observer, a seat's address and a reload of the lobby
- [ ] 4.2 Draw the map with stars, locks and the doctrines after the last level; verify by a browser test, and that a reader is told stars and locks in words
- [ ] 4.3 Lead the old step, fight and army addresses to the level, and a locked level to what opens it; verify each, and that the back button leaves

## 5. Icons and cards

- [ ] 5.1 Add the 25 icons of `art/icons.md` to `sprites.js`; verify by a test that holds them to the vocabulary, and that no two are alike in one colour
- [ ] 5.2 Rewrite `rules.js` as cards with a tray, numbers, signals, the push mark, the sentence, and starting from a doctrine; verify by browser tests of building every kind of rule, only unlocked icons offered, and the push only where unlocked
- [ ] 5.3 Order cards by dragging, by touch, and from the keyboard; verify by a browser test of each
- [ ] 5.4 Draw the one meter, with prices, C and machine code behind buttons; verify by tests of rules that fit, rules that do not, and nothing shown until asked
- [ ] 5.5 Show the icons beside their words in `RULE_LANGUAGE.md`; verify a test holds its table to the vocabulary

## 6. The level's screen

- [ ] 6.1 Build `level.js` with the board, the line, the hint and Fight, laid out as in design decision 13; verify by a browser test of what is in view at 1280 by 800 and 360 by 740, with one type and with eight, and that no page scrolls sideways
- [ ] 6.2 Build `workshop.js`: tabs, a new type from a sprite, blocks that are pressed, the budget, renaming and removing; verify by browser tests including a full army, an over-budget formation and a refused statistic
- [ ] 6.3 Keep changes through one queue that Fight joins; verify by browser tests of fighting straight after a change with a slow server, an unreachable server, and leaving at once
- [ ] 6.4 Arrange the formation on the level's board, choosing the flag carrier there, and read an enemy in the workshop's place; verify by browser tests that no compute or rule of the enemy is shown
- [ ] 6.5 Show a level's new icons the first time it is opened; verify they are shown once
- [ ] 6.6 Add both modules to those served and to `MODULE_DESCRIPTION.md`; verify `test_static_serving.py` passes

## 7. The fight, its result and studying it

- [ ] 7.1 Play a fight at once at two turns a second, reading ahead, with only skip; verify by browser tests of the pace, a slow turn, no turn left out, and reduced motion
- [ ] 7.2 Withhold the result as in design decision 5; verify by a browser test that reads the page's text, title, labels and live region on every turn of a win and of a loss
- [ ] 7.3 Show YOU WIN, YOU LOSE, DRAW or STALEMATE with its reason, stars and scores, stopping at `shown_until`; verify each of the four by a browser test
- [ ] 7.4 Offer the next level or another try first, with the keyboard on it and everything as it was left; verify by a browser test of winning, losing, and winning the last level
- [ ] 7.5 Study a fight on the same board, with the chosen unit's cards and what the turn did with each; verify by browser tests of the latest fight, a first win after its rules were changed, and a unit asleep
- [ ] 7.6 Remove the ladder, briefing, army, formation and fight pages, their styles and their walks, after matching each check of an old walk to a new one; verify nothing refers to them

## 8. The whole game

- [ ] 8.1 Play levels 1 to 8 through the interface from a new account with the reference armies, and once from the keyboard alone; verify each is won with three stars
- [ ] 8.2 Look at every state at 1280, 768 and 360 wide, and under simulated colour blindness; verify icons, stars and the acted-on card are still told apart
- [ ] 8.3 Rewrite the campaign part of `README.md`; verify every step it describes by following it
- [ ] 8.4 Run both backends' full suites and flake8; verify nothing fails that did not before, and report anything that does
- [ ] 8.5 Run `openspec validate arcade-campaign --strict`; verify it passes

## Workflow follow-up

- Show the finished screens for approval.
- Archive the change and sync its specs once approved.
