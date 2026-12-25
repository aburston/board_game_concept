# Tasks

## 1. Units that slide

- [x] 1.1 Write a walk that samples unit positions each frame through a fight and a replay. Verify it fails on the page as it is, having seen no unit between squares
- [x] 1.2 Animate units from their old squares when the turn shown changes to a neighbouring one of the same record, and remove the CSS transition. Verify with the walk forwards and back, and that a jump, a skip and another record's turn place units at once
- [x] 1.3 Carry a slide on through a redraw. Verify in the walk that choosing a unit mid-slide neither restarts nor shortens it
- [x] 1.4 Hold the marks of a fight until the units arrive, with their words there from the start. Verify the order in the walk, and that both are immediate with reduced motion
- [x] 1.5 Replace the source check for the CSS transition in `test_static_serving.py` with what is now true, and see to `campaign_showing.cjs`, which reads the transition's length. Verify both pass, and that dragging a unit on the deploy board still follows the pointer

## 2. The beat

- [x] 2.1 Write `beat.js`: the tempo, the grid, the next beat or part of one after a time, and a callback at it; add it to the module list in `test_static_serving.py`. Verify under Node with a pretended clock that thirty deadlines never drift, that lateness within 50 ms is forgiven, and that more waits for the next beat
- [x] 2.2 Show a fight's first showing on the grid. Verify `campaign_showing.cjs` still passes, slow turn included
- [x] 2.3 Take reading ahead out of `showThrough` and use it for `play` too, on the grid, at every speed. Verify in a walk that thirty turns at two a second take fifteen seconds to within a tenth, with each answer held back 100 ms, and that `turns_in_order.cjs` still passes
- [x] 2.4 Drop what was read ahead when the knowledge shown, the seat or the reader changes. Verify that turning on what an army knew while playing never shows a turn drawn the other way
- [x] 2.5 Take up a change of speed on the next beat. Verify in the walk from one to four turns a second and back
- [x] 2.6 Hold playback while the page is hidden. Verify with the visibility changed in a walk that no turn passes and that it goes on from the same one

## 3. Saying so

- [x] 3.1 Describe `beat.js` and the slide in `MODULE_DESCRIPTION.md`, correct the head of `board.js`, and list the new requirements and what tests them in `SPEC_COVERAGE.md`. Verify each test named there exists

## 4. The whole of it

- [x] 4.1 Measure frame times playing the stock game at four turns a second in a phone-sized window with the processor slowed four times. Verify that turns stay on the beat, and report the longest frame
- [x] 4.2 Run both backends' full suites, the walks and flake8. Verify nothing fails that did not before, and report anything that does
