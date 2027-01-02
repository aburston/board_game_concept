# web-interface Delta

## ADDED Requirements

### Requirement: A Step's Formation Is Shown And Can Be Changed

For an open step the interface SHALL show the formation on the board as the
campaign proposed it or its account left it, with the points it costs against
the step's budget and the types it uses against those the step allows. The
account SHALL be able to place, move and take back units and choose the flag
carrier, by dragging and by choosing a square. The squares it may not place on
SHALL be greyed out.

#### Scenario: Going up a level

- **WHEN** a player goes on from a level they have won to one they have not opened
- **THEN** the board shows the units of the level before and no others, and the budget shows what is left to spend

#### Scenario: Rearranging

- **WHEN** an account drags a unit of the formation to another square of its half
- **THEN** the unit stands there, and it is the same unit

#### Scenario: Over the step's limits

- **WHEN** a formation costs more than the step's budget or uses more types than it allows
- **THEN** the interface says which and by how much, and does not offer to fight

### Requirement: A Level's Board Can Be Cleared At One Press

While the player has units on a level's board that may be taken back, the
interface SHALL offer one control that takes all of them back at one press,
without asking first, as resetting the formation does. The control SHALL NOT be
offered with no units on the board, on a level that gives an exact set, or while
a fight is shown or studied.

#### Scenario: Clearing

- **WHEN** a player with twelve units on the board presses the control to clear it
- **THEN** none of their units is on the board, the whole budget is there to spend, and nothing was asked

#### Scenario: Resetting after clearing

- **WHEN** the player then resets the formation
- **THEN** the units the level began with are on the board

#### Scenario: Nothing to clear

- **WHEN** no unit of the player's is on the board, or the level is one of the first four of Basics
- **THEN** no control to clear is offered

#### Scenario: On a phone

- **WHEN** a level is shown in a window 360 by 640 with every other tool beneath the board
- **THEN** the control can be seen whole and pressed without scrolling

## REMOVED Requirements

### Requirement: A Step's Formation Is Filled In And Can Be Changed

**Reason**: The campaign no longer fills a formation up with the newest type.
**Migration**: "A Step's Formation Is Shown And Can Be Changed" keeps the rest of it.
