# unit-program Specification

## Purpose

The controller a unit runs: a program its type carries, executed every turn
by each unit of the type against what its army knows, paying for every
instruction in energy by a published tariff. This is what makes a unit a robot
rather than a piece - it senses, thinks, orders itself, talks to its friends
and sleeps - and it is what the game was named for.

## Requirements

### Requirement: The Machine Runs Compiled Forth

The machine's program SHALL be Forth text of the word set these requirements
name, produced by the language's compiler from a type's source and stored
with the type; no player SHALL be asked to write it. The same machine code,
run against the same snapshot, memory and inbox, SHALL give the same result.

#### Scenario: Machine code is what runs

- **WHEN** a type's units think
- **THEN** they run the machine code stored with the type, not a fresh compilation of its source

#### Scenario: Forth is not a program

- **WHEN** a player sets `north move` as a program
- **THEN** it is refused, naming line 1, as C that does not parse

### Requirement: A Type Carries A Program

The system SHALL let a unit type with compute above 0 carry a program, set
during setup and fixed when its owner's setup is committed, and SHALL run it
for every unit of the type on every turn the unit is on the board, awake and
not destroyed. A program SHALL be source in the language `program-language`
defines, stored with the machine code it compiled to, and MAY be empty. A
type with compute 0 SHALL carry no program, having no controller to run one.

#### Scenario: Setting a program on a type

- **WHEN** a player sets a program on one of their types during setup
- **THEN** every unit of that type runs its machine code from the first turn of play

#### Scenario: A type with a controller and no program

- **WHEN** a type with compute above 0 carries no program
- **THEN** its units are legal and do nothing of their own accord

#### Scenario: A program on a type with no controller

- **WHEN** a player sets a program on a type with compute 0
- **THEN** it is refused, saying the type has no controller

#### Scenario: A program is fixed at commit

- **WHEN** a player's setup has been committed
- **THEN** setting a program on any of their types is refused, as redefining a type is

#### Scenario: Redefining a type replaces its program

- **WHEN** a player redefines a type under its own name during setup
- **THEN** its units run the program the redefinition carries, or none if it carries none

### Requirement: Units Of One Type Share Code And Nothing Else

Every unit of a type SHALL run the same program, and each unit SHALL have its
own stacks, memory, meter, sleep state and inbox, none of which another unit
can read or write. A program SHALL be able to tell which unit is running it,
by the unit's number among the units of its type, so that one program can
give different units different roles.

#### Scenario: Two units of one type

- **WHEN** two units of one type run their program in the same turn
- **THEN** each reads its own stacks, memory, meter, sleep state and inbox
- **AND** neither can read or write the other's

#### Scenario: A unit knows which it is

- **WHEN** the third unit of a type, in name order, runs `me`
- **THEN** it reads 2 as its number, and the first reads 0

### Requirement: Thinking Is Paid For Through The Meter

The system SHALL keep, for each unit with a controller, a tick meter whose
capacity is the ticks a point of compute buys times the type's compute. Ticks
a program spends SHALL be added to it; each time it reaches capacity the unit
SHALL pay 1 energy and the meter SHALL be reduced by its capacity, carrying
the remainder across turns, so that no tick is free. The energy SHALL be
charged in the think phase, before movement. A type SHALL still cost the sum
of its four statistics, and the ticks a point buys SHALL be one published
number for the whole game.

#### Scenario: A small program over several turns

- **WHEN** a point buys a hundred ticks and a unit with compute 2 spends 60 ticks on each of four turns
- **THEN** it pays 1 energy on the fourth turn, when the meter reaches 200
- **AND** 40 ticks carry into the fifth turn

#### Scenario: Thinking leaves less for the fare

- **WHEN** a unit with 1 energy pays 1 energy to the meter and has ordered a move whose fare is 1
- **THEN** the move is refused for want of energy, as a move the unit cannot pay for is

#### Scenario: Compute buys ticks

- **WHEN** a point buys a hundred ticks and two units run the same 300-tick program every turn, one with compute 3 and one with compute 6
- **THEN** the first pays 1 energy a turn and the second 1 energy every two turns

### Requirement: A Controller Halts At The Cap

