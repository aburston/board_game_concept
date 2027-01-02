## Why

The up and down arrows that move a card stand at its left, squeezed between the drag handle and the first icon. They look jammed in, and on a phone held in the right hand they are the far side of the screen from the thumb that is to press them.

## What Changes

- The two arrows stand at the right-hand end of every card that has them, in the same place on each card whatever else is on it.
- What a card costs and the word of a warning stand just to their left.
- The drag handle stays at the left.
- What the arrows do, their size, when they are greyed out, dragging and the keyboard are all as they were.

## Capabilities

### New Capabilities

### Modified Capabilities

- `web-interface`: the arrows that move a card are at its right-hand end.

## Impact

- `http/static/rules.js` (`renderCard`) and `http/static/style.css`.
- The browser walk `campaign_order`.
- Nothing in the rules, the record or the server.
