# Tasks

## 1. The levels

- [x] 1.1 Read a Hacker level file that names the step it repeats, and verify by test that opponent, budget, types and the targets for points and turns are the step's, and that a file with a missing or too generous tick target is refused
- [x] 1.2 Write the solutions and tick targets for levels 1 to 4, and verify by test that each wins with three stars
- [x] 1.3 Write the solutions and tick targets for levels 5 to 8, and verify by test that each wins with three stars
- [x] 1.4 Verify by test that each step's shipped cards, brought in as C, win their Hacker level turn for turn as the step is won, and miss only the tick star
- [x] 1.5 Verify by test that every shipped solution strikes the enemy flag itself on the turn it falls

## 2. The campaign

- [x] 2.1 Add the chapter to what a campaign reports and to what opens what, and verify by test that its first level is open in a new save, that each win opens only the next, and that arrival and the other chapters are unchanged
- [x] 2.2 Keep types and a formation for each level, begun from the level before or the first level's starting type, and verify by test that an edit on one level reaches no other and that an old win can be repeated
- [x] 2.3 Bring in a type from Workshop as the C its cards became, and verify by test its program, its independence, and the refusals for no room and no army
- [x] 2.4 Keep a program's text whether or not it compiles, up to 65,536 characters, and verify by test that a broken text is read back and an over-long one refused
- [x] 2.5 Fight a level, refusing a fielded program that does not compile by type and line, and verify by test that a refused fight is not counted
- [x] 2.6 Give a kept fight its programs and the lines that ran, and verify by test that they are as fought after the type is edited
- [x] 2.7 Verify by test on both backends that a save made before this change opens with every level, star and fight it had, and that clearing a save clears Hacker too

## 3. The server

- [x] 3.1 Add the routes for a Hacker level's types and programs, and verify by test the answers, the refusals, and that another account's are not reachable
- [x] 3.2 Describe the chapter and its routes in the README, and verify each request shown works as written

## 4. The editor

- [ ] 4.1 Lift the editor, listing and cost table out of the armoury into a shared module, and verify that the armoury's existing browser walks pass unchanged
- [ ] 4.2 Show Hacker on the map and open its levels, and verify in a browser that a new player can reach and win the first level by touch and by keyboard
- [ ] 4.3 Put the editor in the workshop's place on a Hacker level, with statistics, looks, adding, removing and bringing in types, and verify in a browser that a program is written, refused, corrected and fought
- [ ] 4.4 Verify in a browser that typing keeps the caret while checks arrive, that `Tab` leaves the editor, and that a long and a wrapped line keep their costs beside them
- [ ] 4.5 Verify at 360 by 640 and at 1280 by 720 that only the program's text scrolls, and that the fight button returns when a phone's keyboard closes
- [ ] 4.6 Show the code with the lines that ran when a kept fight is studied, and verify in a browser

## 5. Together

- [ ] 5.1 Add the new requirements to `SPEC_COVERAGE.md`, and verify each names a test that exists
- [ ] 5.2 Run the whole suite on both backends, browser walks included, and verify it passes
- [ ] 5.3 Play the chapter's first and last levels in the Android build's screen size, and look at screenshots of the editor, the refusal and the replay