A controller SHALL halt for the turn when its program has spent, within that
turn, the ticks a point of compute buys times the type's compute, so that
thinking never costs more than 1 energy in one turn, and SHALL halt when the
meter would charge energy the unit does not have. A halted controller SHALL
leave the unit with no order for the turn, whatever `move` it had run, and
the halt SHALL be recorded in the unit's trace with the source line it
stopped on and the machine word.

#### Scenario: Thinking within a turn

- **WHEN** a unit with compute 5 spends five times the ticks a point buys in one turn
- **THEN** it pays 1 energy and halts at that tick

#### Scenario: Thinking when the energy is gone

- **WHEN** a unit with 0 energy runs a program whose ticks would fill the meter
- **THEN** it halts at the word that would have filled it
- **AND** it gives no order this turn

#### Scenario: A halted program's order is dropped

- **WHEN** a program runs `move(NORTH)` and then halts at the cap
- **THEN** the unit holds this turn
- **AND** its trace says it halted and on which source line

### Requirement: Sleep Is How A Unit Rests

The system SHALL switch a unit's controller off for `n` turns, `n` being 1 to
100, when its program runs `sleep` with `n` on the stack; no sleep SHALL last
longer. A sleeping unit SHALL give no order, spend no ticks, and recover
energy under the rest rule like every unit standing on the board. Being in a
fight SHALL wake it: the exchange is fought on the ordinary terms, and its
controller runs again on the next turn, whatever `n` remained. Nothing else
SHALL wake a sleeper; a message SHALL NOT.

#### Scenario: Sleeping and resting

- **WHEN** a unit runs `3 sleep` on a turn and is not attacked
- **THEN** its controller does not run on the next three turns
- **AND** it recovers 2 energy on each of them, up to the energy its type was designed with

#### Scenario: The longest sleep

- **WHEN** a unit runs `100 sleep` and is never attacked
- **THEN** its controller runs again on the hundred-and-first turn, so no unit is dormant for free
- **AND** sleeping again costs it the tick of another `sleep`

#### Scenario: Woken by a blow

- **WHEN** a sleeping unit's square is contested
- **THEN** it strikes every other unit in the square if it can pay its attack, as a waking unit would
- **AND** its controller runs on the next turn

#### Scenario: A message does not wake a sleeper

- **WHEN** a friend sends a sleeping unit a message
- **THEN** the sleeper's controller does not run until its sleep ends
- **AND** the message waits in its inbox

#### Scenario: A sleeping unit pays nothing to its meter

- **WHEN** a unit sleeps for three turns
- **THEN** its meter is unchanged by them

### Requirement: The Army Shares One Map

The system SHALL keep, for each player, one map of the board as that player's
army knows it, and SHALL give every unit of the army with a controller the
same map to read. The map SHALL be updated when the turn resolves, from every
friendly unit's contact at once, and read by every controller as it stood
when the turn began. Holding it SHALL cost nothing; reading it SHALL cost the
ticks the instruction set says. A type with compute 0 SHALL contribute to the
map and read nothing from it.

#### Scenario: An enemy met by one unit is known to all

- **WHEN** one unit of an army fights an enemy on a square
- **THEN** on the next turn every controller of that army reads that square as holding that enemy, with its design and the turn it was met

#### Scenario: The map is read as the turn began

- **WHEN** a unit walks onto a square this turn
- **THEN** no controller reads the square as known until the next turn

#### Scenario: A turret feeds the map

- **WHEN** a unit of a type with compute 0 fights an enemy
- **THEN** its army's map holds that enemy from the next turn
- **AND** the turret itself reads nothing

### Requirement: A Square Is Known By Standing, Fighting Or Seeing

The map SHALL hold, for each square: that it is unknown; that it was known
empty, with the last turn a friendly unit stood on it or saw it empty; that a friend stands
on it; or that an enemy was met on it, with the turn it was met and the
attack and health its type was designed with. It SHALL hold the square of
every standing flag. A square SHALL become known only by a friendly unit
standing on it, fighting on it, or ending a turn beside it, as `visibility` says
what a unit sees: nothing further off is sensed. A square seen with no enemy on it
SHALL no longer hold one remembered there.

