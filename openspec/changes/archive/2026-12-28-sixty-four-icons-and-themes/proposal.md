# Proposal

## Why

A player has sixteen little pictures to give their types and hears eight tunes over
forty-eight levels, so armies look alike and every chapter has the same music. The
buttons do not look like one game either: some have a picture, some a typed character
such as `▶` or `⚑`, and many only a word.

## What Changes

- **64 sprites in place of 16.** The sixteen there are stay as they are, and 48 are
  drawn: 16 creatures, 16 machines and 16 characters. Each has its own shape, its own
  colours and two frames, as now.
- **64 classical themes in place of 8**, each a different work or movement. The eight there are
  stay as they are, and 56 are written out.
- **Every level has a theme of its own.** Today the sixth level of every chapter is
  *In the Hall of the Mountain King*. The 48 levels take 48 of the themes, and
  Workshop keeps the eight it has. The map and replays shuffle all 64, and 16 of them
  are heard only there.
- **Every button has an icon and its words.** The icons are drawn in the pixels
  everything else is drawn in, and one action has one icon on every screen. The typed
  characters go. Links drawn as buttons are held to the same.
- **Buttons that are only a sign gain a word**, such as `⏮`, `▲` and `×`. A few stay a
  picture alone, because the picture is the choice or there is no room for a word:
  - sprites, a type's tab and squads, where the picture is what is chosen
  - the `−` and `+` beside a figure, and `A−` and `A+`
  - a number or signal to choose
  - the settings gear, in a window less than 900 wide

  Each of these still tells a reader its name, as now.

### The 56 new themes

| level | Basics | Command | Hacker |
| --- | --- | --- | --- |
| 1 | Beethoven, *Ode to Joy, from Symphony No. 9* | Sousa, *The Stars and Stripes Forever* | Bach, *Prelude in C, from The Well-Tempered Clavier* |
| 2 | Mozart, *Eine kleine Nachtmusik* | Schumann, *Soldiers' March* | Clementi, *Sonatina in C, Op. 36 No. 1* |
| 3 | Pachelbel, *Canon in D* | Mozart, *Requiem, the Dies irae* | Mozart, *Piano Sonata No. 16, "Facile"* |
| 4 | Haydn, *Surprise Symphony, the Andante* | Wagner, *Lohengrin, the Bridal Chorus* | Schubert, *Moment musical No. 3* |
| 5 | Bizet, *Carmen, the prelude* | Mendelssohn, *A Midsummer Night's Dream, the Wedding March* | Kuhlau, *Sonatina in C, Op. 20 No. 1* |
| 6 | Offenbach, *Orpheus in the Underworld, the galop* | Chopin, *Piano Sonata No. 2, the Funeral March* | Burgmüller, *Arabesque* |
| 7 | Dvořák, *New World Symphony, the Largo* | Schubert, *Marche militaire No. 1* | Satie, *Gnossienne No. 1* |
| 8 | Handel, *Messiah, the Hallelujah chorus* | Dvořák, *New World Symphony, the finale* | Paganini, *Caprice No. 24* |

| level | Freeplay | level | Freeplay |
| --- | --- | --- | --- |
| 1 | Bach, *Violin Concerto in A minor* | 9 | Schumann, *The Happy Farmer* |
| 2 | Vivaldi, *Winter, from The Four Seasons, the Largo* | 10 | Mussorgsky, *Pictures at an Exhibition, The Great Gate of Kiev* |
| 3 | Rameau, *Les Sauvages* | 11 | Fauré, *Pavane* |
| 4 | Beethoven, *Pathétique Sonata, the rondo* | 12 | Dvořák, *American Quartet* |
| 5 | Mozart, *Symphony No. 40* | 13 | Chopin, *Revolutionary Étude* |
| 6 | Grieg, *March of the Trolls* | 14 | Rimsky-Korsakov, *Flight of the Bumblebee* |
| 7 | Handel, *Music for the Royal Fireworks, La Réjouissance* | 15 | Johann Strauss II, *Thunder and Lightning Polka* |
| 8 | Purcell, *King Arthur, the Cold Song* | 16 | Rachmaninoff, *Prelude in C sharp minor* |

| only in the shuffle | |
| --- | --- |
| Mozart, *The Magic Flute, the overture* | Schubert, *The Trout* |
| Bach, *Orchestral Suite No. 3, the Air* | Schubert, *Rosamunde, as in the Impromptu in B flat* |
| Beethoven, *Symphony No. 7, the Allegretto* | Schumann, *Träumerei, from Scenes from Childhood* |
| Bach, *Concerto for Two Violins in D minor* | Grieg, *Wedding Day at Troldhaugen* |
| Mozart, *Symphony No. 25* | Beethoven, *Pathétique Sonata, the Adagio* |
| Tchaikovsky, *Violin Concerto in D* | Bach, *Little Fugue in G minor* |
| Chopin, *Prelude in E minor, Op. 28 No. 4* | Chopin, *Prelude in D flat, the Raindrop* |
| Bach, *Two-part Invention No. 13* | Rameau, *Tambourin* |

All are out of copyright, and none is in three. Fifty are copied from public-domain
scores. The rest of the first draft of this list had no score that could be reached, so
works that had one took the place of most of it. Six are from memory, marked as such in
`works.js`, and are the first to check by ear: Haydn's *Surprise*, Offenbach's galop,
Wagner's *Bridal Chorus*, Chopin's *Funeral March*, Mozart's Symphony No. 40 and
*Flight of the Bumblebee*.

Non-goals:

- More icons for the rules. There is one for each condition, action and order in the
  language, 42 of them, and another would stand for nothing.
- Recordings or any other sound file, works in three, and choosing a piece or being
  shown its name.
- Drawing or uploading a sprite.
- Icons on plain links within text, and on the lines that open and close a listing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `unit-sprites`: the set is of 64, and no two are nearly the same shape
- `soundtrack`: a theme for every level in place of eight for each chapter, and 64 in
  the shuffle
- `web-interface`: a button has an icon and words, and the 64 sprites can be looked
  through where one is chosen

## Impact

- `domain/sprites.py` for the names. The API takes 48 more; none is taken away, so
  every saved game and campaign opens as before.
- `http/static/`: `sprites.js`, `themes.js`, a new module for the notes, `app.js` and
  every module that draws a button, and `style.css`. This adds roughly 120 KB of
  source to what the browser loads.
- The Android app carries the same files and gets all of it.
- The tests of the sprites, the music and the serving of files, the browser walks that
  find a button by a typed character, and `tests/browser/listen.html`.
- `README.md`, `GAME_RULES.md`, `MODULE_DESCRIPTION.md` and `SPEC_COVERAGE.md`.
- No change to the rules of the game, the storage or the dependencies.
