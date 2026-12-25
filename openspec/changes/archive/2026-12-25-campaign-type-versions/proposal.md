# Proposal

## Why

A campaign has one army, and every level's formation points at its types by
name. Improving a type for level 6 therefore changes it in the levels already
won with it: they go over budget and cannot be fought, or are lost where they
were won. A player is punished for the thing the game is about, which is
redesigning units.

## What Changes

- **An edit on one level leaves the others alone.** The first time a type is
  edited on a level while another level uses it, the level gets a new
  **version** of its own: `Runner` becomes `Runner-II` there, then `Runner-III`
  for the next such level. Further edits on that level change that version, so
  a version is not made for every press.
- **It happens by itself, and says so.** A notice names the new version and the
  levels that keep the old one, and offers **change it everywhere**, which puts
  the edit into the original instead.
- **Only what can change a fight makes a version**: attack, health, energy,
  compute and cards. A name, symbol or sprite is changed for every version.
- **Later levels start from the latest work.** A level not yet arranged is
  still filled in from the level before, and so with the versions used there.
- **Versions take no room.** All the versions of a type count as one towards
  how many types the army may hold. In a formation each counts on its own, as
  the units there are of two designs.
- **Removing a type removes it from the level it is removed on.** Levels
  already arranged with it keep it, and it stops taking up room in the army.
- **BREAKING**: on a level's screen, an edit or a removal no longer reaches
  every other level. Over HTTP a request that does not say which level it is
  made on still does, so another client goes on working.

Not in this change:

- Repairing levels already broken by earlier edits. Their first wins are still
  kept and can be studied, but their formations stay as they are.
- Going back to an earlier state of a type, beyond the versions other levels
  hold.
- Versions in the multiplayer armoury, where a setup belongs to one game.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `campaign-army`: a type has versions; an edit or a removal made on a level
  leaves the others as they were; how versions are named, counted and filled in.
- `campaign-progress`: an earlier level is fought again with the versions it
  holds, not the army as it now is.
- `web-interface`: the notice and its choice, which versions the workshop
  shows, and what removing a type says.

## Impact

- **Service layer**: `service/campaign.py` - changing, removing, proposing and
  counting types.
- **HTTP API**: `PUT` and `DELETE /campaign/army/<name>` take the level they
  are made on; one new route puts a version's design everywhere. Answers gain
  fields and lose none.
- **Storage**: a campaign's document gains optional fields. One kept before
  this change needs no conversion, on either backend.
- **Web interface**: `workshop.js`, and the queue of changes in `level.js`,
  which must follow a type to its new name.
- **Rules of the game**: none change. A version is an ordinary type in a fight.
- **Order**: this comes before `campaign-chapters`, which builds on it.
