## Context

`renderCard` (`rules.js`) puts the handle and then the arrows first on a card. The change that added them (`2027-01-01-done-and-card-arrows`) chose the left so that whatever changes the order stood together, and because the right end held the ticks and the warnings. The ticks and the warning are in `.card-end`, which `margin-left: auto` pushes to the right, and a card may have neither.

## Goals / Non-Goals

**Goals:** the arrows at the right edge, in line down the list, with no card taller or wider than it is.

**Non-Goals:** larger arrows; moving the handle; a setting for the left hand; the **UP** and **DOWN** of an open card.

## Decisions

**The arrows are added last, after `.card-end`.** They take `margin-left: auto` themselves only where a card has no `.card-end`, or the two would share the spare room between them and the arrows would not be in line. Moving them in the page and not by `order` in the style keeps what a reader meets in the order that is seen.

**No room is needed for it.** The same things stand on the card with the same gaps, in another order. It was tried in the running page, at 360 by 640 and 1280 by 800, over all sixteen of the widest cards with costs and warnings shown: every card was as high as before (48 or 55 pixels), none held more than it had room for, nothing overlapped, and the arrows ended 5 to 8 pixels from the edge.

**The handle stays at the left.** At the right it would be beside the arrows, where a thumb that missed one would pick the card up. A drag is a longer, more deliberate thing than a press.

## Risks / Trade-offs

- [In the left hand the arrows are now the far side] → Accepted. **UP** and **DOWN** on the open card and dragging by the handle, which is at the left, are still there.
- [The cost is no longer at the very edge] → It is still in line, as the arrows are as wide on every card.
