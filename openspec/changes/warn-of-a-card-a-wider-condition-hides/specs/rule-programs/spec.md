## MODIFIED Requirements

### Requirement: A Rule That Can Never Act Is Known

The system SHALL say of each rule whether another above it always keeps it from
acting, and which: the first that does. One does where its condition is
`always`, or holds whenever the rule's does, and either its action always settles
the turn - `hold`, `sleep` or `sleep as long as I may` - or both rules give an order
and it is to the same squad or to everyone. It SHALL be said of no rule that could
act on some turn.

#### Scenario: Below a rule that always settles the turn

- **WHEN** the second of three rules is "always, hold"
- **THEN** the third is said never to act, because of the second

#### Scenario: Below an order the squad always has

- **WHEN** a list has "always, order the Lances to form a line on row 8" above "when the Lances have formed up, order the Lances to take their flag"
- **THEN** the lower is said never to act, because of the upper

#### Scenario: The same two the other way round

- **WHEN** "when the Lances have formed up, order the Lances to take their flag" is above "always, order the Lances to form a line on row 8"
- **THEN** neither is said never to act

#### Scenario: An order to everyone below one to a squad

- **WHEN** "always, order everyone to take their flag" is below "always, order the Lances to hold"
- **THEN** it is not said never to act, as the other squads have it

#### Scenario: Below a step

- **WHEN** a rule is below "always, step forward, not onto my own"
- **THEN** it is not said never to act, as a step that cannot be taken passes on

#### Scenario: The same condition twice

- **WHEN** "when I carry the flag, hold" is above "when I carry the flag, sleep 1 turn"
- **THEN** the lower is said never to act, because of the upper

#### Scenario: What the game ships

- **WHEN** the solutions of every level, the units given and the stock doctrines are checked
- **THEN** nothing is said of any of their rules, but that a unit given in Basics may have one its figures never meet

#### Scenario: Below a wider condition

- **WHEN** "when my energy is below 5, sleep 1 turn" is above "when my energy is below 3, hold"
- **THEN** the lower is said never to act, because of the upper

#### Scenario: Below a narrower condition

- **WHEN** "when my energy is below 3, hold" is above "when my energy is below 5, sleep 1 turn"
- **THEN** neither is said never to act

## ADDED Requirements

### Requirement: One Condition Is Known To Take In Another

The system SHALL take a condition to hold whenever another does where both ask the
same thing, of the same squad if of any, and its number takes in the other's: one as
large or larger for energy, health, the distances and how many are left, and one as
small or smaller for the turn and the turns without an order. It SHALL take no other
two conditions that differ to be so.

#### Scenario: A distance

- **WHEN** "when an enemy is known within 6 squares, hold" is above "when an enemy is known within 2 squares, sleep 1 turn"
- **THEN** the lower is said never to act

#### Scenario: A turn

- **WHEN** "when it is turn 5 or later, hold" is above "when it is turn 9 or later, sleep 1 turn"
- **THEN** the lower is said never to act, and the other way round neither is

#### Scenario: Two squads

- **WHEN** a headquarters holds when the Lances have fewer than 4 left, and below that sleeps when the Spears have fewer than 2 left
- **THEN** the lower is not said never to act

#### Scenario: Numbers that are names

- **WHEN** "when I am number 3 of my type, hold" is above "when I am number 2 of my type, sleep 1 turn"
- **THEN** the lower is not said never to act

#### Scenario: Two things asked

- **WHEN** "when my energy is below 5, hold" is above "when my health is below 3, sleep 1 turn"
- **THEN** the lower is not said never to act

### Requirement: What A Type's Figures Settle Is Known

The system SHALL say of a rule that its condition is never met where it asks for less
energy than 2, or than all the type holds if that is less, or for less health than 1,
and SHALL say the least the unit has. An amount that is a name SHALL be worked out
from the type first. A condition that the figures make so on every turn SHALL be
taken for `always`, as SHALL the first turn or later and no order for one turn.

#### Scenario: Energy a unit always has

- **WHEN** a type that holds 8 energy has the rule "when my energy is below 2, sleep 1 turn"
- **THEN** the rule is said never to be met, as the unit always has 2

#### Scenario: A named amount

- **WHEN** a type of 4 health and 1 attack has the rule "when my energy is below a step and a strike, sleep 1 turn", which comes to 2
- **THEN** the rule is said never to be met, and with 9 health and 1 attack it is not

#### Scenario: More than it can hold

- **WHEN** a type that holds 8 energy has "when my energy is below 9, hold" above "always, step forward, not onto my own"
- **THEN** the lower is said never to act, because of the upper

#### Scenario: The figures are changed

- **WHEN** the energy of that type is raised to 9
- **THEN** nothing is said of either
