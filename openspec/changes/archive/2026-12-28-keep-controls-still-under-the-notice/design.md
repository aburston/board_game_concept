# Design

## Context

`pages.js` divides rows into pages by what fits, from the first row on. Less room meant
other divisions everywhere, and the page with the row in sight could begin elsewhere.

## Goals / Non-Goals

**Goals:** what a player is about to press is where it was when the notice comes.

**Non-Goals:** keeping room for a notice that is not there, which a phone has not got.

## Decisions

**A page is held by its first row, while there is less room than there was.** The rows
before it are divided by themselves, so a page before it may hold less than would fit.
More room, or another width, divides them all from the first again.

**The notice stands between the rows and the foot, not under the foot.** So the button
that turns the pages stays, and the notice takes only from the end of the rows.

## Risks / Trade-offs

- [A control at the end of a full page is where the notice comes] → It goes over to the
  next page. Laid over it instead, the notice would hide it with no page to find it on.