#### Scenario: A square walked on

- **WHEN** a friendly unit ends a turn on a square where it met nothing
- **THEN** every controller of that army reads the square as known empty, as of that turn, from the next turn on

#### Scenario: The map is not a sensor

- **WHEN** an enemy stands on a square no friendly unit has stood on, fought on or seen
- **THEN** every controller of that army reads the square as unknown

#### Scenario: Stale knowledge stays stamped

- **WHEN** an enemy was met on a square five turns ago and no friendly unit has stood there or seen it since
- **THEN** the map still reads the square as holding that enemy, met five turns ago
- **AND** a program can tell how old the sighting is from the turn it reads

#### Scenario: Friends are always on the map

- **WHEN** a controller reads the square of any of its army's units
- **THEN** it reads a friend there, as of the turn being resolved

#### Scenario: An enemy seen beside a unit

- **WHEN** a turn ends with an enemy on a square beside a friendly unit
- **THEN** from the next turn every controller of that army reads that square as holding that enemy, with its design and that turn

#### Scenario: An empty square seen

- **WHEN** a friendly unit ends a turn beside a square that nothing stands on
- **THEN** from the next turn every controller of that army reads the square as known empty, as of that turn

#### Scenario: A remembered enemy that has gone

- **WHEN** the map holds an enemy on a square and a friendly unit ends a turn beside that square with no enemy on it
- **THEN** the map no longer holds an enemy there

#### Scenario: Seeing is not fighting

- **WHEN** a unit ended last turn beside an enemy and fought nothing
- **THEN** `contact` gives -1 -1 -1 -1
- **AND** `nearest-enemy` gives that enemy's square

### Requirement: The Radio Carries Three Words

The system SHALL deliver a message a program sends with `say` to the named
friendly unit, or to every friendly unit with a controller when sent to
`all`, anywhere on the board, at the start of the next turn's think phase. A
message SHALL be three cells and nothing else. A message to a unit that is
not the sender's, or does not exist, SHALL be dropped and recorded in the
sender's trace.

#### Scenario: A targeted message

- **WHEN** a unit's program runs `7 3 5 say runner1` on turn 4
- **THEN** on turn 5 the friendly unit `runner1` reads 7, 3, 5 from its inbox
- **AND** no other unit does

#### Scenario: A broadcast

- **WHEN** a unit's program runs `1 0 0 say all`
- **THEN** on the next turn every friendly unit with a controller has that message in its inbox
- **AND** no enemy unit does

#### Scenario: A message to an enemy

- **WHEN** a program names an enemy unit as the recipient
- **THEN** nothing is delivered
- **AND** the sender's trace records the message as dropped

### Requirement: The Inbox Persists And Is Ordered

Each unit's inbox SHALL hold every message delivered to it until it is read
with `recv` or discarded with `flush`, without limit and without expiry.
Messages SHALL be delivered in a settled order: by the turn they were sent,
then by the sender's name, then in the order the sender's program said them.

#### Scenario: The inbox persists

- **WHEN** a unit is sent four messages over four turns and reads none of them
- **THEN** on the fifth turn `recv` returns them one at a time, oldest first

#### Scenario: Messages arrive in a settled order

- **WHEN** two friends each send a unit a message on the same turn
- **THEN** the unit reads the one from the sender with the lower name first, whichever program ran first

#### Scenario: A sleeper's inbox fills

- **WHEN** a unit sleeps three turns and is sent a message on each
- **THEN** on waking it reads all three, oldest first

### Requirement: The Controller Trace Is Kept For Its Owner

The system SHALL record, for every unit with a controller on every turn, what
its controller did, as part of the game's record, readable by the unit's
owner and by the observer and by no other seat. Neither a type's program nor
its compute SHALL be readable by another seat: contact discloses a type's
attack, health and energy, and nothing discloses how it thinks.

#### Scenario: Reading a unit's trace

- **WHEN** a seat reads the record of a turn
- **THEN** for each of its own units it reads the ticks spent, the energy charged, the order given, the messages said and any dropped, whether it slept and for how long, whether it was woken, and whether it halted

