# Spec Delta

## ADDED Requirements

### Requirement: An Account Is Shown Only Where There May Be Another

A server SHALL say, to any client that asks who it is signed in as, whether it only
ever has one player. Where it has, the interface SHALL show no user name and no way
to sign out on any screen. Anywhere else both SHALL be shown as they are.

#### Scenario: A server with one player

- **WHEN** a player opens the saves, the map, a level or settings on a server that says it has one player
- **THEN** nothing on the screen names the account or offers to sign out

#### Scenario: Any other server

- **WHEN** a player opens the map or a level on a server started with `bgcapiserver`
- **THEN** their name and the way to sign out are there, as before
