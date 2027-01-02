# The Rule Language: Programming Units Without Writing C

A unit type in the campaign is programmed with a list of rules. A rule is a
sentence:

> when **my energy is below a step and a strike**, **sleep 1 turn**

The half after *when* is a **condition** and the half after the comma is an
**action**. In the campaign's workshop a rule is a card with two icons on it,
the condition's and the action's, each chosen from a tray that grows as you win
levels. Nothing is typed. Point at a card, or open it, and it reads as the
sentence.

A rule list is not a second kind of program. The game turns it into the same C
a player in the ordinary game would write, compiles it with the same compiler
and charges it the same ticks; the C is folded beneath the cards for anyone
who wants to read it, and `PROGRAMMING_GUIDE.md` is the guide to that language.
This document is the guide to the rules. It was checked against
`src/board_game_concept/domain/rule_program.py`, and
`tests/test_rule_language_guide.py` holds every entry and every price in the
tables below to that module, so that what you read here is what the game does.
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

When you study a fight, each of a unit's cards says what the turn on show did
with it: *passed over*; *tried*, when it was *tried and passed on*; *did this*,
when it was *acted on*; *not reached*, for a card below the one that settled the
turn; or *stopped here*, when thinking was *halted here* because the ticks ran
out.

## 2. What a rule list costs

Thinking is paid for in ticks, and a type's **compute** buys a cap of 100
ticks a turn for each point. A unit that reaches its cap is halted where it
stands in its list, with whatever order it had given by then, which is
usually none.

Every entry has a price, in the table below: the most ticks it can cost. The
price of a program is the most one turn can cost it - every test the unit
could reach, and the dearest thing it could then do. The workshop works
that out as you build and shows it on one meter: whether the cards fit under
the type's cap and, when they do not, what compute would carry them. **Costs**
puts the price of each half on its card. A turn usually costs
less than the price: a rule that settles the turn early leaves the rest of
the list unpaid for.

A list holds sixteen rules at most.

## 3. The vocabulary

The price is in ticks. The level is the first that offers the entry; once you
have it, it is yours for every type, at every level. A move marked PUSH is the
move of the same icon with **PUSH** pressed on its card: it goes even onto a
square one of your own stands on.

