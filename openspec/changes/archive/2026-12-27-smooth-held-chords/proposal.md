# Proposal

## Why

The music whines. Under every theme a chord is held for up to a bar, and with it
come faint high tones, far above the note and at pitches that belong to no part
of the tune. They are uncomfortable to listen to, and they are loudest to the
ear while building, which is where a player stays longest.

## What Changes

- **The held chords are played by a smooth voice.** They keep their notes,
  their length and very nearly their loudness, and lose the high tones.
- A test holds the chords to it, so that the whine cannot come back unnoticed.

The user compared the two by ear, the chords as they are and as proposed, and
found the whine gone.

Non-goals:

- The melody and the sound effects, which the user finds right as they are.
- The bass, the drums, and every other part of the music. The bass has high
  tones of the same kind, but its notes are too short to whine.
- Sound of more bits. The browser already makes it finer than sixteen, and the
  whine comes from the shape of the wave.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `soundtrack`: a new requirement that the held chords have no tones far above
  their notes.

## Impact

- `http/static/`: `voices.js` and `music.js`.
- `tests/test_sounds.py` and `tests/test_music.py`.
- `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No change to the rules of the game, the server's API, the storage or the
  dependencies.
