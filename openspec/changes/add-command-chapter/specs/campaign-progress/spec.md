# Spec Delta

## MODIFIED Requirements

### Requirement: A Chapter Opens The Next

The first level of Basics SHALL be open to every campaign, and each later one
SHALL open when the one before it is first won, and in no other way. Winning the last level of Basics
SHALL open the first step of Workshop, and winning the last step SHALL open the
first level of Command and the first eight of Freeplay. Until Workshop is open an account SHALL be refused a type in its
army, being told which level opens it.

#### Scenario: From Basics to Workshop

- **WHEN** an account wins the eighth level of Basics for the first time
- **THEN** the first step of Workshop may be fought and a type may be added

#### Scenario: Trying to go ahead

- **WHEN** a new account that has won two levels of Basics asks to fight the fourth, the first step or a doctrine
- **THEN** each is refused, saying what must be won first

#### Scenario: A type too soon

- **WHEN** a new account adds a type to its army
- **THEN** it is refused, saying that winning Basics opens it

#### Scenario: From Workshop to Command

- **WHEN** an account wins the last step of Workshop for the first time
- **THEN** the first level of Command and the first eight levels of Freeplay may be fought, and no other level of either
