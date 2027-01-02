# rule-programs Specification

## Purpose

The language a campaign player programs a type in: an ordered list of
condition-and-action rules chosen from a fixed vocabulary, what each
condition and action means, the C a rule list becomes, what it costs, and
what a turn's run did with each rule.

## Requirements

### Requirement: A Rule Program Is An Ordered List Of Rules

A rule program SHALL be an ordered list of rules, each one condition and one
action from the vocabulary with whatever number, signal, squad, order or place they ask for. It
SHALL be put together by choosing, and nothing in it SHALL be typed as code.
It MAY be empty and SHALL hold no more than sixteen rules. A type with
compute 0 SHALL carry none, having no controller to run one.

#### Scenario: Building a rule

- **WHEN** a player chooses the condition `my energy is below` with the number 3 and the action `hold`
- **THEN** the program holds the rule "when my energy is below 3, hold"

#### Scenario: An empty program

- **WHEN** a type with compute above 0 carries a program of no rules
- **THEN** its units are legal and give no order of their own accord

#### Scenario: Too many rules

- **WHEN** a seventeenth rule is added to a program
- **THEN** it is refused, saying a program holds sixteen rules at most

#### Scenario: A type with no controller

- **WHEN** a rule program is given to a type with compute 0
- **THEN** it is refused, saying the type has no controller

### Requirement: The First Rule That Settles The Turn Decides It

Each turn a unit SHALL try its rules in order. A rule whose condition does
not hold SHALL be passed over. A rule whose condition holds SHALL have its
action tried, and an action that settles the turn - a step, a hold or a
sleep - SHALL end the turn's thinking, so that no later rule is tried or
paid for. A program none of whose rules settles the turn SHALL leave the
unit with no order.

#### Scenario: The first rule that holds acts

- **WHEN** a unit with 1 energy runs "when my energy is below 3, hold" followed by "always, step forward, not onto my own"
- **THEN** it holds, and the second rule is neither tried nor paid for

#### Scenario: A rule that does not hold is passed over

- **WHEN** a unit with 5 energy runs the same program
- **THEN** the first rule is passed over and the unit orders a step forward

#### Scenario: Nothing settles the turn

- **WHEN** no rule of a program holds
- **THEN** the unit gives no order this turn

### Requirement: An Action That Cannot Be Carried Out Passes On

A step that has no square it may take SHALL NOT settle the turn: the rule
SHALL pass on and the next rule SHALL be tried. Telling SHALL never settle
the turn, so that a unit may tell and then act.

#### Scenario: A blocked step passes on

- **WHEN** a unit runs "always, step forward, not onto my own" followed by "always, hold" with one of its own on the square ahead
- **THEN** the step is not ordered and the unit holds

#### Scenario: Telling and then acting

- **WHEN** a unit runs "when I fought last turn, tell everyone alarm" followed by "always, hold" on the turn after a fight
- **THEN** its friends are sent the signal and the unit holds

### Requirement: Conditions About The Unit Itself

The vocabulary SHALL hold these conditions: `always`, which holds every
turn; `my energy is below` an amount, the amount being a number, a step (the
type's move fare) or a step and a strike (the fare plus the type's attack);
`my health is below` a number; `I carry the flag`; `I fought last turn`; and
`I am number N of my type`, numbering the type's units from 1 in name order.

#### Scenario: A named amount follows the type

- **WHEN** a type whose move fare is 2 and whose attack is 3 uses `my energy is below a step and a strike`
- **THEN** the condition holds for a unit with 4 energy and not for one with 5

#### Scenario: A fight is remembered for one turn

- **WHEN** a unit fought an enemy on turn 6
- **THEN** `I fought last turn` holds on turn 7 and not on turn 8

#### Scenario: One program, different roles

- **WHEN** three units of a type run a rule beginning `I am number 1 of my type`
- **THEN** it holds for the first in name order and for neither of the others

### Requirement: Conditions About What The Army Knows

