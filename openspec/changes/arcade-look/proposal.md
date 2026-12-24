# Proposal

## Why

The web interface draws a battle as letters in circles on a pale form. A
Runner and a Keep have the same outline, health and energy are smooth bars
whose value has to be guessed, and colour says two things at once: green is
both "yours" and "healthy", red both "an enemy" and "nearly dead". A player
should be able to look at the board and see what each unit is, whose it is and
exactly what it has left.

This is the first of three intended changes. It settles the look; quieter
screens and programs built from icons follow as changes of their own and reuse
what is made here.

## What Changes

- **A dark arcade theme.** The interface has one scheme: a black field, neon
  colours and pixel-style headings. Program code, tables and sentences stay in
  a plain readable face. **BREAKING**: the light scheme is removed, and a
  browser that asks for a light one is given the dark one.
- **Units are drawn as pixel-art sprites** in place of a letter in a ring.
  Each of the eight default types has a sprite of its own, and about eight
  more are drawn for types a player designs. The set is fixed and ships with
  the game.
- **A player picks a type's sprite** from that set when designing it. The
  choice is kept with the type and published wherever its symbol is, and
  nowhere else, so it tells an opponent nothing they could not already see.
  It has no effect on the rules or on what a type costs.
- **Sprites shuffle between two frames** as the replay moves from turn to
  turn. A reader who asks for reduced motion sees one still frame.
- **Every point is its own block.** Health, energy, attack and compute are
  drawn as rows of separate blocks with a gap between each, never as a
  continuous bar. One block is one point; energy of ten or more is drawn as
  tens and ones, a ten being a block of a different shape, so 34 is three tens
  and four ones. Points lost from health are left as empty blocks.
- **Each statistic has its own icon, colour and row**, the same wherever it
  appears. The board shows health and energy; the armoury and the forces list
  show all four, with the figure beside the blocks, except that an enemy's
  compute stays undisclosed as it is today. The point budget is drawn
  in blocks too, each worth a stated number of points, beside its figure.
- **Sprites are many-coloured.** Each has a palette of its own, so a type is
  told by its colours as well as its shape. Both armies' units of a type look
  the same, and every sprite is drawn the right way up.
- **A frame says whose a unit is.** Its square is framed and tinted in its
  player's colour: a seat's own in a solid line, an enemy's in a broken one.
  With more than two players, or to a watcher, each unit also carries its
  player's number. A player's colour is used for nothing but ownership.
- **Levels are counted, not coloured.** The energy ring and the red, amber and
  green levels are removed: how many blocks are lit says how much is left.
- **Each unit stands apart.** It is drawn within its own square, touching no
  neighbour, with a small number telling it from others of its type. The
  number stays the same for the whole game.

Non-goals:

- Moving, folding or removing panels, tables, explanations or the turn log.
- Building programs from icons, or any change to the program language.
- Drawing or uploading sprites of a player's own.
- Sound, and any change to how the command-line roles draw a board: they go
  on using the symbol, which every type still has.

## Capabilities

### New Capabilities

- `unit-sprites`: the fixed set of sprites, which one a type has, what a type
  that names none is given, and that a sprite never affects play.

### Modified Capabilities

- `web-interface`: health and energy are shown as countable blocks in place
  of a proportional bar and ring, and the level colours go; ownership is told
  by a frame's colour and line, and by number where that is not enough; the armoury offers a sprite; the
  interface has one dark scheme.
- `unit-types`: a type's definition may name a sprite, checked against the
  set when the type is defined.
- `default-army`: each type in the catalogue names its sprite.
- `game-persistence`: a type's sprite is kept with its definition, and a game
  saved before sprites existed still opens, its types given a sprite as any
  type that names none is.
- `visibility`: a sprite is disclosed exactly where a type's symbol is, and a
  flag whose carrier has not been met discloses neither.

## Impact

- `src/board_game_concept/http/static/`: `board.js`, `armoury.js`, `play.js`,
  `lobby.js` and `style.css`, plus a module holding the sprites. They are drawn
  in the page from data, so there is no build step, no font or image to
  download and no new dependency.
- `domain/unit.py` and `domain/army.py`: the sprite on a type and in the
  catalogue. Turn resolution is untouched, and so is the determinism
  invariant.
- `service/` and `storage/`: the sprite passes through the add-type command,
  the published views, the replay and both backends. SQLite adds the
  missing column to an older game when it is opened.
- HTTP API: an optional `sprite` when a type is added, and a `sprite` beside
  `symbol` in views. A client that sends none is still accepted.
- CLI: `add type` is unchanged; a type defined there gets the default sprite.
- Tests that assert on the ring, the bands, the light scheme or the list of
  static files, and the documents that describe the web interface.
- On a phone a ten-wide board leaves about 36 pixels a square. Blocks are
  therefore drawn in rows of five, which was tried at that size and reads.
