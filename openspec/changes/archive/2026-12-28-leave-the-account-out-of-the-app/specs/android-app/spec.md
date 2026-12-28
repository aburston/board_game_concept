# Spec Delta

## ADDED Requirements

### Requirement: The App Has No Account To See

No screen of the app SHALL name the account it plays as or offer to sign out, as
there is only ever one player and nobody else to sign in as.

#### Scenario: Looking for it

- **WHEN** the player opens the saves, the map, a level and settings in the app
- **THEN** there is no user name and no way to sign out on any of them

#### Scenario: An app updated

- **WHEN** an app that showed them is updated and opened again
- **THEN** they are gone, and the player's saves are as they were

## MODIFIED Requirements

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
