# Design

## Context

See `proposal.md` for why. What shapes the approach:

- The page is one `render()` that replaces the whole of `<main>`, board and
  all. `board.js` gives each unit a `data-key` so that it might keep its
  element, and nothing reads it. A CSS transition does not run on an element
  that is new.
- Two things show turns to a timer in `turns.js`: `play`, for a replay, waits
  for a turn and then sets a timer; `showThrough`, for a fight's first showing,
  reads four turns ahead and sets a timer after each is shown.
- Measured on a local server, in milliseconds between turns:

| playback | meant | measured |
| --- | --- | --- |
| a fight's first showing | 500 | 500 to 512 |
| a replay at 1 | 1000 | 1029 to 1051 |
| a replay at 2 | 500 | 526 to 588 |
| a replay at 4 | 250 | 268 to 327 |

- Nothing on a campaign screen is drawn while something is held down
  (`app.js`), so a turn may be drawn late through no fault of the clock.

## Goals / Non-Goals

**Goals:**

- One clock for both kinds of playback, which a soundtrack can later lead
  without either of them being changed.
- A slide that belongs to the turn, not to the element.

**Non-Goals:**

- Keeping elements across a render, for units or anything else.
- A frame loop.

## Decisions

### The slide is played on new elements

After a board is drawn, each unit whose square differs from its square on the
turn before is given an animation, through the Web Animations API, from its old
transform to its new. `board.js` remembers one thing: the slide under way, as
the record and turn it leads to, where each unit began, and when it started. A
redraw of the same turn starts the same animations with their time already run
to where it should be, which is what lets a slide outlive a render.

The caller says which record a board is of, so that turn 5 of one fight is
never slid to from turn 4 of another. The CSS transition is removed; a dragged
unit no longer needs an exception from it.

*Instead of* keeping each unit's element and moving it: `render()` replaces
everything, and an exception for the board would have to survive screens, sides
and panes changing around it.

### Half a beat to arrive

A slide takes 250 ms, or half the turn if that is less: 125 ms at four turns a
second. It gathers speed towards its end, so that it reads as an arrival. The
present 320 ms is longer than a whole turn at the fastest speed.

This puts a unit's leaving on the beat and its arriving, with the mark of what
it met, on the offbeat. The marks are held back by the same length and are in
the document from the start, so that a reader's description of a square does
not wait.

The sprite's second frame still changes with the turn, as it leaves.

### Beats are counted, not timed one from another

A new module, `beat.js`, holds the tempo as its one constant, and a grid: an
origin and a length. It answers when the next beat, or part of one, falls after
a given time, and calls back at it. Every deadline is reckoned from the origin,
so that lateness is never carried forward.

Its time is the page's, `performance.now()`. The grid's origin is the moment
playback begins when nothing else is keeping time, so a fight still starts at
once. The module lets something else set the grid; only `soundtrack` will.

A turn shown up to 50 ms late, through a slow draw, is on time: the next is
still reckoned from the beat. Later than that and it waits for the next beat,
or half beat at four turns a second.

`BEAT` in `level.js` and the period in `play` both become beats a turn.

### One reader-ahead

What `showThrough` does to read ahead is taken out and used by `play` as well,
two turns ahead at the slower speeds and four at the fastest. What was read is
kept by turn, by whose knowledge is shown, and by reader, and dropped when any
of them changes, when playing stops, and once shown. `showTurn` keeps its
numbering of requests, so that a late answer still cannot replace a newer one.

### Hidden pages

`visibilitychange` holds playback and lets it go. On return the grid is begun
again if nothing else keeps it. A browser slows a hidden page's timers to about
one a second, so without this a fight would crawl on unseen.

## Risks / Trade-offs

- [A unit destroyed this turn vanishes as the turn begins, a quarter of a second
  before the mark that says it fell] → Accepted here: the record gives where it
  fell only by the event. To be judged once it can be seen and heard.
- [Up to sixty-four units animated at once on a phone] → Only transforms are
  animated, which the browser can do away from the page's own work; measured in
  the walk with the stock army.
- [Walks that read a unit's position mid-slide] → They wait for the turn's
  animations to finish, by one shared helper.
- [Skipping, or pausing, on the way] → The slide under way is let finish on a
  pause and dropped on a skip.

## Migration Plan

Nothing is stored and nothing served changes. Undoing it is undoing the commit.
