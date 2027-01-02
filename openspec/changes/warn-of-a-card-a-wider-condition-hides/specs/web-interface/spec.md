## MODIFIED Requirements

### Requirement: A Card That Cannot Work Says So

A card in the workshop that can never act, whose unit's figures never meet it, that
asks about a squad that does not report, that reports too late, or whose order nobody
carries out SHALL say so on its face by a word as well as by its look. Opened, it
SHALL say in a sentence what is in its way, naming the card by its number, the squad
by its name or the least the unit has, and what would mend it. A reader SHALL be told
the same with the card.

#### Scenario: An order that is never given

- **WHEN** the workshop shows a headquarters whose second card orders a squad that its first always orders
- **THEN** the second card says that it is never reached, and opened says that card 1 always orders that squad first and that it should be above it

#### Scenario: By keyboard and on a phone

- **WHEN** a card with a warning is reached from the keyboard, or opened in a window of 360 by 640
- **THEN** a reader is told what is in its way, and nothing on the screen scrolls

#### Scenario: A card another blocks

- **WHEN** a card can never act because of one above it
- **THEN** the word on its face is "blocked"

#### Scenario: A card the figures rule out

- **WHEN** a unit that holds 14 energy has the card "when my energy is below 2, sleep 1 turn"
- **THEN** the word on its face is "unmet", and opened it says that the unit never begins a turn with less than 2 energy
