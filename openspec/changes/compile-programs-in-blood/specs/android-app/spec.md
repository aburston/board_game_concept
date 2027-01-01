## ADDED Requirements

### Requirement: The Blood App Installs Beside The Python App

The game SHALL be offered as two Android apps, one that compiles programs with
Python and one that compiles them with Blood. Both SHALL be installable on one
phone at once. The Blood app's app ID SHALL be the Python app's followed by
`.blood`, and the name shown for it SHALL be the Python app's followed by
"Blood".

#### Scenario: Installing the second app

- **WHEN** the Blood app is installed on a phone that has the Python app
- **THEN** both are on the phone, each under its own name
- **AND** the Python app and its saves are as they were

#### Scenario: Updating one of them

- **WHEN** a newer build of either app is installed
- **THEN** that app is updated and the other is not changed

#### Scenario: The licences shortcut

- **WHEN** the licences shortcut of either app is used with both installed
- **THEN** that app's own licences are shown

### Requirement: Both Apps Can Be Open At Once

The Blood app SHALL serve its page on port 45680 and the Python app on port
45679, each on the phone's loopback address only.

#### Scenario: Opening one after the other

- **WHEN** one app is open and the other is opened
- **THEN** both are running, and a level can be fought in each

#### Scenario: One app asks the other

- **WHEN** a request carrying one app's proof is sent to the other app's port
- **THEN** it is refused

### Requirement: Each App Keeps Its Own Saves

Saves, settings and progress made in one app SHALL NOT appear in the other, and
removing one app SHALL NOT remove what the other keeps.

#### Scenario: A first opening

- **WHEN** the Blood app is opened for the first time on a phone with progress in the Python app
- **THEN** its saves are empty, and the Python app's are as they were

#### Scenario: Removing one

- **WHEN** the Blood app is uninstalled
- **THEN** the Python app opens with its saves

### Requirement: The Phones The Blood App Runs On

The Blood app SHALL install and run on 64-bit ARM phones with Android 9 or
later. The Python app SHALL still install on Android 7 or later.

#### Scenario: A phone with Android 9

- **WHEN** the Blood app is installed on a 64-bit ARM phone with Android 9 and opened
- **THEN** it opens, and a level whose units run programs can be fought

#### Scenario: A phone with Android 8

- **WHEN** both apps are tried on a 64-bit ARM phone with Android 8.1
- **THEN** the Python app installs, and Android refuses the Blood app

### Requirement: The Blood App Compiles With Blood

The Blood app SHALL compile every program with the Blood compiler, and SHALL
say that it cannot start if that compiler cannot be loaded.

#### Scenario: The compiler is missing

- **WHEN** the Blood app is opened and its compiler cannot be loaded
- **THEN** the screen says the game could not be started, and why