#### Scenario: A halt is traced

- **WHEN** a controller halts, at the cap or at a fault
- **THEN** its owner reads, against that turn, that it halted and on which line of the source, and the machine word is kept for whoever asks for the machine code

#### Scenario: Another seat's trace is withheld

- **WHEN** a seat reads the record of a turn
- **THEN** nothing of any other seat's controllers is in it: not their ticks, their orders, their words, their programs or the lines they ran

### Requirement: A Program May Call A Subroutine

`: name ... ;` SHALL define `name` as a subroutine: `name` (1 tick) runs its
body; `;` and `exit` (1 tick each) return to the word after the use. Calls
SHALL nest sixteen deep on the return stack, which `>r` shares; a seventeenth
call, or a `>r` that would overfill it, SHALL halt the controller as a fault.
`exit` outside a definition SHALL end the run. A definition SHALL NOT hold
another or use its own name; the compiler SHALL emit a function as one
definition and refuse what breaks these rules.

#### Scenario: A call and a return

- **WHEN** a program defines `: step north move ;` and runs `step`
- **THEN** the body runs and the program continues at the word after `step`
- **AND** the use and the `;` cost 1 tick each, and what runs between them costs what it costs

#### Scenario: Calls nest

- **WHEN** a definition uses another defined word
- **THEN** each return comes back to the word after the use that reached it

#### Scenario: An early return

- **WHEN** a definition runs `exit` inside an `if ... then`
- **THEN** the rest of the definition is skipped and the program continues after the use

#### Scenario: A stray return

- **WHEN** a program runs `exit` outside any definition
- **THEN** the run ends, as at `halt`, keeping whatever order it had set

#### Scenario: Calls too deep

- **WHEN** a program's seventeenth nested call is reached
- **THEN** the controller halts at that use, the unit has no order this turn, and the trace records the halt

#### Scenario: The stack does not outlive the run

- **WHEN** a program ends a run inside a definition, by `halt` or `sleep`
- **THEN** the next run begins with nothing to return to

#### Scenario: A definition inside a definition

- **WHEN** a program opens a `:` before the last one's `;`
- **THEN** it is refused when it is set, naming the line

### Requirement: A Controller Is A Stack Machine

A unit's controller SHALL be a stack machine with no registers: a data stack
of 32 cells and a return stack of 16 cells, both empty when a run begins and
discarded when it ends, and the memory the requirement below defines. A
sensor SHALL push its answer onto the data stack and an actuator SHALL take
its arguments from it, so that every value a program handles is on a stack
or in memory.

#### Scenario: A sensor pushes and an actuator pops

- **WHEN** a program runs `pos drop drop north move`
- **THEN** `pos` leaves the unit's x and y on the stack, the two `drop`s remove them, and `move` takes `north` from the stack as its direction

#### Scenario: The stacks do not outlive the run

- **WHEN** a run ends with three cells left on the data stack
- **THEN** the next run of that unit begins with both stacks empty

### Requirement: A Cell Is Thirty-Two Bits

Every value a program handles SHALL be a cell: a 32-bit two's-complement
integer from -2147483648 to 2147483647. Arithmetic SHALL wrap within that
range. `/` and `mod` SHALL round toward zero and agree with each other, so
that `a b / b * a b mod +` is `a`; dividing by zero SHALL give 0 and SHALL
NOT halt. A number in the source that does not fit a cell SHALL be refused
when the program is set.

#### Scenario: Arithmetic wraps

- **WHEN** a program runs `2147483647 1+`
- **THEN** the stack holds -2147483648

#### Scenario: Division rounds toward zero

- **WHEN** a program runs `-7 2 /` and then `-7 2 mod`
- **THEN** the stack holds -3 and -1

#### Scenario: Division by zero

- **WHEN** a program runs `5 0 /`
- **THEN** the stack holds 0 and the run continues

#### Scenario: A number too big for a cell

- **WHEN** a program's source contains `4294967296`
- **THEN** it is refused when it is set, naming the line

### Requirement: Memory Is A Thousand And Twenty-Four Cells

