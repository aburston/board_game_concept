# Spec Delta

## ADDED Requirements

### Requirement: Sight Comes With A Level

The campaign SHALL bring sight as it brings a card: with a level. Level 7 of Command SHALL
bring it. Until an account may fight that level, a type of its army given sight SHALL be
refused, saying which level brings it; from then on a type MAY be given sight and fought
at any level. A briefing SHALL name sight among what its level brings, and SHALL tell each
opposing type's sight wherever it tells its attack, health and energy.

#### Scenario: Before the level that brings it

- **WHEN** an account that may not yet fight level 7 of Command gives a type sight 1
- **THEN** it is refused, saying that level 7 of Command brings sight, and the army is unchanged

#### Scenario: At the level that brings it

- **WHEN** an account that may fight level 7 of Command gives a type sight 1
- **THEN** the army holds it, and it costs 4 points more

#### Scenario: At an earlier level afterwards

- **WHEN** that account fights an earlier level with a type that sees
- **THEN** the fight is fought, as it is with a card a later level brought

#### Scenario: The briefing of the level

- **WHEN** an account reads the briefing of level 7 of Command
- **THEN** sight is among what the level brings, with the cards it brings

#### Scenario: An opponent that sees

- **WHEN** an account reads, in an ordinary save, the briefing of a level one of whose opposing types has sight 2
- **THEN** it reads that type's sight with its attack, health and energy

#### Scenario: The levels as they are shipped

- **WHEN** the shipped levels are read
- **THEN** no opposing type of any of them has sight
- **AND** every shipped solution wins its level as it did, in as many turns and ticks
