# The Rule Language: Programming Units Without Writing C

A unit type in the campaign is programmed with a list of rules. A rule is a
sentence:

> when **my energy is below a step and a strike**, **sleep 1 turn**

The half after *when* is a **condition** and the half after the comma is an
**action**. You choose each from a short vocabulary, which grows as you climb
the campaign's ladder. Nothing is typed but the odd number.

A rule list is not a second kind of program. The game turns it into the same C
a player in the ordinary game would write, compiles it with the same compiler
and charges it the same ticks; the C is shown beside the rules for anyone who
wants to read it, and `PROGRAMMING_GUIDE.md` is the guide to that language.
This document is the guide to the rules. It was checked against
`src/board_game_concept/domain/rule_program.py`, and
`tests/test_rule_language_guide.py` holds every entry and every price in the
table below to that module, so that what you read here is what the game does.
The requirements behind it are the `rule-programs` specification under
`openspec/`.

---

## 1. How a unit reads its rules

Each turn a unit that is awake starts at the top of its list and works down.
With each rule it does one of three things.

1. **It passes the rule over.** The condition does not hold, so the action is
   not tried, and the unit goes on to the next rule. The test is paid for; the
   action is not.
2. **It tries the rule and passes on.** The condition holds, but the action
   does not settle the turn, so the unit goes on to the next rule. That
   happens two ways. A step with no square it may take passes on: *step
   forward* with one of your own on the square ahead, or with the edge of the
   board there, gives no order. And *tell everyone* never settles a turn, so
   that a unit may tell and then act.
3. **It acts on the rule.** The condition holds and the action settles the
   turn: a step is ordered, or the unit holds, or it goes to sleep. The
   turn's thinking ends there. No later rule is tried, and none is paid for.

A unit that gets to the bottom of its list without a rule settling the turn
gives no order: it stands where it is, awake.

So the order of the rules is the program. Put the rule that must win first,
and end with a rule that always holds if the unit should never be left without
an order. Passing on is what lets one rule say *step towards the enemy flag*
without a rule for each way of being blocked: when the step cannot be taken
the next rule gets its turn.

When you watch a fight back, each of a unit's rules carries one of these
marks for the turn on show: *passed over*, *tried and passed on*, *acted on*
- or *not reached*, for a rule below the one that settled the turn, and
*halted here*, for the rule a unit was in when its ticks ran out.

## 2. What a rule list costs

Thinking is paid for in ticks, and a type's **compute** buys a cap of 100
ticks a turn for each point. A unit that reaches its cap is halted where it
stands in its list, with whatever order it had given by then, which is
usually none.

Every entry has a price, in the table below: the most ticks it can cost. The
price of a program is the most one turn can cost it - every test the unit
could reach, and the dearest thing it could then do. The army screen works
that out for the type as you edit, says whether it fits under the type's cap,
and says what compute would carry it when it does not. A turn usually costs
less than the price: a rule that settles the turn early leaves the rest of
the list unpaid for.

A list holds sixteen rules at most.

## 3. The vocabulary

The price is in ticks. The step is the rung of the ladder whose win unlocks
the entry; once unlocked it is yours for every type, at every step.

| Kind | Entry | Step | Price | What it means |
|---|---|---|---|---|
| condition | always | 1 | 2 | Holds every turn. |
| action | step forward, not onto my own | 1 | 75 | One step towards the enemy's edge of the board. Passes on when one of your own is on that square, or the board ends there. An enemy on it is stepped onto, which is a fight. |
| condition | my energy is below *amount* | 1 | 4 | Holds when the unit's energy is less than the amount: a number from 1 to 100, or *a step*, or *a step and a strike* (see below). |
| action | sleep *N* turns | 1 | 2 | Sleep for 1 to 100 turns. A sleeping unit does not think and does not pay for thought; it is woken early by a fight on its square. |
| action | hold | 2 | 2 | Stand on this square, awake. Settles the turn. |
| action | step forward, even onto my own | 2 | 83 | The same as *step forward, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | step towards the enemy flag, not onto my own | 3 | 140 | One step towards the nearest enemy flag: along the longer of the two gaps first, and along the other when that way is taken by one of your own or the edge. Passes on when neither will do, and when no enemy flag is left. |
| action | step towards the enemy flag, even onto my own | 3 | 156 | The same as *step towards the enemy flag, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | step left, not onto my own | 3 | 75 | One step to the unit's left, as it faces the enemy's edge of the board. Passes on when one of your own is on that square, or the board ends there. An enemy on it is stepped onto, which is a fight. |
| action | step left, even onto my own | 3 | 83 | The same as *step left, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | step right, not onto my own | 3 | 75 | One step to the unit's right, as it faces the enemy's edge of the board, with the same care as a step left. |
| action | step right, even onto my own | 3 | 83 | The same as *step right, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| condition | no enemy flag is left | 3 | 6 | Holds when there is no enemy flag on the board to walk at. |
| condition | I carry the flag | 4 | 2 | Holds while the unit is carrying your flag. |
| condition | I fought last turn | 4 | 9 | Holds when the unit was in a fight on its square the turn before, whoever began it. |
| action | sleep as long as I may | 4 | 2 | Sleep for 100 turns, the longest the game allows, or until a fight on its square wakes it. |
| action | step towards my flag, not onto my own | 4 | 140 | One step towards your own flag, chosen as a step towards the enemy flag is. Passes on for the unit that carries the flag, which is already there. |
| action | step towards my flag, even onto my own | 4 | 156 | The same as *step towards my flag, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| condition | one of my own is ahead of me | 5 | 42 | Holds when the next square towards the enemy's edge has one of your own units on it. |
| condition | I am number *N* of my type | 5 | 4 | Holds for one unit of the type: number 1 is the first of the type's units, number 2 the next, up to 16. It is how units of one type are given different jobs. |
| condition | my health is below *N* | 5 | 4 | Holds when the unit's health is less than a number from 1 to 10. |
| action | step back, not onto my own | 5 | 77 | One step towards your own edge of the board, with the same care as a step forward: never onto one of your own. |
| action | step back, even onto my own | 5 | 85 | The same as *step back, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | explore, not onto my own | 6 | 246 | One careful step towards the nearest square your army knows nothing of. It always settles the turn: when there is nothing left to find, or it has got no nearer for twenty turns, the unit sleeps as long as it may. |
| action | explore, even onto my own | 6 | 338 | The same as *explore, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| condition | nothing unknown is left | 6 | 9 | Holds when your army's map has no unknown square. |
| condition | an enemy is known within *N* squares | 6 | 30 | Holds when the nearest enemy on your army's map is within 1 to 18 steps of the unit. |
| condition | the enemy flag is within *N* squares | 6 | 29 | Holds when the nearest enemy flag is within 1 to 18 steps of the unit. |
| action | step towards the nearest known enemy, not onto my own | 6 | 144 | One step towards the nearest enemy on your army's map, chosen as a step towards a flag is. Passes on when the army knows of no enemy. |
| action | step towards the nearest known enemy, even onto my own | 6 | 160 | The same as *step towards the nearest known enemy, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | step away from the nearest known enemy, not onto my own | 6 | 131 | One careful step directly away from the nearest enemy on your army's map. Passes on when the army knows of none, or no careful step leads away. |
| action | step away from the nearest known enemy, even onto my own | 6 | 177 | The same as *step away from the nearest known enemy, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | tell everyone *signal* | 7 | 8 | Sends the signal to every one of your units that thinks. Never settles the turn. |
| condition | I heard *signal* | 7 | 7 | Holds when the signal was among the messages waiting for the unit when it began to think. A list with this condition in it also pays to listen, once a turn: 182 ticks at most. |

