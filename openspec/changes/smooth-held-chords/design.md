# Design

## Context

See `proposal.md` for why. What shapes the approach:

- `voices.js` draws each wave in 32 steps, as a console held them, and works
  out 39 harmonics from the steps. Steps leave a trace at the 31st and 33rd
  harmonics, each about a thirtieth as loud as the note.
- `music.js` holds the chords, its `drone` part, on `triangle`, for up to a bar.
- `soundtrack.js` sends the melody through a low-pass filter. The drone goes
  round it.

Measured by rendering the game's own modules offline, weighted as the ear hears:

| the drone of level 3 | now | smooth |
| --- | --- | --- |
| strongest tones over 1.8 kHz, first bar, against its loudest low tone | 3410 and 3630 Hz, 11 dB under | 1813 Hz, 34 dB under |
| all of it between 2 and 7 kHz | -61.5 dB | -77.8 dB |
| the whole of it | -51.1 dB | -52.0 dB |

3410 and 3630 Hz are 31 and 33 times the 110 Hz of the chord's lowest note. An
ear is far keener there than at 110 Hz, so what is a thirtieth on paper is heard
as much more. Level 8 measures much the same.

## Goals / Non-Goals

**Goals:**

- Take the tones away where they are made, not cover them.
- Leave every other sound exactly as it is.

**Non-Goals:**

- A general rework of the voices.

## Decisions

### A voice of its own, `smooth`

A triangle made from its harmonics and not from steps: the odd ones up to the
15th, each as loud as one over its square, at the loudness of `triangle`. Only
the drone uses it.

*Instead of* smoothing `triangle` itself: the kick, the explosion, the result
tunes and the picking up and putting down of a unit use it too, and those are
liked as they are.

*Instead of* sending the drone through the melody's filter: that one opens and
closes over sixteen bars, so the whine would come and go, and the chords would
change in tone with it.

*Instead of* a filter for the drone alone: it only turns the tones down, and is
one more node to keep for what a wave can do by itself.

### Stop at the 15th harmonic

The highest note of a chord is 59, or 247 Hz, whose 15th harmonic is 3.7 kHz and
a 225th as loud as the note. What is left out above it is too faint to miss.

### Tested as harmonics, without a browser

`test_no_voice_whistles_above_its_note` already reads the harmonics each voice
is made with under Node. It allows `triangle` a twentieth, which is why it never
caught this. The new voice is held to a thousandth above the 16th, and
`test_music.py` holds the drone to the new voice.

## Risks / Trade-offs

- [The chords lose some of their console grit] → That grit is the whine. The
  melody, bass and drums keep theirs, and the user has heard the result.
- [The user heard one theme, level 3's] → The voice is the same under all eight.
  The last task has the user listen to others.
- [Some whine is left in fights, from the bass] → Its notes last a tenth of a
  second. If it is heard, that is a change of its own.
