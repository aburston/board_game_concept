# Design

## Context

See `proposal.md` for why. What shapes the approach:

- `beat-clock` leaves a grid of beats in the page's time, which something else
  may set, and turns that are shown on it. `sound-effects` leaves the voices, a
  place for music on the way out, and `play(name, at)`.
- Beats a turn, at 120 to the minute:

| speed | a turn | beats |
| --- | --- | --- |
| 0.5 | 2 s | 4, one bar |
| 1 | 1 s | 2 |
| 2, and every fight | 0.5 s | 1 |
| 4 | 0.25 s | a half |

- A fight of level 1 was over in eleven turns, about five seconds. A bar is two
  seconds. The stock game takes 74 turns.
- The page's clock and the audio's are different clocks, and what the audio
  plays is heard some time after it is asked for: a few milliseconds on a desk,
  a fifth of a second through wireless headphones.
- A turn read ahead is in the page before it is shown.

## Goals / Non-Goals

**Goals:**

- Music as a plain function of a few things, testable without a speaker.
- A single number to change the tempo by.

**Non-Goals:**

- A tracker, or a format for songs.
- Music that follows the scrubber.

## Decisions

### The music leads

While the audio runs, its clock is the grid. Notes are placed on it exactly, a
tenth of a second ahead, by a timer that wakes every 25 ms. `beat.js` is told,
in the page's time, when each beat will be heard, allowing for the delay the
browser reports, and turns are shown to that.

*Instead of* the page's clock leading: a page's timers are uneven by several
milliseconds. An eye forgives that in a turn, and an ear does not in a drum.

When music begins while turns are already playing, it takes up the grid they
are on. When the audio stops, is hidden or is refused, `beat.js` carries on
from the last beat it was told of.

```
 beat       1               2               3               4
 kick       █               █               █               █
 bass           ▪   ▪   ▪       ▪   ▪   ▪       ▪   ▪   ▪       ▪   ▪   ▪
 hat                ×               ×               ×               ×
 units      ├──────┤        ├──────┤        ├──────┤        ├──────┤
 fighting           ✸               ✸                               ✸
          turn 5          turn 6          turn 7          turn 8
```

### Layers

| part | voice | heard |
| --- | --- | --- |
| drone | triangle | always |
| pulse | pulse through the sweep, a line with more rests than notes | always, quieter when sparse |
| kick | triangle falling, and noise | while turns play |
| bass | pulse, on the three sixteenths after each beat | while turns play |
| melody | two pulses, a hair apart | while turns play |
| hat, clap and high arpeggio | noise, pulse | fighting in the last four turns shown |

The kick begins with the first turn shown, on its beat, so that the drop is the
fight's. The other parts come in on the beat as well and leave at the end of a
bar. A fight is too short for a bar's wait at its beginning.

### Chip voices, a trance track's treatment

The voices are those of `sound-effects`. What makes it trance is added on the
music's way out: a resonant low-pass filter opening and closing over sixteen
bars, 32 seconds, and a dip on every kick. The filter
is kept from whistling: it resonates only a little. A second cycle of twelve bars
changes the pulse's pattern, so that the two together repeat only after
forty-eight bars. The way out is dipped a little further for an explosion, and
well down for a flag and a result.

*Instead of* the strict sound of a console, which had no filter: the sweep is
most of what makes such music hypnotic. The user was offered both and took this.

### The melody

`melody(units)` answers a pattern of sixteen steps over two bars. Each unit, in
order of its player, square and type, picks a step from its column and row and a
note from its type's attack, health and energy; the notes are of the minor
pentatonic of A. Two units on a step make it louder and not a discord. Where
fewer than five steps are filled, the pattern is laid over itself half a bar on.
The drone, the bass and the pulse's line go round four chords, A minor, F, C and
G, two bars of each, which every note of the melody goes with.

*Instead of* an unbroken run of sixteenths over one held note, which is what was
first made: the user heard it as a tone that never stopped and was far too loud.
No pitch above the bass is now there for more than half of the time.

A small change must be heard, so the pattern also begins on a step taken from
all the units together. A formation differing by one square then gives another
melody; the test tries every such move of a level's army.

It is worked out from the first turn that has both armies, which the viewer has
been shown, and is the same for either seat.

### What it may know

`music.js` is told three things, and only as each turn is shown: the units at
the start, whether this turn had fighting in it, and whether turns are playing.
It has no way to the record, to how many turns there are, or to what has been
read ahead. That is how it cannot tell an ending. The part it plays at each step
is a plain function of those and of the step, so the requirement can be tested
by comparing two lists.

### Where it plays

A screen says whether it has music, in one table beside the screens in `app.js`:
the map, a level, and a game with an outcome. Between two of them nothing is
touched; to any other it fades in a second and a half and stops.

### Changing the tempo

The tempo is the constant in `beat.js`. Everything here is reckoned in steps, so
another value moves the music and the turns together. The spec says two turns a
second and 120 beats, so a change to it is a change to those two requirements:
at 138, nearer to most trance, a turn would take 435 ms.

## Risks / Trade-offs

- [Delay that a device does not report puts the sound behind the picture] →
  Turns still keep their pace against one another. A setting for it is left out
  until somebody needs it.
- [120 is slow for trance] → The sixteenths carry the drive. To be judged by ear
  before the rest is built, which is why hearing it is the first task.
- [Music worked out by rule may be dull or odd] → The key and the bass are
  fixed; the first levels' and the stock army's melodies are listened to.
- [The load on a phone of about a dozen voices at once] → Voices are few and
  short; measured with the processor slowed.
- [Music from the first press, in an office] → It begins quieter than the
  effects, and `M` ends both.

## Migration Plan

The browser's entry for the volume gains one for the music, and an entry without
it is read as it was. Undoing it is undoing the commit.
