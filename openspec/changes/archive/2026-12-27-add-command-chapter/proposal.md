# Proposal

## Why

Workshop teaches a unit to think for itself. It never teaches an army to act
together, so armies pile up, block each other and strike their own, and after its
eight levels there is only Freeplay. Radio is there, but the cards can send only
four fixed signals to everyone.

## What Changes

- A new chapter, **Command**, between Workshop and Freeplay: eight levels, played
  as Workshop is, with the same army and with cards. Each brings new cards, an
  enemy that shows the problem, and a hint at how the cards solve it.
- One unit is made the headquarters by the cards it is given. It gives orders to
  **squads**. A squad is a type, picked by its sprite.
- Soldiers get one card, **do as I was told**, that carries out whatever order came
  last.

  | Level | The problem | New cards |
  |---|---|---|
  | 1 First Order | Nobody moves until told. | *order* a squad to *take their flag* or *hold*; *do as I was told* |
  | 2 Two Squads | One squad must stay while one goes. | *guard my flag* |
  | 3 Form Up | Arriving one at a time loses. | *form a line on row N*; *it is turn N or later* |
  | 4 Ready | Going by the clock is too early or too late. | *report to headquarters*; *a squad has formed up* |
  | 5 Waves | The first attack is not enough. | *a squad has fewer than N left*; *fall back* |
  | 6 Two Sides | The front is shut. | *go to a square*, picked on the board |
  | 7 Alarm | The enemy comes for my flag while I am away. | *the nearest enemy is within N squares of my flag*; *meet the nearest enemy* |
  | 8 Silence | They hunt the headquarters. | *I have heard no order for N turns*; *I have no orders* |

- **The thinking limit is raised**: compute may be 0 to 20, where it was 0 to 10, so
  a unit may think up to 2,000 ticks a turn. Each point still costs what it did.
  More than one headquarters may be used too, each with squads of its own.
- **Freeplay has sixteen levels.** The eight there are now stay as they are and open
  after Workshop. Eight harder ones open after Command, built so that armies
  without command cards lose. Nothing stops a player from trying.
- After Workshop a player is sent on to Command, and after Command to the map.

Not in this change:

- Writing programs in C. That is `add-hacker-chapter`, and neither needs the other.
- Command cards in multiplayer, where programs are written in C.

## Capabilities

### New Capabilities

- `campaign-command`: the chapter: its levels, the cards each brings, what each
  must demand of a player, and its stars.
- `command-cards`: the cards that give, carry and obey orders, and what each means.

### Modified Capabilities

- `campaign-ladder`: a campaign has four chapters, and Freeplay sixteen levels in
  two halves; a card may be unlocked by a level of Command.
- `campaign-progress`: what opens Command and the second half of Freeplay.
- `campaign-saves`: how far a save has got, and where it is taken up, include
  Command.
- `rule-programs`: a card may name a squad, an order and a place; what a rule list
  becomes may depend on the formation; a headquarters hears
  sixteen messages.
- `soundtrack`: levels 9 to 16 of Freeplay have the same eight themes again.
- `unit-types`: compute may be up to 20.
- `web-interface`: where a player arrives and what follows a win include Command,
  and a card may hold a squad, an order and a place.

## Impact

- `domain/rule_program.py`: the new cards and the C they become.
- `domain/unit.py`: the range of compute, in campaign and multiplayer alike. No
  type that exists today changes.
- `service/campaign.py`: the chapter, the second half of Freeplay, and cards that
  name types.
- `http/static/`: new icons, the tray, choosing a squad, a row and a square, and
  twenty blocks of compute.
- Sixteen new enemies, each with a solution. This is most of the work.
- Saves already made keep everything. One that has finished Workshop finds Command
  open. No new dependency.
