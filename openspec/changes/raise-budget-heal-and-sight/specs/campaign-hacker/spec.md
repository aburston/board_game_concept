# Spec Delta

## MODIFIED Requirements

### Requirement: A Level Of Hacker Keeps Its Own Types

Each level of Hacker SHALL keep its own types, each with a name, a symbol, a
sprite, its five statistics and a C program, and its own formation. A change
made on one level SHALL change no other level, and SHALL NOT change the army of
Workshop. A type's statistics and looks SHALL be held to what `campaign-army`
holds them to.

#### Scenario: Editing a later level

- **WHEN** an account wins the second level, edits the same type on the third, and fights the second again unchanged
- **THEN** the second level's fight goes as the win did, turn for turn

#### Scenario: One type too many

- **WHEN** a level that allows two types holds two and a third is added
- **THEN** it is refused, saying how many the level allows
