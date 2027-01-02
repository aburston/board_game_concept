## ADDED Requirements

### Requirement: The Commands Need Nothing Installed

The system SHALL build each command as a program that runs on a supported system with no Python, and no other language's runtime, installed.

#### Scenario: A machine with no Python

- **WHEN** a built command is run on a supported system that has no Python
- **THEN** it starts its role

### Requirement: A Role Is Found By Its Name

The system SHALL give a role one name: the command it is called by, which is also what it calls itself. The name SHALL appear in the source it is built from, so that searching the repository for it reaches the code that implements it.

#### Scenario: Finding the code behind a command

- **WHEN** someone searches the repository for a command's name
- **THEN** they reach the code that starts its role

### Requirement: The Commands Can Be Put On The Path

The system SHALL provide the three role commands as executables that can be put on the path together, so that each can be run by name without naming an interpreter, a source file or a directory. They MAY be one program called by several names.

#### Scenario: Building the program makes the commands

- **WHEN** the program is built
- **THEN** the three commands are beside it
- **AND** running one by name alone starts its role

#### Scenario: No interpreter or file path needed

- **WHEN** a role is started by its command name
- **THEN** it runs without the caller naming an interpreter, a source file or the directory the program is in

### Requirement: No Command For Anything Else

The system SHALL provide a command for each interactive role, one for the server, and the one program they are. It SHALL NOT provide developer tooling as a command.

Support files that are not programs - the shell completion scripts among them - SHALL be shipped as files to source or copy, named and documented where the commands are documented. They SHALL NOT add a name to the path.

#### Scenario: Shell completion adds no command

- **WHEN** the program is built and its shell completion is sourced
- **THEN** the completion is a file the shell reads, not a program that is run
- **AND** no command is added by it

#### Scenario: No command for developer tooling

- **WHEN** the program is built
- **THEN** what tests it has no command of its own

## REMOVED Requirements

### Requirement: One Name Per Role

**Reason**: The three roles are one program, and no file is named for a command.

**Migration**: Replaced by "A Role Is Found By Its Name".

### Requirement: Installation Onto The Path

**Reason**: There is no package to install: the program is built, with its names beside it.

**Migration**: Replaced by "The Commands Can Be Put On The Path".

### Requirement: Only The Roles Are Installed

**Reason**: It is about what a Python package installs, and the test harness is gone.

**Migration**: Replaced by "No Command For Anything Else".