The vocabulary SHALL hold these conditions, each read from the army's map
and the flags as the turn began: `one of my own is ahead of me`, ahead being
the next square towards the enemy's edge; `an enemy is known within N
squares`; `the enemy flag is within N squares`; `no enemy flag is left`; and
`nothing unknown is left`. Distance SHALL be counted in steps.

#### Scenario: A friend ahead

- **WHEN** one of a unit's own stands on the next square towards the enemy's edge
- **THEN** `one of my own is ahead of me` holds, for either seat

#### Scenario: Only a known enemy counts

- **WHEN** an enemy stands two squares away on a square the army has never stood or fought on
- **THEN** `an enemy is known within 3 squares` does not hold

#### Scenario: The flag is always known

- **WHEN** an enemy flag stands four steps from a unit that has met no enemy
- **THEN** `the enemy flag is within 4 squares` holds

### Requirement: Steps That Fight

The vocabulary SHALL hold the actions `step forward, not onto my own`,
`step back, not onto my own`, `step left, not onto my own`, `step right,
not onto my own`, `step towards the enemy flag, not onto my own`, `step
towards my flag, not onto my own` and `step towards the nearest known
enemy, not onto my own`. Left and right SHALL be as the unit faces the
enemy's edge. Each SHALL order one step and settle the turn. None SHALL
step onto a square one of the unit's own stands on, or off the board, and
each SHALL say so in its words; any other square may be taken, an enemy's
included. A step towards a square SHALL try the direction of the longer gap
first and then the other.

#### Scenario: Left is as the unit faces

- **WHEN** a unit of the bottom seat and a unit of the top seat each run `step left, not onto my own`
- **THEN** the first orders a step west and the second a step east

#### Scenario: Forward is towards the enemy's edge

- **WHEN** units of both seats run `step forward, not onto my own`
- **THEN** each orders a step towards the other's edge of the board

#### Scenario: Going round its own

- **WHEN** a unit runs `step towards the enemy flag, not onto my own` with one of its own on the square in the direction of the longer gap
- **THEN** it orders a step in the other direction towards the flag

#### Scenario: Walking into an enemy

- **WHEN** the square towards the enemy flag holds a known enemy
- **THEN** the unit orders the step onto it

#### Scenario: Nothing to walk at

- **WHEN** a unit runs `step towards the enemy flag, not onto my own` and no enemy flag is left
- **THEN** no step is ordered and the rule passes on

### Requirement: Every Move Has A Forced Twin

Every move that will not go onto one of the unit's own - the steps that
fight and the steps that avoid - SHALL have a forced twin whose words are
the move's with `even onto my own` in place of `not onto my own`. The twin
SHALL do what its move does in every situation but one: where its move
would pass on, or try another square, because one of the unit's own stands
on the square, the twin SHALL order the step onto it. A friend that moves
off that square the same turn SHALL make way; one that does not SHALL be
fought, as any two units ordered onto one square are. A twin SHALL never
step onto the unit's own square or off the board. A twin SHALL be unlocked
by the step that unlocks its move, and not before step 2.

#### Scenario: Mirrors where no friend is in the way

- **WHEN** a move and its twin are run by units of either seat, in the middle of the board and at its edges, with and without an enemy known, and none of the unit's own nearby
- **THEN** both give the same order and their rules read the same

#### Scenario: A forced step goes onto its own

- **WHEN** a unit runs "always, step forward, even onto my own" followed by "always, hold" with one of its own on the square ahead
- **THEN** the first rule is acted on and the unit orders the step

### Requirement: Steps That Avoid

The vocabulary SHALL hold the actions `explore, not onto my own`, a step
towards the nearest square the army knows nothing of, and `step away from
the nearest known enemy, not onto my own`. Each SHALL step only onto a
square the army's map calls unknown or empty, and so never onto one of the
unit's own. `explore` SHALL try a step aside when the way towards is closed, and
SHALL sleep as long as a unit may when nothing unknown is left or when
twenty turns have brought the unit no nearer.

#### Scenario: A careful step

- **WHEN** a unit runs `explore, not onto my own` and the square towards the nearest unknown holds a known enemy
- **THEN** it does not step onto that square, and tries another

#### Scenario: Nothing left to find

- **WHEN** a unit runs `explore, not onto my own` with every square known
- **THEN** it sleeps as long as a unit may

#### Scenario: Out of reach

- **WHEN** twenty turns of `explore, not onto my own` have brought a unit no nearer to an unknown square
- **THEN** it sleeps as long as a unit may rather than pace

### Requirement: Waiting And Sleeping

The vocabulary SHALL hold the actions `hold`, which keeps the unit where it
is for the turn; `sleep N turns`, N being 1 to the longest sleep the game
allows; and `sleep as long as I may`. Each SHALL settle the turn, and a
sleep SHALL be the sleep `unit-program` defines: it costs no thinking while
it lasts and a blow ends it.

#### Scenario: Holding is not sleeping

- **WHEN** a unit runs `hold` on one turn
- **THEN** its rules are tried again on the next

#### Scenario: Sleeping

- **WHEN** a unit runs `sleep 3 turns` and is not attacked
- **THEN** its rules are not tried on the next three turns

### Requirement: Signals Between Units

The vocabulary SHALL hold the action `tell everyone` a signal, which sends
that signal to every friendly unit with a controller, and the condition `I
heard` a signal, which holds when that signal was among the messages waiting
when the unit began to think this turn. A signal SHALL be one of a small
fixed set of named words. A program that uses `I heard` SHALL empty its
inbox every turn it runs.

#### Scenario: A signal is heard next turn

- **WHEN** one unit tells everyone `alarm` on turn 4
- **THEN** `I heard alarm` holds for each awake friend on turn 5 and not on turn 6

#### Scenario: A sleeper hears on waking

- **WHEN** a unit is told `alarm` while asleep
- **THEN** it is not woken, and `I heard alarm` holds on the turn it next thinks

### Requirement: A Unit Hears The First Eight Messages Waiting

A unit SHALL hear the signals among the first eight messages that were
waiting when it began to think, or the first sixteen where its program asks how a
squad is. A signal that was only among later messages
SHALL NOT be heard, that turn or after.

#### Scenario: More messages wait than a unit can read

- **WHEN** nine messages are waiting for a unit and only the ninth is `alarm`
- **THEN** `I heard alarm` does not hold, and the inbox is empty when the unit has thought

#### Scenario: Eight messages are all read

- **WHEN** eight messages are waiting for a unit and only the eighth is `alarm`
- **THEN** `I heard alarm` holds

### Requirement: A Rule List Becomes C

A rule list SHALL be turned into C against `unit.h` and compiled by the
game's own compiler, so that a unit runs an ordinary program under the
published tariff. The same rules for the same type, in a formation of the
same types and units, SHALL always become the same C. Every rule list the vocabulary allows SHALL compile, and what it
becomes SHALL hold no loop.

#### Scenario: Any rule list compiles

- **WHEN** a program is built from any conditions and actions of the vocabulary, up to sixteen rules
- **THEN** the game's compiler accepts what it becomes

#### Scenario: A C compiler agrees

- **WHEN** the C a rule list became is given to an ordinary C compiler with `unit.h` on its include path
- **THEN** it compiles without an error or a warning

#### Scenario: The same rules, the same C

- **WHEN** one rule list is turned into C twice for one type and one formation
- **THEN** the two texts are the same

#### Scenario: Cards that name no squad

- **WHEN** a program with no card of `command-cards` is turned into C for two different formations
- **THEN** the two texts are the same

### Requirement: Each Rule Shows What It Costs

For a rule list and the type that carries it the system SHALL say, in ticks,
what each rule costs to test and what its action costs to carry out, the
most a turn of the program can cost, and the cap the type's compute buys. It
SHALL say when the most a turn can cost is more than the cap, since such a
program can halt.

#### Scenario: Pricing a rule

- **WHEN** a player builds "when my energy is below 3, hold"
- **THEN** the rule shows the ticks of its test and the ticks of its action

#### Scenario: The most a turn can cost is never exceeded

- **WHEN** any unit runs any rule program on any turn
- **THEN** it spends no more ticks than the most that program was said to cost

#### Scenario: Too much thinking for the compute

- **WHEN** the most a turn of a program can cost is more than the type's cap
- **THEN** the player is told the program can halt and what compute would carry it

### Requirement: What A Turn Did With Each Rule

For a unit's run on a turn the system SHALL say of each rule of its program
whether it was not reached, passed over, tried and passed on, or acted on,
worked out from the lines the unit's trace records as run. A run that halted
SHALL name the rule it halted in.

#### Scenario: Reading a turn

- **WHEN** a unit with 5 energy runs "when my energy is below 3, hold", "always, step forward, not onto my own", "always, hold" with the way ahead clear
- **THEN** the first rule reads passed over, the second acted on and the third not reached

#### Scenario: A rule that could not act

- **WHEN** the same unit has one of its own ahead
- **THEN** the second rule reads tried and passed on and the third acted on

#### Scenario: A halt

- **WHEN** a unit's run halts at the cap while its third rule is being tried
- **THEN** the third rule reads halted here and the unit gave no order

### Requirement: The Stock Doctrines Are Offered As Rule Lists

The hunter, explorer, vanguard and warden SHALL each be offered as a rule
list a player may give a type and then change. Each SHALL keep the doctrine
`default-army` states for the stock program of its name, and SHALL be
offered once every condition and action it uses is unlocked.

#### Scenario: The hunter as rules

- **WHEN** a type is given the hunter's rule list
- **THEN** its units walk at the enemy flag round their own, and sleep a turn when they cannot afford a step and a strike or when their own stand both ways round

#### Scenario: Changing a doctrine

- **WHEN** a player gives a type the vanguard's rule list and removes a rule
- **THEN** the type carries the list as changed, and the vanguard offered to other types is as it was

### Requirement: The C And The Machine Code Are Read On Request

The C a type's rule list became, and the machine code that C compiled to,
SHALL be readable by the type's owner on request and shown nowhere unasked.
What is shown SHALL be what the type's units run. Neither SHALL be editable
where a rule program is built.

#### Scenario: Asking for the C

- **WHEN** an owner asks for the C of a type that carries a rule program
- **THEN** they read a C program in which each rule's words stand as a comment beside the lines it became

#### Scenario: Not shown unasked

- **WHEN** an owner builds a rule program and reads its costs
- **THEN** no C and no machine word is shown until they ask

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
- **THEN** nothing is said of any of their rules

#### Scenario: Below a wider condition

- **WHEN** "when my energy is below 5, sleep 1 turn" is above "when my energy is below 3, hold"
- **THEN** the lower is said never to act, because of the upper

#### Scenario: Below a narrower condition

- **WHEN** "when my energy is below 3, hold" is above "when my energy is below 5, sleep 1 turn"
- **THEN** neither is said never to act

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
