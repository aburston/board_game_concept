## Context

`warnings` (`domain/rule_program.py`) finds the rules that cannot work, and comes to the page with the price of the cards. `_above` finds the rule in the way: the first above whose condition is `always` or equal to the rule's own and whose action stops it. The change that made it (`2026-12-28-warn-of-cards-that-never-act`) left numbers out, as each kind of condition needs its own rule and one mistake is a false warning.

## Goals / Non-Goals

**Goals:** close that gap without ever warning of a card that could act.

**Non-Goals:**

- Cards hidden by several together, such as "energy below 5" and "turn 1 or later" over anything.
- Conditions that are never so for this unit or this board, such as "I am number 9 of my type" where there are two.
- A step below the very same step. It is reached, though it does nothing that the first did not.
- A program written in C.
- New words, or another look for the mark.

## Decisions

**Each condition says which way its number widens.** An entry of the vocabulary gains one field: wider as the number grows (`energy_below`, `health_below`, `enemy_within`, `flag_within`, `flag_threatened`, `fewer_left`), wider as it shrinks (`turn`, `silence`), or neither, which is the default. A condition added later is then not compared until somebody says it may be. A list of ids beside `_above` would do the same, and would be forgotten.

**`_above` asks whether one condition takes in the other.** It is so for `always`, for equal conditions, and for the same id and squad with the numbers the right way round. Both callers, never and too late, have it from there.

**The words stay.** "Card 1 ends the turn first, so this is never reached. Move this above card 1" is as true of a wider condition, and moving it above does mend it.

**Tried before it was proposed.** In a throwaway copy, random lists were thought through with and without each card newly said never to act. Over 974 such cards, of all eight conditions, the unit did and said the same every time. Nothing the game ships was warned of.

## Risks / Trade-offs

- [A false warning is worse than none] → The comparison is only within one condition, whose answer is one measure against a number. The random test is extended to every condition with a number, and every list the game ships is held to no warning.
- [An army a player already has shows a warning it did not] → It is true of it, and stops nothing.
