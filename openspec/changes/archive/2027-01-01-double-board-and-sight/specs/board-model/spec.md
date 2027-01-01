# Spec Delta

## ADDED Requirements

### Requirement: Board Creation And Size

The system SHALL create a rectangular board of configurable dimensions, with
every square initially empty. Each dimension SHALL be a whole number from 2 to 16.

#### Scenario: Creating a board

- **WHEN** a board is created with size_x 4 and size_y 4
- **THEN** the board reports those dimensions
- **AND** every square contains an empty marker

#### Scenario: The largest board

- **WHEN** a board is created with size_x 16 and size_y 16
- **THEN** the board reports those dimensions

#### Scenario: A dimension that is not allowed

- **WHEN** a board is created with a non-integer dimension, or a dimension below 2 or above 16
- **THEN** creation fails

## REMOVED Requirements

### Requirement: Board Creation

**Reason**: Its limit of 10 is replaced by 16. `Board Creation And Size` states the rest of it unchanged.
**Migration**: None. Every size allowed before is still allowed.
