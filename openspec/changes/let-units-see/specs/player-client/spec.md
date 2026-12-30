# Spec Delta

## ADDED Requirements

### Requirement: A Type's Sight Is Given After Its Compute

The client SHALL take a type's sight as a number after its compute in `add type`, and
SHALL read a type defined without one as having none. Wherever it lists a type's
statistics - the player's own types and the designs they have met - it SHALL list its
sight, and a cost it gives SHALL count it.

#### Scenario: Defining a type that sees

- **WHEN** the player runs `add type Scout s 0 4 6 2 2`
- **THEN** the type is recorded with sight 2

#### Scenario: Defining a type with no sight named

- **WHEN** the player runs `add type` with no number after the compute
- **THEN** the type is recorded with no sight, as it was before there was sight

#### Scenario: A sight outside its range

- **WHEN** `add type` is given a sight of 4
- **THEN** the client reports the error and takes no action

#### Scenario: Listing types

- **WHEN** the player lists their types, one of which has sight 2
- **THEN** its sight is listed, and its cost counts 12 points for it
