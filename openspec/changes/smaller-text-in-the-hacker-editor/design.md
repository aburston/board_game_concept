# Design

## Context

The editor is a `textarea` over a hidden copy of itself, which has a row to each line
and carries the line's number and cost. Both take their font from `.code-sheet`, and
the room for the costs is in `ch`, so one font size moves all of it together. The size
is `0.9rem`, 14.4 px, on every screen.

The same component draws the armoury's editor. The volumes of sound are already kept by
the browser, in `localStorage`, with a fallback for one that keeps nothing.

The figures in the proposal were measured in the page as it is, with only the font size
and line height changed, using the 22-line program the chapter's solutions share.

## Goals / Non-Goals

**Goals:**

- As much of a program in view as can still be read.
- Nothing different for a player who does not ask for it.

**Non-Goals:**

- The armoury's editor, the listing of a studied fight, the cards' C and machine code.
- Lines that do not wrap, or that scroll sideways.
- Any other text of the game.

## Decisions

**Four sizes, from today's 14.4 px down to 8.** 8 px is the floor because an Android
WebView, which the app is drawn in, will not by default draw text any smaller; a 7 px
size would look the same there as 8. It is also about where the letters of C stop being
told apart. No larger size is offered, as what was asked for is more in view.

**The lines are set closer as they get smaller**: 1.45, 1.35, 1.3 and 1.2 times the
text's height. At 8 px this gives three more lines on a phone than 1.45 would have.

**Two buttons, beside Edit.** The row under the editor is full on a phone, with the
verdict, Costs and Machine code. The row with the type's name has room. Two buttons
rather than one that goes round, so that going back is one press. They are drawn as a
small and a large letter, the height of the buttons beside them, whatever the text's
size. In Settings the choice would be two screens away from what it changes.

**The page is not drawn again.** Pressing a button changes a property on the editor
that is there. The caret, the undo of the textarea and what is not yet kept are left
alone. Pressed with
a pointer, the keyboard stays in the program, so a phone's stays up. Reached with
`Tab`, the editor has been left, and is drawn again as it is on any leaving. The line at the top is found before the change and scrolled to after it, as
every line above it has another height.

**The browser remembers it, not the save.** What can be read depends on the screen, so
a phone and a computer each keep their own.

## Risks / Trade-offs

- [8 px is too small for some] → It is chosen, a press at a time, and today's size is
  what everyone begins with.
- [Pressing where the caret should go is harder in small text] → One press makes it
  larger again; the line stays in view.
- [A phone whose own settings force a larger least size] → The text stops getting
  smaller there. The lines and their costs still agree, as both take the same size.
- [An iPhone zooms in when text under 16 px is written in] → It does so today at 14.4
  px. Nothing here changes that.
- [The name's row is full with a long name] → The name is cut short with an ellipsis
  before a button is; measured at 360 by 640 with the longest name there may be.
