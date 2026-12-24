# web-interface Delta

## ADDED Requirements

### Requirement: The Lobby Offers The Campaign

The lobby SHALL offer the campaign to every account that may hold a seat,
beside the games and not in place of them, saying how far up the ladder the
account has got. It SHALL NOT offer it to the observer. The campaign SHALL
have an address of its own, so that it can be returned to directly.

#### Scenario: A player's lobby

- **WHEN** a registered account opens the lobby
- **THEN** the campaign is offered with the step the account has reached, and the games are listed as before

#### Scenario: The observer's lobby

- **WHEN** the observer opens the lobby
- **THEN** no campaign is offered

#### Scenario: Returning by address

- **WHEN** the campaign's address is opened again
- **THEN** the campaign is shown as it was left

### Requirement: The Ladder Is Shown With What Has Been Won

The campaign SHALL show its steps in order, each saying whether it has been
won, is open to be fought, or is not yet open, and for a step that has been
won its best points, turns and ticks. A step that is not open SHALL say
which step opens it and SHALL offer nothing to do. Once the last step is won
the doctrines SHALL be shown the same way.

#### Scenario: Reading the ladder

- **WHEN** an account that has won two steps opens its campaign
- **THEN** two steps are shown as won with their bests, the third as open and the rest as not yet open

#### Scenario: A step not yet open

- **WHEN** a step that is not open is chosen
- **THEN** the interface says which step must be won first and offers no fight

### Requirement: A Step Is Briefed Before It Is Fought

For an open step the interface SHALL show, before any fight, what the step
teaches, its budget, the types it allows, what it unlocks, and the opponent:
its units drawn on the board where they will stand, with its flag, and each
opposing type's attack, health and energy listed where they can be compared
with the player's own.

#### Scenario: Opening a step

- **WHEN** an account opens a step it may fight
- **THEN** the opponent's formation is drawn on its half of the board and its types' statistics are listed

#### Scenario: What a step unlocks is said

- **WHEN** a step that unlocks vocabulary is opened
- **THEN** the conditions and actions it unlocks are named in words

### Requirement: The Army Is Designed In The Campaign

The interface SHALL let an account add, change and remove the types of its
army, showing a type's cost as its statistics are chosen, as the armoury
does, and how many types the army may hold now. Where the army is full it
SHALL say which step makes room for another type, before a type is
attempted and not after.

#### Scenario: The cost moves with the design

- **WHEN** a type's attack, health, energy or compute is being chosen
- **THEN** the cost shown is the sum of the four as currently chosen

#### Scenario: A full army

- **WHEN** the army holds as many types as it may
- **THEN** the interface says which step makes room for another, and does not offer to add one

#### Scenario: Removing a type is confirmed

- **WHEN** an account asks to remove a type that formations use
- **THEN** it is told its units will leave those formations, and the type is removed only once it confirms

### Requirement: A Rule Program Is Built By Choosing

The interface SHALL let an account build a type's program as a list of
rules, each put together by choosing a condition and an action from those
unlocked and giving whatever number or signal they ask for. Rules SHALL be
added, removed and moved up and down, and each SHALL be read as a sentence.
The stock doctrines that are unlocked SHALL be offered as starting points.
Nothing SHALL be typed as code.

#### Scenario: Adding a rule

- **WHEN** an account adds a rule and chooses a condition and an action
- **THEN** the rule is shown in the list as a sentence, such as "when my energy is below 3, hold"

#### Scenario: Order matters and can be changed

- **WHEN** an account moves a rule above another
- **THEN** the list shows it there, and it will be tried first

#### Scenario: Only what is unlocked is offered

- **WHEN** an account chooses a condition or an action
- **THEN** it is offered those its campaign has unlocked and no other

#### Scenario: Starting from a doctrine

- **WHEN** an account chooses the hunter as a starting point
- **THEN** the list holds the hunter's rules, which it may then change

### Requirement: A Rule Program Shows What It Costs

Beside each rule the interface SHALL show the ticks its test costs and the
ticks its action costs, and for the program the most a turn can cost against
the cap the type's compute buys, as the server reports them. Where the most
a turn can cost is more than the cap it SHALL say the program can halt and
what compute would carry it.

#### Scenario: Reading the costs

- **WHEN** an account builds a program
- **THEN** each rule shows its ticks, and the most a turn can cost is shown against the type's cap

#### Scenario: Too little compute

