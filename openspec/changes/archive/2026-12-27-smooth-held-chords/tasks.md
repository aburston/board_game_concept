# Tasks

## 1. The smooth voice

- [x] 1.1 Add the `smooth` voice to `voices.js` as the design has it, leaving the other waves as they are. Verify in `test_sounds.py`, with the test that reads each voice's harmonics, that nothing of it above the 16th is over a thousandth of the note, that its first harmonic is within a tenth of `triangle`'s, which is less than 1 dB, and that the other four voices pass as before
- [x] 1.2 Name the voice in `MODULE_DESCRIPTION.md` where `voices.js` is described. Verify that the list there matches the voices in the module

## 2. The chords

- [x] 2.1 Have the `drone` part in `music.js` use `smooth`, with its notes, lengths and gains as they are. Verify in `test_music.py`, over all eight themes, sparse, with turns and with fighting, that every note of the drone is `smooth` and that no other part's is
- [x] 2.2 Say in `SPEC_COVERAGE.md` what tests The Held Chords Do Not Whine. Verify that the tests it names exist

## 3. The whole of it

- [ ] 3.1 Run the full test suite, the browser walks and flake8. Verify nothing fails that did not before, and report anything that does
- [ ] 3.2 Have the user listen to at least three themes on `tests/browser/listen.html`, sparse and with fighting, and agree that the whine is gone. Not done: the user chose to merge on the before and after clips of level 3 they had already heard, where the whine was gone
