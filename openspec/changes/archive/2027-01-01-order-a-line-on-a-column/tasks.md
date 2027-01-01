# Tasks

Archived on 1 January 2027, and not built. None of these was begun, and none is ticked.

## 1. The order

- [ ] 1.1 Before anything else, keep the C every level's shipped solution becomes, and its price, as a test that holds them to what they are; verify it passes on the code as it stands
- [ ] 1.2 Add `column` to `ORDERS` in `domain/rule_program.py`: number 8, `form a line on column {}`, a place from 1 to 8, unlocked by the sixth level of Command; verify the card reads as a sentence, is refused with a column of 0 or 9, and is refused on the fifth level naming the sixth
- [ ] 1.3 Give `Field` whether any card of the formation orders a column, false where it is not said, and set it in `field_of`; verify a formation whose headquarters orders one, one whose second in command does, and one where nobody does
- [ ] 1.4 Write `to_column()`, and the column's case in `obey()` and `in_place()`, only for a formation that orders one; verify the test of 1.1 still passes, and that a formation with a column order compiles for every field the command cards are compiled for
- [ ] 1.5 Verify on a board the scenarios of `command-cards`: three units in three rows, two in one row, one already there, a far seat counting from the same left, and that no unit steps onto its own
- [ ] 1.6 Verify `has formed up` holds from the turn a reporting squad stands on its column, and that a plan of two stages - a line on a column, then the flag - goes when it has
- [ ] 1.7 Verify that in a formation that orders a column, each of the other seven orders is carried out step for step as in one that does not
- [ ] 1.8 Price the order and a soldier that obeys it; verify no run costs more than its program was said to, and note the prices for the table in `RULE_LANGUAGE.md`

## 2. The level, and what a fight shows

- [ ] 2.1 Verify the sixth level of Command unlocks both orders and shows both as new, and that its shipped solution still wins with three stars
- [ ] 2.2 Add to the sixth level's lesson one sentence naming the second way; verify the level reads as written
- [ ] 2.3 Verify `service/orders.py` reads the order back from a fight's record as "form a line on column 2", with the turn it was given and who gave it

## 3. The card

- [ ] 3.1 Draw `art/rules/order_column.svg` and the sprite `order_column`, the row's icon stood on end; verify every icon is still told from every other without colour
- [ ] 3.2 Verify in the card editor that the order is offered from the sixth level, that its column is chosen as a row is, and that the card reads in words "order the Lances to form a line on column 2"

## 4. Documents

- [ ] 4.1 Add the order to the tables of `RULE_LANGUAGE.md` and to `GAME_RULES.md` where the orders are listed, with what it costs; verify the table matches the vocabulary, as its test requires
- [ ] 4.2 Add the new requirement and scenarios to `SPEC_COVERAGE.md` with the test each names, and verify that each exists
- [ ] 4.3 Run the whole suite on both backends and verify that it passes
