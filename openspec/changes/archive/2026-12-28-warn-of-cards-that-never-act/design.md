# Design

## Context

A rule list is an ordered list of `if`s, and `domain/rule_program.py` knows of each
entry whether it settles the turn. A move, and `do as I was told`, settle it only
when they can be carried out. An `order` does not settle it, but the first to a squad
in a turn is the only one sent.

The workshop already has two things like this. The price of a type's rules is worked
out by the server for the formation of the level, with the army and on
`POST /campaign/rules/check`, and drawn when it comes. The word **gone** on a card
whose squad has nobody on the board is worked out in the page, from the army and the
formation it holds.

The three mistakes were fought on level 6 with four Lances: each lines up on row 8 by
turn 6 and never moves again. In the right order the same army wins on turn 11.

## Goals / Non-Goals

**Goals:**

- Say what is certain, at the card it is about, with what would mend it.
- Never warn of a list that works.

**Non-Goals:**

- Working out whether a plan is a good one, or whether a unit will ever get there.
- Comparing conditions that differ: "energy below 3" under "energy below 5, sleep" can
  never act either, and is not warned of.
- Mending the cards for the player, or stopping a fight.
- The Stock lists and the cards of Basics, which are the game's own and have none.

## Decisions

**The server decides, the page says.** The check goes beside the price, in the domain,
and comes with it: a list `warnings`, each with the number of the rule, its kind -
`never`, `late`, `unheard` or `ignored` - and the number of the rule above, if one is in
its way. The page has the words, and the squad from the card. In the page it would be a second copy of which entries
settle a turn, which the page does not know now, and which only a test in a browser
could hold to the engine.

The cost is that a warning comes when the server has answered, as a price does, rather
than at once. Until then a card that was moved keeps no warning of its old place: what
was said is dropped with the change, so nothing false is on the screen.

**`always` and the very same condition, and nothing cleverer.** These two can be shown
to be so whatever the turn: a condition has one answer in a turn. Anything about ranges
of numbers needs a rule for every kind of condition, and one mistake in it would be a
false warning, which is worse than none.

**A report under *do as I was told* is its own kind.** It can act - on a turn when the
unit has no order, or no way on - so "never" would be untrue. But a unit in its place
holds there, at that card, so the one thing the report is for, that the squad is in
place, is never sent. It is said to come too late, and counts as no report for whoever
asks whether the squad has formed up. For *has fewer than N left* it does count: a unit
still on its way may be counted by it, so to call that question never so would be
untrue.

**An order is ignored only where nothing goes by it.** A squad with no *do as I was
told* may still use an order as a sign, with *I have no orders* or *I have heard no
order*, so either counts as going by it.

**Asked of a squad, not of a type.** A squad is every version of a type in the
formation, so one version that reports is enough for no warning: its reports are heard.
A type with no compute runs no cards, and does not report.

**One warning to a card.** A squad with nobody on the board is said to be gone and no
more, as that is the thing to mend first; then `never`, `late`, `unheard` and `ignored`, in that order. More
than one would not fit on a card at 360 wide.

**Why is said beneath an open card, in room always kept for it.** A warning comes with
the price, a moment after an edit. Among the card's controls it would move whatever
was about to be pressed; it stands beside the button that turns the page instead, and
nothing moves. The word stands there with it, as an open card has the less room.

**The words.** At the end of the card's face, beneath its ticks where those are shown:
**never**, **too late**, **unheard** and **ignored**. Opened:

| Kind | Sentence |
|---|---|
| never, the turn is over | Card 2 always ends the turn first, so this is never reached. Move this above card 2. |
| never, already ordered | Card 1 always orders the Lance squad first, so this order is never given. Move this above card 1. |
| late | A unit in its place stops at card 1, so headquarters never hears that it is there. Move this above card 1. |
| unheard | No Lance reports, so this is never so. Give the Lance "always, report to headquarters" as its first card. |
| ignored | No Lance does as it was told, so nobody carries this out. Give the Lance "always, do as I was told". |

Where the card above has the same condition rather than `always`, "always" is left out.

## Risks / Trade-offs

- [A warning on a list that works] → Only the two cases that hold whatever the turn; a
  test that no list the game ships has one; and a test that fights lists with and
  without each card warned of as `never`, and finds the fights the same turn for turn.
- [A card's face has little room on a phone] → The word shares its place with the ticks,
  and is measured by the walks at 360 by 640, with the longest card there is.
- [A player means to leave a card for later at the bottom] → It is a word on a card and
  stops nothing.
- [The headquarters' warning is mended in another type] → The sentence names the squad
  and the card to give it.
