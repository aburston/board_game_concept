# Spec Delta

## MODIFIED Requirements

### Requirement: Every Level Has A Composer's Theme

Each of the eight levels of a chapter SHALL have the theme of one well-known
work, always the same for that level, and no two levels of a chapter SHALL share
a composer. In each chapter they SHALL be, in order,
by Vivaldi, Bach, Tchaikovsky, Brahms, Mozart, Grieg, Rossini and Beethoven.

#### Scenario: Opening a level

- **WHEN** a player opens level 6
- **THEN** within one bar the music is *In the Hall of the Mountain King*, however often the level is opened

#### Scenario: Another army

- **WHEN** a player moves a unit and fights the same level again
- **THEN** the theme is the same

#### Scenario: On to the next level

- **WHEN** a player goes from level 4 to level 5
- **THEN** the theme changes from Brahms to Mozart within one bar, with no gap in the beat

#### Scenario: The same place in another chapter

- **WHEN** a player opens the sixth level of Basics, of Workshop or of Freeplay
- **THEN** the music is *In the Hall of the Mountain King*

### Requirement: Other Screens Shuffle The Themes

Where music plays and no level is open, the themes SHALL come in an
order left to chance. All eight SHALL be heard before any is heard again, and no
theme SHALL follow itself. One SHALL give way to the next as it ends, after no
less than thirty seconds unless a replay is played or a level is opened.

#### Scenario: Staying on the map

- **WHEN** a player stays on the map until eight themes have been heard
- **THEN** they were eight different themes

#### Scenario: Round again

- **WHEN** the eighth theme of a shuffle ends
- **THEN** the shuffle begins again in a new order, and not with the theme just heard

#### Scenario: A doctrine

- **WHEN** a player who has won every step opens a doctrine
- **THEN** its music is the theme of its place in Freeplay, and is not taken from the shuffle
