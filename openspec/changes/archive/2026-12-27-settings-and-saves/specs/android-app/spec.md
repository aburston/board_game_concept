# Spec Delta

## ADDED Requirements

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
