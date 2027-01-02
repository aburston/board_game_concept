# android-app Specification

## Purpose

The game as an installable Android app: one file that holds everything needed
to play the campaign on a phone with no other machine and no network, what
opening it does, whose it is, and where it keeps what it is given.

## Requirements

### Requirement: The App Listens Only On Loopback

While it runs, the app SHALL accept connections on the phone's own loopback
address and on no other address, over any protocol. Nothing a player, a
setting or another app can do SHALL widen that.

#### Scenario: Everything the app has open

- **WHEN** the app is open on its campaign and every socket belonging to it is listed
- **THEN** exactly one accepts connections, and it is bound to `127.0.0.1`

#### Scenario: The phone's network address

- **WHEN** the phone is joined to a network and a connection is made to the game's port at the phone's address on that network
- **THEN** the connection is refused

### Requirement: The App's Server Answers Only The App

The server inside the app SHALL refuse every request that does not prove it
comes from the app's own page, whatever its path or method, including those
the served contract answers without an account. A refusal SHALL carry nothing
of the game, and a refused request SHALL change nothing that is kept.

#### Scenario: Another app asks for the page

- **WHEN** another app on the phone requests the game's page, or any path that needs no account, without the proof
- **THEN** it is refused, and the answer does not contain the page or anything of the game

#### Scenario: Another app tries to register

- **WHEN** another app on the phone sends a registration without the proof
- **THEN** it is refused, and no account is made

#### Scenario: An account's token alone

- **WHEN** a request carries a valid account token but not the proof
- **THEN** it is refused

#### Scenario: A web page in the phone's browser

- **WHEN** a page from elsewhere, open in the phone's browser, gets a request to the game's port under any host name
- **THEN** it is refused

#### Scenario: The player plays

- **WHEN** the player opens the app, and fights a level
- **THEN** the page is answered throughout, as it was before this requirement

### Requirement: The Proof Is New Each Time And Kept By The App

What proves a request comes from the app SHALL be unguessable, SHALL be made
afresh each time the server is started, and SHALL NOT be written to the game's
storage, shown to the player, or readable by script in the page.

#### Scenario: A key from an earlier run

- **WHEN** the app is stopped and opened again, and a request carries the proof from the run before
- **THEN** it is refused

#### Scenario: The screen is made again

- **WHEN** the system makes the app's screen again while its server is still running
- **THEN** the page opens on the campaign and is answered

### Requirement: Other Servers Are Unchanged

A server started with `bgcapiserver` SHALL NOT ask for the app's proof, and
SHALL answer as the served contract says.

#### Scenario: A browser and a server in a terminal

- **WHEN** a browser with no credential opens a server started with `bgcapiserver`
- **THEN** it is given the page, and can register and sign in

### Requirement: The App Offers No Multiplayer

The app SHALL be the campaign alone: no screen of it SHALL link to the lobby or to
a multiplayer game, or name multiplayer, and no address SHALL lead there. Games
kept in the app from before SHALL be left as they are and not deleted.

#### Scenario: Looking for it

- **WHEN** the player opens the map, a level of each chapter, settings and the result of a fight in the app
- **THEN** there is no link to multiplayer on any of them

#### Scenario: An app updated while in the lobby

- **WHEN** the app was last closed on the lobby and is opened again after an update
- **THEN** the player is asked which save to play

#### Scenario: The same version in a browser

- **WHEN** the same version of the game is served by `bgcapiserver` and opened in a browser
- **THEN** multiplayer is offered as before

### Requirement: The App Has No Account To See

No screen of the app SHALL name the account it plays as or offer to sign out, as
there is only ever one player and nobody else to sign in as.

#### Scenario: Looking for it

- **WHEN** the player opens the saves, the map, a level and settings in the app
- **THEN** there is no user name and no way to sign out on any of them

#### Scenario: An app updated

- **WHEN** an app that showed them is updated and opened again
- **THEN** they are gone, and the player's saves are as they were

### Requirement: The App Runs Without Python

The Android app on the Blood branch SHALL carry no Python. Its own server SHALL be the Blood one.

#### Scenario: What the app carries

- **WHEN** the built app is unpacked
- **THEN** it holds no Python file and no Python library
