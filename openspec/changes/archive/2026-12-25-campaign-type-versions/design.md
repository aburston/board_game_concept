# Design

## Context

See `proposal.md` for why, and `specs/` for what is required. What shapes the
approach:

- A campaign is one document (`service/campaign.py`). Its `types` are a list,
  each known by its `name`; `formations`, by step key, hold units that name
  their type. `change_type` alters the one entry they all point at.
- A formation is kept only once it is arranged or fought. Until then
  `_proposal` works it out afresh from the step before, and ends by filling in
  units of `types[-1]`, the type most recently added.
- The page keeps every press at once, through one queue in `level.js`. A
  request waiting in it names the type it changes when it is queued.
- Type names may hold no space. A kept fight has its own copy of its types.

## Goals / Non-Goals

**Goals:**

- A formation nobody has touched fights as it last fought.
- No version is made that a player would not recognise as one.
- Documents kept before this change work unconverted.

**Non-Goals:**

- A history of a type. Versions exist because steps differ, not to be undone to.
- Telling a player that an edit to the very level they are on breaks their own
  earlier win of it. That win is still kept to be studied.

## Decisions

### 1. A version is an ordinary type with two more fields

A version is an entry of `types` with `family`, the name of the type it is a
version of, and `version`, a number from 2. An entry with neither is its own
family's first. `made_from` names the entry it was copied from. The name, and
so everything that points at it, is worked out once as `<family>-<numeral>`.

*Instead of*: a copy of the whole army kept with each step. It would protect
old steps as well, but nothing could be shared between steps, "everywhere"
would have no meaning, and what a player sees would have no name for the
difference.

*Instead of*: lists of versions nested in a type. Every reader of `types` and
every unit would need a second key.

### 2. The step decides, not the press

`change_type` is given the step the edit is made on. The rule is:

```
 the edit alters a statistic or the rules?  no -> change in place, all versions
        | yes
 another step uses this entry?              no -> change this entry
        | yes
 make a version, give it to this step, change that
```

After the first press this step alone uses the version, so every later press
takes the middle line. Nothing has to count presses or time them.

A step *uses* an entry when its kept formation holds a unit of it or when the
step has a swap to it (decision 3). A step merely proposed uses nothing, so
editing the newest type before it has ever been fielded makes no version.

*Instead of*: making a version only where another step has been *won*. A
formation carefully arranged and not yet won is work too.

### 3. A swap, for steps not yet arranged

Changing a step that is still proposed is the commonest case: open the next
level, press `+`. Its formation must go on being proposed, so that a dearer
unit means fewer of them and not a formation over budget. So the document gains
`swaps`: by step key, a map from one entry's name to the version that takes its
place there. `_proposal` applies it to what it copies from the step before.

An arranged formation has its units repointed instead and needs no swap. When a
proposal becomes arranged its units already name the version; the swap is kept,
so that putting the formation back to what is proposed keeps the player's edit.

*Instead of*: arranging the formation when the version is made. The proposal
would stop following the budget at the moment it is most needed.

### 4. What the fill uses

`_proposal` fills with the type most recently added. New versions are put in
`types` straight after the last of their family, never at the end, so `types[-1]`
still leads to the newest family. The entry used is the step's swap if it has
one, else the version the step before uses, else the family's first held.
An entry marked `removed` is neither copied nor filled in.

### 5. Counting and removing

`room` is compared with the number of families not marked `removed`.
`_fight_refusal` goes on counting entries, so two versions in a formation are
two types.

Removing on a step takes the family's units out of that step's formation and
its swaps. If no other step uses any of the family it is deleted. Otherwise its
entries are marked `removed`: kept for the steps that hold them, taking no room.

This lets an account hold more designs in all than its room. No fight is made
easier by it, since a step still limits the types it is fought with.

### 6. Everywhere

`POST /campaign/army/<name>/everywhere` copies the version's statistics and
rules into its `made_from` entry, repoints units and swaps, and deletes the
version. If the entry has been edited since, the version's design wins: it is
what the player is looking at.

After it, the page sends edits to that type with no step until the level is
left. Without that, the next press would make a version again.

### 7. The page follows a type to its new name

A version is made by the server, so presses already queued name the old type.
Sent as they are, each would ask to change `Runner` on this step. Two things
stop that:

- The queue looks up the type's name when a request is *sent*. The answer to a
  change says the name now used, and the queue remembers it.
- The server also applies the step's swap, or the version its formation holds,
  to a name that the step no longer uses. A second tab, or another client, is
  then safe as well.

The chosen type, the remembered page of the workshop and the units on the board
are renamed as a rename does now.

### 8. The answers

`PUT` and `DELETE /campaign/army/<name>` take `step` in the body and the query
respectively. Without it both reach every step, as they do today. The answer to
a change gains `made_from` and `kept_by`, the steps that keep the old version,
only when a version was made. The army's types gain `family`, `version` and
`removed`.

## Risks / Trade-offs

- [The army fills with versions] → the workshop offers only those a level uses,
  and there can be no more versions of a type than levels that use it, but for
  those a player has taken off every board. Those are listed under the type and
  go when it is removed.
- [A queued press changes the wrong version] → decision 7, held by a browser
  test with a slow server and three presses.
- [Somebody relies on edits reaching every level] → the notice offers it at the
  moment it matters.
- [Two versions on one board look alike] → they share a sprite, which says what
  they are; the workshop and a chosen unit show the numeral.

## Migration Plan

Nothing is converted: fields and `swaps` that are absent mean one version of
everything. The first edit on a level after the change makes the first version.
Formations already spoiled stay so until their player changes them.

To roll back, install the version before. It reads versions as separate types
and ignores `swaps`. It counts each towards room, so an account may be unable to
add a type until it removes some. This was checked on both backends: a campaign
saved with versions opened, was edited and fought in the version before with
nothing done to it first. That version offers a removed type again, proposes the
last version on levels not arranged, and drops the marker from a type it edits.
