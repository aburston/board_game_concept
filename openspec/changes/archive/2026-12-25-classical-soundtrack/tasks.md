# Tasks

## 1. The eight themes, heard first

- [x] 1.1 Write `themes.js` with its shape and a reader of the `lead` strings, and *Spring* as the first; list it in `test_static_serving.py` and `MODULE_DESCRIPTION.md`. Verify under Node that every bar has sixteen places and every theme sixteen bars, a chord for each, and a first note within the first beat
- [x] 1.2 Give `notesAt` a theme and the step within it, with the parts as the design's table has them, beside the melody the game still plays. Verify in `test_music.py` that the same inputs give the same notes, that the theme is there while sparse and louder while turns play, that there is a kick on every beat, and that `music.js` and `themes.js` import nothing
- [x] 1.3 Write out the other seven. Verify that there are eight composers over levels 1 to 8, that every note is in A minor or C major or among the theme's `strays`, that no eight bars are followed by the same eight, and that no theme passes the limits on held and high notes
- [x] 1.4 Give the listening page a button for each theme in place of the armies. Verify that each plays there sparse, with turns and with fighting
- [x] 1.5 Have the user listen to all eight and settle wrong notes, loudness, and whether the Toccata stays or gives way to the Badinerie. If it gives way, change the proposal and the design before going on

## 2. Beginning a theme

- [x] 2.1 Count steps from where the theme began, begin it again as turns begin to play, and close what is held from before. Verify under Node that a fight begun on each beat of a bar has the theme's first note within a beat of its first turn and no drone of the old chord after it
- [x] 2.2 Verify in `music.cjs` that the kicks stay 500 ms apart through a fight begun, ended and begun again, and that a replay's change of speed does not begin the theme again
- [x] 2.3 Fit the test of two fights alike for ten turns to a level's theme. Verify that the notes of the ten are the same in both

## 3. Which theme

- [x] 3.1 Write the shuffle as a function of a random source. Verify under Node over a thousand rounds that each eight are all different and that none follows itself
- [x] 3.2 Have each screen say a level's number, the shuffle, or nothing, change theme at the next bar, and take out `melody(units)`, the parts it was played by, `musicFrom` and the reading of the opening turn. Verify in `music.cjs`, from a mark left as a theme begins, that each level opened has its own, that the map, a replay and a doctrine have the shuffle's, that the map to a replay keeps the one playing, and that the lobby is still silent
- [x] 3.3 Deal the next as a shuffled theme ends after sixteen bars, and let a level's go round. Verify under Node with a stand-in clock over five minutes

## 4. Saying so

- [x] 4.1 Describe the music in `README.md` with the eight works, the changed modules in `MODULE_DESCRIPTION.md`, and what tests each requirement in `SPEC_COVERAGE.md`. Verify that nothing there still says the melody comes from the armies

## 5. The whole of it

- [x] 5.1 Play the stock game at four turns a second in a phone-sized window with the processor slowed four times. Verify that no note is placed late, and report the longest frame
- [x] 5.2 Run both backends' full suites, the walks and flake8. Verify nothing fails that did not before, and report anything that does
- [ ] 5.3 Have the user play three levels, stay on the map for two themes and watch one replay, and agree the result
