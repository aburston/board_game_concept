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

### Requirement: A Question Nobody Answers Is Known

The system SHALL say of a condition about a squad that the squad does not report,
where the squad has a unit in the level's formation and no version of it there has
a `report to headquarters` that could act. Where the squad has nobody in the
formation it SHALL say only that, as it does.

#### Scenario: Soldiers with no report

- **WHEN** a headquarters asks whether the Lances have formed up and no card of the Lance reports
- **THEN** the question is said to be about a squad that does not report

#### Scenario: Given the card

- **WHEN** the Lance is then given "always, report to headquarters" as its first card
- **THEN** nothing is said of the headquarters' question

#### Scenario: One version of two reports

- **WHEN** a level has units of two versions of the Lance and only one has the report
- **THEN** nothing is said of a question about the Lances

#### Scenario: A squad that is not here

- **WHEN** the squad asked about has no unit in the formation and no report either
- **THEN** the card says only that nobody of it is on the board

### Requirement: A Report That Comes Too Late Is Known

The system SHALL say of a `report to headquarters` that it comes too late where a
rule above it is `do as I was told` with the condition `always` or one that
holds whenever the report's does, and SHALL name that rule. Such a report SHALL count as
none where a condition asks whether the squad has formed up, and as a report where
one asks how many of it are left, as a unit still on its way may be counted by it.

#### Scenario: Reporting below obeying

- **WHEN** a soldier has "always, do as I was told" above "always, report to headquarters"
- **THEN** the report is said to come too late, because of the card above, and a question whether that squad has formed up is said to be about a squad that does not report

#### Scenario: Reporting above obeying

- **WHEN** the report is moved above it
- **THEN** nothing is said of either

#### Scenario: How many are left, of late reports

- **WHEN** a headquarters asks whether the Lances have fewer than 2 left and the Lance has its report below "always, do as I was told"
- **THEN** the report is said to come too late, and nothing is said of the question

#### Scenario: Below obeying on a wider condition

- **WHEN** a soldier has "when it is turn 3 or later, do as I was told" above "when it is turn 6 or later, report to headquarters"
- **THEN** the report is said to come too late, because of the card above

### Requirement: An Order Nobody Carries Out Is Known

The system SHALL say of an order that nobody carries it out, where the squad has a
unit in the level's formation and no version of it there has a card that could act
and goes by its orders: `do as I was told`, `I have no orders` or `I have heard no
order for N turns`. An order to everyone SHALL be said so of where that is true of
every squad.

#### Scenario: Soldiers that do not obey

- **WHEN** a headquarters orders the Lances to take the enemy flag and the Lance's cards are "always, report to headquarters" and "always, hold"
- **THEN** the order is said to have nobody to carry it out

#### Scenario: Obeying that is never reached

- **WHEN** the Lance has "always, do as I was told" below "always, hold"
- **THEN** the order is said to have nobody to carry it out, and the Lance's card is said never to act

#### Scenario: An order used as a sign

- **WHEN** the Lance has no `do as I was told`, and has "when I have no orders, step forward, not onto my own"
- **THEN** nothing is said of the order

#### Scenario: Everyone, of whom some obey

- **WHEN** a headquarters orders everyone and one squad of two has `do as I was told`
- **THEN** nothing is said of the order

### Requirement: An Order Can Name Any Square Of The Board

An order to form a line on a row SHALL take any row of the campaign's board, and
an order to go to a square any column and any row of it, each counted from 1 and
so from 1 to 16. A place outside them SHALL be refused.

#### Scenario: The far corner

- **WHEN** a squad is ordered to go to column 16, row 16
- **THEN** its units walk towards the square in the last column of the row at the enemy's own edge

#### Scenario: The last row

- **WHEN** a squad is ordered to form a line on row 16
- **THEN** its units walk towards the row at the enemy's own edge

#### Scenario: A row that is not there

- **WHEN** a card is given row 17
- **THEN** it is refused, saying which rows there are
