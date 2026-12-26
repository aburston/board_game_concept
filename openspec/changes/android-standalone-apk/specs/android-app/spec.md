# Spec Delta

## Purpose

The game as an installable Android app: one file that holds everything needed
to play the campaign on a phone with no other machine and no network, what
opening it does, whose it is, and where it keeps what it is given.

## ADDED Requirements

### Requirement: The App Is The Whole Game

The app SHALL contain everything it needs to play: installing the one file
SHALL be the whole of the setup, and the app SHALL NOT require another app,
another machine, an account anywhere else, or a network connection, at
install, at first launch or afterwards.

The app SHALL show the same web interface a browser is served, as a client of
the same served contract, resolved by the same rules. A fight in the app
SHALL go turn for turn as the same fight goes anywhere else.

#### Scenario: First launch with no network

- **WHEN** the app is installed and opened on a phone in aeroplane mode
- **THEN** the game's first screen is shown, and a campaign level can be fought to its end

#### Scenario: The same fight as elsewhere

- **WHEN** a campaign step is fought in the app with a given army and formation
- **THEN** every turn and the outcome are the same as that step fought with the same army and formation through a browser against `bgcapiserver`

### Requirement: The App Opens Signed In As Its One Player

The app SHALL keep one local player account, made the first time the app is
opened, and SHALL open signed in as that account every time. It SHALL NOT
show the sign-in screen on launch, ask for a username or password, or require
a password to be changed before play. The account SHALL be an ordinary player
account, entitled to nothing a registered player is not.

#### Scenario: First launch

- **WHEN** the app is opened for the first time
- **THEN** the player is taken to their campaign without being asked to sign in or register

#### Scenario: A later launch

- **WHEN** the app is closed and opened again
- **THEN** the player is signed in as the same account, with the campaign as they left it

#### Scenario: Opened after signing out

- **WHEN** the player signs out in the page and then closes and reopens the app
- **THEN** the app opens signed in again

### Requirement: What The App Is Given Is Kept

The app SHALL keep games, the account and campaign progress in storage that
belongs to the app alone. They SHALL survive the app being closed, being
stopped by the system, the phone restarting, and a newer build of the app
being installed over it. Nothing committed SHALL be lost by the app being
stopped at any moment.

#### Scenario: Stopped by the system

- **WHEN** the app is sent to the background, stopped by the system, and opened again
- **THEN** every level won before is still won, and the army is as it was saved

#### Scenario: Updated

- **WHEN** a newer build of the app is installed over an older one
- **THEN** it installs without the older one being removed first, and the campaign is as it was

### Requirement: The App Answers Only To Itself

The game's server inside the app SHALL be reachable from the phone it runs on
and from nowhere else. The app SHALL NOT ask for any permission beyond what
reaching its own server needs, and SHALL NOT send anything off the phone.

#### Scenario: Another device on the same network

- **WHEN** the app is running on a phone joined to a Wi-Fi network
- **THEN** a request to the phone from another device on that network is not answered by the game

#### Scenario: Permissions

- **WHEN** the app is installed
- **THEN** the player is asked to grant nothing

### Requirement: The App Says When It Cannot Start

When the game inside the app cannot be started, the app SHALL say so on the
screen, in words, with the reason it was given, rather than showing a blank
page or closing.

#### Scenario: The server fails to start

- **WHEN** the app is opened and its server cannot be started
- **THEN** the screen says the game could not be started and why

### Requirement: The Phone's Back Goes Back

The phone's back action SHALL return to the screen the player was on before,
and SHALL leave the app only from the first screen.

#### Scenario: Back from a level

- **WHEN** the player opens a level from the campaign map and presses back
- **THEN** the campaign map is shown

### Requirement: Everything The Campaign Needs Can Be Done By Touch

Every action needed to play the campaign from its first level to its last -
building an army, writing a program, fighting, and watching a fight turn by
turn - SHALL be possible on a touchscreen with no physical keyboard.

#### Scenario: Watching a fight

- **WHEN** a fight has been resolved and its replay is open on a phone
- **THEN** the player can step a turn forward and back, play and pause, and reach the first and last turn by touch

### Requirement: The Installable File Is Built From The Repository

The repository SHALL build the installable file with one documented command,
and its continuous integration SHALL build it and keep it where it can be
downloaded. Every build SHALL be signed with the same key, so that any build
installs over any earlier one.

#### Scenario: A push

- **WHEN** a commit is pushed
- **THEN** an installable file built from that commit can be downloaded from the run

#### Scenario: Two builds

- **WHEN** a build from one commit is installed and then a build from a later commit
- **THEN** the second installs over the first

### Requirement: The Current Build Has One Lasting Address

The current build of the default branch SHALL be published at one address
that does not change from build to build. Following it on a phone SHALL
download the installable file itself - not an archive holding it - without
signing in to anything, and it SHALL NOT stop working with age. The README
SHALL give that address, as a link and as a QR code of it, with what a person
has to allow on a phone to install from it.

A build of any other branch SHALL NOT replace what that address gives.

#### Scenario: Followed on a clean phone

- **WHEN** a person who has no GitHub account opens the address in a phone's browser
- **THEN** the installable file is downloaded, and tapping it offers to install the app

#### Scenario: A newer build

- **WHEN** a commit is pushed to the default branch and its build succeeds
- **THEN** the same address gives the build of that commit

#### Scenario: A push to another branch

- **WHEN** a commit is pushed to a branch that is not the default branch
- **THEN** the address still gives the default branch's build

#### Scenario: A build that fails

- **WHEN** a commit is pushed to the default branch and its build fails
- **THEN** the address still gives the last build that succeeded
