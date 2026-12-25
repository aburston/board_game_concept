# Proposal

## Why

A replay goes by at an even pace with nothing to carry it, and many of its turns
are only marching. A hypnotic trance track whose beat the units move to turns
the same turns into something to watch, and the game already runs at exactly
120 beats to the minute.

This follows `beat-clock`, which puts turns on a beat, and `sound-effects`,
which makes the sounds that fall between them.

## What Changes

- **A soundtrack** in 8-bit voices with a trance track's slow filter sweeps and
  pumping, made by the page as it runs.
- **Units move on the beat.** They leave on the kick and arrive, with their
  strikes and explosions, on the offbeat. The music keeps the time and the turns
  follow it.
- **It never stops between fights.** A level's fight lasts seconds, so one
  track runs on: sparse while an army is being built, with the kick, the bass
  and the melody coming in when the fight begins.
- **It answers the fight.** It thickens while there is fighting and thins when
  there is none, going only by turns already shown, so that it never gives away
  an ending.
- **Every fight has its own melody**, taken from where the armies stand at its
  start. The same start always gives the same one.
- **Music has its own volume**, beside the effects.

Non-goals:

- Music in the lobby, the armoury, or before signing in.
- A choice of tracks, or a tempo the player can set. The tempo stays one setting
  in the source, to be tuned by ear.
- Changing the speeds a replay offers.

## Capabilities

### New Capabilities

- `soundtrack`: where music plays, how it keeps time with the turns, what it
  answers to, and what it must not give away.

### Modified Capabilities

- `game-sound`: music and effects each have their own volume, and one switch
  turns off both.

## Impact

- `http/static/`: a new module for the music; `beat.js`, `sound.js`,
  `sound-control.js`, `turns.js`, `play.js` and `level.js`.
- The browser walks, `test_static_serving.py`, `README.md`,
  `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No change to the server, the storage or the HTTP contract, no new dependency,
  and no music files.
- Depends on `beat-clock` and `sound-effects` being built first.
