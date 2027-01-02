## Context

See proposal.md for why. `exchangeAttacks` (`domain/unit.py`) gathers every blow of an exchange and then applies them one after another, appending an `attacked` event with `damage=unit.attack`. `turn_feed.py` stamps the square on it and decides which seats read it. `marksFrom` (`play.js`) adds `damage` up by square, into `taken` or `dealt`, and `drawFight` and `describeFight` (`board.js`) show the sum.

Two constraints matter. Nothing in a resolution may depend on the order a list holds its members in. And a turn can hold more than one exchange: a unit may survive a contest and be struck again falling back, with both exchanges marked on one square.

## Goals / Non-Goals

**Goals:**

- A right figure in every case above, with turns already recorded still readable.

**Non-Goals:**

- The skull and the figure can still be about different units: a seat that destroys an enemy and is hurt doing it sees a skull beside its own loss.
- `destroyed` is recorded again for each further blow on a unit already at zero, so a unit can be named twice as destroyed on a square. That is a separate defect, left as it is.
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

### Say "health lost"

"3 damage taken" beside an account reading "attacks pawn for 10" looks like a contradiction. `describeFight` says "3 health lost here this turn" for the seat's own units and "5 health lost by others" for the rest. The text of the `attacked` event is not changed.

## Risks / Trade-offs

- [A seat in a three-way fight can work out what a third player did to an enemy, from that enemy's health before and after] → Accepted. It is told only of units it struck or was struck by, whose remaining health its view already shows. Its `visibility` is otherwise unchanged.
- [A test or stored turn compares an event's details exactly] → The full suite is run on both backends. Both details are additions and no existing key changes.
- [Old and new turns of a game in progress are marked differently] → Accepted. Recorded turns are not rewritten.
