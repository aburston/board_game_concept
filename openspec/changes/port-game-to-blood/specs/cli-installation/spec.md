## ADDED Requirements

### Requirement: The Commands Need Nothing Installed

The system SHALL build each command as a program that runs on a supported system with no Python, and no other language's runtime, installed.

#### Scenario: A machine with no Python

- **WHEN** a built command is run on a supported system that has no Python
- **THEN** it starts its role
