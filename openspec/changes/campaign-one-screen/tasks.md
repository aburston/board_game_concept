# Tasks

## 1. Pages

- [ ] 1.1 Write `pages.js`: divide a box's rows into pages by measured height, hide the rows of the others, draw the page button only where there is more than one, and divide again on resize. Verify with a walk over a test page: uneven rows are each seen once and in order, one page has no button, and a resize keeps the row in use in sight
- [ ] 1.2 Turn to the page of a control when it is asked for by `data-focus`, and keep the keyboard on the page button when it is pressed, saying the page to a reader. Verify in the same walk
- [ ] 1.3 Show every row and let the page scroll where a row cannot fit or the window is under the design's floor. Verify at 640 × 360 and with the text at twice its size that everything can be reached

## 2. The workshop

- [ ] 2.1 Draw a type as rows under a heading that is on every page, through `pages.js`; keep a page for each type while the level is open; remove the scroll restoring and the redraw hold on touch. Verify with a type of sixteen cards that each is seen once, in order, at 360 × 640 and 1280 × 720
- [ ] 2.2 Replace the separate flags with `level.over`, and give the hint, the new icons, the looks, the sprites and the stock doctrines the workshop's place with a button to close them. Verify each opens alone and closes to the page it was opened from
- [ ] 2.3 Give a card being changed the workshop's place, with its sentence, tray, values and tools, paged where the tray needs it. Verify a card is added, changed, moved and removed at 360 × 640 with every icon unlocked, and that closing shows the page the card is on
- [ ] 2.4 Do the same for the C and the machine code, with long lines carried on. Verify every line of a sixteen-card type's C can be read and nothing scrolls sideways
- [ ] 2.5 Page what is read of an enemy and of a unit being studied, with the C that ran. Verify a sixteen-card unit's marks can all be read while stepping through turns, and the page stays as turns pass
- [ ] 2.6 Turn the page under a card held over the page button, and across pages with `Alt` and the arrows. Verify by mouse, by finger and by keyboard that the last of sixteen cards is made the first, and that letting go elsewhere leaves the order alone

## 3. The two sides

- [ ] 3.1 Add `level.side` and the narrow layout: one side at a time, and the bar with the flip button and FIGHT as the last row of both. Verify at 360 × 640 and 768 × 1024 that both buttons keep their place when flipped, and at 1280 that there is no flip button
- [ ] 3.2 Put the types to place, Hint, Study and Reset beneath the board on its side, the board taking the space left. Verify with eight types at 360 × 640 that all fit, and that a chosen type is placed without flipping
- [ ] 3.3 Flip where a press asks for it: an enemy, a studied unit, the hint, starting a fight, trying again; and not on picking up a unit. Verify each in a walk, with the side, type and page returned to
- [ ] 3.4 Turn the new side in, and only when the side changes; with reduced motion show it at once. Verify that a redraw starts no animation and that reduced motion has none
- [ ] 3.5 Fit the showing, the result over the board, and the offline notice. Verify a win with three stars and a new icon, a loss, and a lost server at 360 × 640, and that the board does not move or change size from preparing to studying

## 4. The map

- [ ] 4.1 Make the map fill the window and page it by rows, opening at the furthest level's page. Verify at 360 × 640 and 1280 × 720, with all levels won and the doctrines offered, that every place is reached and the furthest level is in sight on arriving

## 5. Bringing the rest along

- [ ] 5.1 Teach `level.cjs` to flip and to turn to a control, replace the walk that scrolls the workshop by finger, and update `test_static_serving.py`. Verify every campaign walk passes on both backends
- [ ] 5.2 Describe the two sides and the pages in `README.md`, and list the new requirements and what tests them in `SPEC_COVERAGE.md`. Verify the text against the running screens

## 6. The whole of it

- [ ] 6.1 Write the walk that finds scrolling: every state in the design's list, at its six sizes, with eight types and sixteen cards. Verify it fails when a box is made to scroll and when a row is lost, and passes otherwise
- [ ] 6.2 Play a level at 360 × 640 from building to studying, once by finger and once from the keyboard alone. Verify with a walk for each
- [ ] 6.3 Measure the time from a press to the screen being drawn with sixteen cards. Verify it is under 100 ms
- [ ] 6.4 Look at every state at 360 × 640, 768 × 1024 and 1280 × 720 in screenshots, and correct what is cramped, cut off or out of line
- [ ] 6.5 Run both backends' full suites and flake8. Verify nothing fails that did not before, and report anything that does
