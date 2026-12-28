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
| 1 | Beethoven, *Ode to Joy* | Elgar, *Pomp and Circumstance* No. 1 | Bach, Prelude in C major, BWV 846 |
| 2 | Mozart, *Eine kleine Nachtmusik* | Strauss I, *Radetzky March* | Clementi, Sonatina Op. 36 No. 1 |
| 3 | Pachelbel, Canon in D | Verdi, *Anvil Chorus* | Mozart, Sonata No. 16, K. 545 |
| 4 | Haydn, *Surprise* Symphony, second movement | Wagner, *Bridal Chorus* | Delibes, *Pizzicato* from Sylvia |
| 5 | Bizet, *Carmen*, the prelude | Mendelssohn, *Wedding March* | Tchaikovsky, *Dance of the Sugar Plum Fairy* |
| 6 | Offenbach, *Orpheus*, the galop | Chopin, *Funeral March* | Debussy, *Golliwogg's Cakewalk* |
| 7 | Dvořák, *New World*, the Largo | Schubert, *Marche militaire* No. 1 | Satie, *Gnossienne* No. 1 |
| 8 | Handel, *Hallelujah* | Tchaikovsky, *1812* Overture, the finale | Paganini, Caprice No. 24 |

| level | Freeplay | level | Freeplay |
| --- | --- | --- | --- |
| 1 | Bach, *Badinerie* | 9 | Dvořák, *Humoresque* No. 7 |
| 2 | Vivaldi, *Winter*, first movement | 10 | Mussorgsky, *The Great Gate of Kiev* |
| 3 | Handel, *Arrival of the Queen of Sheba* | 11 | Borodin, *Polovtsian Dances* |
| 4 | Brahms, Symphony No. 1, the finale | 12 | Saint-Saëns, *Fossils* |
| 5 | Mozart, Symphony No. 40 | 13 | Liszt, *Hungarian Rhapsody* No. 2 |
| 6 | Grieg, Piano Concerto | 14 | Rimsky-Korsakov, *Flight of the Bumblebee* |
| 7 | Rossini, *The Barber of Seville* overture | 15 | Strauss II, *Tritsch-Tratsch-Polka* |
| 8 | Beethoven, *Turkish March* | 16 | Berlioz, *March to the Scaffold* |

| only in the shuffle | |
| --- | --- |
| Mozart, *The Magic Flute* overture | Schubert, *The Trout* |
| Mozart, *The Marriage of Figaro* overture | Clarke, *Prince of Denmark's March* |
| Beethoven, Symphony No. 7, the Allegretto | Charpentier, *Te Deum*, the prelude |
| Bach, *Brandenburg Concerto* No. 3 | Bizet, *Farandole* |
| Handel, *La Réjouissance* | Grieg, *Wedding Day at Troldhaugen* |
| Tchaikovsky, *Trepak* | Dvořák, *New World*, the finale |
| Tchaikovsky, *Dance of the Reed Flutes* | Fučík, *Entry of the Gladiators* |
| Brahms, *Hungarian Dance* No. 1 | Strauss II, *Thunder and Lightning* polka |

All are out of copyright, and none is in three. Rachmaninoff's Prelude in C sharp
minor, Smetana's *Bartered Bride* overture and Tchaikovsky's *Marche slave* are held
back for any that does not survive the beat.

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
