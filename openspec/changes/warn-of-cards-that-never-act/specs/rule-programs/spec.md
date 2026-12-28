# Spec Delta

## ADDED Requirements

### Requirement: A Rule That Can Never Act Is Known

The system SHALL say of each rule of a list whether another above it always keeps
it from acting, and which one does. That SHALL be so where the one above has the
condition `always`, or the very condition the rule has, and either its action
always settles the turn - `hold`, `sleep` or `sleep as long as I may` - or both
give an order and the one above is to the same squad or to everyone. The nearest
the top that does so SHALL be the one named. It SHALL NOT be said of a rule that
could act on some turn, whatever the turn is like, and SHALL change nothing of what
the rules do or cost.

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

- **WHEN** the solutions of every level, the opponents written in cards and the stock doctrines are checked
- **THEN** nothing is said of any of their rules
