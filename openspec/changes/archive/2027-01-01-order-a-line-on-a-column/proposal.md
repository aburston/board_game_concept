# Proposal

**Archived on 1 January 2027, and not built.** It came out of an exploration of how to
make the game deeper, which was closed with no rule adopted. None of its tasks was begun,
so it changed nothing in the game, and what it asks of the specifications was not folded
into them. It was written for the 8 by 8 board, before the game moved to a board of 16 by
16 on which every unit sees the squares around it (`double-board-and-sight`). The columns
it numbers from 1 to 8 are that board's. What follows is the proposal as it stood. To take
it up again, move this folder back to `openspec/changes/order-a-line-on-a-column`.

## Why

A headquarters can order a squad to form a line on a row and has no way to order one on
a column. A screen down one side of the board, a flank held while the rest go round, or
a file that goes up one edge together all have to be made from `go to` a square, which
packs a squad round one square and not along a line. Rows and columns are the two ways
an eight by eight board is cut, and the cards give a player one of them.

## What Changes

- **An eighth order: `form a line on column N`.** Columns are counted from the left, as
  `go to` counts them. A unit told so goes to the nearest free square of that column,
  stepping aside where one of its own is in the way, and holds there, as a unit told to
  form a line on a row does.
- **`has formed up` holds for it** as it does for a row: from the first turn on which
  every unit of the squad that reported was on the column.
- **Command 6 brings it**, beside `go to` a square. That level is about going round, and
  already has the two squads and the sides to try it on. The level's shipped solution
  is left as it is.
- **It is drawn with an icon of its own**, beside the row's.
- A fight shows it among a unit's orders: "form a line on column 2", the turn it was
  given and who gave it.

### What it will not do

It will not make the top levels harder, and it will not stop an army that lines up on
the last row and walks round the walls. An attacker can use it as well as a defender.
What stops that plan is how the opponents stand and what they answer, which is
`harden-the-top-levels`.

### Not included

- A line between two named squares, or on a diagonal.
- Any change to an opponent. They are written in C and can form any line already.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-cards`: the orders gain `form a line on column N`; where it leads, and when a squad sent there has formed up
- `campaign-command`: the sixth level unlocks it with the order to go to a square

## Impact

- `domain/rule_program.py`: the order, its number in a message, and the C `do as I was
  told` becomes for it. Every program of a formation in which no card orders a column
  becomes the C it became before.
- `service/orders.py`: the order read back in words when a fight is studied.
- `art/rules/order_column.svg` and the sprite `order_column`, new. The card editor
  offers the order by the table it already reads.
- `GAME_RULES.md`, `RULE_LANGUAGE.md`.
- `tests/test_command_cards.py`, `tests/test_campaign_command.py`.
- No level's opponent, solution or targets change, and no save.
