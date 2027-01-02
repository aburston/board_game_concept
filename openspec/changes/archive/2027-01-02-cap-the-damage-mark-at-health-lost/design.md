## Context

See proposal.md for why. `exchangeAttacks` (`domain/unit.py`) gathers every blow of an exchange and then applies them one after another, appending an `attacked` event with `damage=unit.attack`. `turn_feed.py` stamps the square on it and decides which seats read it. `marksFrom` (`play.js`) adds `damage` up by square, into `taken` or `dealt`, and `drawFight` and `describeFight` (`board.js`) show the sum. `drawFight` chooses the figure by `taken || dealt` and the skull by whether anything fell, each without regard to the other. `marksFrom` already lists the seat's own fallen in `lost`, which nothing reads.

Two constraints matter. Nothing in a resolution may depend on the order a list holds its members in. And a turn can hold more than one exchange: a unit may survive a contest and be struck again falling back, with both exchanges marked on one square.

## Goals / Non-Goals

**Goals:**

- A right figure in every case above, with turns already recorded still readable.

**Non-Goals:**

- The figure is a side's total on the square, not the loss of the unit that fell: where one unit falls and another of its side is hurt, both are counted.
- The account of a turn already recorded still repeats a destruction. Recorded turns are not rewritten, and the page shows the account the server wrote.
- The health kept for a destroyed unit still goes below zero.

## Decisions

### Record the health struck, not the health lost

Each `attacked` event gains `target_health`, the struck unit's health before any blow of the exchange lands, and `target_player`, its owner's number. The health is read for every target before the loop that applies the blows.

*Rejected: the health each blow took.* Blows land together, so when 10 and 3 land on health 3, which of them took the 3 is only an accident of list order.

*Rejected: one new event for each unit's loss.* It is order-free, but adds a line to every account, or a kind that must be hidden from it, and another rule about who is told.

*Rejected: working it out in the browser from the health left.* A record keeps one health for the end of the turn, which cannot be divided between two exchanges, and an enemy's includes blows this seat was not told of.

### Cap by unit, then add up the square

On each square, for each unit struck, `marksFrom` keeps the sum of the damage and the greatest `target_health` seen. The unit's loss is the smaller of the two. The greatest is its health as the first exchange there began, so the cap holds over several exchanges. `taken` and `dealt` are then sums of losses, and keep their names.

A blow without `target_health` leaves its unit uncapped, which is today's figure.

### A unit is its name and its player

Names are unique only within one player's units, and two default armies share them. Matched by name alone, two Pawns would be capped as one and both counted as the seat's own. Units are keyed by player and name, and `isMine` is given both. Without `target_player` it falls back to the name.

### One side for the skull and the figure

`drawFight` chooses a side first, and takes the picture's colour and the figure from it:

| On the square | Side | Picture |
|---|---|---|
| one of the seat's own fell | own, `taken` | skull |
| only others fell | others, `dealt` | skull |
| nobody fell, the seat lost health | own, `taken` | blades |
| nobody fell, the seat lost none | others, `dealt` | blades |

The skull is given the class `mine` with its figure, in the colours the figure already has: `--danger` for the seat's own and `--ink-soft` for the others'. The blades keep `--warn`. Where `dealt` is nothing the skull stands alone, and never falls back to `taken`.

`lost` is matched by player as well as name. A `destroyed` event already names its owner, alone, in `players`.

*Rejected: both figures on the square.* A square is about 21 pixels wide on a phone, and the mark often shares it with a unit.

*Rejected: changing only the skull's colour.* A skull beside a figure is read as one fact, whatever the colours.

### Record a destruction where the unit crosses zero

`incomingAttack` appends `destroyed` whenever a blow leaves health at zero or below, and so again for each blow after the fatal one. It appends it only where the unit was not destroyed already. The health goes on being reduced, as now. The other place that destroys a unit, the ring in `resolveContest`, takes only units still standing and cannot repeat one.

Turns already recorded hold the repeats, so `marksFrom` also keeps each fallen unit once, by player and name, in `fallen` and in `lost`.

*Rejected: announcing every destruction after the last blow of the exchange.* It would also stop an account saying a unit is destroyed before giving its own blow, but it reorders every account of a fight, which was not asked for.

### Say what it cost in health

"3 damage taken" beside an account reading "attacks pawn for 10" looks like a contradiction. `describeFight` says "cost 3 health here this turn" for the seat's own units and "cost others 5 health" for the rest. It does not say "lost": a fight being shown may not tell how it ends, and the walk that holds it to that reads every word on the page. The text of the `attacked` event is not changed.

## Risks / Trade-offs

- [A seat that destroys an enemy no longer sees its own loss on that square] → The unit that was hurt survived, and its health blocks show it. The words for the square still give both sides.
- [Colour alone tells whose skull it is] → The words for the square name the units that fell and give each side's loss.
- [In a three-way fight the others' figure counts only the blows the seat was told of] → Accepted. It is so today, and the rule about who is told is not changed.
- [A seat in a three-way fight can work out what a third player did to an enemy, from that enemy's health before and after] → Accepted. It is told only of units it struck or was struck by, whose remaining health its view already shows. Its `visibility` is otherwise unchanged.
- [A test or stored turn compares an event's details exactly] → The full suite is run on both backends. Both details are additions and no existing key changes.
- [Old and new turns of a game in progress are marked differently] → Accepted. Recorded turns are not rewritten.
