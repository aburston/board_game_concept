# campaign-command Specification

## Purpose

The chapter between Workshop and Freeplay that teaches an army to act together:
its levels, the command cards each brings, what each must demand, and the harder
half of Freeplay that follows it.

## Requirements

### Requirement: Command Is Eight Levels Played As Workshop Is

Each level of Command SHALL set a budget and a number of types, name one opponent
of its own, say in one line what it asks and offer a hint, as a step of Workshop
does. It SHALL be fought with the campaign's one army, under the rules
`campaign-army` gives a step for versions and formations.

#### Scenario: Bringing the army

- **WHEN** an account that has won Workshop opens the first level of Command
- **THEN** every type of its army may be placed, within the level's budget and number of types

#### Scenario: An older level is left as it was

- **WHEN** a type used on a step of Workshop is given a command card on a level of Command
- **THEN** the step keeps the type as it was fought

### Requirement: Command Opens Level By Level

Each level of Command after the first SHALL open when the one before it is first
won, and in no other way. Winning the last SHALL open the last eight levels of
Freeplay, all at once.

#### Scenario: Winning a level

- **WHEN** an account wins the third level of Command for the first time
- **THEN** the fourth is open and the fifth is not

#### Scenario: The harder half too soon

- **WHEN** an account that has not won the last level of Command asks to fight the ninth level of Freeplay
- **THEN** it is refused, saying that level 8 of Command must be won first

### Requirement: Each Level Brings Its Cards

Each level of Command SHALL unlock cards of `command-cards` when it may first be
fought, SHALL show them as new, and SHALL need at least one of them in its shipped
solution. By the last level every such card SHALL be unlocked. A card once
unlocked MAY be used on any level of Workshop, Command or Freeplay.

#### Scenario: A card too soon

- **WHEN** an account on the second level of Command gives a type the card `a squad has formed up`
- **THEN** it is refused, naming the card and the level that unlocks it

#### Scenario: An order too soon

- **WHEN** an account on the first level opens the choice of orders
- **THEN** it is offered `take their flag` and `hold` and no others

### Requirement: The First Level Begins With A Headquarters

On the first level of Command an account SHALL be offered a headquarters and a
soldier ready made, each with the cards that level unlocks, to be added to the army
and changed as any type is. Neither SHALL be added unless it is chosen.

#### Scenario: Choosing them

- **WHEN** an account chooses the ready made pair and starts the fight with the formation proposed
- **THEN** the headquarters' order reaches the soldiers and they carry it out

### Requirement: A Level Of Command Needs Command

From the third level on, no level SHALL be won by its shipped solution's units and
formation with every command card taken out, or with a headquarters whose only
card orders everyone to the enemy flag. Over the spread of formations its tests
fight, the solution's cards SHALL win at least twice as often as either.

#### Scenario: Everybody charge

- **WHEN** a level from the third on is fought with its solution's formation and one order, to everyone, to take the enemy flag
- **THEN** it is not won

#### Scenario: The cards of Workshop alone

- **WHEN** the same level is fought with the same units, each running a stock doctrine instead of its command cards
- **THEN** it is not won

### Requirement: Every Level Of Command Is Proven Winnable

Each level SHALL ship with a solution made of cards unlocked by then, within its
budget and number of types, that wins within all three of its targets. No unit of
it SHALL halt, and one of its own units SHALL strike the flag on the turn it falls.
The system's own tests SHALL prove it.

#### Scenario: A solution wins

- **WHEN** a level is fought with its shipped solution
- **THEN** it is won with three stars and no unit's controller is halted

### Requirement: Command Has Stars

Each level of Command SHALL publish targets for points, turns and ticks and earn a
star for each from its own bests, as a step of Workshop does.

#### Scenario: Three stars

- **WHEN** a level is won within all three of its targets
- **THEN** it has three stars and the campaign's total has three more

### Requirement: Freeplay Has A Harder Half

Levels 9 to 16 of Freeplay SHALL be eight opponents of their own at the default
budget, with no limit on types, in order from the easiest. Each SHALL be beaten by
a shipped solution that uses command cards, and by no reference army of a step of
Workshop.

#### Scenario: Workshop's armies

- **WHEN** a level from the ninth to the sixteenth is fought with each step's reference army in turn
- **THEN** none of them wins

#### Scenario: Trying anyway

- **WHEN** an account fights the ninth level with no command card in its army
- **THEN** the fight is fought as any other and nothing is refused

#### Scenario: The first half

- **WHEN** a save that had won levels of Freeplay before this change is opened
- **THEN** each is still won and may still be fought, whatever has been won of Command

### Requirement: The Chapter's Opponents Keep Off Their Own

No opponent of Command, or of the harder half of Freeplay, SHALL order a unit onto
a square where another of its own stood when the turn began.

#### Scenario: Every opponent

- **WHEN** each of these levels is fought
- **THEN** no order of its opponent is onto a square one of its own units stood on when the turn began

### Requirement: A Command Fight Shows Its Orders

When a kept fight is studied, a chosen unit of the player's SHALL show the order
that stands for it, the turn it was given and who gave it, and the orders and
reports it sent on that turn. Nothing the opponent said SHALL be shown.

#### Scenario: Why a soldier turned back

- **WHEN** a player chooses a Lance on the turn it began to fall back
- **THEN** they read "fall back", the turn it was given and the headquarters that gave it