- **WHEN** an account lowers a type's compute until the cap is less than the most a turn can cost
- **THEN** the interface says the program can halt and what compute would carry it

### Requirement: The C And The Machine Code Are Folded Beneath The Rules

Beneath a rule program the interface SHALL offer the C the rules became and
the machine code that C compiled to, each folded shut until the account
opens it, and SHALL show nothing of either while it is folded. Neither SHALL
be editable there.

#### Scenario: Opening the C

- **WHEN** an account opens the C beneath a rule program
- **THEN** it reads the C program, each rule's words a comment beside the lines it became

#### Scenario: Folded until asked

- **WHEN** an account builds a rule program and reads its costs
- **THEN** no C and no machine word is on the screen

### Requirement: A Step's Formation Is Filled In And Can Be Changed

For an open step the interface SHALL show the formation on the board as the
campaign filled it in, with the points it costs against the step's budget
and the types it uses against those the step allows. The account SHALL be
able to place, move and take back units and choose the flag carrier, by
dragging and by choosing a square. The squares it may not place on SHALL be
greyed out.

#### Scenario: A formation ready to fight

- **WHEN** an account opens a step it has not arranged
- **THEN** the board shows a formation already filled in from its types, and what it costs against the budget

#### Scenario: Rearranging

- **WHEN** an account drags a unit of the formation to another square of its half
- **THEN** the unit stands there, and it is the same unit

#### Scenario: Over the step's limits

- **WHEN** a formation costs more than the step's budget or uses more types than it allows
- **THEN** the interface says which and by how much, and does not offer to fight

### Requirement: A Step Is Fought And Its Fight Watched

The interface SHALL let an account fight an open step, SHALL say that the
fight is being fought until it is answered, and SHALL then show how it
ended - won, lost, drawn or stopped undecided and why - and open the fight
in the replay. Where the fight opened a step or made room for a type it
SHALL say so. The kept fights of a step SHALL be offered to be watched
again.

#### Scenario: Winning a step

- **WHEN** an account fights a step and wins it for the first time
- **THEN** it is told it won and in how many turns, that the next step is open and that its army has room for another type
- **AND** the fight is shown in the replay

#### Scenario: Losing a step

- **WHEN** an account fights a step and loses
- **THEN** it is told it lost and on which turn its flag fell, and the fight is shown in the replay

#### Scenario: Watching an earlier fight

- **WHEN** an account opens a step it has won
- **THEN** the fight that first won it and the latest fight are offered to be watched

### Requirement: The Replay Shows What A Program Did

Where a unit's trace is shown for a turn, the replay SHALL show the unit's
program with what ran on that turn marked. In a campaign fight it SHALL show
the rule list, each rule reading not reached, passed over, tried and passed
on, acted on or halted here. In a multiplayer game it SHALL show the
program's listing with the lines that ran marked. A mark SHALL be told by
more than colour.

#### Scenario: Why a campaign unit did what it did

- **WHEN** an account chooses one of its units on a turn of a kept fight
- **THEN** it reads the unit's rules, each saying what the turn did with it, beside the ticks and the order the trace already shows

#### Scenario: Choosing an opposing unit

- **WHEN** an account chooses an opposing unit on a turn of a kept fight
- **THEN** it reads the unit's type, attack, health, energy and square, and is told its program and how it thinks are not shown

#### Scenario: A C program in a multiplayer game

- **WHEN** a seat chooses one of its units on a turn of a resolved game
- **THEN** it reads the type's listing with the lines that ran on that turn marked

#### Scenario: A halt is shown where it happened

- **WHEN** a campaign unit's controller halted on the turn
- **THEN** the rule it halted in reads halted here

#### Scenario: Another seat's program

- **WHEN** a seat chooses a unit that is not its own
- **THEN** no program is shown, as no trace is

#### Scenario: A game recorded before lines were kept

- **WHEN** a seat chooses one of its units in a game resolved before lines were recorded
- **THEN** the listing is shown unmarked, saying the game was recorded before lines were kept

### Requirement: The Campaign Can Be Played From The Keyboard

Everything the campaign offers by pointing SHALL be reachable from the
keyboard alone: choosing a step, designing a type, building and reordering
rules, arranging a formation, fighting, and driving the replay of a fight.

#### Scenario: A step from the keyboard

- **WHEN** an account uses only the keyboard
- **THEN** it can design a type, build its rules, change their order, place its units, choose the flag carrier, fight the step and step through the replay
