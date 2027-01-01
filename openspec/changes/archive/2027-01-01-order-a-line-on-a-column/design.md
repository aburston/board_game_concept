# Design

## Context

See proposal.md for why. What shapes the approach:

- An order is a message of three numbers. The second holds the squad and which order
  it is, sixteen to a squad, and the third the place it names. Seven orders are numbered
  1 to 7 in `ORDERS`, each with the level that unlocks it and the range of its place.
- `do as I was told` becomes a call of `obey()`, which holds where `in_place()` says so
  and otherwise takes the step its order asks for. A line on a row is walked by
  `to_line()`: straight at the row, and aside where that square is closed.
- Cards become C for a formation. A `Field` says which squads stand in it, which is
  this program's, and who asks how a squad is. It is made from every type's cards, so
  what one type's cards are can change the C another type's become.
- A card is priced by the most its C can cost, and a type's cards have to fit its
  compute. Every shipped solution is proven within a target of ticks. So a change to
  `obey()` reaches every soldier of every army, and can cost it ticks.
- The card editor draws an order by the icon named for it, and asks for a place by the
  range the order gives. The orders a fight shows are read back through the same table.

## Goals / Non-Goals

**Goals:**

- The order, heard, carried out, reported on and read back as the other seven are.
- No army that orders no column changes by a tick or a point.

**Non-Goals:**

- Harder levels. An attacker can use the order as well as a defender.
- Lines other than a row or a column.

## Decisions

### It is the eighth order, and names one number

`column`, number 8, read as `form a line on column N`, with a place from 1 to 8. A
column is counted from the left for either seat, as the column of `go to` is. Sixteen
order numbers are kept for each squad, so eight is free.

### Where it leads is the row's rule, turned

A unit steps along its own row straight at the column. Where that square is closed it
steps aside, up or down the board, half of a squad trying one way first and half the
other, as on a row. It is in place when it stands on the column, and holds there.

| Way | Why or why not |
|---|---|
| On the column (chosen) | It is a line. `has formed up` means what it means for a row |
| Within a step of it, as `go to` | A squad of eight would be in place while still a clump |
| Spread evenly along it | A unit cannot know how many of its squad are left |

A unit that starts on the column is already in place. A squad with more units than its
half has rows for spreads up the column, into the other half, which is what stepping
aside does on a row too.

### An army that orders no column becomes the C it became

`Field` gains whether any card of the formation orders a column. `obey()` and
`in_place()` are written with the column's case, and `to_column()` is written at all,
only where one does. Everywhere else every program is, to the letter, what it was.

| Way | Why or why not |
|---|---|
| By the formation (chosen) | No type's price moves, no solution's ticks move, and a test can hold the C to what it was |
| Always in `obey()` | Every soldier of every army pays for a case it never meets. A type that only just fits its compute might not, and every target of ticks is proven again |
| A second card, `do as I was told, columns too` | A soldier with the wrong one of two obeying cards fails silently |

A headquarters that is given a column order makes its soldiers' C a little longer.
That is already so of a question about a squad, which adds to what each soldier
reports. Where a type no longer fits, the workshop says so, as it does now.

### Command 6 brings it, and its solution stays

The order is unlocked where `go to` a square is, by the sixth level. The level's
solution uses `go to`, which is enough for a level to need its cards. Its lesson gains
one sentence naming the second way.

### Its icon is the row's, turned

`art/rules/order_column.svg` and the sprite `order_column`: the row's icon stood on end,
so the two differ by shape and not by colour.

## Risks / Trade-offs

- [A plain plan that goes round gets easier to write] → It was already written with
  `go to`. `check-no-one-plan-wins` can carry "a line on column 1, then the flag" on its
  list, and `harden-the-top-levels` is held to it.
- [Two versions of `obey()` drift apart] → One text with the column's lines marked, and
  a test that every other order is carried out the same under both.
- [A soldier's price changes when its headquarters is edited] → Shown where the price is
  shown, and no different from adding a question.
