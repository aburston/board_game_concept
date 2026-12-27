# command-cards Specification

## Purpose

The cards by which one unit commands others: orders given to a squad, soldiers
that carry them out, reports that come back, and what each means exactly.

## Requirements

### Requirement: A Squad Is A Type

A card that names a squad SHALL name a type of the army, or everyone, and SHALL
mean every unit of that type in the formation, whichever version of it the level
uses. Where the formation has none, an order SHALL be sent to nobody and a
condition about the squad SHALL NOT hold.

#### Scenario: Picking a squad

- **WHEN** a headquarters orders its Lances to take the enemy flag and the formation has three Lances and two Runners
- **THEN** the three Lances have that order and the Runners do not

#### Scenario: A type renamed

- **WHEN** a type that a card names is renamed
- **THEN** the card names it by its new name

#### Scenario: A type removed

- **WHEN** a type that a card names is removed from the army
- **THEN** the card says its squad is gone, and orders nobody

### Requirement: Orders Are Given By A Card

The vocabulary SHALL hold the action `order` a squad to do one of: `take their
flag`, `hold`, `guard my flag`, `form a line on row N`, `fall back`, `go to` a
square, or `meet the nearest enemy`. Giving an order SHALL NOT settle the turn, so
that several may be given and the headquarters may still act.

#### Scenario: Two squads in one turn

- **WHEN** a headquarters' first card orders the Lances forward and its second orders the Runners to guard the flag
- **THEN** both orders are sent on the same turn

### Requirement: The First Order To A Squad Stands

When more than one card of a unit would order a squad on one turn, the first in
order SHALL be sent and the others SHALL pass on. An order to everyone SHALL be an
order to each squad that has not had one.

#### Scenario: A plan of two stages

- **WHEN** a headquarters has "when the Lances have formed up, order the Lances to take their flag" above "always, order the Lances to form a line on row 5"
- **THEN** the Lances are ordered to the line until they have formed up, and to the flag from then on

### Requirement: An Order Is Heard On The Next Turn And Kept

An order SHALL reach each unit of the squad on the turn after it is given, or when
it next wakes. It SHALL stand until another order reaches the unit, whatever
becomes of the one that gave it. Of several waiting, the last given SHALL stand.

#### Scenario: The headquarters falls

- **WHEN** a headquarters that is not carrying the flag is destroyed after ordering a squad to take the enemy flag
- **THEN** the squad goes on towards the flag

### Requirement: Do As I Was Told

The vocabulary SHALL hold the action `do as I was told`, which carries out the
order that stands and settles the turn when it steps or holds. It SHALL never step
onto one of the unit's own. Where no order stands, or the step it wants is closed,
it SHALL pass on.

#### Scenario: No orders

- **WHEN** a unit whose cards are "always, do as I was told" and "always, hold" has been told nothing
- **THEN** the first card passes on and it holds

#### Scenario: Choosing to rest first

- **WHEN** a card above it says to sleep when energy is low, and it is
- **THEN** the unit sleeps, and carries out its order when it wakes

### Requirement: Where An Order Leads

A unit told to form a line on a row SHALL go to the nearest free square of it,
stepping aside where its own is taken, and one told to guard the flag or go to a
square SHALL go within one step of it. One told to fall back SHALL go to its army's first
two rows. Having arrived it SHALL hold. Rows SHALL be
counted from the army's own edge, for either seat.

#### Scenario: Two in one column

- **WHEN** two units in one column are told to form a line on a row with free squares beside that column
- **THEN** both come to stand on the row

#### Scenario: Meeting the enemy

- **WHEN** a squad is told to meet the nearest enemy and the army knows of none
- **THEN** its units pass on to their next card

### Requirement: Reporting To Headquarters

The vocabulary SHALL hold the action `report to headquarters`, which tells every
unit whose cards ask how a squad is that this unit stands, and whether it is where
its order leads. It SHALL NOT settle the turn, and SHALL reach no other unit.

#### Scenario: Nobody asks

- **WHEN** a unit reports and no unit in the formation has a card about a squad
- **THEN** nothing is sent and the card passes on

### Requirement: How A Squad Is

The vocabulary SHALL hold two conditions read from reports. `a squad has formed
up` SHALL hold from the first turn on which every unit of it that reported was
where its order leads. `a squad has fewer than N left` SHALL hold, once the squad
has reported at all, when fewer than N reported on this turn and on the last.

#### Scenario: Formed up is remembered

- **WHEN** a squad has formed up and is then ordered forward
- **THEN** the condition still holds, and the squad is not called back to its line

#### Scenario: A squad that never reports

- **WHEN** a squad's cards do not include the report
- **THEN** neither condition ever holds for it

#### Scenario: One turn's rest

- **WHEN** a unit of a squad of three sleeps for a single turn and the others are awake
- **THEN** `the squad has fewer than 3 left` does not hold

### Requirement: Conditions For A Commander And The Commanded

The vocabulary SHALL hold the conditions `it is turn N or later`; `the
nearest enemy is within N squares of my flag`, of the enemy nearest the unit that
asks among those its army knows; `I have heard no order
for N turns`; and `I have no orders`.

#### Scenario: Silence

- **WHEN** a unit was last given an order on turn 10 and none reaches it afterwards
- **THEN** `I have heard no order for 4 turns` holds from turn 14 and `I have no orders` does not hold

#### Scenario: A second in command

- **WHEN** a unit has "when I have heard no order for 4 turns, order everyone to take their flag" and the headquarters is destroyed
- **THEN** it gives that order four turns after the last it heard

### Requirement: More Than One May Command

Any number of units MAY give orders. A unit SHALL obey whichever order reached it
last, and of two given on one turn, that of the sender whose name comes later.

#### Scenario: Two headquarters

- **WHEN** one headquarters orders only the Lances and another only the Runners
- **THEN** each squad does as its own headquarters says

### Requirement: Command Cards And Signals Do Not Mix

An order or a report SHALL NOT be heard as a signal, and a signal SHALL NOT be
taken as an order. Every program made without a card of this capability SHALL
become the C it became before these cards existed.

#### Scenario: An alarm beside an order

- **WHEN** a unit is sent an order and `alarm` on one turn
- **THEN** `I heard alarm` holds and the order stands