Each unit SHALL have a memory of 1024 cells addressed 0 to 1023, every cell
0 when the unit is deployed and each keeping its value from turn to turn
until the program writes it. `@` SHALL replace the address on the stack
with the cell's value and `!` SHALL store the value beneath the address
into the cell, each at 1 tick. An address outside the memory SHALL halt the
controller as a fault.

#### Scenario: Memory persists

- **WHEN** a program runs `7 100 !` on one turn and `100 @` on the next
- **THEN** the stack holds 7

#### Scenario: Memory starts cleared

- **WHEN** a unit's program reads any cell on the first turn of play
- **THEN** it reads 0

#### Scenario: An address off the end

- **WHEN** a program runs `1024 @`
- **THEN** the controller halts at `@`, the unit has no order this turn, and the trace records the halt

### Requirement: Flags Are Minus One And Zero

A comparison SHALL push -1 for true and 0 for false, and every word that
tests a flag SHALL treat any value other than 0 as true, so that flags
combine with `and`, `or` and `invert` and a sensor's answer can be tested
without comparing it.

#### Scenario: A true comparison

- **WHEN** a program runs `3 3 =`
- **THEN** the stack holds -1

#### Scenario: Anything but zero is true

- **WHEN** a program runs `7 if north move then`
- **THEN** the unit's order is north

### Requirement: A Fault Halts The Controller

Taking from an empty data stack, pushing onto a full one, overfilling the
return stack and addressing memory outside 0 to 1023 SHALL each halt the
controller for the turn at the word that caused it, as reaching the cap
does: the word is not charged, the unit gives no order, and the halt is
recorded in the trace with the word and its source line.

#### Scenario: Taking from an empty stack

- **WHEN** a program runs `drop` with nothing on the stack
- **THEN** the controller halts at `drop` and the unit has no order this turn

#### Scenario: Overflowing the data stack

- **WHEN** a program pushes a thirty-third cell
- **THEN** the controller halts at the word that pushed it

#### Scenario: A fault drops the order

- **WHEN** a program runs `north move` and then faults
- **THEN** the unit holds this turn
- **AND** its trace says it halted, at which word and on which line

### Requirement: Every Word Has One Published Cost

The system SHALL execute exactly the words the requirements below name, each
costing the ticks they state, and SHALL charge no word by what it returns,
by the turn, or by the board. A number, a constant's name and a variable's
name SHALL cost 1 tick each. Nothing in the set SHALL read anything but the
board as the turn began, the army's map, the flags and the unit's own
stacks, memory and inbox; nothing SHALL yield a random number or the clock.

#### Scenario: A sensor's cost does not depend on its answer

- **WHEN** `nearest-enemy` is run with twelve enemies on the map and again with none
- **THEN** it costs 4 ticks both times

#### Scenario: The same board gives the same orders

- **WHEN** the same program is run twice against the same snapshot, memory and inbox
- **THEN** it gives the same order, says the same words, and spends the same ticks

#### Scenario: A loop costs what it runs

- **WHEN** a `begin ... until` loop goes round ten times
- **THEN** the ten `until`s and everything inside them are counted in the ticks

#### Scenario: A line is priced by its words

- **WHEN** a line of machine code reads `pos dist 3 <`
- **THEN** its cost is 4 ticks: 1 for each word, and a source line is priced by the words compiled from it

### Requirement: The Stack Words

`dup drop swap over rot nip tuck 2dup 2drop 2swap` SHALL rearrange the data
stack as the words of that name do in Forth, and `>r` and `r>` SHALL move
the top cell to the return stack and back, each costing 1 tick.

#### Scenario: Rearranging the stack

- **WHEN** a program runs `1 2 3 rot`
- **THEN** the stack holds 2 3 1, top last, and the line cost 4 ticks

#### Scenario: Keeping a value aside

- **WHEN** a program runs `5 >r 1 2 + r>`
- **THEN** the stack holds 3 5

### Requirement: The Arithmetic And Logic Words

`+ - 1+ 1- negate abs sign min max` SHALL cost 1 tick each and `* / mod`
SHALL cost 2. `sign` SHALL leave -1, 0 or 1. `and or xor` SHALL be bitwise
and `invert` SHALL flip every bit, each at 1 tick.

