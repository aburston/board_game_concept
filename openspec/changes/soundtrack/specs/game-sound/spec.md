# Spec Delta

## ADDED Requirements

### Requirement: Music And Effects Have Their Own Volumes

The volume control SHALL set the music and the effects apart from one another,
each down to nothing, and SHALL begin with the music the quieter of the two.
Turning sound off SHALL silence both. Both volumes SHALL be remembered by the
browser as the volume of the effects is.

#### Scenario: Effects alone

- **WHEN** a player turns the music down to nothing and starts a fight
- **THEN** strikes and explosions are heard without music, and the turns keep their pace

#### Scenario: Off and on again

- **WHEN** a player who has set the two apart presses `M` twice
- **THEN** both go silent, and both come back as they were set

#### Scenario: Music brought back during a fight

- **WHEN** a player turns the music up from nothing while a fight is being shown
- **THEN** it is heard on the beat the turns are being shown on

#### Scenario: A browser that remembers only the effects

- **WHEN** a player who set the volume before there was music opens the game
- **THEN** the effects are as they were set, sound that was off is still off, and the music is at its first volume
