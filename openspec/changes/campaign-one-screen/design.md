# Design

## Context

See `proposal.md` for why. What shapes the approach:

- The page is one `render()` that replaces the whole of `<main>`. `level.js`
  restores the workshop's scroll position after each draw, and `campaign.js`
  puts the keyboard back by `data-focus`.
- Nothing is drawn again while something is held down (`app.js`) or dragged
  (`dragging` in `level.js`).
- Below 900 wide the board and the workshop are stacked, and the workshop gets
  what is left. Measured with two cards:

| window | workshop's space | what it holds | with the hint | with a card open |
| --- | --- | --- | --- | --- |
| 1280 × 720 | 652 | 652 | 876 | 782 |
| 768 × 1024 | 324 | 691 | 915 | 876 |
| 360 × 640 | 148 | 705 | 1049 | 937 |

- A closed card is about 55 high at every width. A program holds up to 16.

## Goals / Non-Goals

**Goals:**

- One way of dividing things into pages, used by the workshop, by whatever
  takes its place, and by the map.
- Pages come from what is measured, so that a font, a translation or a new
  statistic cannot bring scrolling back.

**Non-Goals:**

- Paging any multiplayer screen, though the module is not to depend on the
  campaign.

## Decisions

### Two sides below 900, both columns above

`level.side` is `board` or `shop`. Below 900 the stylesheet shows the one the
level's `data-side` names; above it, both. Both are always in the document,
with the hidden one `display: none`, so that widening the window needs no
state and the board keeps its size.

The bar (the line, the flip button, FIGHT) moves out of the board's column in
the narrow layout and is the last row of the screen on both sides. Because the
line is in it, the reason a formation cannot be fought is on both sides too.
In a study the bar holds the turn's controls, so a unit's cards can be read
turn by turn without flipping back.

*Instead of* flipping only the panel under the board: at 360 × 640 that leaves
148 pixels, two cards' worth, for everything. The user chose the whole screen.

*Instead of* an address for each side: Back would then step through flips
rather than leave the level.

### The bottom of a narrow screen

```
 BOARD SIDE                WORKSHOP SIDE
+--------------------+    +--------------------+
| < MAP  LEVEL 8 *** |    | < MAP  LEVEL 8 *** |
+--------------------+    +--------------------+
|                    |    | [A] [B] [+ TYPE]   |
|                    |    | Bastion x1    Edit |
|       board        |    | attack  ####    -+ |
|                    |    | health  ######  -+ |
|                    |    | energy  ##      -+ |
|                    |    | compute #       -+ |
+--------------------+    | 7 left of 320      |
| [A] [B]  to place  |    | card 1             |
| Hint  Study  Reset |    | card 2             |
|                    |    |      [ 1 of 3 > ]  |
+--------------------+    +--------------------+
| A full army. Use.. |    | A full army. Use.. |
| [UNITS]    > FIGHT |    | [BOARD]    > FIGHT |
+--------------------+    +--------------------+
```

The board takes the square that is left once the rows beneath it have their
height, so it is the board and not the buttons that gives way at 640 high.

### Pages are measured, and hidden rather than not drawn

A new module, `pages.js`, is given a box and its rows. After the draw, and
before the browser paints, it measures each row, fills pages in order, and sets
`hidden` on every row not on the page shown. A row is a thing that is never
divided: the statistics, the budget, one card, one line of a listing, one row
of tray icons, one row of the map. The heading (the tabs and the type's name)
is on every page of a type.

Every row stays in the document, so a page can be turned while a card is
dragged without drawing the screen again. `hidden` takes a row out of the tab
order and away from a screen reader, which is what is wanted of it.

A `ResizeObserver` on the box divides it again when its size changes. The room
for the page button is kept in reserve only once the rows are known not to fit
without it, so that a single page has none.

*Instead of* a fixed number of cards to a page: it would have to be right for
every width, text size and statistic, and wrong means scrolling or gaps.

*Instead of* CSS columns moved sideways: rows off the page would still take the
keyboard, and how they divide could not be asked.

### Which page is shown

`level.pages` keeps a page for each thing that is paged, by type or by what is
open, and lasts while the level is open. When a control is asked for by
`data-focus` and is on another page, that page is shown first. This is what
makes the page follow a card that is added or moved. When pages are divided
again in another size, the page shown is the one holding the row that has the
keyboard, or otherwise the first row that was in sight; in the same size it is
the page of the same number, so that a line that comes or goes as turns pass
does not turn it.

### What is opened is one value

`level.over` names what fills the workshop: `hint`, `icons`, `card`, `looks`,
`sprites`, `stock`, `c`, `machine`, or null. It replaces the separate `hint`,
`fresh`, `stock` and `looks` flags and the folds of the campaign's C and
machine code, so two cannot be open at once. `level.from` keeps the side it was
opened from, for closing it. `Costs` stays a toggle: it adds figures to the
cards and takes no room.

A card's tray may itself need pages at 360 wide, by the same means.

The hint can be asked for while something else is open. It then goes back to
that, by `level.under`.

### More types than a row holds

Once every level is won an army may hold any number of types. Up to eight are
one row; more are shown seven at a time, with a button after them that turns to
the next seven, on both sides alike. Without it a long army would push the
cards off the screen, and could not be chosen from beneath the board.

### Dragging across pages

The card held is taken out of the flow and follows the pointer. Holding it over
the page button for 0.4 s turns the page and measures the cards there; staying
turns again. Letting go anywhere but among cards puts it back where it was. The
open card's up and down buttons, and `Alt` with the arrows, also cross pages.

With no scrolling to protect, the workshop's hold on redraws while it is
touched goes; the hold while a card or a unit is dragged stays.

### The flip

The side that comes up turns in over 0.16 s, by the stylesheet. With reduced
motion it is simply there. It is drawn only when the side changes and never on
an ordinary redraw.

### The floor

Under 360 × 640, or 900 × 480 where both columns are shown, by a media query,
and wherever one row is higher than its box (very large text), the level drops the fixed height, shows every row, and the
page scrolls. Zooming a desktop to 200 % makes a small window of it, so this is
also what keeps the page usable for people who enlarge it.

### Checking that nothing scrolls

A walk opens each state at 360 × 640, 360 × 740, 768 × 1024, 1280 × 720,
1280 × 800 and 1366 × 600 and fails if the page, or any element in it, has more content than
room, unless it is hidden. It uses a type with sixteen cards and an army of
eight types. It also turns every page and checks each card is seen exactly
once, so that content cannot go missing where it used to scroll.

## Risks / Trade-offs

- [On a phone a unit cannot be edited with the board in view] → Chosen with
  that known. Both sides keep their place, and the flip is one press in the
  same spot.
- [Measuring after each draw costs time on every press] → One pass of reads and
  then one of writes; only the box that is shown is measured. The walk checks
  that a press on a 16-card type is answered within 100 ms.
- [A redraw could move the page under a finger] → The page is kept by row and
  the page button has a fixed place.
- [Content clipped and not noticed, now that no scrollbar shows it] → The walk
  above, and the floor for a row that cannot fit.
- [A phone held sideways scrolls] → Accepted, and in the proposal's non-goals.
- [Many walks work the workshop as it is now] → The shared `level.cjs` learns
  to flip and to turn to a control, so most walks need no change.