#### Scenario: Arithmetic

- **WHEN** a program runs `7 3 - abs negate`
- **THEN** the stack holds -4 and the line cost 5 ticks

#### Scenario: Multiplication costs two

- **WHEN** a program runs `6 7 *`
- **THEN** the stack holds 42 and the line cost 4 ticks

#### Scenario: Flags combine

- **WHEN** a program runs `true false or invert`
- **THEN** the stack holds 0

### Requirement: The Comparison Words

`= <> < >` SHALL compare the two top cells and `0= 0<` SHALL test the top
cell against zero, each replacing what it compares with a flag at 1 tick.

#### Scenario: Comparing

- **WHEN** a program runs `2 5 <` and then `0 0=`
- **THEN** the stack holds -1 -1

### Requirement: The Defining Words

`n constant name`, `variable name` and `create name n allot`, with `n` a
number, SHALL be compile-time and cost no ticks. `constant` SHALL make
`name` push `n`; `variable` SHALL give `name` the lowest memory cell no
definition has taken and `create ... allot` the lowest `n` such cells, so
that `name` pushes the address. Defining a name twice, redefining a built-in
word, or defining more cells than the memory holds SHALL be refused.

#### Scenario: A variable

- **WHEN** a program's first definition is `variable count` and it runs `count @ 1+ count !`
- **THEN** cell 0 is one more than it was, and the line cost 5 ticks

#### Scenario: A constant

- **WHEN** a program defines `20 constant patience` and runs `patience`
- **THEN** the stack holds 20 and the use cost 1 tick

#### Scenario: An array

- **WHEN** a program defines `variable a` then `create seen 8 allot` and runs `seen 3 +`
- **THEN** the stack holds 4, the address of the fourth cell of `seen`

#### Scenario: Too much memory

- **WHEN** a program's variables and arrays come to more than 1024 cells
- **THEN** it is refused when it is set, naming the line that passed the bound

### Requirement: The Built-In Constants

`north east south west` SHALL be 1 to 4, `unknown empty friend enemy
off-board` 0 to 4, and `true false` -1 and 0, each costing 1 tick as a
number does.

#### Scenario: A direction by name

- **WHEN** a program runs `east move`
- **THEN** the unit's order is east and the line cost 2 ticks

### Requirement: The Control Words

`if ... then`, `if ... else ... then`, `begin ... until`, `begin ... again`
and `begin ... while ... repeat` SHALL branch as in Forth, `if`, `until` and
`while` taking a flag. `if else until again while repeat` SHALL cost 1 tick
each time they are passed; `then` and `begin` SHALL cost nothing. `halt`
SHALL end the run at no cost, keeping the order. A structure left open or
closed without being opened SHALL be refused.

#### Scenario: A conditional

- **WHEN** a program runs `energy 3 < if 1 sleep else north move then`
- **THEN** a unit with 2 energy sleeps a turn and a unit with 5 moves north

#### Scenario: A counted loop

- **WHEN** a program runs `3 begin 1- dup 0= until drop`
- **THEN** the loop runs three times and the line costs 14 ticks

#### Scenario: An unbalanced structure

- **WHEN** a program has an `if` with no `then`
- **THEN** it is refused when it is set, naming the line of the `if`

#### Scenario: A program that would loop

- **WHEN** a program's only path is `begin again`
- **THEN** it is accepted; the cap stops it when it runs

### Requirement: The Sensors

