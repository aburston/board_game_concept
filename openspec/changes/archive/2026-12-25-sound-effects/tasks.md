# Tasks

## 1. Making sound

- [x] 1.1 Write `sound.js`: the voices, the way out with its volumes and limiter, starting at the first press, and `play` by name at a time; list it in `test_static_serving.py`. Verify with a stand-in for Web Audio that nothing is made before a press, that what was asked for earlier is dropped, and that a page without Web Audio throws nothing
- [ ] 1.2 Write the table of sounds and a page in `tests/browser/` that plays each. Verify every name in the table can be played, and have the user listen to the page and agree to the sounds
- [x] 1.3 Suspend the audio while the page is hidden and resume it after. Verify in a walk

## 2. The control

- [x] 2.1 Keep the volume and whether sound is off in the browser. Verify they are there after a reload, and hold for the visit where storage throws
- [x] 2.2 Write `sound-control.js`: the speaker button in the header and in a level's heading, and the panel outside `<main>`. Verify in a walk that a drag of the volume goes on through turns being drawn, that the board does not move, and that `campaign_fits.cjs` finds no scrolling at every size with the panel open
- [x] 2.3 Add `M`, and the control's use from the keyboard and by a reader, and name `M` in the replay's keys. Verify that it does nothing in a text field, that Escape returns the keyboard to the button, and that the state is said in words
- [x] 2.4 Allow the control while a fight is first shown. Verify that `campaign_showing.cjs` still finds only SKIP offered below the heading, and that the fight keeps its pace with the panel open

## 3. Presses

- [x] 3.1 Hear presses and choices from one listener, with `data-sound` for the exceptions. Verify by pointer and by keyboard on the lobby, the armoury, a level and a replay, and that a disabled button is silent
- [x] 3.2 Hear a unit picked up, put down and refused, by drag, by click and by key, on the level's board and the armoury's. Verify each in a walk

## 4. Fighting

- [x] 4.1 Write the function from a turn's marks and events to its sounds. Verify under Node: one a square, a fallen unit over a strike, the flag first, four at most, and the same answer each time
- [x] 4.2 Sound a turn as its units arrive, for a fight and a replay, only on going to the next turn. Verify the times against the marks in a walk to within 40 ms, which is what a frame's own lateness allows, and silence for a step back, a scrub, a skip and a redraw
- [x] 4.3 Verify that a seat replaying a three-player game hears nothing of a turn on which only the other two fought
- [x] 4.4 Sound the four results when they are told. Verify in the walk that nothing of them is asked for before the last turn, and that skipping gives the result alone

## 5. Saying so

- [x] 5.1 Describe the sound, its control and `M` in `README.md`, the modules in `MODULE_DESCRIPTION.md`, and the requirements with what tests them in `SPEC_COVERAGE.md`. Verify the text against the running page

## 6. The whole of it

- [x] 6.1 Record eight fights at once through an offline render of the way out. Verify that no sample reaches full scale
- [ ] 6.2 Have the user play a level through and agree the volumes against one another
- [x] 6.3 Run both backends' full suites, the walks and flake8. Verify nothing fails that did not before, and report anything that does
