# Design

## Context

See `proposal.md` for why, and `specs/` for what. What shapes the approach:

- `http/static/` is plain modules with no build step, held to that by
  `tests/test_static_serving.py`, which also lists the files allowed there.
  Packaging ships `static/*`, so a subdirectory would be left out of the wheel.
- The board is one SVG in units of 44 to a square, scaled to its pane.
- A type reaches a unit by copying `UnitType`, and is rebuilt in five places:
  `define_type`, `set_program`, loading a player, restoring a unit, and
  describing a met enemy.
- `me()` already numbers a unit among its type in name order, from 0,
  destroyed units included.
- SQLite applies a schema of `CREATE TABLE IF NOT EXISTS`, which adds a missing
  table and never a missing column.

## Goals / Non-Goals

**Goals:**

- One drawing of a block and one of a sprite, used by every screen.
- An older game opens on either backend without a step the user has to take.
- Resolution never reads a sprite.

**Non-Goals:**

- A general migration framework.
- Rearranging screens. A table keeps its place; only its cells change.

## Decisions

### The square: 44 units, blocks in rows of five

A trial at 36 pixels a square, the widest board on a 360-pixel phone, showed
that rows of five are countable. Ten in one row would leave about 2 pixels a
block. The layout, from a square's top-left corner:

| Part | Where | Size |
|---|---|---|
| Unit number, player number before it where shown | 2.5, 3 | pixel digits 1.6 a pixel |
| Flag | 3, 14 | 6 x 8 |
| Sprite | 10, 3 | 12 x 9 pixels at 2 each |
| Energy tens | 35 to 41.5, up from 22 | 3.2 square, two columns of five |
| Health | 2.5, 24.5 | rows of five, 6.5 x 3, gap 1.5 |
| Energy ones | 2.5, 34.5 | the same |

Everything lies between 2 and 42.5, which leaves the gap between neighbours. A
ten is square and a one is wide, so they differ by shape as well as place.
Energy is at most 100, so ten tens is the most there can be. A design with 5
health or less leaves its second row blank rather than moving energy up: a
statistic is always in the same place.

Zero is a short thin line where the first block would be. Energy has no empty
blocks, since "of 12" does not divide into tens and ones; the forces list and
the description give what it was designed with.

*Alternatives:* a smooth bar with ticks still has to be estimated; a figure on
the board is precise but is the reading the user asked to replace.

### Where a fight is marked

The marks at the foot of a square would now cover the blocks. On a square
nobody holds, the skull and the damage are drawn larger in the middle. On one
that is held, the square keeps its fought-over border and the damage is a
figure on a solid plate over the sprite's lower edge, clear of every block.

### Two new modules: `sprites.js` and `blocks.js`

`sprites.js` holds the pictures as rows of characters, two frames each, with
the digits, icons and heading letters, and turns one into SVG. `blocks.js`
holds a pure function from a value to what is drawn - lit, empty, tens, ones,
nothing - and draws it for the board or for a page. The pure part is what the
tests call through `node`.

Each picture is one `path` rather than a `rect` a pixel: a hundred units would
otherwise be thousands of elements, with hairlines between them when scaled.

*Alternatives:* image files need a directory the wheel does not ship and
cannot take a player's colour; a web font is a binary to license and serve.

### The art is ours

All sixteen are drawn for this game. They are in the manner of an early arcade
game and copy no shape from one. The names are `wall`, `scout`, `pawn`,
`runner`, `line`, `lance`, `keep`, `heavy`, and the spares `fighter`, `crab`,
`squid`, `saucer`, `beetle`, `moth`, `tank` and `ghost`; `fighter` is the
general one.

### Names in the domain, pictures in the page

`domain/sprites.py` holds the names and `sprite_for(name, attack, energy)`,
the rule for a type that names none. The domain validates a name and knows
nothing of the picture; a test holds the two lists equal. The rule takes no
compute because a session never knows an enemy's, and a sprite that turned on
it would disclose it.

