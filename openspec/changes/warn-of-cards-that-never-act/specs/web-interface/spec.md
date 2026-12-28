# Spec Delta

## ADDED Requirements

### Requirement: A Card That Cannot Work Says So

A card of a type's in the workshop that can never act, that asks about a squad that
does not report, or that reports too late SHALL say so on its face by a word as
well as by its look. Opened, it SHALL say in a sentence what is in its way,
naming the card by its number or the squad by its name, and what would mend it.
Its sentence as it is read to a reader SHALL end with the same. What is said SHALL
follow every change of the cards, of another type's cards and of the formation, and
SHALL NOT stop anything from being changed, kept or fought. It SHALL NOT be said of
the cards of a type given in Basics, or of a fight being studied.

#### Scenario: An order that is never given

- **WHEN** the workshop shows a headquarters whose second card orders a squad that its first always orders
- **THEN** the second card says that it is never reached, and opened says that card 1 always orders that squad first and that it should be above it

#### Scenario: Moved above

- **WHEN** the player moves the second card above the first
- **THEN** neither card has a warning

#### Scenario: Mended in another type

- **WHEN** a headquarters' card warns that the Lances do not report, and the player gives the Lance the report as its first card and goes back to the headquarters
- **THEN** the card has no warning

#### Scenario: Fighting all the same

- **WHEN** a type in the formation has a card with a warning
- **THEN** the level can be fought, as it could without

#### Scenario: By keyboard and on a phone

- **WHEN** a card with a warning is reached from the keyboard, or opened in a window of 360 by 640
- **THEN** a reader is told what is in its way, and nothing on the screen scrolls
