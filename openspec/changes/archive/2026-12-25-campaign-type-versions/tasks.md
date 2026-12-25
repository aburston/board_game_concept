# Tasks

## 1. Versions in the service

- [x] 1.1 Give a type `family`, `version` and `made_from`, name versions in Roman numerals, and place them after their family; verify by tests of a second and third version, a version of a version, a name already taken, and a name of 24 characters
- [x] 1.2 Work out which steps use an entry, from kept formations and swaps; verify by tests of a won step, an arranged one, a proposed one and one with a swap
- [x] 1.3 Make a version when `change_type` is given a step and design decision 2 calls for one, repointing an arranged formation; verify by tests that units, squares, numbers and flag are as they were, that a second edit makes no version, and that a refused or empty edit changes nothing
- [x] 1.4 Change name, symbol and sprite for every version, making none; verify by tests of each, on a type held in two versions
- [x] 1.5 Add the test this change is for: win step 2, edit each of its types on step 3 in every statistic and its rules, fight step 2 again; verify every turn is as the win's was, on both backends

## 2. Proposals, room and removal

- [x] 2.1 Keep swaps and apply them in a proposal, and choose what fills it as in design decision 4; verify by tests of a dearer version on a step not arranged, the step after it, a version made on an earlier step, and putting a formation back to what is proposed
- [x] 2.2 Count families towards room and entries towards a step's types; verify by tests of a full army given a version, and of a formation holding two versions at its limit
- [x] 2.3 Remove a type on one step, keeping it for the others, and from every step where none is named; verify by tests of the room freed, the other formation still fought, the flag carrier removed, and the last step to use it
- [x] 2.4 Put a version everywhere; verify by tests of every step that used either, of an original edited since, of a type that is no version, and that kept fights replay unchanged
- [x] 2.5 Read a campaign kept before this change, and open one saved by this change with the version before it; verify the first behaves as one version of everything, and record what the second needs

## 3. Over HTTP

- [x] 3.1 Take a step in `PUT` and `DELETE /campaign/army/<name>`, refuse one that is not open, add the `everywhere` route and the new fields; verify by route tests, and that requests without a step pass the existing tests unchanged
- [x] 3.2 Apply the step's own version to a name it no longer uses, as in design decision 7; verify by a test that sends the same edit twice under the old name and finds one version
- [x] 3.3 Document both in the table of routes in `README.md`; verify each by following it

## 4. The workshop

- [x] 4.1 Send the level with every edit and removal, and look up a queued change's type when it is sent; verify by a browser test of three quick presses against a slow server making one version with all three
- [x] 4.2 Show the notice with its choice, told to a reader and taking the keyboard from nothing; verify by browser tests of putting it away, ignoring it through a fight, leaving the level, and reaching it from the keyboard
- [x] 4.3 Change a type everywhere from the notice, and keep to that until the level is left; verify by a browser test that edits again afterwards and then looks at the other level
- [x] 4.4 Offer only the versions a level uses, with numerals, and list the others under the type's name to be brought in; verify by a browser test with three versions, and that nothing scrolls at 1280 by 800 or 360 by 640
- [x] 4.5 Say on removal which levels keep the type; verify by a browser test of a type one level uses and of one three use
- [x] 4.6 Describe versions in the campaign part of `README.md`, and the walks in `SPEC_COVERAGE.md`; verify the README by following it

## 5. The whole change

- [x] 5.1 Play the eight levels through the interface, redesigning a type on each, then fight all eight again without changing them; verify each goes as its latest win went
- [x] 5.2 Run both backends' full suites and flake8; verify nothing fails that did not before, and report anything that does
- [x] 5.3 Run `openspec validate campaign-type-versions --strict`; verify it passes

## Workflow follow-up

- Show the finished notice and workshop for approval.
- Archive the change and sync its specs once approved, before `campaign-chapters` is begun.
