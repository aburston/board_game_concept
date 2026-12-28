# Spec Delta

## MODIFIED Requirements

### Requirement: What Does Not Fit Is On Another Page

Where the workshop holds more than its space shows, the rest SHALL be on
further pages, and a button at its bottom SHALL turn to the next and from the
last to the first, saying which page of how many is shown. There SHALL be no
such button where there is one page. A page SHALL hold as much as fits,
except before one that kept its first row as its room grew less. Nothing SHALL be
divided between two.

#### Scenario: More cards than fit

- **WHEN** a type with sixteen cards is shown on a phone
- **THEN** its statistics and first cards are on the first page, and the rest follow in order on the next

#### Scenario: One page

- **WHEN** everything of a type fits
- **THEN** no button for turning a page is shown

#### Scenario: The page follows what was done

- **WHEN** a player adds a card and it is on a further page
- **THEN** that page is the one shown once the card has been made

#### Scenario: The window changes

- **WHEN** the window is made higher or lower
- **THEN** the pages are divided again and the thing that was being worked on is still in sight

#### Scenario: Less room under the rows

- **WHEN** something comes to stand under the rows of a page and leaves them less room
- **THEN** the page begins with the row it began with, where it was, and what no longer fits is on the next

### Requirement: A New Version Is Announced

When an edit gives a level a version of its own the interface SHALL say so
without stopping the player: what the version is called and which levels keep
the old one. It SHALL offer to change the type everywhere instead. The notice
SHALL be told to a reader, SHALL take the keyboard from nothing, SHALL move no
control but those it stands in the place of, and SHALL go when it is put away or
the level is left.

#### Scenario: The first edit

- **WHEN** a player presses to raise the health of Runner on level six, and levels two and three use it
- **THEN** the health is raised at once and the workshop shows Runner-II
- **AND** a notice says that levels two and three keep Runner, and offers to change it everywhere

#### Scenario: Pressing on

- **WHEN** the player raises the health three times in quick succession
- **THEN** one version is made with all three, and one notice is shown

#### Scenario: Building on without answering

- **WHEN** the player edits, places units and fights without touching the notice
- **THEN** nothing waits for an answer

#### Scenario: It comes as something is about to be pressed

- **WHEN** a player on a phone has taken a type's last card out, and the notice comes as they press for another
- **THEN** the button to add a card is where it was, and a card is added