| Kind | Icon | Entry | Level | Price | What it means |
|---|---|---|---|---|---|
| condition | ![](art/rules/always.svg) | always | 1 | 2 | Holds every turn. |
| action | ![](art/rules/forward.svg) | step forward, not onto my own | 1 | 75 | One step towards the enemy's edge of the board. Passes on when one of your own is on that square, or the board ends there. An enemy on it is stepped onto, which is a fight. |
| condition | ![](art/rules/energy_below.svg) | my energy is below *amount* | 1 | 4 | Holds when the unit's energy is less than the amount: a number from 1 to 100, or *a step*, or *a step and a strike* (see below). |
| action | ![](art/rules/sleep.svg) | sleep *N* turns | 1 | 2 | Sleep for 1 to 100 turns. A sleeping unit does not think and does not pay for thought; it is woken early by a fight on its square. |
| action | ![](art/rules/hold.svg) | hold | 2 | 2 | Stand on this square, awake. Settles the turn. |
| action | ![](art/rules/forward.svg) PUSH | step forward, even onto my own | 2 | 83 | The same as *step forward, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | ![](art/rules/to_enemy_flag.svg) | step towards the enemy flag, not onto my own | 3 | 140 | One step towards the nearest enemy flag your army knows of: along the longer of the two gaps first, and along the other when that way is taken by one of your own or the edge. Passes on when neither will do, when no enemy flag is left, and while none has been found. |
| action | ![](art/rules/to_enemy_flag.svg) PUSH | step towards the enemy flag, even onto my own | 3 | 156 | The same as *step towards the enemy flag, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | ![](art/rules/left.svg) | step left, not onto my own | 3 | 75 | One step to the unit's left, as it faces the enemy's edge of the board. Passes on when one of your own is on that square, or the board ends there. An enemy on it is stepped onto, which is a fight. |
| action | ![](art/rules/left.svg) PUSH | step left, even onto my own | 3 | 83 | The same as *step left, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | ![](art/rules/right.svg) | step right, not onto my own | 3 | 75 | One step to the unit's right, as it faces the enemy's edge of the board, with the same care as a step left. |
| action | ![](art/rules/right.svg) PUSH | step right, even onto my own | 3 | 83 | The same as *step right, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| condition | ![](art/rules/no_enemy_flag.svg) | no enemy flag is left | 3 | 4 | Holds when there is no enemy flag on the board, found or not. |
| condition | ![](art/rules/carry_flag.svg) | I carry the flag | 4 | 2 | Holds while the unit is carrying your flag. |
| condition | ![](art/rules/fought.svg) | I fought last turn | 4 | 9 | Holds when the unit was in a fight on its square the turn before, whoever began it. |
| action | ![](art/rules/sleep_long.svg) | sleep as long as I may | 4 | 2 | Sleep for 100 turns, the longest the game allows, or until a fight on its square wakes it. |
| action | ![](art/rules/to_my_flag.svg) | step towards my flag, not onto my own | 4 | 140 | One step towards your own flag, chosen as a step towards the enemy flag is. Passes on for the unit that carries the flag, which is already there. |
| action | ![](art/rules/to_my_flag.svg) PUSH | step towards my flag, even onto my own | 4 | 156 | The same as *step towards my flag, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| condition | ![](art/rules/supply_below.svg) | my flag's supply is below *N* | 4 | 4 | Holds when your flag can heal fewer than the number, 1 to 9, before it runs out (see below). It is how a hurt unit decides whether going home is worth the walk. |
| condition | ![](art/rules/friend_ahead.svg) | one of my own is ahead of me | 5 | 42 | Holds when the next square towards the enemy's edge has one of your own units on it. |
| condition | ![](art/rules/number_of_type.svg) | I am number *N* of my type | 5 | 4 | Holds for one unit of the type: number 1 is the first of the type's units, number 2 the next, up to 16. It is how units of one type are given different jobs. |
| condition | ![](art/rules/health_below.svg) | my health is below *N* | 5 | 4 | Holds when the unit's health is less than a number from 1 to 10. |
| action | ![](art/rules/back.svg) | step back, not onto my own | 5 | 77 | One step towards your own edge of the board, with the same care as a step forward: never onto one of your own. |
| action | ![](art/rules/back.svg) PUSH | step back, even onto my own | 5 | 85 | The same as *step back, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| condition | ![](art/rules/flag_not_found.svg) | no enemy flag has been found | 6 | 14 | Holds while an enemy flag still stands and your army does not know where. It never holds on a level that shows its flags. |
| action | ![](art/rules/explore.svg) | explore, not onto my own | 6 | 246 | One careful step towards the nearest square your army knows nothing of. It always settles the turn: when there is nothing left to find, or it has got no nearer for twenty turns, the unit sleeps as long as it may. |
| action | ![](art/rules/explore.svg) PUSH | explore, even onto my own | 6 | 338 | The same as *explore, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| condition | ![](art/rules/nothing_unknown.svg) | nothing unknown is left | 6 | 9 | Holds when your army's map has no unknown square. |
| condition | ![](art/rules/enemy_within.svg) | an enemy is known within *N* squares | 6 | 30 | Holds when the nearest enemy on your army's map is within 1 to 18 steps of the unit. |
| condition | ![](art/rules/flag_within.svg) | the enemy flag is within *N* squares | 6 | 29 | Holds when the nearest enemy flag your army knows of is within 1 to 18 steps of the unit. |
| action | ![](art/rules/to_enemy.svg) | step towards the nearest known enemy, not onto my own | 6 | 144 | One step towards the nearest enemy on your army's map, chosen as a step towards a flag is. Passes on when the army knows of no enemy. |
| action | ![](art/rules/to_enemy.svg) PUSH | step towards the nearest known enemy, even onto my own | 6 | 160 | The same as *step towards the nearest known enemy, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | ![](art/rules/from_enemy.svg) | step away from the nearest known enemy, not onto my own | 6 | 131 | One careful step directly away from the nearest enemy on your army's map. Passes on when the army knows of none, or no careful step leads away. |
| action | ![](art/rules/from_enemy.svg) PUSH | step away from the nearest known enemy, even onto my own | 6 | 177 | The same as *step away from the nearest known enemy, not onto my own*, with one difference: a square one of your own stands on is taken too. A friend that moves off it this turn makes way; one that does not is fought, the two of you striking each other. |
| action | ![](art/rules/tell.svg) | tell everyone *signal* | 7 | 8 | Sends the signal to every one of your units that thinks. Never settles the turn. |
| condition | ![](art/rules/heard.svg) | I heard *signal* | 7 | 7 | Holds when the signal was among the messages waiting for the unit when it began to think. A list with this condition in it also pays to listen, once a turn: 182 ticks at most. |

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
since. How far a unit sees is its type's sight: every square within that many of
it, diagonals counting as one.

