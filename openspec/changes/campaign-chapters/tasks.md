# Tasks

## 1. Chapters in the service

- [ ] 1.1 Give every challenge a chapter and a number within it, and go through each use of `number`, `last_step` and `ladder` in `service/campaign.py`; verify the existing campaign tests pass, changed only where a new account now begins in Basics
- [ ] 1.2 Read Basics files, refusing a bad one as in design decision 4; verify by tests of each refusal, that each level gives the types of the one before and one more, and that the files are in an installed package
- [ ] 1.3 Open levels, Workshop and Freeplay as `campaign-progress` says, and refuse a type before Workshop is open; verify by tests of a new account, each chapter's last win, every attempt to go ahead refused, and winning Basics 3 leaving step 3 as it was
- [ ] 1.4 Keep the place of a campaign begun before; verify on both backends with documents of one holding a type, one that has only fought, one that has won three steps, one that has won all, and one never used, and after removing the only type
- [ ] 1.5 Offer eight doctrines in a fixed order, without Screen; verify by a test with a campaign that has fought Screen, and that the match harness still plays it

## 2. Given units

- [ ] 2.1 Write the eight stock types as cards, with the catalogue's statistics; verify each is lawful, fits its compute, and gives the orders its C does in a set of fights, or record where it does not
- [ ] 2.2 Take a formation's types from the level or the army through one function; verify by tests that a given type and an army type of one name do not meet, and that Basics formations make no version and feed no proposal
- [ ] 2.3 Arrange an exact set and a roster, each with its refusals, and put a level back as it opened; verify by a test of each
- [ ] 2.4 Fight, score and keep a Basics level, with two targets or three; verify by tests of stars, a kept fight studied, and a rule still locked being fought with
- [ ] 2.5 Serve `basics`, `chapters`, `arrive` and `next`, and given types in a briefing; verify by route tests, that nothing of the opponent's thinking is served, and that every field served before is as it was
- [ ] 2.6 Document the new keys and fields in `README.md`; verify each by following it

## 3. The eight levels

- [ ] 3.1 Write the script that measures a level as in design decision 7; verify that it gives the same share twice, and the known share for a level made with one winning column
- [ ] 3.2 Write Basics levels 1 to 8, each adding one stock type, showing its one idea and harder than the last, from one unit to sixteen; verify by fighting each that level 1's opening formation wins and the others' do not, that level 2 is won by moving one unit, that each reference wins with every star, and that the shares fall in order
- [ ] 3.3 Prove all eight in the test suite: opening formation, reference with every star, the opponents' costs and the shares in order; verify it passes on both backends
- [ ] 3.4 Write each level's line and lesson; verify that each line is within sixty characters and that no lesson speaks of designing
- [ ] 3.5 Fight each Freeplay doctrine with at least three different armies and settle the order; verify the results are recorded beside the list

## 4. The map and the way in

- [ ] 4.1 Draw a page for each chapter with the way to the others; verify by browser tests of a new player, one in the middle, one who has finished, the keyboard and a reader's words, and that nothing scrolls at 1280 by 800 or 360 by 640
- [ ] 4.2 Send a player where `arrive` says, after signing in and from the old addresses, and say the chapter in the lobby; verify by browser tests for a new account and one begun before
- [ ] 4.3 Go on from a win by `next`; verify by browser tests of the last level of Basics, the last of Workshop, and a level of Freeplay

## 5. A Basics level's screen

- [ ] 5.1 Show given types and their cards to be read, with nothing to change; verify by a browser test that looks for every control the workshop has elsewhere
- [ ] 5.2 Arrange an exact set and a roster on the board; verify by browser tests by mouse, by finger and from the keyboard
- [ ] 5.3 Draw as many stars as a level has targets, on the map, the heading, the hint and the result; verify by a browser test of a level with two and one with three, and what a reader is told
- [ ] 5.4 Choose the theme by a level's place in its chapter; verify by the music walks for one level of each chapter and for the map

## 6. The whole campaign

- [ ] 6.1 Play all of Basics and on to a win of the first step through the interface, from registering, and once from the keyboard alone; verify each level is won with every star
- [ ] 6.2 Look at a Basics level and each chapter's map at 1280, 768 and 360 wide; verify nothing is cut off
- [ ] 6.3 Rewrite the campaign part of `README.md` for three chapters, and the table in `SPEC_COVERAGE.md`; verify the README by following it
- [ ] 6.4 Run both backends' full suites and flake8; verify nothing fails that did not before, and report anything that does
- [ ] 6.5 Open a campaign saved by this version with the version before it; verify it loads and fights, or record what it needs
- [ ] 6.6 Run `openspec validate campaign-chapters --strict`; verify it passes

## Workflow follow-up

- Show the finished chapters for approval.
- Archive the change and sync its specs once approved.
