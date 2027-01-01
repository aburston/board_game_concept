# Spec Delta

## MODIFIED Requirements

### Requirement: Orders Are Given By A Card

The vocabulary SHALL hold the action `order` a squad to do one of: `take their
flag`, `hold`, `guard my flag`, `form a line on row N`, `fall back`, `go to` a
square, `meet the nearest enemy`, or `form a line on column N`. Giving an order
SHALL NOT settle the turn, so that several may be given and the headquarters may
still act.

#### Scenario: Two squads in one turn

- **WHEN** a headquarters' first card orders the Lances forward and its second orders the Runners to guard the flag
- **THEN** both orders are sent on the same turn

#### Scenario: A row for one squad and a column for another

- **WHEN** a headquarters orders the Lances to form a line on row 5 and the Runners to form a line on column 1
- **THEN** both orders are sent on the same turn, and each squad has its own

## ADDED Requirements

### Requirement: Where A Line On A Column Leads

A unit told to form a line on a column SHALL go to the nearest free square of that
column, stepping aside where its own is taken, and having arrived SHALL hold. It
SHALL be where its order leads when it stands on the column. Columns SHALL be
counted from the left, for either seat.

#### Scenario: A line on a column

- **WHEN** three units in three different rows are told to form a line on column 2, with nothing in their way
- **THEN** each comes to stand on column 2 in the row it started in, and holds

#### Scenario: Two in one row

- **WHEN** two units in one row are told to form a line on a column with free squares above and below that row
- **THEN** both come to stand on the column

#### Scenario: Already there

- **WHEN** a unit standing on column 2 is told to form a line on column 2
- **THEN** it holds where it is

#### Scenario: Formed up on a column

- **WHEN** every unit of a squad that reports stands on the column it was told
- **THEN** `the squad has formed up` holds from that turn

#### Scenario: The far seat

- **WHEN** a unit of the far seat is told to form a line on column 1
- **THEN** it goes to the same column a unit of the near seat would

### Requirement: An Army That Orders No Column Is As It Was

Every program of a formation in which no card orders a line on a column SHALL
become the C it became before that order existed, and SHALL cost what it cost.
Where a card of the formation does order one, every other order SHALL be carried
out as it is where none does.

#### Scenario: A shipped solution

- **WHEN** the programs of any level's shipped solution are made
- **THEN** each is the C it was before this order existed

#### Scenario: A soldier of an army that orders a column

- **WHEN** a headquarters with a card that orders a column tells its soldiers to take the enemy flag
- **THEN** each soldier steps as it would have if no card had ordered a column
