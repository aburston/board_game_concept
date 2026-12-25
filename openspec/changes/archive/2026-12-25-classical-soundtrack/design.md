# Design

## Context

See `proposal.md` for why. What shapes the approach:

- `music.js` is a plain function from a step to notes: four steps to a beat,
  sixteen to a bar, 120 beats to the minute, so a step is an eighth of a second.
  `soundtrack.js` places those notes on the audio's clock and is told of turns.
- The kick is on every beat because the units move on it. It cannot follow a
  piece's own metre.
- Steps are counted from when the music began, and the melody is looked up by
  that count. A fight starts on a beat, wherever the melody then is.
- A fight of level 1 was over in eleven turns: under three bars.
- The sounds in `sounds.js` are in A minor.
- No test can say whether a tune is right. The listening page is how it is
  judged.

## Goals / Non-Goals

**Goals:**

- Themes as data that somebody who reads music can check against a score.
- `music.js` stays a plain function that knows nothing of a record.

**Non-Goals:**

- Faithful arrangements. Each is a tune over a dance beat.
- Themes that follow the replay's scrubber.

## Decisions

### A theme is a table in `themes.js`

Each of the eight has the same shape:

| field | what it is |
| --- | --- |
| `composer`, `work` | for the reader, the tests and the listening page |
| `level` | 1 to 8 |
| `lead` | sixteen bars, each a string of sixteen places: a note's name, `-` to hold, `.` to rest |
| `chords` | a chord for each bar, or two where the harmony moves faster |
| `bass`, `hat`, `clap` | the piece's own rhythm, as places in a bar |
| `strays` | the notes outside A minor and C major that the piece itself has |

Sixteen bars are 32 seconds, which is the least a shuffled theme may last and
the length of the filter's sweep. The second eight are the work's next strain or
a variation, never the first eight again, so that The Music Bears Repeating
holds. The accompaniment keeps its cycle of twelve bars against the theme's
sixteen, so a long stay in the workshop repeats only after forty-eight.

*Instead of* MIDI files: a file would need a reader and be opaque in review, and
a file found somewhere is somebody's edition even where the work is free.

### Setting each work to the grid

| level | work | from → to | a written value on the grid | to watch |
| --- | --- | --- | --- | --- |
| 1 | *Spring* | E → C major | eighth = 2 steps | a pickup |
| 2 | Toccata in D minor | D → A minor | set by ear | free time in the score: the flourishes are squared to sixteenths, the long rests cut to a beat |
| 3 | *Swan Lake* | B → A minor | eighth = 2 steps | long notes, so a busier bass |
| 4 | Hungarian Dance No. 5 | G → A minor | eighth = 2 steps | its changes of tempo are left out |
| 5 | *Rondo alla Turca* | A minor as written | sixteenth = 1 step | a pickup |
| 6 | *Mountain King* | B → A minor | eighth = 2 steps | many strays; its speeding up is left out |
| 7 | *William Tell* | E → C major | sixteenth = 1 step | a gallop in the bass; repeated notes |
| 8 | Fifth Symphony | C → A minor | eighth = 1 step | written so fast that an eighth on two steps would be half speed |

`lead` starts on a beat, and its first note is within that beat. A pickup is
therefore written into the first bar and not before it, and the theme's own
`hat` and `clap` places are moved to suit.

### Steps are counted from where the theme began

`notesAt(at, { theme, playing, fighting })` takes the step within the theme.
`soundtrack.js` holds the step the theme began on and hands over the difference.
The grid of beats is not touched, so nothing the turns follow can shift.

A theme begins:

```
 screen opened          at the next bar       the level's, or the shuffle's next
 a shuffled theme ends  after 16 bars         the shuffle's next
 turns begin to play    on the first turn     the same theme, from its first note
```

A change of speed in a replay does not begin the theme again, since the turns go
on playing. Pausing and playing again does. A level's own theme goes round.
Going between two screens that shuffle keeps the theme that is playing.

The drone holds for a bar and a fight may start on any beat of one, so an old
chord could sound under the new theme. Held notes go out through a gain of their
own that is closed where a theme begins. At most one step of the old theme's
short notes, placed ahead already, is heard with the new.

*Instead of* waiting for the phrase to end: A Fight Begins On The Beat forbids
the wait, and in a fight of three bars the opening is all there is time for.

### Parts

| part | now | after |
| --- | --- | --- |
| drone | four chords, always | the theme's chords |
| pulse | a line over the chords, always | the same line over the theme's chords, resting where the lead strikes a note |
| melody | from the armies, while turns play | the lead: always, one thin voice while sparse, two in full voice while turns play |
| bass | three sixteenths after each beat | the theme's rhythm |
| hat, clap | fixed, with fighting | the theme's places, with fighting |
| arpeggio | the melody three steps late, with fighting | the lead an octave up, together with it and quiet |

A tune with its own echo behind it blurs, which is why the last part changes. Where the
octave would pass the highest pitch the tests allow it is left out.

### The shuffle is outside `music.js`

`soundtrack.js` holds a bag of the eight in a random order, deals from it, and
fills it again when it is empty, swapping the first with another if it is the one
just heard, on a level too. It is a function of a random source handed to it, so a test can give
it one that is known. It lasts as long as the page.

This is the page's music and not a turn's resolution, which stays free of
chance.

### A screen says which music, not whether

`hasMusic(name)` in `app.js` becomes a function answering nothing, a level's
number, or the shuffle, and `wantMusic` takes that. The number is the key in the
level's address, known before the level has been read; a doctrine's key is not a
number and gets the shuffle.

`musicFrom(units)` goes, and with it the reading of the opening turn in `play()`
of `turns.js`, which was only for the melody.

`music.js` still imports nothing and `themes.js` imports nothing. The theme is
handed over, and the test that the music cannot ask what is to come still holds
by looking at imports.

### Where the notes come from

The Bach, Mozart, Grieg and Beethoven were checked against the public-domain
scores of the Mutopia Project. *Spring*, *Swan Lake*, the Hungarian Dance and
*William Tell* could not be: they are written from memory, the third and fourth
lines of the Hungarian Dance's `lead` with the least certainty. The user listened to all eight and
found them right, the Toccata included. The second halves of *Swan Lake*, the
Hungarian Dance, *Mountain King* and *William Tell* are variations and not the
works' next strains.

## Risks / Trade-offs

- [A wrong note in a tune everybody knows is heard at once] → The first group of
  tasks ends with the user listening to all eight, before any is wired in.
- [The Toccata has no steady beat and may not survive one] → Judged by ear
  first. The fallback is Bach's Badinerie, in 2/4; the level stays Bach's.
- [A theme heard for minutes while building wears thin] → One quiet voice, a
  varied second half, and an accompaniment of another length.
- [Strays such as D♯ in *Mountain King* rub against a strike] → Strikes are short
  and the music already dips for a flag, an explosion and a result.
- [Repeated notes in *William Tell* may break the limit on how long one pitch
  sounds] → They are played short; the test's limit stays.
- [Players lose the link between their army and the music] → Accepted, for tunes
  that can be recognised.

## Migration Plan

Nothing is stored and no address changes. Undoing it is undoing the commit.
