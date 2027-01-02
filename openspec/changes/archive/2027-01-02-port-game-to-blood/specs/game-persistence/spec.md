## ADDED Requirements

### Requirement: Games Are Kept In SQLite

The system SHALL keep games, accounts and campaigns in SQLite, and in nothing else. It SHALL open those the Python game kept in SQLite, and the Python game SHALL be able to open what it writes.

#### Scenario: A campaign from the Python game

- **WHEN** a directory with a campaign the Python game saved in SQLite is opened
- **THEN** its saves, armies, formations and stars are as they were

#### Scenario: Going back

- **WHEN** a campaign played on here is opened by the Python game
- **THEN** the Python game shows what was done here

#### Scenario: A game kept in YAML

- **WHEN** a directory holds a game or an account kept in YAML
- **THEN** the system says that it cannot read it and where it is
- **AND** nothing in the directory is changed