**A flag to find.** From Workshop 6 on, and wherever the map says *flag hidden*,
an enemy's flag is not on your army's map until one of your units has had it in
sight or fought its carrier. From then on every unit knows where it was last
seen. Until then *step towards the enemy flag* passes on, so an army wants a card
that looks: *step forward*, *explore*, or a Scout with sight to spare.

**Your flag's supply.** At the end of a turn your flag gives 1 health back to each
hurt unit of yours within two squares, except the one carrying it, and spends 1 of
its supply on each. It begins with 9. With more hurt units there than it can pay
for it heals none of them, and it heals nobody while an enemy is within two
squares of it. The supply comes back at 1 every sixteen turns.

**A signal.** One of four words: *alarm*, *advance*, *retreat*, *rally*. They
mean what your rules make them mean. A signal told on one turn is heard on
the next turn the hearer thinks, and not again after: a unit that asks what
it heard empties its inbox every turn it thinks. A sleeping unit is not woken
by a signal, and hears on waking what was told while it slept. A unit reads
the first eight messages that were waiting and throws the rest away, so in a
turn when more than eight were waiting a signal among the later ones is not
heard.

## 4. Four armies' worth of examples

These are the stock doctrines as rule lists; the workshop's **Stock** offers each one
once every entry in it is unlocked.

**Hunter** walks at the enemy flag, round its own, and fights what it meets;
it rests when it cannot afford a step and a strike.

1. when my energy is below a step and a strike, sleep 1 turn
2. always, step towards the enemy flag, not onto my own
3. when no enemy flag has been found, step forward, not onto my own
4. when no enemy flag has been found, explore, not onto my own
5. always, sleep 1 turn

The third and fourth are how it looks for a flag that is hidden: the second passes
on while nobody has found one, so it crosses the board and then goes wherever
nobody has looked. They are offered from the level that hides flags, and do
nothing where they are shown. The last is what the hunter does when the rest pass
on: boxed in, it rests a turn rather than stand awake.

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

The workshop shows the C a rule list becomes, folded beneath the cards. Each rule is one `if`, with
the rule's number and its condition in a comment beside it, and the helper
functions the rules call stand above `main` with a comment on each saying
what it does. The last line of `main` is a `halt()` that a run reaches only
when no rule settled the turn. The program is yours to read and to learn
from; to change it you change the rules, and the C follows.

## 6. Command: squads and orders

Winning the last level of Workshop opens the chapter **Command**, whose cards let
one unit direct the others. Nothing new thinks: a headquarters is a unit like any
other, whose cards happen to give orders, and it can be destroyed.