### Words the table uses

**Forward and back.** Forward is towards the enemy's edge of the board. A
unit works out which way that is once, on the first turn it thinks, from the
square it was deployed on - which is always in your own half - and keeps to
it wherever it goes after.

**Left and right** are as the unit faces the enemy's edge: for a unit of the
bottom seat, facing north, left is west; for one of the top seat, facing
south, left is east.

**A step.** Every step is to the next square north, south, east or west. No
step goes off the board. A step onto an enemy's square is a fight.

**Not onto my own, and even onto my own.** Every move comes twice. The one
that says *not onto my own* passes on rather than go onto a square one of
your own stands on. Its twin, which says *even onto my own*, is the same
move in every other way - the same squares tried in the same order - but
takes a friend's square too: if the friend has moved off it this turn the
way is clear, and if not, the two fight as any two units on one square do.
A twin is unlocked with its move, and step forward's with step 2, when
there is first more than one unit to tread on. It costs a little more, for
the check that keeps it off its own square.

**A careful step.** *Explore* and *step away from the nearest known enemy*
take only squares your army's map calls unknown or empty: never one it shows
an enemy on.

**A step, and a step and a strike.** The two named amounts of energy are
worked out from the type the rules belong to, so the rule stays right when
you change the type. *A step* is one more than a move costs the type - a move
costs a quarter of its health, rounded up - so a unit with less cannot move
and still have energy left. *A step and a strike* is one more than a move and
the type's attack together.

**Known.** Your army shares one map. A square is known when any of your units
has seen it, and an enemy is known where one was last seen; it may have moved
since.

**A signal.** One of four words: *alarm*, *advance*, *retreat*, *rally*. They
mean what your rules make them mean. A signal told on one turn is heard on
the next turn the hearer thinks, and not again after: a unit that asks what
it heard empties its inbox every turn it thinks. A sleeping unit is not woken
by a signal, and hears on waking what was told while it slept. A unit reads
the first eight messages that were waiting and throws the rest away, so in a
turn when more than eight were waiting a signal among the later ones is not
heard.

## 4. Four armies' worth of examples

These are the stock doctrines as rule lists; the army screen offers each one
once every entry in it is unlocked.

**Hunter** walks at the enemy flag, round its own, and fights what it meets;
it rests when it cannot afford a step and a strike.

1. when my energy is below a step and a strike, sleep 1 turn
2. always, step towards the enemy flag, not onto my own
3. always, sleep 1 turn

The third rule is what the hunter does when the second passes on: boxed in,
it rests a turn rather than stand awake.

**Explorer** walks at the nearest unknown square and fights nothing.

1. when my energy is below a step, sleep 1 turn
2. always, explore, not onto my own
3. always, sleep 1 turn

**Vanguard** steps towards the enemy's edge when it can afford a step and a
strike, and never onto one of its own.

1. when my energy is below a step and a strike, sleep 1 turn
2. when one of my own is ahead of me, sleep 1 turn
3. always, step forward, not onto my own
4. always, sleep 1 turn

**Warden** holds its square, asleep, and strikes back when woken.

1. always, sleep as long as I may

## 5. Reading the C

The army screen shows the C a rule list becomes. Each rule is one `if`, with
the rule's number and its condition in a comment beside it, and the helper
functions the rules call stand above `main` with a comment on each saying
what it does. The last line of `main` is a `halt()` that a run reaches only
when no rule settled the turn. The program is yours to read and to learn
from; to change it you change the rules, and the C follows.
