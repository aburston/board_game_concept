# Proposal

## Why

Nothing a player can build stands against numbers. Health is the only defence, it stops
at 10, and it costs point for point what attack costs. Any unit falls to two blows of 5
or one of 10, so the best soldier is a cheap one, and the best army is as many of it as
the budget buys.

That is what was found. In the second rough league (see `add-depth-meter`) the best army
of each run was a headquarters and seven soldiers of one kind, with one or two of
another: seven of attack 10 and health 4 in one run, seven Lances in the other. A player
has no reason to mix, and nothing to answer a crowd with but a crowd.

A defence that works against many small blows, and fails against a few heavy ones,
would give three kinds of army a reason to exist, each beating one and losing to one.

## What Changes

- **A fifth statistic: armour, from 0 to 4.** Each blow that lands on a unit does its
  attack less the unit's armour, and nothing where that is less than nothing. So a Lance,
  of attack 5, does 1 to armour 4, and a blow of 10 still does 6.
- **Armour costs two points a point**, added to what the type costs. A wall costs its
  health and its armour.
- **A type with no armour is what it was.** Every army, level and kept fight of today
  resolves as it did. The stock army has none.
- **The attacker pays as now.** An attack costs its value in energy whether or not it
  gets through. A blow from a unit's own side is lessened the same way.
- **Armour is known as health is.** It is disclosed with a type's other statistics when
  the type is met, shown wherever they are shown, and read by a program wherever an
  enemy type's attack and health can be read.
- **In a game between players it is there from the start. In the campaign one level
  brings it**, as a level brings a card, so the early levels stay as they are. Which
  level is settled with `harden-the-top-levels`.

### How it is judged

Armour is adopted only if the depth meter says so. A reading with armour is set beside
one without, on the same seeds and then on others:

| The reading with armour shows | Then |
|---|---|
| Armies with armour and armies without both hold a share of the mix, no fewer tiers, and at least four fights in five still with a winner | It is adopted at that price |
| Every army of the mix is armoured, or none is | The price is wrong, and is read again dearer or cheaper |
| Fewer tiers, or more than one fight in five with no winner, at every price | It is not adopted, and this proposal is closed with the readings kept |

Three settings are read: two points a point; three; and two with one more energy for
every move a unit makes for each point of armour, so that armour is weight, as health is.

### What is already known

- **On the levels the Lance is not the cause.** The plan that wins them, a line on the
  last row and then the flag, won 275 of 320 fights with Lances, 272 with a soldier of
  attack 5 and health 10, and 269 with one of attack 10 and health 4. What lets it
  through is where the flags stand, which is `harden-the-top-levels`.
- **Armour does help a wall.** Walls were given armour 2, and charged nothing for it.
  Two closed layouts that sixteen plain armies had won 49 and 28 times in 128 were won
  10 times and never.
- **It does not close an open flag.** Against Freeplay 12 as shipped the same armies
  fell only from 54 wins to 44, and Lances sent round the last row still won all eight.
- **Whether it makes the game deeper is not known.** That is the meter's question, and
  the reason this waits for it.

### Choices made

- **Less from every blow, and not a blow in so many turned aside.** One number, no
  chance, and it bites hardest on the cheapest attack.
- **Four at most.** Attack reaches 10, so nothing can be made proof against a heavy
  blow, and an attack of 5 always does something.
- **Not a dearer Lance.** A Lance is a design any player can make, and its price is the
  sum of its statistics. Changing that sum for one shape would be a rule about a unit
  the game does not have.

### Other ways considered

| Way | Why not first |
|---|---|
| A defender that strikes first | It changes the exchange, which is simultaneous by rule, and favours whoever stands still |
| Health above 10 | It makes everything last longer and changes no balance between the kinds |
| Sight, so a guard can answer | It is proposed, as `let-units-see`. It lets a defence react; it does not let one stand |

### Not included

- Armour that wears away, or that works from one side only.
- New cards.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `unit-types`: a type has a fifth statistic, armour, from 0 to 4; what it means; a wall may have it
- `combat-resolution`: a blow does its attack less the armour of the unit it lands on
- `point-budget`: a type costs the sum of its statistics with armour counted twice
- `visibility`: an enemy type's armour is disclosed with its other statistics
- `unit-program`: a program reads an enemy type's armour where it reads its attack and health
- `campaign-ladder`: a level may bring armour, and a briefing shows each opposing type's
- `web-interface`: armour is set, priced and shown wherever the four statistics are

## Impact

- `domain/unit.py`, `domain/board.py`: the statistic, and what a blow does.
  `domain/army_map.py`: what is remembered of a type that was met.
- `service/campaign.py` and the armoury: what a type costs.
- Every place a type is written or stored gains a field that is 0 where it is absent, so
  no save, level or record changes.
- `GAME_RULES.md`, `PROGRAMMING_GUIDE.md`, `RULE_LANGUAGE.md`; an icon and a colour for
  the fifth row of blocks.
- Depends on `add-depth-meter`, which must breed armies with armour to judge it.
