# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: The Campaign Has Three Chapters`
- TO: `### Requirement: The Campaign Has Four Chapters`

## MODIFIED Requirements

### Requirement: The Campaign Has Four Chapters

A campaign SHALL be four chapters in a fixed order - Basics, Workshop, Freeplay
and Hacker - each of eight levels numbered from one. Basics SHALL be the levels of
`campaign-basics`, Workshop the eight steps, Freeplay the eight doctrines
offered after them, and Hacker the levels of `campaign-hacker`. Every level SHALL have a key that no other has.

#### Scenario: Reading the campaign

- **WHEN** an account reads its campaign
- **THEN** it reads four chapters in order, each with its name and its eight levels, and whether each level is won, open or not yet open

#### Scenario: Two levels of one number

- **WHEN** an account wins the third level of Basics
- **THEN** the third step of Workshop is neither won nor opened by it
