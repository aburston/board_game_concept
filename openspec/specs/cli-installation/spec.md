# cli-installation Specification

## Purpose

What the command-line roles are called, how they come to be on the path, and
where they look for a game. A role has one name: the command it is called by,
and the name it gives itself in its prompt and its usage, are the same word.

## Requirements

### Requirement: Unique Command Names

The system SHALL expose each command-line role under a name unique to this
project: `bgcserver` for the administrator, `bgcclient` for a player, and
`bgcobserver` for the read-only view. No two roles SHALL share a name, and no
role SHALL be named after the file it happens to live in.

#### Scenario: Every role has its own command

- **WHEN** the package is installed
- **THEN** `bgcserver`, `bgcclient` and `bgcobserver` are each available as a
  command
- **AND** each one starts the role it names

#### Scenario: A role names itself by its command

- **WHEN** a role prints its prompt, its usage or an argument error
- **THEN** it names itself by its installed command name
- **AND** the name does not depend on the path the command was invoked by

### Requirement: Games Are Found Relative To The Working Directory

The system SHALL resolve a game against the working directory the command was
run in, not against wherever the command itself was installed. A game number
therefore names `games/_<gameno>` beneath the current directory.

#### Scenario: Opening a game from the directory it lives in

- **WHEN** a role is started by command name in a directory holding `games/`
- **THEN** it reads and writes that game under that directory

#### Scenario: The install location does not hold games

- **WHEN** a role is started from a different working directory
- **THEN** it resolves the game against that directory
- **AND** it does not read or write games beneath wherever it was installed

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