| Icon | Card | Kind | Level | What it means |
|---|---|---|---|---|
| ![](art/rules/order.svg) | order *a squad* to *an order* | action | 1 | Sends the squad an order, one of those below. It never settles the turn, so one unit may order several squads and still act. The first card that orders a squad on a turn is the one that counts. |
| ![](art/rules/obey.svg) | do as I was told | action | 1 | Carries out the last order this unit's squad was given: one step of the way there, and once there it holds. Passes on with no order, and when the order has no way on. |
| ![](art/rules/turn.svg) | it is turn *N* or later | condition | 3 | Holds from that turn on, 1 to 100. |
| ![](art/rules/report.svg) | report to headquarters | action | 4 | Tells every unit whose cards ask how a squad is that this one stands, and whether it is where its order leads. Never settles the turn. With nobody asking, it sends nothing. |
| ![](art/rules/formed_up.svg) | *a squad* has formed up | condition | 4 | Holds from the first turn all of the squad that reported was in place, and for the rest of the fight, though the squad has gone on since. |
| ![](art/rules/fewer_left.svg) | *a squad* has fewer than *N* left | condition | 5 | Holds when fewer of the squad than the number, 1 to 16, reported this turn and the turn before, once the squad has ever reported. One that is asleep does not report. |
| ![](art/rules/flag_threatened.svg) | the nearest enemy is within *N* squares of my flag | condition | 7 | Holds when the enemy nearest to this unit, of those your army knows, is within 1 to 20 steps of your flag. |
| ![](art/rules/silence.svg) | I have heard no order for *N* turns | condition | 8 | Holds when this unit's last order is that many turns old, 1 to 100. Before it has had any it counts from the start. |
| ![](art/rules/no_orders.svg) | I have no orders | condition | 8 | Holds until this unit's squad is first given an order. |

The level is that of Command which brings the card. These cards have no one
price: listening and reporting cost more the more squads and headquarters stand in
the formation, so a type is priced for the level you are on. **Costs** shows it.

**A squad** is every unit of one type, whichever version of it the level uses, so
a second squad is a second type. A card names one squad; an order may be to
*everyone* instead ![](art/rules/everyone.svg), which is every squad, the
headquarters' own among them. A card whose squad has nobody on the board says
**gone** and does nothing: its order goes to nobody, and its question is never so.

**An order** is one of these.

| Icon | Order | Level | What the squad does |
|---|---|---|---|
| ![](art/rules/order_flag.svg) | take their flag | 1 | Walk at the nearest enemy flag your army knows of. While none has been found there is no way on, so the cards below this one are where a squad is told to look. |
| ![](art/rules/order_hold.svg) | hold | 1 | Stand where it is. |
| ![](art/rules/order_guard.svg) | guard my flag | 2 | Go to within a step of your own flag, and stand there. |
| ![](art/rules/order_line.svg) | form a line on row *R* | 3 | Go to the nearest free square of that row and stand there, stepping aside where its own is taken. |
| ![](art/rules/order_back.svg) | fall back | 5 | Go to the first two rows of your own edge, and stand there. |
| ![](art/rules/order_goto.svg) | go to column *C*, row *R* | 6 | Go to within a step of that square, and stand there. |
| ![](art/rules/order_meet.svg) | meet the nearest enemy | 7 | Walk at the nearest enemy your army knows. With none known, there is no way on. |

Rows are counted from your own edge, 1 to 16, and columns from the left. No order
makes a unit step onto one of its own.

**Hearing.** An order given on one turn is heard on the next, or when the unit
next wakes, and it stands until another comes: a squad goes on with its last order
when its headquarters is gone. Being heard is not being obeyed. A soldier needs
the card *do as I was told*, and any card above it comes first. A unit reads the
first eight messages that were waiting, and one whose cards ask how a squad is the
first sixteen.

**Cards that cannot work.** The workshop warns of a card that can do nothing where it
is. It carries a word, and opened it says why, and what would mend it. It is only a
warning: the cards are kept and may be fought with.

| Word | What is wrong |
|---|---|
| **never** | A card above it always comes first. That is one with the condition *always*, or the very condition this one has, that either ends the turn - *hold*, *sleep* or *sleep as long as I may* - or, where both are orders, orders the same squad or *everyone*. The first order to a squad on a turn is the only one given. |
| **too late** | It is a report below *do as I was told*. A unit that is in its place stops there, so its headquarters never hears that it is. |
| **unheard** | It asks how a squad is, and no unit of that squad reports, or, for *has formed up*, reports in time. |
| **ignored** | It orders a squad whose cards do not go by orders: it has no *do as I was told* that it could reach. |

A plan of two stages needs the later order on top: "when the Lances have formed up,
order the Lances to take their flag" above "always, order the Lances to form a line".
Nothing is said of a card that could work on some turn, so a list with no warning
may still be a poor plan.

**More thought.** Commanding takes thinking, so a type may have as much as 20
points of compute.

When you study a fight, a unit shows the order that stands for it, the turn it was
given and who gave it, and what it ordered or reported on that turn.
