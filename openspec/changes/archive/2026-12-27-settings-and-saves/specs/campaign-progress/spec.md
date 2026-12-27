# Spec Delta

## MODIFIED Requirements

### Requirement: A Campaign Is Its Account's Alone

Every account that may hold a seat SHALL have a campaign, begun the first
time it is asked for, and up to three as `campaign-saves` describes, one of them
being played; the observer account, which is shared, SHALL have
none. Each campaign, its army, its formations and its fights SHALL be read and
changed by its own account and by no other, and a request that proves no
account SHALL be refused as any unproven request is.

#### Scenario: A first visit

- **WHEN** a registered account reads its campaign for the first time
- **THEN** it has one, with the first level of Basics open and an empty army

#### Scenario: Another account's campaign

- **WHEN** an account asks for a fight of another account's campaign
- **THEN** it is refused, and nothing of that campaign is disclosed

#### Scenario: The observer

- **WHEN** the observer account asks for a campaign
- **THEN** it is refused, saying the observer has none
