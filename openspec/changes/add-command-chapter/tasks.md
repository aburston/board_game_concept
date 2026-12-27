# Tasks

## 1. Prove that command can be needed

- [x] 1.1 Compare this change with the specs as they stand, bring any requirement changed since up to date, and verify with `openspec validate --strict`
- [x] 1.2 Build the cards of levels 1 to 4 in the rule language, and verify by test each scenario of `command-cards` they cover, that every rule list compiles, and that programs without them become the same C as before
- [x] 1.3 Write a check that fights a level over a spread of formations with its solution, with a charge and with stock doctrines, in about a minute, and verify that it finds Workshop's step 1 does not need command
- [x] 1.4 Make the enemy and solution of level 3, and verify that the check finds the solution winning at least twice as often as either
- [x] 1.5 Show the user the figures and a replay of level 3 before going on, and record in design.md what was agreed

## 2. The rest of the cards

- [x] 2.1 Build the cards of levels 5 to 8, and verify by test each scenario of `command-cards`
- [x] 2.2 Raise compute to 20, and verify by test the range, the cost, the cap and the energy paid, and that every type shipped is as it was
- [x] 2.3 Price every new card and verify by test that no run costs more than its program was said to, and record the worst case of a full headquarters in design.md

## 3. The levels

- [x] 3.1 Make levels 1, 2 and 4, with targets, hints and the ready made pair, and verify each solution by test
- [x] 3.2 Make levels 5 and 6, and verify each solution by test and by the check of 1.3
- [x] 3.3 Make levels 7 and 8, and verify each solution by test and by the check of 1.3
- [ ] 3.4 Make levels 9 to 12 of Freeplay, and verify that a shipped solution beats each and no reference army of Workshop does
- [ ] 3.5 Make levels 13 to 16 of Freeplay, verify them as in 3.4, and put all eight in order by how many armies and formations beat them
- [ ] 3.6 Verify by test that no new opponent steps onto its own, no solution halts, and each solution strikes the flag itself

## 4. The campaign and the server

- [ ] 4.1 Add the chapter and the second half of Freeplay to what a campaign reports and to what opens what, and verify by test every scenario of the specs changed here
- [ ] 4.2 Unlock cards and orders by level, and verify by test the refusals and that they may be used on earlier levels
- [ ] 4.3 Follow a type through cards that name it when it is renamed, removed or given a version, and verify by test
- [ ] 4.4 Verify by test on both backends that saves made before this change keep every level, star, type and fight
- [ ] 4.5 Give a kept fight the orders and reports of the player's units, verify by test, and describe the chapter and the cards in the README

## 5. The screen

- [ ] 5.1 Draw icons for the new cards, orders and conditions, and verify that each is told in words to a reader
- [ ] 5.2 Choose a squad, an order, a row and a square on a card, and verify in a browser by touch and by keyboard
- [ ] 5.3 Show Command on the map and sixteen levels of Freeplay, and verify in a browser what is locked and what each lock says
- [ ] 5.4 Show twenty blocks of compute, and verify at 360 by 640 and at 1280 by 720 that nothing scrolls
- [ ] 5.5 Show a unit's standing order when a fight is studied, and verify in a browser
- [ ] 5.6 Verify in a browser that a player goes from the last of Workshop through the first two levels of Command by touch alone

## 6. Together

- [ ] 6.1 Add the new requirements to `SPEC_COVERAGE.md`, and verify each names a test that exists
- [ ] 6.2 Run the whole suite on both backends, browser walks included, and verify it passes
- [ ] 6.3 Play every new level in a browser with its solution, and look at screenshots of Command 1, 3 and 8 and of Freeplay 16

## Workflow follow-up

- After archiving, retitle the scenario "Compute must be 0 to 10" in `unit-types`: its text says 20, but a change may not rename a scenario.