`pos ( -- x y )`, `health`, `energy`, `flag?` (-1 if I carry the flag),
`me` (my number among my type's units), `turn`, `extent ( -- w h )` and
`dist ( x y -- n )`, the Manhattan distance from my square, SHALL cost 1
tick. `my-flag` and `enemy-flag ( -- x y )`, giving -1 -1 if there is none,
and `contact ( -- x y attack health )`, giving -1 -1 -1 -1 if I fought
nothing last turn, SHALL cost 2.

#### Scenario: Reading myself

- **WHEN** the third unit of a type, in name order, runs `me`
- **THEN** the stack holds 2, and the first unit's holds 0

#### Scenario: The flags

- **WHEN** a program runs `enemy-flag` with two standing enemy flags
- **THEN** the stack holds the square of the nearer, and the line cost 2 ticks

#### Scenario: Last turn's fight

- **WHEN** a unit that fought an enemy last turn runs `contact`
- **THEN** the stack holds that enemy's square, its attack and its health

### Requirement: The Map Words

`map ( x y -- kind turn )` SHALL give a square's kind - 0 unknown, 1 known
empty, 2 friend, 3 enemy, 4 off the board - and the turn it was last known,
at 3 ticks. `enemy-at ( x y -- attack health )` SHALL give the design of the
enemy remembered on a square, or -1 -1, at 3. `nearest-friend`,
`nearest-enemy` and `nearest-unknown ( -- x y d )` SHALL give the nearest
such square to mine and its distance, or -1 -1 -1 if none, at 4.

#### Scenario: Reading a square

- **WHEN** a program runs `3 4 map` for a square an enemy was met on at turn 9
- **THEN** the stack holds `enemy` and 9

#### Scenario: Nearest is settled by position

- **WHEN** two squares are equally near
- **THEN** every `nearest-` word and `enemy-flag` answers the one in the row nearer the seat's own edge of the board - row 0 for the player placed nearer it, the last row for the other - then the one with the lower x, so that the two seats of a mirror make mirrored choices

#### Scenario: Nothing to find

- **WHEN** a program runs `nearest-unknown` with every square known
- **THEN** the stack holds -1 -1 -1

### Requirement: The Radio Words

`say name ( w1 w2 w3 -- )` SHALL send the three cells to the friend whose
name follows `say` in the source, or to every friendly controller when that
name is `all`, at 5 ticks; a `say` with no name after it SHALL be refused
when the program is set. `recv ( -- w1 w2 w3 flag )` SHALL give the oldest
unread message and -1, or four zeros if there is none, at 2 ticks; `flush`
SHALL discard every unread message at 1.

#### Scenario: Saying

- **WHEN** a program runs `7 3 5 say runner1`
- **THEN** `runner1` is sent 7, 3, 5 and the line cost 8 ticks

#### Scenario: Receiving nothing

- **WHEN** a program runs `recv` with an empty inbox
- **THEN** the stack holds 0 0 0 0

#### Scenario: Say without a name

- **WHEN** a program's last word is `say`
- **THEN** it is refused when it is set, naming the line

### Requirement: The Actuators

`move ( dir -- )` SHALL set this turn's order to the direction 1 to 4 taken
from the stack, a later `move` replacing an earlier, and SHALL set no order
for any other value; `hold` SHALL set the order to hold; each costs 1 tick.
`sleep ( n -- )` SHALL end the run and switch the controller off for `n`
turns at 1 tick, an `n` below 1 counting as 1 and above 100 as 100.

#### Scenario: Moving

- **WHEN** a program runs `south move north move`
- **THEN** the unit's order is north

#### Scenario: A direction that is not one

- **WHEN** a program runs `9 move`
- **THEN** the unit's order is unchanged and the run continues

#### Scenario: A sleep beyond the longest

- **WHEN** a program runs `500 sleep`
- **THEN** the unit sleeps 100 turns

### Requirement: The Lines A Controller Ran Are Kept With Its Trace

The record SHALL say, with each controller trace, which lines of the
program's source the controller ran on that turn, readable by whoever may
read the trace and by no one else. Recording them SHALL change nothing a run
does: not its ticks, its energy, its order, its messages or its memory.

#### Scenario: The lines that ran are traced

- **WHEN** a seat reads the record of a turn
- **THEN** for each of its own units it reads which lines of the type's program the controller ran on that turn, and a line the run never reached is not among them

#### Scenario: A sleeping unit ran nothing

- **WHEN** a unit sleeps through a turn without being woken
- **THEN** its trace for that turn names no line as run

#### Scenario: Recording changes nothing

- **WHEN** the same game is resolved with the lines recorded and without
- **THEN** every turn's board, events, ticks, energy, orders and messages are the same

#### Scenario: A game recorded before lines were kept

- **WHEN** a seat reads a turn of a game resolved before lines were recorded
- **THEN** the trace is read as it always was, and says nothing of which lines ran
