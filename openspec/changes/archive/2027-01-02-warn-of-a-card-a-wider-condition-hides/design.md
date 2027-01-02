## Context

`warnings` (`domain/rule_program.py`) finds the rules that cannot work, and comes to the page with the price of the cards. `_above` finds the rule in the way: the first above whose condition is `always` or equal to the rule's own and whose action stops it. The change that made it (`2026-12-28-warn-of-cards-that-never-act`) left numbers out, as each kind of condition needs its own rule and one mistake is a false warning.

## Goals / Non-Goals

**Goals:** close that gap without ever warning of a card that could act.

**Non-Goals:**

- Cards hidden by several together, such as "energy below 5" and "turn 1 or later" over anything.
- Conditions that are never so in this formation or on this board, such as "I am number 9 of my type" where there are two. Those are no figures of the type, and change with the level.
- A step below the very same step. It is reached, though it does nothing that the first did not.
- A program written in C.
- Another look for the mark.

## Decisions

**Each condition says which way its number widens.** An entry of the vocabulary gains one field: wider as the number grows (`energy_below`, `health_below`, `enemy_within`, `flag_within`, `flag_threatened`, `fewer_left`), wider as it shrinks (`turn`, `silence`), or neither, which is the default. A condition added later is then not compared until somebody says it may be. A list of ids beside `_above` would do the same, and would be forgotten.

**`_above` asks whether one condition takes in the other.** It is so for `always`, for equal conditions, and for the same id and squad with the numbers the right way round. Both callers, never and too late, have it from there.

**The figures are put in first.** Before anything is compared, `as_it_is` makes each amount that is a name its number, a condition that is so every turn `always`, and one that never is a mark of its own. Everything after is then the comparison there was, and a squad's report that its figures never let it send counts as none.

**What a unit has at the least follows from the rules, and is not fought out.** A turn ends with every unit resting 2 energy, up to what its type holds, and nothing charges a unit more than it has. So when it thinks it has 2, or all it can hold, and at most what its type holds. Its health is from 1 to what its type has. The first turn is 1, and an order is heard the turn after it is given, so "turn 1 or later" and "no order for 1 turn" are always so. Fighting a sample of games out would show only that a card was not reached in those.

**The word is *blocked*, and *unmet* where nothing is in the way.** Both are short enough for the widest card on a phone. The kind the server sends for the first stays `never`.

**The sentences stay.** "Card 1 ends the turn first, so this is never reached. Move this above card 1" is as true of a wider condition, and moving it above does mend it.

**Tried before it was proposed.** In a throwaway copy, random lists were thought through with and without each card newly said never to act. Over 974 such cards, of all eight conditions, the unit did and said the same every time. Nothing the game ships was warned of.

**A unit given in Basics is given no card that can never act.** The Pawn's and the Scout's sleep when low on energy were two. They come from the stock doctrines, which are right for other units, so the doctrines stay and `_given_type` leaves out what the figures of the type rule out. Every level of Basics was fought before and after, as it opens and as it is solved: each ended the same way on the same turn with the same stars, for 1 to 4 in 100 fewer ticks. Of the 200 formations drawn for each, the share that wins moved by half a point in 100 on levels 4, 5 and 8, as the Pawn's meter fills on other turns, and each level is still harder than the last. A fight that is kept has its own copy of the cards.

## Risks / Trade-offs

- [A false warning is worse than none] → The comparison is only within one condition, whose answer is one measure against a number. The random test is extended to every condition with a number, and every list the game ships is held to no warning.
- [An army a player already has shows a warning it did not] → It is true of it, and stops nothing.
