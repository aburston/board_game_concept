# Design

## Context

See `proposal.md` for why. What shapes the approach:

- `http/static/` has no build step and no dependencies, and a test holds its
  list of files to exactly what is there.
- `marksFrom` in `play.js` already gathers a turn's events by square, with who
  fell on each, from the events the server gave this viewer. Both kinds of
  replay use it.
- A `flag_fallen` event has no square, so it is in no mark.
- One turn of the stock game holds 16 attacks and 8 collisions.
- `render()` replaces the whole of `<main>`, so a slider in it would be
  destroyed under the hand moving it. The page's header is hidden on a level,
  which has a heading of its own, and on a phone that heading drops all but the
  way to the map, the level and its stars.
- Browsers start no sound until the page has been pressed.

## Goals / Non-Goals

**Goals:**

- One place that makes sound, which nothing else has to ask whether it may.
- Room for music beside the effects without rebuilding the way out.

**Non-Goals:**

- Being exact to any one console's chip.

## Decisions

### Synthesised, not recorded

`sound.js` makes every sound with Web Audio: pulse waves of an eighth, a
quarter and a half, a stepped triangle, and noise from a short repeating
sequence, each with a stepped pitch and loudness. A sound is a row of data, as
a sprite is in `sprites.js`: a voice, its notes and their lengths.

| sound | voice | shape |
| --- | --- | --- |
| press | pulse, an eighth | one short high blip |
| choose | pulse, a quarter | two notes, rising |
| pick up, put down | triangle | a quick slide up, or down |
| refused | pulse, a half | two low notes, the same |
| strike | noise and pulse | a snap, 60 ms |
| explosion | noise and triangle | falling, 400 ms |
| flag falling | pulse and noise | four falling notes over an explosion |
| won, lost, drawn, stalemate | two pulses and triangle | under two seconds |

All pitches are of one key, A minor, which `soundtrack` will share.

*Instead of* sound files: they would need making, licensing and serving, and
could not be bent to a beat.

### The way out

```
 effects ──▶ effects volume ─┐
                             ├─▶ master (off / on) ─▶ limiter ─▶ out
 (music) ──▶ (soundtrack)   ─┘
```

The limiter is what keeps a crowded turn from distorting. A volume is squared
before it is used, so that the middle of the slider sounds like the middle. It
begins at half.

### Asked for at a time

`play(name, at)` takes a moment in the page's time, the same as `beat.js` uses,
and turns it into the audio's. A turn's sounds are asked for when it is drawn,
at the moment its units arrive, so that they are placed by the audio's own
clock and not by a timer. With reduced motion that moment is at once.

### One turn, at most four sounds

A function of the marks and events answers the sounds of a turn: the flag if
one fell, then a square with a fallen unit each, then a strike each, cut at
four. Several of a kind are set apart by 15 ms and a small difference in pitch
taken from their squares, not by chance, so that a turn always sounds the same.
It is a plain function, tested without a browser.

It is called by whatever shows the next turn, `showTurn` and the showing in
`level.js`, and never by a render, so a redraw cannot repeat it.

### Presses are heard in one place

One listener on the document hears `click` on any button or link, which a key
raises as well, and `change` on a list or a tick box. A control that means
something else says so with `data-sound`; `none` makes it silent, as on the
play buttons, where the fighting is what is to be heard. The board's keys, and
its picking up and putting down, raise no click and ask for their own.

Only what a person did is heard as a refusal: a message about the connection
is not.

### The control outlives a render

The speaker button is in the page's header and in a level's heading, where it
stays on a phone. What it opens is a small panel in `index.html`, outside
`<main>`, laid over the page beneath the button. So a render never touches a
slider being dragged, and opening it takes no room. `Escape`, a press
elsewhere, or the button closes it, and the keyboard returns to the button.
`sound-control.js` holds both, and the key.

The settings are one entry in `localStorage`, read and written with the same
care for a browser that refuses it as `level.js` takes with its own.

### Starting

The audio is made at the first press, not before. What is asked for while it is
not running is dropped, never queued. When the page is hidden it is suspended.

### How it is tested

A walk puts a stand-in for Web Audio in the page before it loads, which writes
down what was begun and when. What is heard is checked by name and time; how it
sounds is for a person, with a page in `tests/browser/` that plays each one.

## Risks / Trade-offs

- [Sound on from the first press is unwelcome somewhere quiet] → It begins at
  half, `M` ends it at once, and the browser remembers.
- [A press heard hundreds of times in the workshop grates] → It is the shortest
  and quietest of them; to be judged by ear.
- [Wireless headphones play a fifth of a second late] → The delay a browser
  reports is allowed for, up to the time there is before units arrive; what it
  does not report cannot be.
- [A phone's silent switch, or a browser that suspends audio by itself] → Sound
  is resumed at the next press; nothing else waits for it.
- [Three stars and a speaker on a heading 360 wide] → The heading is measured in
  the walk that finds scrolling.

## Migration Plan

Nothing is stored on the server and nothing served changes. Undoing it is
undoing the commit; the entry left in a browser is harmless.
