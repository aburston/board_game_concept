# game-registry Delta

## ADDED Requirements

### Requirement: A Campaign Fight Is Not A Listed Game

A game made by fighting a step of a campaign SHALL NOT be reported when the
games that exist are asked for, SHALL have no seat that can be claimed, and
SHALL NOT be reachable by a game number. It SHALL be reached only through
the campaign it belongs to. Fighting any number of campaign steps SHALL
leave the listing as it was.

#### Scenario: Fighting does not add to the lobby

- **WHEN** an account fights a campaign step and the games that exist are then asked for
- **THEN** the listing holds the games it held before and no other

#### Scenario: A fight has no number to ask by

- **WHEN** any account asks for a campaign fight as a game, by any number
- **THEN** it is answered as a game that does not exist
