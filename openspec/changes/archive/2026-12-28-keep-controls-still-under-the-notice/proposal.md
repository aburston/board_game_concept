# Proposal

## Why

The first edit of a type that other levels use gives this level a version of its own,
and a notice says so once the server has answered. It took its room from the workshop,
whose rows were then divided into pages afresh: on a phone **+ CARD** dropped by about
a hundred pixels, so a tap on its way there met nothing. A walk on a slow machine failed
at that place, on `master`.

## What Changes

- The notice comes over the workshop's foot, and neither the foot nor the page's top
  row moves. Only what stood where the notice comes goes over to the next page.
- A page whose room grows less goes on beginning with the row it began with. When the
  room is back, the pages are divided from the first row again.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `web-interface`: a version's notice moves nothing that it does not stand on, and a
  page keeps its first row when its room grows less

## Impact

- `pages.js`, `workshop.js` and a rule of `style.css`. Nothing of the server.
