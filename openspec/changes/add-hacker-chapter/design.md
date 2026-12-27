# Design

## Context

See proposal.md for the motivation. What matters to the approach:

- Workshop already turns cards into C (`rule_program.generate`) and hands the
  fight ordinary C. From there on nothing knows there were cards.
- The armoury already has an editor. It asks `POST /_/program/check` for each
  line's ticks, the total, the machine code or the refusal.
- Workshop shares one army between steps, and gives a step its own *version* of a
  type when an edit would change another step.
- `Challenge.key` names a level in a save. `basics-` keys are already told apart
  from the army's own.

Measured on this code, with each step's shipped solution:

| Step | Ticks with cards | Workshop's target |
|---|---|---|
| 1 | 579 | 700 |
| 2 | 989 | 1100 |
| 3 | 2490 | 2800 |
| 4 | 2202 | 2500 |
| 5 | 2454 | 2800 |
| 6 | 6460 | 7200 |
| 7 | 8744 | 9100 |
| 8 | 12642 | 14000 |

`int main(void) { move(NORTH); }` wins step 1 on turn 10, as the cards do, for 18
ticks. Steps 6 and 7 were measured with the guard fix of
`fix-guard-striking-its-own`, which this change should follow.

## Goals / Non-Goals

**Goals:**

- Add the chapter without changing the compiler, the machine or how a fight is
  resolved.
- One editor, used by the armoury and by Hacker.

**Non-Goals:**

- A second language, or a place for one in what is stored.
- Versions of types in Hacker.
- New opponents.

## Decisions

### A chapter, not a switch on a type

An "open as C" button on a Workshop type would be less work. But C cannot be
turned back into cards, it would step round the cards a step unlocks, and it
would earn Workshop's tick star at once. A separate kind of save would keep them
apart too, at the cost of a second set of everything a save lists.

### Open from the start, then one level at a time

Someone who came to write C should not have to win sixteen levels of cards first.
Later levels still open in order, as they build on each other. A new player is
still sent to Basics; Hacker is found on the map.

### Each level keeps its own types

A level holds a whole copy of its types instead of sharing an army. That gives
"an old win can be repeated" with no versions, numerals or `swaps`, which exist in
Workshop because its army is shared. The cost is that an improvement is not
carried back to earlier levels. Copying forward covers the common direction.

### Kept in a section of its own

A save gains `hacker: {key: {types, formation}}`, with keys `hacker-1` to
`hacker-8`. Counts, bests and kept fights stay in `steps` under the same keys, as
Basics' do. A save without the section has simply not begun the chapter, so there
is nothing to migrate. Formations are not put in `formations`, whose entries are
taken to be of the army's types.

### Levels name their step

A level file gives its number, name, ask, hint, tick target and solution, and the
step it repeats. Opponent, budget, types, and the targets for points and turns are
read from the step, so the two cannot drift apart.

### Tick targets come from hand-written solutions

A solution is written for each level before its target is set. The target is about
a tenth above what the solution thinks, as Workshop's are, and under half of the
step's target, so that generated C does not earn the star. If a solution cannot get
under half, the solution is improved or the figure in the spec is brought back to
be agreed, not quietly changed.

### Drafts are kept, and checked when fought

Text is stored as typed, through the same queue every change on a level goes
through, a moment after typing pauses. The compiler is asked separately. Storing
only what compiles would lose work whenever a player left mid-line. The fight
compiles what it fields and refuses in the compiler's words.

The compiler already refuses more than 4,096 lines. A program of
65,000 characters took a quarter of a second to compile here, so the cap on
length bounds both the size of a save and what one check costs the server.

### The editor is lifted out of the armoury

The editor, listing and cost table become one module that is told where text is
read from, where it is sent and how large it may be. The armoury keeps its "Set
program" button; Hacker keeps text as it is typed. A plain `textarea` with the
costs in a column beside it is kept, rather than a code-editor library: the page
has no build step or outside scripts, and phones handle a plain one best.

Long lines wrap, as they do where C is read today. Each cost must then stand
beside the first row of its line, so the column is laid out from the same text at
the same width.

### Watching a fight back

The replay of a multiplayer game already marks the lines a unit ran. A kept Hacker
fight uses that view, reading the C from the kept fight.

## Risks / Trade-offs

- [Eight solutions written by hand are most of the work] → They start from the C
  the shipped cards became, which already wins, and are cut down from there.
- [Typing C on a phone is awkward] → Everything works by touch, and bringing in a
  Workshop type gives something to edit rather than an empty page.
- [A redraw could move the caret or close a phone's keyboard] → The text field is
  left in place while it has the focus; a browser test types while checks arrive.
- [A new player opens Hacker first and is lost] → They are sent to Basics, the
  first level's program runs as it is, and the map says the chapter is played in C.
- [An older server reading a newer save] → It does not look at the new section or
  keys. Going back loses nothing, and they are there again on upgrade.
