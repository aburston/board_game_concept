# Spec Delta

## ADDED Requirements

### Requirement: A Reading Says What Seeing Was Worth

Where the game has sight, the armies bred SHALL be able to hold a scout that sees, a watch
post and a sentry, at every sight from 1 to 3. A reading SHALL say how many of its
champions see and what they spent on it, and what share of the mix is armies that see.
Readings taken on the same seeds and sizes under two rules for sight SHALL be told apart
by the commit each names, as every reading is.

#### Scenario: Fresh armies

- **WHEN** a thousand fresh armies are drawn in a game that has sight
- **THEN** among them are armies with a scout that sees, with a watch post, with a sentry, and with nothing that sees

#### Scenario: What a reading says of sight

- **WHEN** a reading is taken in a game that has sight
- **THEN** it gives the number of champions that see, the points they spent on sight, and the share of the mix that sees

#### Scenario: Two readings set side by side

- **WHEN** a reading is taken on the game with sight and another on the game before it, on the same seeds and sizes
- **THEN** each names the commit it was taken on
- **AND** the second says nothing of sight
