# Spec Delta

## ADDED Requirements

### Requirement: A Rule That Can Never Act Is Known

The system SHALL say of each rule whether another above it always keeps it from
acting, and which: the first that does. One does where it has the condition
`always`, or the very condition the rule has, and either its action always settles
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
- **THEN** nothing is said of any of their rules
