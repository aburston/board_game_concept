# Tasks

## 1. Hearing it first

- [x] 1.1 Write `music.js` as a function from a step and what is known to the notes to play, with the parts, the two cycles and a melody given by hand; list it in `test_static_serving.py`. Verify under Node that the same inputs give the same notes and that eight bars never follow themselves unchanged
- [x] 1.2 Add the music's way out, with the sweep and the dips, and a page in `tests/browser/` that plays the sparse and the full music with buttons for fighting, an explosion and each result. Verify it plays for five minutes without a gap or a rising load
- [ ] 1.3 Have the user listen at 120 and at other tempos, and settle the tempo, the parts and their loudness. If the tempo changes, change the requirements that name it before going on

## 2. Keeping time

- [x] 2.1 Place notes on the audio's clock ahead of time, and tell `beat.js` when each beat will be heard. Verify with a stand-in clock running at another rate that the grid follows it for ten minutes to within 10 ms
- [x] 2.2 Take up the turns' grid when music starts while they play, and leave it to the page's clock when the audio stops. Verify in a walk that no turn is early, late or left out through either
- [x] 2.3 Verify in a walk that seventy turns at two a second are within 50 ms of a kick, but for one in twenty that a busy machine may draw up to 100 ms off, that strikes fall halfway between, and the same at every other speed and with a turn held back

## 3. Answering the fight

- [ ] 3.1 Write `melody(units)`. Verify under Node that it is always in the key, the same for the same start, the same from either seat, and different for every single move of each level's reference army; have the user listen to those of the first four levels and the stock army
- [x] 3.2 Bring the parts in and out as turns play, pause, end, and have fighting in them. Verify in a walk that they come with the first turn and leave within a bar, and that the music is never restarted
- [x] 3.3 Verify that two records alike for ten turns, with different ends and lengths, give the same notes for those ten, and that `music.js` is handed neither the record nor its length
- [ ] 3.4 Dip the music for an explosion, a flag and a result. Verify the order in a walk, and by ear

## 4. Where and how loud

- [x] 4.1 Play on the map, a level and a resolved game, and fade elsewhere. Verify in a walk through each screen, signing out included
- [x] 4.2 Give the control a volume for music beside the effects', and read an entry kept before there was one. Verify that each works alone, that `M` restores both, and that the panel fits at 360 × 640

## 5. Saying so

- [x] 5.1 Describe the music in `README.md`, `music.js` in `MODULE_DESCRIPTION.md` with how to change the tempo, and the requirements with what tests them in `SPEC_COVERAGE.md`. Verify the text against the running page

## 6. The whole of it

- [x] 6.1 Play the stock game at four turns a second in a phone-sized window with the processor slowed four times. Verify that no note is placed late, and report the longest frame
- [ ] 6.2 Have the user play three levels and watch one whole replay, and agree the result
- [x] 6.3 Run both backends' full suites, the walks and flake8. Verify nothing fails that did not before, and report anything that does
