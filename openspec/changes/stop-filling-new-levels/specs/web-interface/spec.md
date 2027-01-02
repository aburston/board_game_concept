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

### Requirement: A Level's Board Can Be Cleared On One Confirmation

While the player has units on a level's board that may be taken back, the
interface SHALL offer one control that takes all of them back. It SHALL ask
first, saying how many units would go, and SHALL take none back unless the
player confirms. The keyboard SHALL be put on the answer that keeps them. The
control SHALL NOT be offered with no units on the board, on a level that gives
an exact set, or while a fight is shown or studied.

#### Scenario: Confirming

- **WHEN** a player with twelve units on the board chooses to clear it and confirms
- **THEN** none of their units is on the board and the whole budget is there to spend

#### Scenario: Pressed by accident

- **WHEN** a player chooses to clear the board and then keeps the units, or presses `Esc`
- **THEN** every unit stands where it stood

#### Scenario: Nothing to clear

- **WHEN** no unit of the player's is on the board, or the level is one of the first four of Basics
- **THEN** no control to clear is offered

#### Scenario: On a phone

- **WHEN** a level is shown in a window 360 by 640 with every other tool beneath the board
- **THEN** the control and its question can be seen whole and pressed without scrolling

## REMOVED Requirements

### Requirement: A Step's Formation Is Filled In And Can Be Changed

**Reason**: The campaign no longer fills a formation up with the newest type.
**Migration**: "A Step's Formation Is Shown And Can Be Changed" keeps the rest of it.
