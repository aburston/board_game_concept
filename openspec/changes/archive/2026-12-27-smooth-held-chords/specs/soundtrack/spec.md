# Spec Delta

## ADDED Requirements

### Requirement: The Held Chords Do Not Whine

A chord held under a theme SHALL have no tone higher than sixteen times the
pitch of the note that makes it, but for what is quieter than a thousandth of
that note.

#### Scenario: Building

- **WHEN** a player builds an army on any level without starting a fight
- **THEN** the chords under its theme are heard as low notes only, with no high tone held along with them

#### Scenario: A chord changes

- **WHEN** the harmony of a theme goes from one chord to another
- **THEN** no high tone is heard to move with it

#### Scenario: A fight

- **WHEN** turns play and the theme is in full voice
- **THEN** the same smooth chords are held under it
