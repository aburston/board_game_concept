# Design

## Context

See proposal.md for why. A card in the list and the head of an open card are both drawn
by `renderCard` in `rules.js`. `handOf().moveTo` already moves a card, keeps the change,
and puts the keyboard on the card where it now is, which brings its page into sight. The
icons `up`, `down` and `confirm` are already drawn. `renderOver` in `workshop.js` already
takes other words for the button that puts something away, and gives it the tick.

What limits it is room: at 360 wide a card may hold a handle, two icons, a squad, a
number, **PUSH**, its ticks and a warning, and nothing may scroll or be cut off.

## Goals / Non-Goals

**Goals:** arrows on every card with no card made taller, so that no list takes more pages.

**Non-Goals:** moving a card by more than one place at a press; another way to drag.

## Decisions

**The arrows are one above the other, just after the handle.** What changes the order then
stands together, in the same place on every card, and the right end is left to the ticks
and warnings. Tried in a throwaway copy at 360 by 640, with sixteen of the widest cards
and their costs shown: a column 1.6rem wide leaves at least 9 pixels spare, and cards are
as high as they were (47 or 54). Side by side they would need about 25 pixels more, which
the widest cards have not got. At the right end they would sit where the ticks and
warnings go.

The widths above are in Inter. In a wider typeface, DejaVu Sans, the fullest cards were 2
to 15 pixels too wide, so the handle is narrower than it was, 1.3rem for 1.7rem, and what is
on a card stands closer together in a window less than 600 wide.

**The handle stays.** It is the only way to take a card many places, or to another page,
in one go with a pointer. Taking it out would gain room, but was not asked for.

**Greyed out with `aria-disabled`, not `disabled`.** As the `-` and `+` buttons do. A press
on the greyed arrow is then still a press on a button, which the card knows not to open
for, and a reader is still told that the arrow is there and cannot be used. The style for
it exists.

**The arrows are not stops for Tab.** The other buttons on a card are not either: a card is
one stop, and `Alt` with `↑` or `↓` moves it. Two more stops on each of sixteen cards
would put 32 presses between the list and what follows it.

**A new kind of bare button, `move`.** `app.js` refuses a button without words unless its
kind is listed, and the walks hold the same list. `step` is for a pair that makes something
smaller or larger, which this is not.

**DONE only on an open card.** That is the screen asked about, and where a change has been
made. What is only read has nothing to be done with. The name the button gives itself for
the keyboard, `close`, stays, so that what goes to it needs no change, and `Esc` works as
it did.

## Risks / Trade-offs

- [An arrow is 25 by 22 pixels, small for a finger] → It is as large as fits without a
  taller card; a press that misses it lands on the handle or the card and moves nothing;
  **UP** and **DOWN** on the open card are larger.
- [After a press the card has moved from under the pointer, so a second press in the same
  place moves another card] → The moved card is given the focus, so its sentence is
  the one shown beneath the list; to take a card far, the handle is quicker.
- [A card with more on it than any there is now would not fit] → `campaign_fits` measures
  every card at each size and fails if so.
