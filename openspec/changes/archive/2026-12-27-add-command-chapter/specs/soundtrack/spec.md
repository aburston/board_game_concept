## MODIFIED Requirements

### Requirement: Every Level Has A Composer's Theme

Each of the first eight levels of a chapter SHALL have the theme of one well-known
work, always the same for that level, and no two of them SHALL share
a composer. In each chapter they SHALL be, in order,
by Vivaldi, Bach, Tchaikovsky, Brahms, Mozart, Grieg, Rossini and Beethoven.
Where a chapter has more than eight, its ninth to its sixteenth SHALL have the
same eight again in the same order.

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

- **WHEN** a player opens the sixth level of Basics, of Workshop, of Command or of Freeplay
- **THEN** the music is *In the Hall of the Mountain King*

#### Scenario: The harder half of Freeplay

- **WHEN** a player fights level 14 of Freeplay
- **THEN** the music is *In the Hall of the Mountain King*, as on level 6, and the fight is shown to it