`UnitType` takes `sprite=None` and resolves it at once, so everything after it
has a concrete name. `sprite` stays off the program's `unit.h` and out of the
state compared to detect a repeated position.

`domain/army.py` gains a sprite in each `CATALOGUE` row. `sprite_for` needs
those names and `army` imports `unit`, so the name-to-sprite table lives in
`sprites.py` and `army` reads it from there, avoiding a cycle.

### Where the sprite and number travel

The sprite goes beside `symbol` in the add-type command, both stored records,
the turn record, and the types, designs, units and orders views. The CLI's
tables keep their columns; its JSON gains the field, being the same view.

The number is worked out on the server from the record's full list of units,
destroyed ones included, and published as `number`, 1 higher than `me()`. The
page cannot do it: it is not given the destroyed units. In a seat's view
before resolution it is given for the seat's own units only.

### An older SQLite game gains the column when it is opened

`ensure()` already runs before every use. After the missing-table check it asks
`PRAGMA table_info` about `unit_types`, `units`, `orders` and `known_types`,
and runs `ALTER TABLE ... ADD COLUMN sprite TEXT` where it is absent. This is
done inside `BEGIN IMMEDIATE`, waiting as `_begin` does and asking again once
the lock is held, so two sessions opening one game do not both add it.

A null sprite is resolved by `UnitType` on reading. YAML needs nothing but the
same tolerance, and a turn record without one is resolved where the replay
builds its units. Only this column is ever added: a database lacking `compute`
is still refused.

*Alternatives:* a side table of sprites fits the existing mechanism but cannot
keep a unit's sprite when its type is redefined; refusing older games, as was
done for budgets and compute, would lose a game over its decoration.

### Colour

| Use | Colour |
|---|---|
| Seat's own, or player 1 when watching | green `#3dff8b` |
| The enemy, or player 2 | magenta `#ff5ad1` |
| Player 3 | cyan `#35d7ff` |
| Player 4 | lime-white `#d8ffb0` |
| Attack | orange `#ff9a3c` |
| Health | red `#ff4d4d` |
| Energy | yellow `#ffe14d` |
| Compute | violet `#a99bff` |

Players beyond the fourth take a neutral colour and are told by number. To a
seat in a game of three or more, every enemy is drawn in the enemy colour with
its number. The values are tokens, and a test computes their contrast. The
light tokens and the level tokens are deleted, and `color-scheme` is `dark`.

### Headings

A heading keeps its real text, hidden visually, beside `aria-hidden` SVG words
that wrap as words do. A character with no pixel letter makes the whole heading
fall back to plain bold text, so a name in another script is never dropped.

### Facing and frames

The sprites are drawn facing down the board; the higher-numbered player's in a
two-player game are flipped vertically. Facing goes by player number, as the
halves of the board do, and not by which seat is looking.

The frame is the turn's parity. There is no timer, so a paused board is still
and a turn looks the same reached from either side. Setup screens use the
first frame.

## Risks / Trade-offs

- [Sixteen sprites with two frames are a lot of art to get right] → The spare
  eight are their own task, and every sprite is judged in a contact sheet at
  phone size before it is used.
- [Upside-down sprites may read badly] → A test requires each to differ from
  its flip, and the contact sheet shows both ways up.
- [Red health near a magenta army] → They differ in shape and place, and the
  screenshots are checked with colour vision deficiency simulated.
- [Losing green, amber and red loses a quick warning] → A nearly finished unit
  is mostly empty outlines. If that proves too quiet, emphasis can come later.
- [Numbering follows string order, so `runner10` comes before `runner2`] →
  This is `me()`'s order, and the two should agree.
- [Damage covers part of a sprite on the turn of a fight] → The square cannot
  spare more room, and it lasts one turn.
- [Opening an older SQLite game now writes to it] → It adds one nullable
  column and touches no row.

## Migration Plan

Nothing for a user to do; older games gain the column as they are opened. To
roll back, install the previous version: it names its columns when reading and
writing, so an extra nullable one is ignored, and extra YAML keys are too.
A task checks that claim against the previous version before release.
