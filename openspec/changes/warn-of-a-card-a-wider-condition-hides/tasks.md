## 1. What is known

- [ ] 1.1 Give the conditions of `rule_program.py` the way their number widens, and have `_above` compare by it. Verify in `tests/test_card_warnings.py` every scenario of the two specs, and for each of the eight conditions the wider above, the narrower above and the equal
- [ ] 1.2 Extend the random test there to all eight conditions. Verify that each has cards newly said never to act and that taking one out changes nothing the unit does or says
- [ ] 1.3 Verify that a condition with a number that is not compared (`number_of_type`) warns of nothing, and that nothing the game ships is warned of
- [ ] 1.4 Say in the guide to the cards, if it describes the warnings, that this is one of them, and add the tests to `SPEC_COVERAGE.md`. Verify by searching both

## 2. Integration

- [ ] 2.1 Verify in a browser that a card hidden by a wider one is marked, that opened it names the card above, and that moving it above takes the mark away
- [ ] 2.2 Verify with the full suite on both backends and every browser walk
