# Proposal

## Why

The soundtrack's melody is worked out by rule from where the armies stand. It is
in key and never the same twice, but it is nobody's tune: there is nothing in it
to recognise or to look forward to on the next level. The campaign has eight
levels, and eight great composers left tunes that everybody knows.

## What Changes

- **Each level has a composer.** Its music is made from one famous work, with
  its melody, its harmony and a rhythm of its own under them:

  | level | composer | work |
  | --- | --- | --- |
  | 1 The Post | Vivaldi | *Spring*, from The Four Seasons |
  | 2 The Keep | Bach | Toccata and Fugue in D minor |
  | 3 The Corner | Tchaikovsky | *Swan Lake*, the swans' theme |
  | 4 The Raid | Brahms | Hungarian Dance No. 5 |
  | 5 The Line | Mozart | *Rondo alla Turca* |
  | 6 Out of Sight | Grieg | *In the Hall of the Mountain King* |
  | 7 Raiders | Rossini | *William Tell* overture, the finale |
  | 8 Flag Hunt | Beethoven | Symphony No. 5, first movement |

- **The other screens with music shuffle all eight**: the map, a replay, and the
  doctrines fought after the last level. Each is heard once before any is heard
  again.
- **The theme is heard while building**, thin and quiet. A fight lasts seconds,
  so a theme kept for the fight would hardly be heard.
- **A fight begins its theme from the first note**, on its first turn.
- **The melody no longer comes from where the armies stand.** Moving a unit does
  not change the music, and the shuffle is left to chance.

The voices, the tempo, the turns kept to the beat, and the parts that come in
with a fight and with fighting all stay.

Non-goals:

- Music on screens that have none now, such as the lobby and the armoury.
- Recordings, MIDI files or any other music file. The notes are written out in
  the source, from works long out of copyright.
- Works in three, such as a waltz, or in triplets: they do not fit the beat the
  units move to.
- Choosing a piece, or being shown its name.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `soundtrack`: a theme for each level and a shuffle elsewhere take the place of
  a melody from the armies; a fight begins its theme from the first note; the
  theme is heard thinly while building; and what the music may depend on now
  names the level and the shuffle.

## Impact

- `http/static/`: a new module for the themes; `music.js`, `soundtrack.js`,
  `turns.js` and `app.js`.
- `tests/test_music.py`, `tests/test_static_serving.py`, `tests/browser/music.cjs`
  and the listening page `tests/browser/listen.html`.
- `README.md`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No change to the rules of the game, the server's API, the storage or the
  dependencies.
