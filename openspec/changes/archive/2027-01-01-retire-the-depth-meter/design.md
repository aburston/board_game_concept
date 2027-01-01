# Design

## Context

The depth meter lives in `matches/depth.py`, with a bench of five armies, two kept
readings, three write-ups, 151 tests and a specification of eighteen requirements. It
also added one thing to the game's code: the fight it asks of the game, 180 lines in
`service/campaign.py`.

It was built on the 8 by 8 game. The game's default branch has since moved to a board of
16 by 16 with sight of the squares around a unit, and merged with that the meter fails 13
of its tests. The exploration it served is closed: three rules were read and none was
adopted. What is wanted of the close is that everything is on record and that the game's
code is left as it was.

## Goals / Non-Goals

**Goals**

- Nothing of the meter is lost. Every file is kept as it was built, with its history.
- The game's code and documents carry nothing of an exploration that adopted nothing.
- A merge with the default branch adds records and changes nothing else.
- Whoever takes the meter up again can run it as it stood, and can see what it needs to
  read the larger board.

**Non-Goals**

- Bringing the meter up to the 16 by 16 game, or taking any reading of that game.
- Changing any rule, level, card or screen.
- Rewriting the records of the changes that built and used the meter.

## Decisions

### The meter is archived, not brought up to the new board

The failures are not wording. The meter's fights end differently from the campaign's, its
bench has lost the property that makes it a bench, and both kept readings are of rules
that have changed. Mending that is a bench laid out again and every reading taken again,
for a question that is not being asked now.

*Considered:* leaving the meter in place and merging. That puts 13 failing tests on the
default branch. *Considered:* holding the meter to an 8 by 8 board of its own. It would
then measure a game nobody plays, with sight it was never read with.

### It is kept as built, at the paths it had

Everything sits under `as-built/` at the path it had in the tree, so a record that names
`matches/RESULTS-SIGHT.md` or `tests/test_depth_meter.py` is read by putting `as-built/`
in front. The files are moved, not copied, so their history follows them.

The copies are not made to run where they lie. The meter, its tests, the bench and the
kept readings find each other by their old paths, and changing those would make the
archive something other than what was built. Commit `8d9c76d` is the tree to run.

### The five edited files go back to what they were

The fight in `service/campaign.py` has one caller, the meter. Left behind it would be
code with no use and no test. The paragraphs in `README.md`, `MODULE_DESCRIPTION.md` and
`SPEC_COVERAGE.md` would describe files that are not there, and the lines in
`.gitignore` would guard a folder that is gone. Each is put back as the commit before
the meter has it, and the edits are kept as one patch, `as-built/what-it-changed.patch`,
for whoever needs them again.

### The capability is retired, not emptied

A specification with no requirements is not valid, and one with eighteen requirements and
no code behind it would be a promise nobody keeps. The delta removes all eighteen and the
change is marked `retire_capabilities`, so the specification leaves `openspec/specs` and
is kept with the rest under `as-built/`.

### Older records are pointed, not rewritten

Five archived changes name the meter's files. They say what was so when they were
written, and stay as they are, with one added line at the head of each proposal and of
each readings file saying where the files now are. One command is changed: the recipe in
`let-units-heal` read the kept readings from the working tree, and now reads them from
`as-built/`.

## Risks / Trade-offs

- **The meter cannot be run from the default branch** → The proposal names the commit
  that runs it and gives the commands.
- **The bench is no longer to hand for a quick fight** → It is five small files under
  `as-built/matches/bench/`, and they are for the 8 by 8 board in any case.
- **A later change to the game makes the patch stale** → It is written against the 8 by
  8 game and says so. It is a record of what the meter needed, not something kept
  applying.
- **The records name commits that a squashed merge would leave out of the default
  branch's history** → The branch is merged with a merge commit, so they stay in it.
