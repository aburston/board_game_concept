# Tasks

## 1. Done

- [x] 1.1 Have the button that leaves an open card say **DONE** with the `confirm` icon, by the words `renderOver` already takes, and verify in `campaign_sides.cjs` that it says so, that it goes back to the list with the change kept, and that the hint still says **CLOSE**
- [x] 1.2 Say in `README.md` that a card is left by **DONE** and the rest by **CLOSE**, and verify against the screen

## 2. Arrows

- [x] 2.1 Add the bare kind `move` to `app.js` and to `dressed` in `tests/browser/walk.cjs`, and verify that `buttons.cjs` still sees a kind that is not listed refused
- [x] 2.2 Draw both arrows after the handle on each card of the list, not on the open card's head nor on a studied fight's cards, moving by `moveTo`, and greyed out with `aria-disabled` at the ends; verify in `campaign_order.cjs` a move up, a move down, both ends, a list of one card, and that no press opens a card
- [x] 2.3 Verify in `campaign_order.cjs` that the arrows work with a finger, and that a card moved over the edge of a page is in sight on the page it went to
- [x] 2.4 Style the arrows as one column 1.6rem wide that makes no card taller, and verify with `campaign_fits` at each of its sizes and with `campaign_enlarged`
- [x] 2.5 Verify in `campaign_study.cjs` that the cards of a studied fight have no arrows
- [x] 2.6 Add the arrows to the ways to order cards in `README.md`, and the new requirement and its tests to `SPEC_COVERAGE.md`; verify that each test named exists

## 3. Together

- [ ] 3.1 Run the whole suite, browser walks included, and verify that it passes
