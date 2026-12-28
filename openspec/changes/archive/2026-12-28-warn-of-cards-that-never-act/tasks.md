# Tasks

## 1. What can never act

- [x] 1.1 Work out in `domain/rule_program.py` which rules can never act and which rule keeps them from it, and verify with a test of each scenario of `rule-programs`
- [x] 1.2 Work out which reports come too late and which questions about a squad nobody answers and which orders nobody carries out, for the units of a formation, and verify with a test of each scenario of `command-cards`
- [x] 1.3 Verify that no solution, given unit or stock doctrine has a warning
- [x] 1.4 Verify that a list goes turn for turn the same with and without each card said never to act, over lists drawn by a fixed seed

## 2. Served

- [x] 2.1 Send the warnings with each type's price in the army of a level and from `POST /campaign/rules/check`, on both backends, and verify that they follow the formation and another type's cards
- [x] 2.2 Verify that a save, a kept fight and the C a list becomes are as they were

## 3. On the card

- [x] 3.1 Draw the word on the card's face, the sentence where it is opened, and the same for a reader, and drop a warning as soon as the cards are changed
- [x] 3.2 Verify in a browser that the stall of level 6 is warned of in each of its forms, that each is mended as its sentence says, and that the level is then won
- [x] 3.3 Verify by mouse, by finger and from the keyboard alone, and that nothing scrolls at 360 by 640 and at 1280 by 720

## 4. Together

- [x] 4.1 Say what the warnings mean in `RULE_LANGUAGE.md` and `README.md`, and describe the field where the routes are listed
- [x] 4.2 Add the new requirements to `SPEC_COVERAGE.md`, and verify that each names a test that exists
- [x] 4.3 Run the whole suite on both backends, browser walks included, and verify that it passes
