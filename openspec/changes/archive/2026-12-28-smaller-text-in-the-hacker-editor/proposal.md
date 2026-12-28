# Proposal

## Why

The text of a program in Hacker is one size, and on a phone it is a large one: 11
lines of 26 characters are in view, and most lines of C are longer than that, so they
wrap and take two or three. A program of 23 lines takes nearly four screens to read.
The player cannot see enough of what they are writing at once.

## What Changes

- Two buttons on a type of Hacker, **A−** and **A+**, make the text of the editor
  smaller and larger.
- There are four sizes. The largest is today's, and is what everyone begins with, so
  nothing changes for a player who does not press them. The smallest is very small:

  | Size | Phone, 360 by 640 | Computer, 1280 by 720 |
  |---|---|---|
  | 14.4 px (today) | 11 lines of 26 | 20 lines of 52 |
  | 12 px | 15 lines of 33 | 26 lines of 64 |
  | 10 px | 18 lines of 42 | 32 lines of 78 |
  | 8 px | 25 lines of 55 | 44 lines of 100 |

- The line numbers, the costs beside each line and the mark on a refused line change
  size with the text.
- The size is remembered by the browser, for every program and level of Hacker.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-hacker`: the size of the editor's text can be chosen, and is remembered

## Impact

- `program-editor.js` holds the sizes and what the browser has kept; `workshop.js`
  draws the two buttons; `style.css` takes the size from a property.
- `README.md` mentions the buttons where it describes the code.
- Nothing is sent to the server or kept in a save. The editor of the armoury, the
  listings and every other screen are as they were.
